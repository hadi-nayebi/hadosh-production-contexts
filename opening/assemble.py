"""Assemble one continuous timeline at 30 fps. Never concatenate AAC tracks."""
from pathlib import Path
import subprocess as sp, json,os, sys
R=Path(__file__).resolve().parent
work=Path(os.environ.get('CACHE','/tmp/opening')).resolve()
folder=Path(os.environ.get('OPENING_DIR',str(R))).resolve()
unit1=folder/'Direction-01-R3.mp4'
firstwav=Path(os.environ.get('FIRST_MIX',str(folder/'Unit-01.wav'))).resolve()
def ff(*a):sp.run(['ffmpeg','-nostdin','-v','error','-y',*map(str,a)],check=True)
def check(path,n):
 info=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,codec_name,width,height,duration,start_time,avg_frame_rate,sample_rate,nb_frames','-of','json',str(path)]))
 a=info['streams']
 v=a[0]
 assert [v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames'])]==[1280,720,'30/1',n],info
 for t in a:
  assert abs(float(t['duration'])-n/30)<.002 and abs(float(t['start_time']))<.0001,info
 if len(a)>1:assert len(a)==2 and int(a[1]['sample_rate'])==48000
 print(path.name,n,path.stat().st_size,flush=True)
frames=[0,1290,2782,4145,1908]
def clip(i):
    n=frames[i]
    v=work/f'u{i}/picture.mp4'
    wav=R/f'sound/u{i}.wav'
    edition='R4'
    out=folder/f'Direction-{i:02}-{edition}.mp4'
    check(v,n)
    ff('-i',v,'-i',wav,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart','-metadata',f'title=Direction • Section Zero • Unit {i}',out)
    check(out,n)
def opening():
    check(unit1,1290)
    first=work/'first.mp4'
    ff('-i',unit1,'-map','0:v','-c','copy',first)
    pictures=[first]+[work/f'u{u}/picture.mp4' for u in (2,3,4)]
    waves=[firstwav]+[R/f'sound/u{u}.wav' for u in (2,3,4)]
    listing=work/'picture-list.txt'
    listing.write_text(''.join("file '"+str(p)+"'\n" for p in pictures))
    args=['-f','concat','-safe','0','-i',listing]
    for p in waves:args+=['-i',p]
    fx=''.join(f'[{i}:a]atrim=end_sample={frames[i]*1600},asetpts=PTS-STARTPTS[a{i}];' for i in range(1,5))
    fx+='[a1][a2][a3][a4]concat=n=4:v=0:a=1[a]'
    out=folder/'Direction-Opening-R4.mp4'
    ff(*args,'-filter_complex',fx,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart','-metadata','title=Direction • Section Zero • Opening',out)
    check(out,sum(frames))
if __name__=='__main__':
 for item in sys.argv[1:] or ['2','3','4','all']:
    if item=='all':opening()
    else:clip(int(item))
