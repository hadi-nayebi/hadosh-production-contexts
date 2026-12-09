#!/usr/bin/env python3
"""Section Zero polish #6 — Beat 009 camera push: smooth speed only.

Patch script (Muse, branch muse/section-zero-polish). Changes ONLY the frames of the
Beat 009 push (global frames 1098..1169, 0:36.600-0:38.967 at 30 fps) of the review cut.
Same first frame, same landing frame, same frame count -> nothing downstream shifts.
Audio is never decoded or re-encoded (stream copy).

Method: measure the camera path frame-to-frame with SIFT homographies, turn it into a
cumulative "progress" curve, then re-sample the same path with one quintic
(smootherstep) ease. Each output frame is synthesized from its two neighbouring source
frames, each warped by a fractional homography to the exact in-between position and
cross-faded. No new imagery, no blur.

usage:
  b009_retime.py SRC.mp4 OUTDIR            # writes retimed PNGs + measure json
  b009_retime.py SRC.mp4 OUTDIR --apply OUT.mp4   # also writes full patched cut
"""
import sys, os, json, subprocess, glob
import numpy as np, cv2

FPS = 30
F0, F1 = 1098, 1169          # last static frame before the push, first static frame after
PAD = 18                     # extra frames decoded on each side (for checks/plots)

def extract(src, d):
    os.makedirs(d, exist_ok=True)
    a, n = F0 - PAD, (F1 - F0) + 2 * PAD + 1
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf",
                    f"select='between(n,{a},{a+n-1})'", "-vsync", "0",
                    os.path.join(d, "s_%04d.png")], check=True)
    fs = sorted(glob.glob(os.path.join(d, "s_*.png")))
    assert len(fs) == n, (len(fs), n)
    return a, fs

SIFT = cv2.SIFT_create(4000); BF = cv2.BFMatcher()
CL = cv2.createCLAHE(3, (8, 8))
GX, GY = np.meshgrid(np.linspace(100, 1180, 12), np.linspace(80, 640, 8))
GRID = np.float32(np.c_[GX.ravel(), GY.ravel()]).reshape(-1, 1, 2)

def feats(img):
    g = CL.apply(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)); return SIFT.detectAndCompute(g, None)

def homog(fa, fb):
    m = BF.knnMatch(fa[1], fb[1], k=2)
    good = [x for x, y in m if x.distance < 0.75 * y.distance]
    A = np.float32([fa[0][x.queryIdx].pt for x in good]); B = np.float32([fb[0][x.trainIdx].pt for x in good])
    h, _ = cv2.findHomography(A, B, cv2.RANSAC, 2.0)
    return h

def speeds(imgs):
    """mean grid displacement (px/frame, 1280 wide) between consecutive frames."""
    F = [feats(i) for i in imgs]; Hs = []; s = []
    for i in range(len(imgs) - 1):
        try: h = homog(F[i], F[i + 1])
        except (cv2.error, ValueError, TypeError): h = None
        Hs.append(h)
        if h is None: s.append(float("nan")); continue
        s.append(float(np.mean(np.linalg.norm(cv2.perspectiveTransform(GRID, h) - GRID, axis=2))))
    return Hs, np.array(s)

def frac(h, a):
    h = h / h[2, 2]; return np.eye(3) + a * (h - np.eye(3))

def smootherstep(x): return x * x * x * (x * (6 * x - 15) + 10)

def retime(imgs, Hs, spd):
    """imgs/Hs/spd cover only F0..F1 (N+1 frames). returns N+1 new frames."""
    N = len(imgs) - 1
    cum = np.r_[0, np.cumsum(spd)]
    out = [imgs[0]]
    W, Hh = imgs[0].shape[1], imgs[0].shape[0]
    for k in range(1, N):
        p = cum[-1] * smootherstep(k / N)
        u = float(np.interp(p, cum, np.arange(N + 1)))
        i = min(int(u), N - 1); a = u - i
        h = Hs[i]
        A = cv2.warpPerspective(imgs[i], frac(h, a), (W, Hh), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        B = cv2.warpPerspective(imgs[i + 1], frac(np.linalg.inv(h), 1 - a),
                                (W, Hh), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        out.append(cv2.addWeighted(A, 1 - a, B, a, 0))
    out.append(imgs[-1])
    return out

def main():
    src, od = sys.argv[1], sys.argv[2]
    raw = os.path.join(od, "src"); new = os.path.join(od, "retimed"); os.makedirs(new, exist_ok=True)
    a, fs = extract(src, raw)
    imgs = [cv2.imread(f) for f in fs]
    lo, hi = F0 - a, F1 - a
    Hs, spd = speeds(imgs[lo:hi + 1])
    res = retime(imgs[lo:hi + 1], Hs, spd)
    patched = imgs[:lo] + res + imgs[hi + 1:]
    for j, im in enumerate(patched):
        cv2.imwrite(os.path.join(new, f"r_{j+1:04d}.png"), im)
    _, spd_before = speeds(imgs); _, spd_after = speeds(patched)
    json.dump({"first_global_frame": a, "F0": F0, "F1": F1, "fps": FPS,
               "speed_before": spd_before.tolist(), "speed_after": spd_after.tolist()},
              open(os.path.join(od, "measure.json"), "w"))
    def stat(s):
        j = np.abs(np.diff(s)); return dict(peak=round(float(s.max()), 2), max_jump=round(float(j.max()), 2), jumps_over_1_5=int((j > 1.5).sum()))
    print("before", stat(spd_before)); print("after ", stat(spd_after))
    if "--apply" in sys.argv:
        out = sys.argv[sys.argv.index("--apply") + 1]
        # replace frames a..a+len-1 with patched PNGs; everything else passes through unchanged
        n = len(patched)
        fc = (f"[0:v]trim=end_frame={a},setpts=PTS-STARTPTS[v0];"
              f"[1:v]setpts=PTS-STARTPTS[v1];"
              f"[0:v]trim=start_frame={a+n},setpts=PTS-STARTPTS[v2];[v0][v1][v2]concat=n=3:v=1:a=0[v]")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-framerate", str(FPS), "-i", os.path.join(new, "r_%04d.png"),
                        "-filter_complex", fc, "-map", "[v]", "-map", "0:a", "-c:a", "copy",
                        "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", str(FPS), out], check=True)

if __name__ == "__main__":
    main()
