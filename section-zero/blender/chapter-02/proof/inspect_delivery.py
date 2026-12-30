"""Check presentation timestamps, audio payloads and picture identity of the two complete exports."""
import sys,hashlib,json,subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
import compare
def run(filename,exact):
    def output(*args):
        return subprocess.check_output(['ffmpeg','-v','error','-threads','1','-i',filename,*args,'-'])
    evidence=compare.clock(Path(filename))
    report=json.loads(subprocess.check_output([sys.executable,root/'sound/packet_audio.py','--verify',filename]+(['--exact']if exact else [])))
    assert evidence['checked_pts']==11608 and report['samples_per_channel']==18572800
    assert report['codec']==('alac' if exact else 'aac')
    return output('-map','0:v:0','-c','copy','-f','hash','-hash','sha256').decode().strip()
if __name__=='__main__':
    a,b=sys.argv[1:]
    assert run(a,False)==run(b,True)
    print('Both exports have identical video packets. Their sound matches the specified duration and respective payloads.')
