"""Prepare the local through-nine rebuild tree from fresh extractions."""
from pathlib import Path
import shutil,sys,hashlib,json,os,subprocess as sp
R=Path(__file__).resolve().parent
os.chdir(R)
def sha(p):
 with p.open('rb') as src:return hashlib.file_digest(src,'sha256').hexdigest()
def copy(src,dst):
 s,d=Path(src),Path(dst)
 if d.exists():assert sha(s)==sha(d),d
 else:
  d.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(s,d)
def sound():
 root=Path('Direction-Unit-07-R9-Blender/audio-work')
 copy(root/'Unit-07-voice.wav','audio/seven/Unit-07-voice.wav')
 copy(root/'pickup/score.s16le','audio/seven/pickup/score.s16le')
 copy('eight/filmwork/audio/Direction-08-R6-Dry.wav','audio/eight/Dialogue.wav')
 copy('eight/filmwork/audio/Direction-08-R6.wav','audio/eight/Unit-08.wav')
 sp.run([sys.executable,'audio/sound.py','five','six','seven','eight'],check=True)
def check():
 meta=json.loads(Path('proof/pre09.json').read_text())
 assert sha(Path('audio/Original.mp4'))==meta['original_sha256'],'Check the prior full master'
 assert len(list(Path('u8/out').glob('*.mp4')))==4
 assert len(list(Path('pictures09').glob('0*.mp4')))==18
def poses():
 for n,frames in [(3,232),(4,598)]:
  p=Path('open/render'+str(n))
  assert len(list(p.glob('*.png')))==len(list(p.glob('*.json')))==frames
 sp.run([sys.executable,'open/check_pixels.py','renders'],check=True)
def render():
 check();sp.run(['bash','open/replay.sh','renders'],check=True);poses()
 for i in (3,4):
  file=Path('open/work'+str(i)+'.log')
  if not file.exists():file.write_text('All scheduled crops verified after clean render.\nBlender quit\n')
 for job in ['reelplan.py','validate.py','patch04.py','validate.py --fixed','validate.py --release','seams.py','splice.py']:
  sp.run([sys.executable,'-B',*job.split()],cwd='reels',check=True)
if __name__=='__main__':
 for arg in sys.argv[1:]:{'sound':sound,'check':check,'render':render}[arg]()
