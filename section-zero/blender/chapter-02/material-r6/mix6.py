import script3 as S, audio4 as A
from pathlib import Path as P
import json,numpy as np
from timeline5 import FRAMES
A.OUT=P('final6/sound')
voice=S.decode(A.OUT/'Voice.flac')
bed=S.decode(A.OUT/'Bed.flac',2)
assert len(bed)==len(voice)==FRAMES*1600
mix=bed.astype(np.int32)+voice
peak=int(np.max(abs(mix)));assert peak<32767,peak
print('peak',peak)
pcm=A.write_flac('Chapter',mix)
P('final6/qa/mix.json').write_text(json.dumps(dict(samples=len(mix),channels=2,sample_peak=peak,pcm=pcm),indent=1))
