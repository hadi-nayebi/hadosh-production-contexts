"""Leave the centered workshop narration in place and shape the stereo room bed."""
import argparse
import json
import tempfile
from pathlib import Path
import subprocess as sp
import numpy as np
from scipy.io.wavfile import write

RATE=48000
FRAMES=9137
SAMPLES=FRAMES*1600


def decode(file):
    raw=sp.check_output(["ffmpeg","-v","error","-i",str(file),"-vn","-ar",str(RATE),"-ac","2","-f","f32le","-"])
    return np.frombuffer(raw,dtype='<f4').reshape(-1,2)[:SAMPLES]


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("picture",type=Path)
    cli.add_argument("original",type=Path)
    cli.add_argument("output",type=Path)
    args=cli.parse_args()
    source=decode(args.original)
    assert len(source)==SAMPLES
    middle=np.mean(source,axis=1)
    lateral=(source[:,0]-source[:,1])*.5
    for row in json.loads(Path(__file__).with_name("opening-audio-cues.json").read_text()):
        a,b=(round(row[k]*RATE) for k in ("start","end"))
        size=b-a
        pulse=np.linspace(0,1,size)
        slope=np.minimum(pulse/.25,(1-pulse)/.31)
        slope=np.clip(slope,0,1)
        lateral[a:b]*=1-slope*slope*(3-2*slope)*row["attenuation"]
    adjusted=np.column_stack((middle+lateral,middle-lateral)).astype('f4')
    assert float(np.max(np.abs(np.mean(adjusted,axis=1)-middle)))<1e-6
    with tempfile.TemporaryDirectory() as name:
        wav=Path(name)/"audio.wav"
        write(wav,RATE,adjusted)
        sp.run(["ffmpeg","-v","error","-nostdin","-y","-i",str(args.picture),"-i",str(wav),
                "-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-b:a","192k",
                "-movflags","+faststart",str(args.output)],check=True)


if __name__=="__main__":
    main()
