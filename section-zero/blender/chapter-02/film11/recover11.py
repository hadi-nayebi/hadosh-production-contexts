"""Recover editable native cache windows from a checked master. Does not decode or encode video."""
from render_all11 import windows, W, ROOT, FRAMES
from join11 import digest,video_info,check
from pathlib import Path
import json,subprocess,argparse,tempfile
def extract(master,ref,spans):
 info=json.loads((ref/'qa/assembly.json').read_text())
 check(digest(master)==info['movie_sha256'],'The film must match the source edition.')
 table=ref/'qa/pictures.sha256'
 check(digest(table)==info['rgb_manifest_sha256'],'Invalid picture table.')
 h={int(i):x for x,i in map(str.split,table.read_text().splitlines())}
 config,pictures=video_info(master,info['frames'])
 W.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(dir=W) as d:
  for a,b,delta in spans:
   v=Path(d)/f'{a}.mp4';j=v.with_suffix('.json')
   first=a+delta
   command=['ffmpeg','-v','error','-nostdin','-xerror','-y','-ss',f'{(first-1)/30:.8f}','-i',str(master),'-map','0:v:0','-frames:v',str(b-a+1),'-an','-c:v','copy','-map_metadata','-1','-video_track_timescale','15360','-movie_timescale','48000','-movflags','+faststart',str(v)]
   subprocess.run(command,check=True)
   config2,packets=video_info(v,b-a+1)
   check((config2,packets)==(config,pictures[first-1:b+delta]),('cache differs',a,b))
   j.write_text(json.dumps([dict(frame=f,rgb=h[f+delta],source=master.name,source_frame=f+delta)for f in range(a,b+1)])+'\n')
   v.replace(W/v.name);j.replace(W/j.name)
   print('Verified',a,b,flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('film',type=Path)
 p.add_argument('--replace',action='store_true',help='Replace existing local edits with the delivered frames.')
 args=p.parse_args()
 extract(args.film,ROOT,[(a,b,0)for a,b in windows if args.replace or not ((W/f'{a}.mp4').exists() or (W/f'{a}.json').exists())])
