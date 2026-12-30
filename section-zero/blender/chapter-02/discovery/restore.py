"""Recover the signed R2 sound master from its two lossless stems, then rebuild the revised chapter."""
import script3 as mx,hashlib,json
from pathlib import Path as P
from subprocess import run
import numpy as np
def restore():
 root=P('r2/sound')
 vocals=mx.decode(root/'media/Narration.flac')[:,0]
 bed=mx.decode(root/'media/Bed.flac',2)
 base=root/'Chapter2.wav'
 combined=bed.astype('i4')+vocals[:,None]
 assert abs(combined).max()<=32767
 if not base.exists():mx.write(base,combined.astype('<i2'))
 assert np.array_equal(mx.decode(base,2),combined)
 for x in 'AB':
  if not (P('r3/sound')/f'Chapter-{x}.flac').exists():raise ValueError('Unpack the scene archive into this folder before the rebuild.')
 mx.make()
 for x in 'AB':
  p=P(f'r3/sound/Chapter-{x}.wav')
  chip=mx.decode(p,2)
  dry=chip.astype('i4')-bed
  assert np.array_equal(dry[:,0],dry[:,1])
  assert np.array_equal(chip,mx.decode(p.with_suffix('.flac'),2))
  stem=p.with_name(f'Voice-{x}.flac')
  if not stem.exists():
   run(['ffmpeg','-v','error','-f','s16le','-ar','48000','-ac','1','-i','-','-compression_level','8',stem],input=dry[:,0].astype('<i2').tobytes(),check=True)
  assert np.array_equal(mx.decode(stem)[:,0],dry[:,0])
  print('Verified lossless music + dry narration',x)
if __name__=='__main__':restore()
