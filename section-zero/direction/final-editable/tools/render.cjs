// Usage: node tools/render.cjs output.mp4 [firstFrame endFrameExclusive [query]]
// The renderer asks the player for every frame and its audio graph on the same clock.
'use strict';
const fs = require('node:fs'), path = require('node:path'), os = require('node:os');
const {once} = require('node:events'), {spawn} = require('node:child_process');
const {chromium} = require('playwright');
const root = fs.realpathSync(path.join(__dirname,'..'));
const [dest, first='0', last, query=''] = process.argv.slice(2);
const movie = require('../video.json');
const from = Number(first), to = Number(last ?? movie.frameCount);
const rate = movie.audio.sampleRate, fps = movie.fps;
const sample = f => Math.round(f * rate / fps);
if (!dest || !/\.mp4$/i.test(dest) || fs.existsSync(dest)) throw Error('Choose a new .mp4 path');
if (![from,to].every(Number.isSafeInteger) || from < 0 || from >= to || to > movie.frameCount)
  throw Error('Invalid frame interval');

async function main(){
  const temp = fs.mkdtempSync(path.join(os.tmpdir(),'capture-'));
  const pcm = path.join(temp,'mix.f32le');
  const url = 'http://film.localhost/';
  let browser, encoder;
  try {
    browser = await chromium.launch({executablePath: process.env.CHROMIUM || undefined,
      args:['--no-proxy-server','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader',
        '--enable-unsafe-swiftshader','--disable-background-timer-throttling',
        '--disable-renderer-backgrounding','--disable-gpu-compositing']});
    const page = await browser.newPage({viewport:{width:movie.frame[0],height:movie.frame[1]}});
    const cdp = await page.context().newCDPSession(page);
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    await page.route('**/*',async route=>{
      const req = route.request(), loc = new URL(req.url());
      if (loc.origin===new URL(url).origin && req.method()==='GET') {
        const name = decodeURIComponent(loc.pathname.slice(1))||'index.html';
        const abs = path.resolve(root,name);
        if (fs.existsSync(abs) && fs.realpathSync(abs).startsWith(root+path.sep) && fs.statSync(abs).isFile())
          return route.fulfill({path:abs});
      }
      errors.push('Missing or nonlocal dependency '+loc.pathname);
      return route.abort();
    });
    await page.exposeFunction('writeAudioChunk',data=>fs.appendFileSync(pcm, Buffer.from(data,'base64')));
    await page.goto(url+(query?'?'+query.replace(/^\?/,''):''));
    await page.waitForFunction(()=>window.filmPlayer?.ready||!document.querySelector('#message').hidden,null,{timeout:120000});
    await page.evaluate(async ({rate,start,end})=>{
      if(!filmPlayer.ready) throw Error(document.querySelector('#message').textContent);
      if(Math.round(filmPlayer.duration*manifest.fps)!==manifest.frameCount) throw Error('Duration mismatch');
      document.querySelector('#action').hidden=true;
      document.querySelector('#bar').style.display='none';
      // Mix on the full timeline so an excerpt includes the middle of any fade.
      soundContext=new OfflineAudioContext(2,end+rate,rate);
      scheduleSound(0);
      const latency=Math.round(soundOrigin*rate);
      if(latency<0 || latency>rate) throw Error('Unexpected audio lead');
      const mixed=await soundContext.startRendering();
      const left=mixed.getChannelData(0), right=mixed.getChannelData(1);
      for(let i=start;i<end;i+=rate*4){
        const n=Math.min(rate*4,end-i), pair=new Float32Array(n*2);
        for(let j=0;j<n;j++){
          pair[2*j]=left[i+j+latency]; pair[2*j+1]=right[i+j+latency];
        }
        const bytes=new Uint8Array(pair.buffer);
        let binary='';
        for(let k=0;k<bytes.length;k+=16384) binary+=String.fromCharCode(...bytes.subarray(k,k+16384));
        await window.writeAudioChunk(btoa(binary));
      }
    },{rate,start:sample(from),end:sample(to)});
    if(fs.statSync(pcm).size!==8*(sample(to)-sample(from))) throw Error('Truncated mix');
    if(errors.length) throw Error(errors.join('\n'));
    encoder=spawn('ffmpeg',['-nostdin','-v','error','-n','-f','image2pipe','-vcodec','mjpeg',
      '-framerate',String(fps),'-i','pipe:0','-f','f32le','-ar',String(rate),'-ac','2','-i',pcm,
      '-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-g',String(Math.round(fps*2)),
      '-c:a','aac','-b:a','176k','-movflags','+faststart',dest],{stdio:['pipe','ignore','inherit']});
    encoder.stdin.on('error',e=>errors.push(e.message));
    const closed=once(encoder,'close').catch(e=>{errors.push(e.message);return [-1]});
    for(let i=from;i<to;i++){
      await page.evaluate(async frame=>{
        filmPlayer.renderFrame(frame/manifest.fps+1e-8);
        const pending=Array.from(document.images).filter(im=>im.src&&!im.complete&&im.getBoundingClientRect().width);
        await Promise.all(pending.map(im=>im.decode()));
        document.body.offsetWidth;
      },i);
      const frame=await cdp.send('Page.captureScreenshot',{format:'jpeg',quality:96,optimizeForSpeed:true});
      if(errors.length || encoder.exitCode!==null) throw Error(errors.join('\n')||'Encoder exited');
      if(!encoder.stdin.write(Buffer.from(frame.data,'base64'))) await once(encoder.stdin,'drain');
      if((i-from)%300===0) console.log('Frame',i,'of',to);
    }
    encoder.stdin.end();
    const [code]=await closed;
    if(code!==0||errors.length) throw Error(errors.join('\n')||'Encoder failed');
    console.log('Saved',dest,to-from,'frames');
  } finally {
    if(encoder && encoder.exitCode===null) encoder.kill();
    if(browser) await browser.close();
    fs.rmSync(temp,{recursive:true,force:true});
  }
}
main().catch(e=>{console.error(e);process.exitCode=1});
