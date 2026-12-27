#!/usr/bin/env python3
"""Verify test-splice.mp4 against candidate deliver, Cut 16 tail, Unit 5 head.

Decoded-frame checks use raw yuv420p hashes. Brightness/step metrics use
rgb24 frames: mean = mean of per-pixel RGB mean; step = mean absolute
per-channel difference and count of pixels with any channel difference > 30
(the independent review's metric: its Cut 16 1795->1796 step reproduces as
2.176/4572); origin dot = pixels with R+G+B > 600.
"""
import hashlib
import os
import subprocess as sp

import numpy as np

P = os.path.expanduser("~/workspace/projects/section-zero-blender/")
CAND = P + "unit4-ravi-v1/deliver/Unit-04-Ravi-v1.mp4"
TEST = P + "unit4-ravi-v1/items/R1-tail/test-splice.mp4"
FILM = P + "cut16-build/out/Direction-Units-01-06-Cut-16.mp4"
U5 = P + "unit5-ravi-v1/deliver/Unit-05-Ravi-v1.mp4"
W, H = 1280, 720
FS = W * H * 3 // 2
YS = W * H


def raw_frames(path, vf=None, frames=None):
    cmd = ["ffmpeg", "-v", "error", "-threads", "2", "-i", path]
    if vf:
        cmd += ["-vf", vf, "-fps_mode", "passthrough"]
    if frames:
        cmd += ["-frames:v", str(frames)]
    cmd += ["-f", "rawvideo", "-pix_fmt", "yuv420p", "-"]
    pd = sp.Popen(cmd, stdout=sp.PIPE)
    while True:
        buf = pd.stdout.read(FS)
        if not buf:
            break
        assert len(buf) == FS, len(buf)
        yield buf
    pd.stdout.close()
    assert pd.wait() == 0


def rgb_frames(path, indices0):
    """rgb24 frames at given 0-based indices, in order."""
    expr = "+".join("eq(n\\,%d)" % i for i in indices0)
    cmd = ["ffmpeg", "-v", "error", "-threads", "2", "-i", path,
           "-vf", "select='%s'" % expr, "-fps_mode", "passthrough",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = sp.run(cmd, stdout=sp.PIPE, check=True).stdout
    n = W * H * 3
    assert len(raw) == n * len(indices0), (len(raw), len(indices0))
    return [np.frombuffer(raw[i * n:(i + 1) * n], np.uint8)
            .reshape(H, W, 3).astype(np.float64)
            for i in range(len(indices0))]


def gray(rgb):
    return rgb.mean(axis=2)


def step(a, b):
    d = np.abs(a - b)
    return d.mean(), int((d.max(axis=2) > 30).sum())


def main():
    cand_hashes = [hashlib.sha256(f).hexdigest() for f in raw_frames(CAND)]
    test_hashes, tail_y = [], []
    for i, f in enumerate(raw_frames(TEST)):
        test_hashes.append(hashlib.sha256(f).hexdigest())
        if i >= 1815:
            tail_y.append(f[:YS])
    print("candidate frames:", len(cand_hashes))
    print("test frames:", len(test_hashes))
    same_head = sum(c == t for c, t in zip(cand_hashes[:1815],
                                           test_hashes[:1815]))
    print("head 1-1815 decoded-identical to candidate: %d/1815" % same_head)

    # Tail vs Cut 16 local 1796-1908 (film 0-based 10044-10156), Y plane.
    diffs, identical = [], 0
    vf = "select=between(n\\,10044\\,10156)"
    for j, f in enumerate(raw_frames(FILM, vf=vf)):
        a = np.frombuffer(tail_y[j], np.uint8).astype(np.int16)
        b = np.frombuffer(f[:YS], np.uint8).astype(np.int16)
        diffs.append(np.abs(a - b).mean())
        identical += tail_y[j] == f[:YS]
    print("tail frames vs Cut16 local1796-1908: %d frames, Y-identical %d, "
          "mean |Y diff| avg %.4f max %.4f (frame %d)"
          % (len(diffs), identical, float(np.mean(diffs)),
             float(np.max(diffs)), 1816 + int(np.argmax(diffs))))

    t1815, t1816, t1928 = rgb_frames(TEST, [1814, 1815, 1927])
    c1795, c1796, c1908 = rgb_frames(FILM, [10043, 10044, 10156])
    (u5first,) = rgb_frames(U5, [0])

    print("last frame mean: %.4f  origin dot px R+G+B>600: %d"
          % (gray(t1928).mean(), int((t1928.sum(axis=2) > 600).sum())))
    print("Cut16 last frame mean: %.4f  dot: %d"
          % (gray(c1908).mean(), int((c1908.sum(axis=2) > 600).sum())))
    for label, a, b in [
            ("seam test out1815->1816", t1815, t1816),
            ("Cut16 own local1795->1796", c1795, c1796),
            ("join test out1928 -> Unit5 first", t1928, u5first),
            ("Cut16 last -> Unit5 first (ref)", c1908, u5first)]:
        m, px = step(a, b)
        print("%s: %.4f mean / %d px>30" % (label, m, px))


if __name__ == "__main__":
    main()
