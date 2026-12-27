"""W5b verify (F7a + F7c): music proof, old shutter gone, new onset on target, loudness = v1, voice identical to v1."""
import sys, os, json
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
H = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, H + '/kit'); import audio as KA
V1 = H + '/unit3-ravi-v1/work/audio/u3-v1'; V2 = H + '/unit3-ravi-v2/work/audio/u3-v2'
L1 = json.load(open(V1 + '.json')); L2 = json.load(open(V2 + '.json'))
rd = lambda p: sf.read(p, dtype='float64')[0]
m1, b1, m2, b2 = rd(V1 + '.wav'), rd(V1 + '-music-bed.wav'), rd(V2 + '.wav'), rd(V2 + '-music-bed.wav')
fx_wav = rd(L2['effects'][0]['wav']); fo = L2['effects'][0]['sample_offset']
fx = np.zeros_like(m2); fx[fo:fo + len(fx_wav)] = fx_wav
LSB = 2 ** -23; R = {}
sh = L2['shutter']; on_old = sh['old_bed_onset']; end_old = sh['burst_score'][1] - L2['offset']
# 1 music proof (rerun independently)
R['music_proof'] = KA.verify_music_run(V2 + '-music-bed.wav', L2['score'], score_offset=L2['offset'], fade=0,
                                       gain_env=L2['gain_env'], tol=LSB)
d = np.abs(b2 - b1).max(1); nz = np.where(d > LSB)[0]
R['bed_differs_from_v1_only_in_duck'] = dict(ok=bool(len(nz) and nz.min() >= L2['gain_env'][0][0] and nz.max() <= L2['gain_env'][-1][0]),
                                             first=int(nz.min()), last=int(nz.max()))
# 2 voice: placement identical and voice signal (mix - bed - fx) identical to v1 (mix - bed)
R['takes_placement_identical'] = dict(ok=L1['takes'] == L2['takes'], n=len(L2['takes']))
v1 = m1 - b1; v2 = m2 - b2 - fx; e = float(np.abs(v2 - v1).max())
R['voice_signal_identical'] = dict(ok=e <= 3 * LSB, max_err_lsb24=e / LSB)
# 3 no shutter left at the old place: everything except voice in mix, HF > 4 kHz, old burst window +-2 f
sos = butter(4, 4000, 'hp', fs=48000, output='sos')
nonvoice = (m2 - v1).mean(1); hf = sosfilt(sos, nonvoice)
win = slice(on_old - 3200, end_old + 3200)
rms_db = lambda x: float(20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-12))
hf1 = sosfilt(sos, b1.mean(1))
R['old_position_silent'] = dict(ok=rms_db(hf[win]) < -90 and float(np.abs(nonvoice[win]).max()) <= 2 * LSB,
                                v2_nonvoice_hf_db=rms_db(hf[win]), v1_bed_hf_db_same_window=rms_db(hf1[win]),
                                v2_nonvoice_peak_lsb=float(np.abs(nonvoice[win]).max()) / LSB, window_frames=[1 + win.start / 1600, 1 + win.stop / 1600])
# 4 new onset: first 1 ms HF window above -60 dB near target (same detector on the score gives the score onset)
def onset(sig, lo, hi):
    """first 1 ms window whose >4 kHz level is 20 dB above the median of the 200 ms before the search window
    (200 ms filter pre-roll; the first run's fixed -60 dB threshold fired on the high-pass filter's start-up transient)."""
    h = sosfilt(sos, sig[lo - 9600:hi]); w = 48
    lv = [rms_db(h[i:i + w]) for i in range(0, len(h) - w, w)]
    base = float(np.median(lv[:200])); R.setdefault('onset_baselines_db', []).append(base)
    for k in range(200, len(lv)):
        if lv[k] > base + 20: return lo - 9600 + k * w
tgt = sh['onset_sample']
o_new = onset(nonvoice, tgt - 9600, tgt + 9600)
sc = rd(L2['score']).mean(1); o_sc = onset(sc, sh['burst_score'][0] - 9600, sh['burst_score'][0] + 9600)
R['detector_on_score'] = dict(onset=o_sc, vs_measured=o_sc - sh['burst_score'][0])
R['new_onset'] = dict(ok=abs(o_new - tgt) <= 1600, detected=o_new, target=tgt, err_frames=(o_new - tgt) / 1600,
                      v2_frame=1 + o_new / 1600, flash_peak_v2=sh['flash_peak_v2'],
                      detector_bias_corrected_err_frames=(o_new - tgt - (o_sc - sh['burst_score'][0])) / 1600)
# 5 loudness vs v1
l1, l2 = KA.loudness(V1 + '.wav'), KA.loudness(V2 + '.wav')
R['loudness'] = dict(ok=l2['ok'] and abs(l1['lufs'] - l2['lufs']) <= 0.1 and abs(l1['true_peak'] - l2['true_peak']) <= 0.1, v1=l1, v2=l2)
# 6 clicks: the only jumps are the shutter transient itself, moved by exactly the intended shift
c1, c2 = L1['clicks'], L2['clicks']; shift = (tgt - on_old) / 48000
R['clicks'] = dict(ok=len(c1) == len(c2) and all(abs(b - a - shift) < 1e-3 for a, b in zip(c1, c2)), v1=c1, v2=c2, expected_shift_s=shift)
R['length_identical'] = dict(ok=m1.shape == m2.shape, samples=len(m2))
R['all_ok'] = all(v.get('ok', True) for v in R.values() if isinstance(v, dict) and 'ok' in v)
json.dump(R, open(H + '/unit3-ravi-v2/items/W5b/verify.json', 'w'), indent=1, default=float)
print(json.dumps(R, indent=1, default=float))
