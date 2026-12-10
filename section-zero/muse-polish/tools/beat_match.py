"""Measurement tool (local): per-beat picture and sound match of a system render against the reference cut.
usage: python beat_match.py CUT_PNG_DIR SYS_PNG_DIR CUT_AUDIO SYS_MP4 SCENE_JSON OUT_JSON"""
import sys, json, numpy as np, cv2, subprocess as sp
cut_dir, sys_dir, cut_audio, sys_mp4, scene, out = sys.argv[1:]
beats = json.load(open(scene))['beats']
def psnr(a, b):
    m = ((a.astype(np.float32) - b.astype(np.float32)) ** 2).mean()
    return 10 * np.log10(65025 / max(m, 1e-6))
def ssim(a, b):
    a = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(np.float32); b = cv2.cvtColor(b, cv2.COLOR_BGR2GRAY).astype(np.float32)
    C1, C2 = 6.5025, 58.5225
    mu1 = cv2.GaussianBlur(a, (11, 11), 1.5); mu2 = cv2.GaussianBlur(b, (11, 11), 1.5)
    s1 = cv2.GaussianBlur(a * a, (11, 11), 1.5) - mu1 ** 2; s2 = cv2.GaussianBlur(b * b, (11, 11), 1.5) - mu2 ** 2; s12 = cv2.GaussianBlur(a * b, (11, 11), 1.5) - mu1 * mu2
    return float((((2 * mu1 * mu2 + C1) * (2 * s12 + C2)) / ((mu1 ** 2 + mu2 ** 2 + C1) * (s1 + s2 + C2))).mean())
def pcm(f):
    x = sp.check_output(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', '48000', '-f', 'f32le', '-']); return np.frombuffer(x, np.float32).reshape(-1, 2)
A = pcm(cut_audio); B = pcm(sys_mp4); n = min(len(A), len(B)); A, B = A[:n], B[:n]
res = {}
for k, (t0, t1) in beats.items():
    f0, f1 = round(t0 * 30), round(t1 * 30)
    ps, ss = [], []
    for f in range(f0, f1):
        a = cv2.imread(f'{cut_dir}/{f:05d}.png'); b = cv2.imread(f'{sys_dir}/{f:05d}.png')
        ps.append(psnr(a, b))
        if f % 3 == 0: ss.append(ssim(a, b))
    s0, s1 = int(t0 * 48000), int(t1 * 48000)
    err = A[s0:s1] - B[s0:s1]
    snr = 10 * np.log10((A[s0:s1] ** 2).sum() / max((err ** 2).sum(), 1e-12))
    res[k] = {'frames': [f0, f1], 'psnr_mean': round(float(np.mean(ps)), 2), 'psnr_min': round(float(np.min(ps)), 2), 'worst_frame': f0 + int(np.argmin(ps)),
              'ssim_mean': round(float(np.mean(ss)), 4), 'audio_snr_db': round(float(snr), 2)}
    print(k, res[k])
json.dump(res, open(out, 'w'), indent=1)
