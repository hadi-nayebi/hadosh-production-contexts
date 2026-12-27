#!/usr/bin/env python3
"""Review checks for Unit 5 v5 / Unit 6 v4 grid renders. No Blender.
One decode pass per film (ffmpeg -threads 1). Usage:
  python3 review_check.py 5 [--film PATH] [--out DIR]
  python3 review_check.py 6 [--film PATH] [--out DIR]
Writes frames (full + 400px phone + 4x boundary crops), diffs vs the
reference encode, join frames, audio identity, and results.json.
Exit 0 = all hard checks pass, 1 = a hard check failed (flags never fail).
"""
import argparse, hashlib, json, os, subprocess, sys
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
FF = ["ffmpeg", "-threads", "1", "-v", "error"]

CFG = {
    5: dict(
        film="unit5-ravi-v2/deliver/Unit-05-Ravi-v5.mp4",
        ref="unit5-ravi-v2/deliver/Unit-05-Ravi-v3.mp4", frames=3095,
        mix="unit5-ravi-v2/work/audio/u5-v2-mix.wav",
        mix_sha="ae21e1274560b8d31e5286fb72386f87876185b43eefcd718df6608c43c314a9",
        lufs=-14.77, tp=-1.85,
        events={486: "A1 plane", 717: "A2 next", 1680: "B local", 2927: "C origin (85%)"},
        boundary={345: "A1 mask spot y+1 (abs step ~2.2/255)",
                  744: "A2 mask spot y-3 (~1.8/255)",
                  1706: "B mask spot x-2 (~1.9/255)"},
        # frames that must match the reference encode (encode noise only)
        same=[1, 100, 303, 2995, 3050, 3095],
        extra=[9, 200, 538, 620, 706, 880, 1960, 1961, 1962, 1963, 1964, 2895, 2990],
        prev=("unit4-ravi-v2/deliver/Unit-04-Ravi-v4.mp4", 1962, "join 4->5"),
        nxt=("unit6-ravi-v2/deliver/Unit-06-Ravi-v2.mp4", 1, "join 5->6 (vs U6 v2 f1)"),
    ),
    6: dict(
        film="unit6-ravi-v2/deliver/Unit-06-Ravi-v4.mp4",
        ref="unit6-ravi-v2/deliver/Unit-06-Ravi-v2.mp4", frames=2346,
        mix="unit6-ravi-v2/work/audio/u6-v2-mix.wav",
        mix_sha="9cd47832a22b1987da0682a7cedb95f61422c4615e173b10197127751327b5d0",
        lufs=-14.76, tp=-1.94,
        events={547: "D2 dimensions"},
        boundary={},
        same=[1, 2346],
        extra=[300, 505, 590, 620, 1830, 2190],
        prev=("unit5-ravi-v2/deliver/Unit-05-Ravi-v3.mp4", 3095, "join 5->6 (vs U5 v3 last)"),
        nxt=None,
    ),
}


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def probe(path):
    r = run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0",
             "-show_entries", "stream=width,height,r_frame_rate,nb_read_packets",
             "-of", "json", path])
    s = json.loads(r.stdout)["streams"][0]
    return dict(w=s["width"], h=s["height"], fps=s["r_frame_rate"],
                frames=int(s["nb_read_packets"]))


def extract(path, frames, outdir, tag):
    """frames: 1-based. One decode pass. Returns {frame: png path}."""
    os.makedirs(outdir, exist_ok=True)
    sel = "+".join(f"eq(n\\,{f-1})" for f in frames)
    pat = os.path.join(outdir, f"{tag}-%04d.png")
    r = run(FF + ["-i", path, "-vf", f"select='{sel}'", "-fps_mode", "vfr", pat])
    if r.returncode:
        raise RuntimeError(f"extract {tag}: {r.stderr[-500:]}")
    got = sorted(f for f in os.listdir(outdir) if f.startswith(tag + "-"))
    if len(got) != len(frames):
        raise RuntimeError(f"extract {tag}: wanted {len(frames)}, got {len(got)}")
    return {f: os.path.join(outdir, g) for f, g in zip(frames, got)}


def arr(p):
    return np.asarray(Image.open(p).convert("RGB")).astype(np.int16)


def diffstat(a, b):
    d = np.abs(a - b)
    return dict(mean=round(float(d.mean()), 3), max=int(d.max()),
                changed_gt3=int((d.max(axis=2) > 3).sum()),
                changed_gt8=int((d.max(axis=2) > 8).sum()))


def phone(png, out):
    im = Image.open(png)
    im.resize((400, round(400 * im.height / im.width)), Image.LANCZOS).save(out)


def crop4x(png, refpng, out):
    """4x crop centred on the strongest new-vs-ref difference (the grid line)."""
    d = np.abs(arr(png) - arr(refpng)).max(axis=2)
    y, x = np.unravel_index(int(np.argmax(d)), d.shape)
    im = Image.open(png)
    box = (max(0, x - 90), max(0, y - 60), min(im.width, x + 90), min(im.height, y + 60))
    im.crop(box).resize(((box[2] - box[0]) * 4, (box[3] - box[1]) * 4),
                         Image.NEAREST).save(out)
    return dict(peak_at=[int(x), int(y)], peak=int(d.max()), box=list(box))


def audio_pcm_sha(path):
    r = subprocess.run(FF + ["-i", path, "-vn", "-f", "s16le", "-ac", "2",
                             "-ar", "48000", "-"], capture_output=True)
    return hashlib.sha256(r.stdout).hexdigest(), len(r.stdout)


def loudness(path):
    r = run(["ffmpeg", "-threads", "1", "-i", path, "-vn", "-af", "loudnorm=print_format=json",
                  "-f", "null", "-"])
    js = r.stderr[r.stderr.rindex("{"):]
    d = json.loads(js[:js.index("}") + 1])
    return float(d["input_i"]), float(d["input_tp"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("unit", type=int, choices=[5, 6])
    ap.add_argument("--film")
    ap.add_argument("--out")
    a = ap.parse_args()
    c = CFG[a.unit]
    film = a.film or os.path.join(ROOT, c["film"])
    ref = os.path.join(ROOT, c["ref"])
    out = a.out or os.path.join(os.path.dirname(__file__), f"out-u{a.unit}")
    os.makedirs(out, exist_ok=True)
    res, hard = {"unit": a.unit, "film": film}, []

    def check(name, ok, detail):
        res[name] = dict(pass_=bool(ok), **detail)
        if not ok:
            hard.append(name)
        print(f"{'PASS' if ok else 'FAIL'} {name}: {detail}")

    if not os.path.exists(film):
        print(f"FILM NOT LANDED: {film}"); return 2
    p = probe(film)
    check("format", p == dict(w=1280, h=720, fps="30/1", frames=c["frames"]), p)

    want = sorted(set(list(c["events"]) + list(c["boundary"]) + c["same"] + c["extra"]
                      + [1, c["frames"]]))
    new = extract(film, want, out, "new")
    old = extract(ref, want, out, "ref")
    for f in want:
        phone(new[f], os.path.join(out, f"phone-f{f:04d}.png"))
        if f in c["events"] or f in c["boundary"]:
            info = crop4x(new[f], old[f], os.path.join(out, f"crop4x-f{f:04d}.png"))
            res[f"crop_f{f}"] = info
    res["events"] = {str(f): dict(label=c["events"][f],
                                  diff_vs_ref=diffstat(arr(new[f]), arr(old[f])))
                     for f in c["events"]}
    for f, lab in c["events"].items():
        print(f"EVENT f{f} {lab}: diff vs ref {res['events'][str(f)]['diff_vs_ref']}"
              f"  (phone-f{f:04d}.png, crop4x-f{f:04d}.png)")

    for f in c["same"]:
        s = diffstat(arr(new[f]), arr(old[f]))
        check(f"unchanged_f{f}", s["mean"] <= 2.5 and s["changed_gt8"] < 2000, s)

    if a.unit == 5:
        # C shrunk 85%: line ends dissolve inside frame -> edges quiet at f2927
        d = np.abs(arr(new[2927]) - arr(old[2927])).max(axis=2)
        edges = dict(left=int((d[:, :4] > 3).sum()), right=int((d[:, -4:] > 3).sum()),
                     top=int((d[:4, :] > 3).sum()), bottom=int((d[-4:, :] > 3).sum()),
                     left_max=int(d[:, :4].max()))
        check("C_edges_inside_frame", edges["left"] == 0 and edges["right"] == 0, edges)
        # end hold static + f1962 glitch gone (lit pixels continuous)
        hold = diffstat(arr(new[2995]), arr(new[3095]))
        check("end_hold_static", hold["mean"] <= 2.5, hold)
        lit = {f: int((arr(new[f]).max(axis=2) > 40).sum())
               for f in (1960, 1961, 1962, 1963, 1964)}
        steps = [abs(lit[f] - lit[f - 1]) / lit[f - 1] for f in (1961, 1962, 1963, 1964)]
        check("f1962_glitch_gone", max(steps) < 0.05, dict(lit=lit, max_step=round(max(steps), 4)))
        for f, lab in c["boundary"].items():
            print(f"BOUNDARY f{f} {lab}: inspect crop4x-f{f:04d}.png for a visible step"
                  f" along the line; diff {diffstat(arr(new[f]), arr(old[f]))}")

    # joins: last/first frame luma step vs neighbours
    for key, mine in (("prev", 1), ("nxt", c["frames"])):
        if not c[key]:
            continue
        path, fr, lab = c[key]
        other = extract(os.path.join(ROOT, path), [fr], out, key)[fr]
        a1, a2 = arr(new[mine]), arr(other)
        s = diffstat(a1, a2)
        s["luma_step"] = round(abs(float(a1.mean()) - float(a2.mean())), 3)
        res[lab] = s
        print(f"JOIN {lab}: {s}  (new f{mine} vs {os.path.basename(path)} f{fr})")

    mix = os.path.join(ROOT, c["mix"])
    mix_sha = hashlib.sha256(open(mix, "rb").read()).hexdigest()
    check("mix_file_unchanged", mix_sha == c["mix_sha"], dict(sha=mix_sha[:12]))
    sha_new, n_new = audio_pcm_sha(film)
    sha_ref, n_ref = audio_pcm_sha(ref)
    check("audio_identical_to_ref_encode", sha_new == sha_ref and n_new == n_ref,
          dict(new=sha_new[:12], ref=sha_ref[:12], bytes=n_new))
    lufs, tp = loudness(film)
    check("loudness", abs(lufs - c["lufs"]) <= 0.3 and tp <= -1.0,
          dict(lufs=lufs, tp=tp, expect=[c["lufs"], c["tp"]]))

    res["hard_fails"] = hard
    json.dump(res, open(os.path.join(out, "results.json"), "w"), indent=1)
    print("HARD FAILS:", hard or "none", "->", os.path.join(out, "results.json"))
    return 1 if hard else 0


if __name__ == "__main__":
    sys.exit(main())
