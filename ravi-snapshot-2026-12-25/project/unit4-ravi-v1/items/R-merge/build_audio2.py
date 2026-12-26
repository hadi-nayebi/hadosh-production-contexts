"""New mix = old mix - old shutter fx + fx shifted +7f. Bed/voice untouched by construction."""
import sys, os, json, subprocess as sp
import numpy as np
H = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, H+'/kit'); import audio as KA
total = 1928*1600; SHIFT = 7*1600
def read(path):
    raw = sp.check_output(['ffmpeg','-v','error','-i',path,'-f','f32le','-ac','2','-ar','48000','-'])
    a = np.frombuffer(raw, dtype='<f4').reshape(-1,2).astype('float64')
    assert len(a) == total, (path, len(a))
    return a
def write(path, a):
    sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar','48000','-i','-',
            '-c:a','pcm_s24le',path], input=a.astype('<f4').tobytes(), check=True)
old = read(H+'/unit4-ravi-v1/work/audio/u4-v1.wav')
fx0 = read(H+'/clean-music/units/u4-effects.wav')
fx = np.zeros_like(fx0); fx[SHIFT:] = fx0[:-SHIFT]
mix = old - fx0 + fx
nz = np.nonzero(np.abs(fx).max(1) > 0)[0]
print('fx nonzero', nz[0], nz[-1], 'first frame', nz[0]/1600+1)
out = H+'/unit4-ravi-v1/work/audio/u4-v1-reviewfix.wav'; write(out, mix)
write(H+'/unit4-ravi-v1/work/audio/u4-v1-effects-reviewfix.wav', fx)
d = np.abs(mix-old).max(1); nz2 = np.nonzero(d > 1e-6)[0]
print('diff vs old: samples', nz2[0], nz2[-1], 'frames', round(nz2[0]/1600+1,2), round(nz2[-1]/1600+1,2), 'max', d.max())
mono = mix.mean(1); j = np.where(np.abs(np.diff(mono)) > 0.25)[0]
print('loudness', KA.loudness(out), 'clicks>', [round(i/48000,4) for i in j[:50]])
json.dump(dict(shutter_shift_frames=7, fx_first_sample=int(nz[0]), audible_onset_out=700.7, gain=0.346,
               loudness=KA.loudness(out)), open(out.replace('.wav','.json'),'w'), indent=1)
