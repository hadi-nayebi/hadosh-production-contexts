"""Make a 315-frame preview of the existing Unit 8 R2 opening in a new folder.

    python opening78.py <extracted Unit 8 R2 root> <R2 PNG cache> <destination>

Uses the registered 100 percent, three-sample Cycles cache. The 48 kHz
stereo is cut in the quiet gap following the word "hypersphere".
"""
import argparse
from pathlib import Path
import hashlib
import json
import subprocess as sp
import wave
from join78 import info,check,sha
N=315
PROFILE='9046ac60678f674c258c030e15d9bfda824e3ea46f202612e1f8a6dc94a4318c'
BLEND='3f3979e4c857f39ba4b30780e60abfbc24c7d95f5e9fe9d1ac064c6392bd6389'
AUDIO='4b0ff169db6ecde82d522090f45c91edb8cfa7054b77836e8c642bc8f5ba4cea'

def make(root,cache,out):
    blend=root/'filmwork/unit8-final/Picture-08-GEN.blend'
    audio=root/'filmwork/audio/Unit-08.wav'
    check(sha(blend)==BLEND and sha(audio)==AUDIO,'This utility expects the registered Unit 8 R2 source')
    check((cache/'profile').read_text().strip()==PROFILE,'Unexpected render profile')
    digest=hashlib.sha256()
    for i in range(1,N+1):
        frame=cache/f'{i:05d}.png'
        digest.update(bytes.fromhex(sha(frame)))
    out.mkdir(parents=True,exist_ok=True)
    wav=out/'u8-open.wav'
    film=out/'u8-open.mp4'
    receipt=out/'u8-open.json'
    check(not any(p.exists() for p in [wav,film,receipt]),'Choose a new directory')
    with wave.open(str(audio),'rb')as a,wave.open(str(wav),'wb')as b:
        b.setparams(a.getparams())
        data=a.readframes(N*1600)
        check(len(data)==N*1600*6 and not any(data[-1600*6*12:]),'End the preview in silence')
        b.writeframes(data)
    sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-n','-threads','2','-filter_threads','2','-framerate','30','-start_number','1','-i',str(cache/'%05d.png'),'-i',str(wav),'-frames:v',str(N),'-vf','scale=1280:720:flags=lanczos:out_color_matrix=bt709,setsar=1,format=yuv420p','-c:v','libx264','-threads','3','-preset','fast','-crf','14','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-pix_fmt','yuv420p','-video_track_timescale','15360','-movie_timescale','48000','-movflags','+faststart','-c:a','aac','-ar','48000','-ac','2','-b:a','256k',str(film)],check=True)
    n,header=info(film,wav)
    check(n==N,'Wrong opening duration')
    record=dict(scene_sha256=BLEND,original_audio_sha256=AUDIO,profile=PROFILE,frames=N,samples=N*1600,seconds=N/30,png_hashes_sha256=digest.hexdigest(),movie_sha256=sha(film),pcm_sha256=sha(wav),avc=header)
    receipt.write_text(json.dumps(record,indent=2)+'\n')
    print(receipt)

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for arg in ('source','cache','out'):cli.add_argument(arg,type=Path)
    a=cli.parse_args()
    make(a.source,a.cache,a.out)
