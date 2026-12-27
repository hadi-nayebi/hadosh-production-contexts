import librosa, numpy as np, soundfile as sf, json, sys
def load(p, sr=22050):
    y, s = librosa.load(p, sr=sr, mono=True); return y, s
y, sr = load('work/u1src/u1audio/score.wav')
print('score dur', len(y)/sr)
tempo, beats = librosa.beat.beat_track(y=y, sr=sr, units='time')
print('tempo', tempo, 'nbeats', len(beats))
d=np.diff(beats); print('ibi median', np.median(d), 'min', d.min(), 'max', d.max())
print('first beats', np.round(beats[:6],3))
# phase vs BEAT grid 3.53/8
B=3.53/8
print('residual vs grid(k*B-0.006):', np.round(((beats+0.006)/B - np.round((beats+0.006)/B))*B,3)[:40])
# rms envelope
rms=librosa.feature.rms(y=y, frame_length=2048, hop_length=512)[0]; t=librosa.times_like(rms, sr=sr, hop_length=512)
for s in range(0, int(len(y)/sr)+1, 2):
    m=(t>=s)&(t<s+2); print(f'{s:2d}s rms {20*np.log10(rms[m].mean()+1e-9):6.1f} dB')
