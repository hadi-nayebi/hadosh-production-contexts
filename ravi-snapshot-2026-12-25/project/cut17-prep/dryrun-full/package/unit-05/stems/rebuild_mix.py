"""Run python3 rebuild_mix.py [path/to/new-mix.wav]. Uses Python 3 and NumPy."""
import argparse, hashlib, json, wave
from pathlib import Path
import numpy as np
base=Path(__file__).resolve().parent
rate=48000
samples_per_frame=1600

def samples(path,channels,n_frames):
    with wave.open(str(path),'rb') as f:
        assert (f.getnchannels(),f.getframerate(),f.getsampwidth(),f.getnframes())==(channels,rate,3,n_frames*samples_per_frame),f"{path.name} must have exactly {n_frames*1600} samples, PCM24, {channels} ch, 48 kHz"
        b=np.frombuffer(f.readframes(f.getnframes()),dtype='u1').reshape(-1,channels,3).astype('i4')
    return b[:,:,0] + (b[:,:,1]<<8) + ((b[:,:,2]<<24)>>8)

def mix(output):
    manifest=json.loads((base/'u5-strips.json').read_text())
    bed=samples(base/'u5-score.wav',2,manifest['frames'])
    end=0
    for cue in manifest['strips']:
        a=cue['start']-1; b=cue['end']
        assert end<=a<b<=manifest['frames'],cue
        stem=(base/cue['file']).resolve()
        assert stem.parent==base
        bed[a*samples_per_frame:b*samples_per_frame] += samples(stem,1,b-a)
        end=b
    assert bed.min()>=-8388608 and bed.max()<8388608,'Mix clips. Lower the replacement voice or score level.'
    if output.exists():
        raise FileExistsError(f'{output} exists. Choose a fresh destination.')
    with wave.open(str(output),'wb') as f:
        f.setframerate(rate)
        f.setsampwidth(3)
        f.setnchannels(2)
        f.writeframes(bed.astype('<i4').view('u1').reshape(-1,4)[:,:3].tobytes())
    print(hashlib.sha256(output.read_bytes()).hexdigest(),output)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path,nargs='?',default=base/'Unit5-review.wav')
    mix(parser.parse_args().output)
