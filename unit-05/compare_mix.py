import sys, pathlib, json
import scipy.io.wavfile as wf, numpy as np
R=pathlib.Path(__file__).resolve().parent
r,o=wf.read(sys.argv[2] if len(sys.argv)>2 else R/'Unit5.wav')
r2,y=wf.read(sys.argv[1])
assert r==r2==48000
print(o.shape,y.shape,o.dtype,y.dtype)

assert o.shape==y.shape and o.dtype==y.dtype
o=o>>8;y=y>>8
m=json.load(open(R/'stems/u5.json'))
for row in m['beats']:
 a=(row['start']-1)*1600;b=row['end']*1600
 dif=[]
 for j in (-1,0,1):
  d=o[a+4:b-4,0]-y[a+4+j:b-4+j,0];dif.append((int(abs(d).max()),round(float(np.std(d)),2)))
 print(row['id'],dif)
d=o-y
assert np.max(np.abs(d))<=1, 'VSE mix differs from preview master by more than 1 LSB'
print('max absolute 24-bit error',np.max(abs(d)), 'RMS error dBFS',20*np.log10(np.std(d)/8388608))
