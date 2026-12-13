// Frame-accurate capture of the HTML player: serves the branch, draws frame t, pipes PNGs to ffmpeg.
// node tools/render.mjs --out renders/x.mp4 [--from 0] [--to 151] [--noaudio] [--stills 1.0,2.0 --dir qa/stills] [--scale 1]
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import {spawn} from 'node:child_process';
import {createRequire} from 'node:module';
const require = createRequire('/home/claude/tools/chrom/');
const chromium = (m => m.default || m)(require('@sparticuz/chromium')); const puppeteer = require('puppeteer-core');
const A = Object.fromEntries(process.argv.slice(2).reduce((a,v,i,arr)=>{ if(v.startsWith('--')) a.push([v.slice(2), arr[i+1]&&!arr[i+1].startsWith('--')?arr[i+1]:true]); return a;},[]));
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const MIME = {'.html':'text/html','.js':'text/javascript','.json':'application/json','.png':'image/png','.jpg':'image/jpeg','.webp':'image/webp','.ttf':'font/ttf','.wav':'audio/wav'};
const srv = http.createServer((req,res)=>{ const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
  fs.readFile(p,(e,d)=>{ if(e){res.writeHead(404);res.end();return;} res.writeHead(200,{'Content-Type':MIME[path.extname(p)]||'application/octet-stream'}); res.end(d);}); });
await new Promise(r=>srv.listen(0,r)); const port = srv.address().port;
const browser = await puppeteer.launch({executablePath: await chromium.executablePath(), args: chromium.args, headless:'shell', defaultViewport:{width:1920,height:1080}});
const page = await browser.newPage();
page.on('console', m => console.log('[page]', m.text())); page.on('pageerror', e => console.log('[pageerror]', e.message));
await page.goto(`http://127.0.0.1:${port}/engine/index.html?capture=1&video=../video.json`);
await page.waitForFunction('window.FILM && window.FILM.ready', {timeout: 300000});
const meta = await page.evaluate(()=>({d:window.FILM.duration, fps:window.FILM.fps}));
const grab = async t => { const b64 = await page.evaluate(async t => { await window.FILM.frame(t); return document.getElementById('c').toDataURL('image/png').split(',')[1]; }, t); return Buffer.from(b64,'base64'); };
if (A.stills) {
  const dir = A.dir || 'qa/stills'; fs.mkdirSync(path.join(ROOT,dir),{recursive:true});
  for (const t of String(A.stills).split(',').map(Number)) { fs.writeFileSync(path.join(ROOT,dir,`t${t.toFixed(2).padStart(7,'0')}.png`), await grab(t)); console.log('still', t); }
} else {
  const from = +(A.from||0), to = +(A.to||meta.d), fps = meta.fps;
  const out = path.resolve(ROOT, A.out || 'renders/video.mp4'); fs.mkdirSync(path.dirname(out),{recursive:true});
  const ff = spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',String(fps),'-c:v','png','-i','-','-c:v','libx264','-preset','slow','-crf','14','-pix_fmt','yuv420p','-r',String(fps),out],{stdio:['pipe','inherit','inherit']});
  const n0 = Math.round(from*fps), n1 = Math.round(to*fps); const T=Date.now();
  for (let n=n0; n<n1; n++) { const buf = await grab(n/fps); if(!ff.stdin.write(buf)) await new Promise(r=>ff.stdin.once('drain',r));
    if (n%150===0) console.log(`frame ${n}/${n1} ${((Date.now()-T)/1000).toFixed(0)}s`); }
  ff.stdin.end(); await new Promise(r=>ff.on('close',r));
  const mix = path.join(ROOT, 'assets/audio/mix.wav');
  if (!A.noaudio && fs.existsSync(mix) && from === 0) {   // mux the mix; the picture stream is copied, not re-encoded
    const tmp = out.replace(/\.mp4$/, '.picture.mp4'); fs.renameSync(out, tmp);
    await new Promise(r => spawn('ffmpeg',['-y','-loglevel','error','-i',tmp,'-i',mix,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','320k','-ar','48000','-movflags','+faststart',out],{stdio:'inherit'}).on('close',r));
    fs.unlinkSync(tmp);
  }
  console.log('wrote', out);
}
await browser.close(); srv.close();
