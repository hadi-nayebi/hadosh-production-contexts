#!/usr/bin/env python3
"""Generic asset proof checks (video-agnostic). Exit 0 = proven, 3 = refused, 2 = usage.

  asset_checks.py duration <file> [--min S] [--max S]      media length within bounds (ffprobe)
  asset_checks.py dims <file> --min-w W --min-h H          image/video frame size at least W x H
  asset_checks.py provenance <file> --require k1,k2,...    every key present with a non-empty value;
                                                           *_url keys must be http(s) URLs
  asset_checks.py --selftest                               planted good/bad cases
Bounds come from the video's standards via mint-time tokens; a missing standard stops at mint.
"""
import json, os, re, subprocess, sys, tempfile

def probe(path, entries):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", entries, "-of", "json", path],
                       capture_output=True, text=True)
    if r.returncode != 0:
        return None
    return json.loads(r.stdout or "{}")

def duration(path, mn=None, mx=None):
    d = probe(path, "format=duration")
    try:
        s = float(d["format"]["duration"])
    except Exception:
        return False, f"unreadable duration: {path}"
    if mn is not None and s < mn: return False, f"{s:.2f}s < min {mn}"
    if mx is not None and s > mx: return False, f"{s:.2f}s > max {mx}"
    return True, f"{s:.2f}s ok"

def dims(path, w, h):
    d = probe(path, "stream=width,height")
    try:
        st = [x for x in d["streams"] if "width" in x][0]
        W, H = int(st["width"]), int(st["height"])
    except Exception:
        return False, f"unreadable size: {path}"
    if W < w or H < h: return False, f"{W}x{H} < {w}x{h}"
    return True, f"{W}x{H} ok"

def provenance(path, keys):
    if not os.path.isfile(path): return False, f"missing {path}"
    vals = {}
    for line in open(path, encoding="utf-8"):
        m = re.match(r"^([A-Za-z_][\w]*):\s*(.*?)\s*$", line)
        if m: vals[m.group(1)] = m.group(2).strip('"\'')
    for k in keys:
        v = vals.get(k, "")
        if not v or v.lower() in ("null", "none", "todo", "tbd", "?"):
            return False, f"empty or missing key: {k}"
        if k.endswith("_url") and not re.match(r"^https?://\S+$", v):
            return False, f"{k} is not a URL"
    return True, f"{len(keys)} keys ok"

def arg(a, name, cast=float):
    return cast(a[a.index(name) + 1]) if name in a else None

def selftest():
    ok = 0; n = 0
    def t(cond, label):
        nonlocal ok, n; n += 1; ok += bool(cond); print(("PASS " if cond else "FAIL ") + label)
    d = tempfile.mkdtemp()
    wav = os.path.join(d, "a.wav"); png = os.path.join(d, "i.png")
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=8000:cl=mono", "-t", "3", wav], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=c=black:s=640x360", "-frames:v", "1", png], check=True)
    t(duration(wav, 2, 4)[0], "duration in bounds accepted")
    t(not duration(wav, 10)[0], "too short refused")
    t(not duration(wav, None, 1)[0], "too long refused")
    t(not duration(os.path.join(d, "none.wav"))[0], "missing file refused")
    t(dims(png, 640, 360)[0], "size ok accepted")
    t(not dims(png, 1920, 1080)[0], "small image refused")
    good = os.path.join(d, "g.yaml"); open(good, "w").write("licence_name: CC BY 4.0\nlicence_url: https://creativecommons.org/licenses/by/4.0/\nlicence_proof: allows public non-commercial repo and published video\nauthor: X\n")
    keys = ["licence_name", "licence_url", "licence_proof", "author"]
    t(provenance(good, keys)[0], "complete provenance accepted")
    bad1 = os.path.join(d, "b1.yaml"); open(bad1, "w").write("licence_url: https://x.org/l\n")
    t(not provenance(bad1, keys)[0], "link-only provenance refused")
    bad2 = os.path.join(d, "b2.yaml"); open(bad2, "w").write("licence_name: TBD\nlicence_url: https://x\nlicence_proof: ok\nauthor: X\n")
    t(not provenance(bad2, keys)[0], "placeholder licence name refused")
    bad3 = os.path.join(d, "b3.yaml"); open(bad3, "w").write("licence_name: CC0\nlicence_url: see site\nlicence_proof: ok\nauthor: X\n")
    t(not provenance(bad3, keys)[0], "non-URL licence_url refused")
    print(f"selftest {ok}/{n}"); return 0 if ok == n else 3

def main(a):
    if not a: print(__doc__); return 2
    if a[0] == "--selftest": return selftest()
    cmd, f = a[0], (a[1] if len(a) > 1 else None)
    if cmd == "duration": r = duration(f, arg(a, "--min"), arg(a, "--max"))
    elif cmd == "dims": r = dims(f, arg(a, "--min-w", int), arg(a, "--min-h", int))
    elif cmd == "provenance" and "--require" in a: r = provenance(f, arg(a, "--require", str).split(","))
    else: print(__doc__); return 2
    print(("OK " if r[0] else "REFUSED ") + r[1]); return 0 if r[0] else 3

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
