#!/usr/bin/env python3
"""Generic asset proof checks (video-agnostic). Exit 0 = proven, 3 = refused, 2 = usage.

  asset_checks.py duration <file> [--min S] [--max S]      media length within bounds (ffprobe)
  asset_checks.py dims <file> --min-w W --min-h H          image/video frame size at least W x H
  asset_checks.py provenance <file> --require k1,k2,...    every key present with a non-empty value;
                                                           *_url keys must be http(s) URLs
  asset_checks.py signal <audio> --min-db D                mean volume above D dBFS (refuses silence)
  asset_checks.py content <image> --min-std S              pixel std-dev at least S (refuses flat/black frames)
  provenance also: --licences a,b,c   licence_name must be in the allow-list; licence_url host must match it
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

LICENCE_HOSTS = {"cc0": "creativecommons.org", "cc-by": "creativecommons.org", "cc-by-sa": "creativecommons.org",
                 "pixabay": "pixabay.com", "mixkit": "mixkit.co", "own-generated": "", "public-domain": ""}

def signal(path, min_db):
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", path, "-af", "volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = re.search(r"mean_volume:\s*(-?[\d.]+|-inf) dB", r.stderr)
    if not m: return False, f"unreadable audio: {path}"
    v = float("-inf") if m.group(1) == "-inf" else float(m.group(1))
    if v < min_db: return False, f"mean {v} dB < {min_db} (silent or near-silent)"
    return True, f"mean {v} dB ok"

def content(path, min_std):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", "format=gray,scale=256:-1", "-frames:v", "1",
                        "-f", "rawvideo", "-"], capture_output=True)
    b = r.stdout
    if r.returncode != 0 or not b: return False, f"unreadable image: {path}"
    n = len(b); mean = sum(b) / n; sd = (sum((x - mean) ** 2 for x in b) / n) ** 0.5
    if sd < min_std: return False, f"std {sd:.1f} < {min_std} (flat/blank frame)"
    return True, f"std {sd:.1f} ok"

def provenance(path, keys, licences=None):
    if not os.path.isfile(path): return False, f"missing {path}"
    vals = {}
    for line in open(path, encoding="utf-8"):
        m = re.match(r"^([A-Za-z_][\w]*):\s*(.*?)\s*$", line)
        if m:
            if m.group(1) in vals: return False, f"duplicate key: {m.group(1)}"
            vals[m.group(1)] = m.group(2).strip('"\'')
    for k in keys:
        v = vals.get(k, "")
        if not v or v.lower() in ("null", "none", "todo", "tbd", "?"):
            return False, f"empty or missing key: {k}"
        if k.endswith("_url") and not re.match(r"^https?://\S+$", v):
            return False, f"{k} is not a URL"
    if licences:
        name = vals.get("licence_name", "").strip().lower()
        if name not in licences: return False, f"licence_name '{name}' not in allow-list"
        host = LICENCE_HOSTS.get(name, None)
        if host and host not in vals.get("licence_url", ""): return False, f"licence_url host is not {host}"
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
    tone = os.path.join(d, "t.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=f=440:r=8000", "-t", "3", tone], check=True)
    t(signal(tone, -40)[0], "audible tone accepted")
    t(not signal(wav, -40)[0], "silent audio refused (Noema break 1)")
    noise = os.path.join(d, "n.png")
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=640x360", "-frames:v", "1", noise], check=True)
    t(content(noise, 10)[0], "real picture accepted")
    t(not content(png, 10)[0], "black image refused (Noema break 2)")
    al = ["cc0", "cc-by", "cc-by-sa", "pixabay", "mixkit"]
    ok1 = os.path.join(d, "ok1.yaml"); open(ok1, "w").write("licence_name: cc-by\nlicence_url: https://creativecommons.org/licenses/by/4.0/\nlicence_proof: allows public non-commercial repo and published video\nauthor: X\n")
    t(provenance(ok1, keys, al)[0], "allow-listed licence accepted")
    fake = os.path.join(d, "f.yaml"); open(fake, "w").write("licence_name: trust me\nlicence_url: https://example.com/ok\nlicence_proof: trust me it is fine\nauthor: X\n")
    t(not provenance(fake, keys, al)[0], "trust-me licence refused (Noema break 3)")
    spoof = os.path.join(d, "s.yaml"); open(spoof, "w").write("licence_name: cc0\nlicence_url: https://example.com/cc0\nlicence_proof: x y z\nauthor: X\n")
    t(not provenance(spoof, keys, al)[0], "allow-listed name with wrong host refused")
    dup = os.path.join(d, "dup.yaml"); open(dup, "w").write(open(ok1).read() + "licence_name: cc0\n")
    t(not provenance(dup, keys, al)[0], "duplicate key refused")
    print(f"selftest {ok}/{n}"); return 0 if ok == n else 3

def main(a):
    if not a: print(__doc__); return 2
    if a[0] == "--selftest": return selftest()
    cmd, f = a[0], (a[1] if len(a) > 1 else None)
    if cmd == "duration": r = duration(f, arg(a, "--min"), arg(a, "--max"))
    elif cmd == "dims": r = dims(f, arg(a, "--min-w", int), arg(a, "--min-h", int))
    elif cmd == "provenance" and "--require" in a:
        lic = arg(a, "--licences", str); r = provenance(f, arg(a, "--require", str).split(","), lic.split(",") if lic else None)
    elif cmd == "signal": r = signal(f, arg(a, "--min-db"))
    elif cmd == "content": r = content(f, arg(a, "--min-std"))
    else: print(__doc__); return 2
    print(("OK " if r[0] else "REFUSED ") + r[1]); return 0 if r[0] else 3

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
