import sys,json,base64,subprocess,os
from pathlib import Path
from playwright.sync_api import sync_playwright
def render(out,start,end,samples=None,w=1280,h=720,fps=30):
 import threading,http.server,functools
 srv=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(Path(__file__).resolve().parent)));threading.Thread(target=srv.serve_forever,daemon=True).start()
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path=os.environ.get('CHROME_BIN','chromium'),args=['--no-sandbox','--disable-dev-shm-usage','--force-device-scale-factor=1'])
  page=b.new_page(viewport={'width':w,'height':h});page.on('pageerror',lambda e:print(e,flush=True))
  page.goto(f'http://127.0.0.1:{srv.server_port}/');page.wait_for_function("window.filmPlayer?.ready || document.querySelector('#message')?.textContent.length",timeout=30000)
  assert page.evaluate('filmPlayer.ready'),page.locator('#message').text_content()
  page.evaluate("document.querySelector('#action').style.display='none'")
  cd=page.context.new_cdp_session(page)
  if samples is None:
   proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-framerate',str(fps),'-i','-','-c:v','libx264','-threads','2','-crf','17','-preset','veryfast','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
  for f in samples if samples is not None else range(start,end):
   page.evaluate('(t)=>filmPlayer.seek(t)',f/fps)
   im=base64.b64decode(cd.send('Page.captureScreenshot',{'format':'jpeg','quality':92,'optimizeForSpeed':True})['data'])
   if samples is not None:Path(f'{out}/{f}.jpg').write_bytes(im)
   else:proc.stdin.write(im)
  if samples is None:proc.stdin.close();assert proc.wait()==0
  b.close()

if __name__ == "__main__":
 import tempfile
 base=Path(__file__).resolve().parent
 manifest=json.loads((base/'video.json').read_text())
 if len(manifest['units']) != 1: raise ValueError('Export one selected unit per pass.')
 unit_path=base/manifest['units'][0]['src']
 unit=json.loads(unit_path.read_text())
 def layers(node):
  yield node
  for child in node.get('children',[]): yield from layers(child)
 fps=manifest['fps']
 with tempfile.TemporaryDirectory() as temp:
  video=Path(temp)/'silent.mp4'
  render(str(video),0,round(unit['duration']*fps),fps=fps)
  cmd=['ffmpeg','-v','error','-y','-i',str(video)]
  filters=[]; streams=[]
  for n in layers(unit['root']):
   if n.get('type')!='audio' or n.get('mute'): continue
   idx=len(streams)+1
   first,last=n.get('time',[0,unit['duration']])
   gain=n.get('gain',1)
   if not isinstance(gain,(float,int)): raise ValueError('Offline mix needs a constant gain for this export.')
   cmd+=['-i',str(unit_path.parent/unit['assets'][n['asset']]['src'])]
   filters.append(f"[{idx}:a]atrim=start={n.get('sourceStart',0)}:duration={last-first},asetpts=PTS-STARTPTS,volume={gain},adelay={round(1000*first)}:all=1[s{idx}]")
   streams.append(f'[s{idx}]')
  if streams:
   filters.append(''.join(streams)+f'amix=inputs={len(streams)}:normalize=0[a]')
   cmd+=['-filter_complex',';'.join(filters),'-map','0:v:0','-map','[a]','-c:a','aac','-b:a','160k']
  subprocess.run(cmd+['-c:v','copy','-movflags','+faststart',sys.argv[1]],check=True)
