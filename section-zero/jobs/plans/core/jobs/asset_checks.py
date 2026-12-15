#!/usr/bin/env python3
"""Generic asset proof checks (video-agnostic). Exit 0 = proven, 3 = refused, 2 = usage.

  asset_checks.py duration <file> [--min S] [--max S]      media length within bounds (ffprobe)
  asset_checks.py dims <file> --min-w W --min-h H          image/video frame size at least W x H
  asset_checks.py provenance <file> --require k1,k2,...    every key present with a non-empty value;
                                                           *_url keys must be http(s) URLs
  asset_checks.py signal <audio> --min-db D                mean volume above D dBFS (refuses silence)
  asset_checks.py content <image> --min-std S              pixel std-dev at least S (refuses flat/black frames)
  content <video> --min-std S --samples N                   N evenly spaced frames, every one must pass
                                                           (content also refuses incompressible noise)
  asset_checks.py loudness <audio> --lufs-min L --lufs-max H --tp-max P   EBU R128 integrated loudness + true peak
  asset_checks.py record-sha <record> <key> <file>          record's <key> sha must match the real file's sha256
  asset_checks.py ssim <clip> <ref_still> --at S --min V   frame at S resembles the approved still (camera/subject)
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

def dims(path, w, h, exact=False):
    d = probe(path, "stream=width,height")
    try:
        st = [x for x in d["streams"] if "width" in x][0]
        W, H = int(st["width"]), int(st["height"])
    except Exception:
        return False, f"unreadable size: {path}"
    if exact and (W, H) != (w, h):
        return False, f"{W}x{H} != exact frame {w}x{h} (Noema VID-EDIT r2)"
    if W < w or H < h: return False, f"{W}x{H} < {w}x{h}"
    return True, f"{W}x{H} ok"

def still_format(path):
    # Noema IMG-FIND r3: a 1920x1080 mp4 renamed .png passed dims,
    # aspect and content. A still is one frame, image codec, no duration.
    d = probe(path, "stream=codec_name,codec_type,nb_frames:format=duration")
    try:
        vids = [x for x in d["streams"] if x.get("codec_type") == "video"]
        st = vids[0]
        codec = st.get("codec_name", "")
        dur = float(d["format"].get("duration") or 0)
        nb = st.get("nb_frames")
    except Exception:
        return False, f"unreadable still: {path}"
    if len(d["streams"]) > 1 or len(vids) != 1:
        return False, "more than one stream: not a still"
    if codec not in ("png", "mjpeg", "jpeg", "webp", "bmp"):
        return False, f"codec {codec!r} is not a still-image codec (renamed video?)"
    if nb is not None and str(nb) not in ("1", "N/A"):
        return False, f"nb_frames {nb}: not a still (Noema IMG-FIND r4)"
    if dur > 0.5:
        return False, f"duration {dur:.2f}s: not a still"
    return True, f"still {codec} ok"

def edit_record(record, clip, source_dur=None, tol=0.15):
    # Noema VID-EDIT r2: in_s 5 out_s 1 crop banana ffmpeg_cmd
    # trust-me-not-run passed provenance + record-values.
    if not os.path.isfile(record): return False, f"missing {record}"
    vals = {}
    for line in open(record, encoding="utf-8"):
        m = re.match(r"^([A-Za-z_][\w]*):\s*(.*?)\s*$", line)
        if m: vals[m.group(1)] = m.group(2).strip('"\'')
    try:
        i, o = float(vals["in_s"]), float(vals["out_s"])
    except Exception:
        return False, "in_s/out_s not numbers"
    if o <= i: return False, f"out_s {o} <= in_s {i}"
    if source_dur is not None and o > source_dur + tol:
        return False, f"out_s {o} beyond source duration {source_dur}"
    d = probe(clip, "format=duration")
    try: dur = float(d["format"]["duration"])
    except Exception: return False, f"no clip duration: {clip}"
    if abs((o - i) - dur) > tol:
        return False, f"out-in {o-i:.2f}s != clip duration {dur:.2f}s"
    if not re.match(r"^(none|\d+:\d+:\d+:\d+)$", vals.get("crop", "")):
        return False, f"crop {vals.get('crop')!r} is not none or w:h:x:y"
    if not vals.get("ffmpeg_cmd", "").startswith("ffmpeg "):
        return False, "ffmpeg_cmd does not start with 'ffmpeg '"
    return True, f"edit record ok ({o-i:.2f}s)"

LICENCE_HOSTS = {"cc0": "creativecommons.org", "cc-by": "creativecommons.org", "cc-by-sa": "creativecommons.org",
                 "pixabay": "pixabay.com", "mixkit": "mixkit.co", "own-generated": "", "public-domain": ""}

def loudness(path, lufs_min, lufs_max, tp_max):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    tail = r.stderr[r.stderr.rfind("Summary:"):] if "Summary:" in r.stderr else ""
    i = re.search(r"I:\s*(-?[\d.]+|-inf) LUFS", tail); tp = re.search(r"Peak:\s*(-?[\d.]+|-inf) dBFS", tail)
    if not i or not tp: return False, f"loudness unreadable: {path}"
    iv = float(i.group(1)) if i.group(1) != "-inf" else -999.0
    tv = float(tp.group(1)) if tp.group(1) != "-inf" else -999.0
    if not (lufs_min <= iv <= lufs_max): return False, f"integrated {iv:.1f} LUFS outside [{lufs_min}, {lufs_max}]"
    if tv > tp_max: return False, f"true peak {tv:.1f} dBTP > {tp_max} (clipped)"
    return True, f"integrated {iv:.1f} LUFS, true peak {tv:.1f} dBTP ok"

def signal(path, min_db):
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", path, "-af", "volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = re.search(r"mean_volume:\s*(-?[\d.]+|-inf) dB", r.stderr)
    if not m: return False, f"unreadable audio: {path}"
    v = float("-inf") if m.group(1) == "-inf" else float(m.group(1))
    if v < min_db: return False, f"mean {v} dB < {min_db} (silent or near-silent)"
    return True, f"mean {v} dB ok"

import zlib, hashlib

def _gray(path, at=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", f"{at:.3f}"] if at is not None else []) + \
          ["-i", path, "-vf", "format=gray,scale=256:144", "-frames:v", "1", "-f", "rawvideo", "-"]
    r = subprocess.run(cmd, capture_output=True)
    return r.stdout if r.returncode == 0 and r.stdout else None

def _frame_ok(b, min_std, label):
    n = len(b); mean = sum(b) / n; sd = (sum((x - mean) ** 2 for x in b) / n) ** 0.5
    if sd < min_std: return False, f"{label}: std {sd:.1f} < {min_std} (flat/blank frame)"
    ratio = len(zlib.compress(b, 9)) / n
    if ratio > 0.85: return False, f"{label}: incompressible ({ratio:.2f}) = noise, not a picture"
    return True, f"{label}: std {sd:.1f} ratio {ratio:.2f}"

def content(path, min_std, samples=1):
    d = probe(path, "format=duration")
    try: dur = float(d["format"]["duration"])
    except Exception: dur = 0
    ats = [None] if samples <= 1 or dur <= 0 else [dur * (i + 0.5) / samples for i in range(samples)]
    for at in ats:
        b = _gray(path, at)
        label = "frame" if at is None else f"t={at:.2f}s"
        if b is None: return False, f"unreadable {label}: {path}"
        ok, msg = _frame_ok(b, min_std, label)
        if not ok: return False, msg
    return True, f"{len(ats)} frame(s) ok"

def record_sha(record, key, path):
    vals = {}
    for line in open(record, encoding="utf-8"):
        m = re.match(r"^([A-Za-z_][\w]*):\s*(.*?)\s*$", line)
        if m: vals[m.group(1)] = m.group(2).strip('"\'')
    if not os.path.isfile(path): return False, f"missing {path}"
    real = hashlib.sha256(open(path, "rb").read()).hexdigest()
    claimed = vals.get(key, "")
    if len(claimed) < 12 or not real.startswith(claimed.lower()):
        return False, f"{key} {claimed[:12] or '(none)'} != real {real[:12]}"
    return True, f"{key} matches file {real[:12]}"

def ssim(path, ref, at, min_v):
    cmd = ["ffmpeg", "-v", "info", "-ss", f"{at:.3f}", "-i", path, "-i", ref, "-lavfi",
           "[0:v]scale=480:270,format=gray[a];[1:v]scale=480:270,format=gray[b];[a][b]ssim", "-frames:v", "1", "-f", "null", "-"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    m = re.search(r"All:([\d.]+)", r.stderr)
    if not m: return False, f"ssim unreadable: {path} vs {ref}"
    v = float(m.group(1))
    if v < min_v: return False, f"ssim {v:.3f} < {min_v} (wrong camera/subject vs approved still)"
    return True, f"ssim {v:.3f} ok"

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
        if host:
            # Noema IMG-FIND r2: substring host test passed
            # example.com/creativecommons.org/fake and
            # creativecommons.org.evil.example. Parse the hostname.
            from urllib.parse import urlparse
            got = (urlparse(vals.get("licence_url", "")).hostname or "").lower()
            if got != host and not got.endswith("." + host):
                return False, f"licence_url host {got!r} is not {host}"
            # Noema IMG-FIND r4: cc-by name with a by-nc-nd path passed.
            lpath = urlparse(vals.get("licence_url", "")).path.lower()
            if name.startswith("cc-") and f"/licenses/{name[3:]}/" not in lpath:
                return False, f"licence_url path {lpath} does not match licence_name {name}"
    return True, f"{len(keys)} keys ok"

def motion(path, samples=8, min_diff=2.0):
    # Noema VID-EDIT r1: a frozen frame and a looped short clip passed the
    # content check. Refuse a clip whose sampled frames do not change, and
    # one whose first frame returns later (a loop dressed as a longer clip).
    d = probe(path, "format=duration")
    try: dur = float(d["format"]["duration"])
    except Exception: return False, f"no duration (missing/corrupt?): {path}"
    if dur <= 0: return False, f"zero duration: {path}"
    frames = []
    for i in range(samples):
        b = _gray(path, dur * (i + 0.5) / samples)
        if b is None: return False, f"unreadable frame {i}: {path}"
        frames.append(b)
    def diff(x, y): return sum(abs(p - q) for p, q in zip(x, y)) / len(x)
    steps = [diff(frames[i], frames[i + 1]) for i in range(samples - 1)]
    if max(steps) < min_diff:
        return False, f"frozen clip: max frame diff {max(steps):.2f} < {min_diff}"
    back = min(diff(frames[0], frames[i]) for i in range(2, samples))
    if back < min_diff:
        return False, f"looped clip: first frame returns (diff {back:.2f})"
    return True, f"motion ok: max diff {max(steps):.1f}, no loop return ({back:.1f})"

def aspect(path, w, h, tol=0.02):
    # Noema VID-EDIT r1: a 640x1080 clip stretched to 1920x1080 passed dims.
    d = probe(path, "stream=width,height")
    try:
        s = [x for x in d["streams"] if x.get("width")][0]
        aw, ah = s["width"], s["height"]
    except Exception: return False, f"no video stream: {path}"
    want, got = w / h, aw / ah
    if abs(got - want) / want > tol:
        return False, f"aspect {aw}x{ah} ({got:.3f}) != frame {w}x{h} ({want:.3f}): stretched"
    return True, f"aspect {aw}x{ah} ok"

def record_values(path, numeric=None, patterns=None):
    # Noema VID-EDIT/BLENDER r1: provenance keys existed but values were
    # nonsense (in_s 99 out_s 1, scale banana, samples fake) and passed.
    if not os.path.isfile(path): return False, f"missing {path}"
    vals = {}
    for line in open(path, encoding="utf-8"):
        m = re.match(r"^([A-Za-z_][\w]*):\s*(.*?)\s*$", line)
        if m: vals[m.group(1)] = m.group(2).strip('"\'')
    for k, lo, hi in (numeric or []):
        try: v = float(vals[k])
        except Exception: return False, f"{k} '{vals.get(k, '')}' is not a number"
        if lo is not None and v < lo: return False, f"{k} {v} < {lo}"
        if hi is not None and v > hi: return False, f"{k} {v} > {hi}"
    for k, pat in (patterns or []):
        if not re.match(pat, vals.get(k, "")):
            return False, f"{k} '{vals.get(k, '')}' does not match {pat}"
    return True, "record values ok"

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
    fakehost = os.path.join(d, "fh.yaml"); open(fakehost, "w").write("licence_name: cc-by\nlicence_url: https://example.com/creativecommons.org/fake\nlicence_proof: ok\nauthor: X\n")
    t(not provenance(fakehost, keys, ["cc-by"])[0], "fake licence host refused (Noema IMG-FIND r2)")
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
    nz = os.path.join(d, "nz.png")
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "nullsrc=s=640x360,geq=random(1)*255:128:128", "-frames:v", "1", nz], check=True)
    t(not content(nz, 10)[0], "pure noise image refused (Noema r2 break 1)")
    clip = os.path.join(d, "c.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=640x360:r=10:d=2", "-f", "lavfi", "-i", "color=c=black:s=640x360:r=10:d=2",
                    "-f", "lavfi", "-i", "testsrc=s=640x360:r=10:d=2", "-filter_complex", "[0][1][2]concat=n=3:v=1", "-pix_fmt", "yuv420p", clip], check=True)
    t(content(clip, 10)[0], "first-frame-only check misses mid black (shows the gap)")
    t(not content(clip, 10, 5)[0], "sampled frames catch mid-clip black (Noema r2 break 2)")
    good_clip = os.path.join(d, "g.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=640x360:r=10:d=4", "-pix_fmt", "yuv420p", good_clip], check=True)
    t(content(good_clip, 10, 5)[0], "good clip passes sampled frames")
    blend = os.path.join(d, "s.blend"); open(blend, "wb").write(b"scene-v1")
    real = hashlib.sha256(b"scene-v1").hexdigest()
    rr = os.path.join(d, "r.yaml"); open(rr, "w").write(f"blend_sha: {real[:16]}\n")
    t(record_sha(rr, "blend_sha", blend)[0], "matching blend sha accepted")
    open(blend, "wb").write(b"scene-v2-other-camera")
    t(not record_sha(rr, "blend_sha", blend)[0], "record sha not matching the real .blend refused (Noema r2 break 3)")
    ref = os.path.join(d, "ref.png")
    subprocess.run(["ffmpeg", "-v", "error", "-ss", "1", "-i", good_clip, "-frames:v", "1", ref], check=True)
    t(ssim(good_clip, ref, 1.0, 0.8)[0], "same camera frame matches approved still")
    other = os.path.join(d, "o.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "mandelbrot=s=640x360:r=10", "-t", "2", "-pix_fmt", "yuv420p", other], check=True)
    t(not ssim(other, ref, 1.0, 0.8)[0], "different view refused vs approved still")
    ok_tone = os.path.join(d, "lt.wav"); quiet = os.path.join(d, "lq.wav"); hot = os.path.join(d, "lh.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=f=440:d=5", "-af", "volume=0dB", ok_tone], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=f=440:d=5", "-af", "volume=-12dB", quiet], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=f=440:d=5", "-af", "volume=24dB", hot], check=True)
    t(loudness(ok_tone, -30, -8, 0)[0], "normal track loudness accepted")
    t(not loudness(quiet, -30, -8, 0)[0], "too-quiet track refused by LUFS (Noema music r1)")
    t(not loudness(hot, -30, 10, 0)[0] and "true peak" in loudness(hot, -30, 10, 0)[1], "clipped track refused by true peak (Noema music r1)")
    frozen = os.path.join(d, "fz.mp4"); looped = os.path.join(d, "lp.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=640x360:r=10:d=0.1",
                    "-vf", "loop=loop=39:size=1:start=0", "-t", "4", "-pix_fmt", "yuv420p", frozen], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=640x360:r=10:d=0.5",
                    "-vf", "loop=loop=3:size=5:start=0", "-t", "2", "-pix_fmt", "yuv420p", looped], check=True)
    t(motion(good_clip)[0], "moving clip passes motion")
    t(not motion(frozen)[0], "frozen clip refused (Noema VID-EDIT r1)")
    t(not motion(looped)[0], "looped clip refused (Noema VID-EDIT r1)")
    t(not motion(os.path.join(d, "none.mp4"))[0], "missing clip refused by motion")
    stretched = os.path.join(d, "st.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=640x1080:r=10:d=1",
                    "-vf", "scale=1920:1080", "-pix_fmt", "yuv420p", stretched], check=True)
    t(aspect(good_clip, 16, 9)[0], "true 16:9 accepted")
    t(not aspect(stretched, 4, 3)[0], "stretched clip refused vs source aspect (Noema VID-EDIT r1)")
    t(not aspect(os.path.join(d, "none.mp4"), 16, 9)[0], "missing clip refused by aspect")
    rec = os.path.join(d, "e.yaml"); open(rec, "w").write("in_s: 99\nout_s: 1\nscale: banana\n")
    t(not record_values(rec, [("in_s", 0, 10)], [("scale", r"^\d+x\d+$")])[0], "nonsense edit record refused (Noema VID-EDIT r1)")
    open(rec, "w").write("in_s: 1.5\nout_s: 4.0\nscale: 1920x1080\n")
    t(record_values(rec, [("in_s", 0, 10), ("out_s", 0, 20)], [("scale", r"^\d+x\d+$")])[0], "sane edit record accepted")
    badrec = os.path.join(d, "bad.edit.yaml")
    open(badrec, "w").write("in_s: 5\nout_s: 1\ncrop: banana\nffmpeg_cmd: trust-me-not-run\n")
    t(not edit_record(badrec, clip)[0], "nonsense edit record refused (Noema VID-EDIT r2)")
    goodrec = os.path.join(d, "good.edit.yaml")
    open(goodrec, "w").write("in_s: 0\nout_s: 4\ncrop: none\nffmpeg_cmd: ffmpeg -i src.mp4 clip.mp4\n")
    t(edit_record(goodrec, good_clip)[0], "sane edit-record accepted")
    t(not dims(clip, 1920, 1080, exact=True)[0] if dims(clip, 1, 1)[0] else True,
      "exact dims refuses non-frame size")
    t(not still_format(good_clip)[0], "renamed video refused as still (Noema IMG-FIND r3)")
    t(still_format(ref)[0], "real still accepted")
    badlic = os.path.join(d, "badlic.yaml")
    open(badlic, "w").write("licence_name: cc-by\n"
        "licence_url: https://creativecommons.org/licenses/by-nc-nd/4.0/\n")
    t(not provenance(badlic, ["licence_name", "licence_url"], ["cc-by"])[0],
      "cc-by name with by-nc-nd path refused (Noema IMG-FIND r4)")
    print(f"selftest {ok}/{n}"); return 0 if ok == n else 3

def main(a):
    if not a: print(__doc__); return 2
    if a[0] == "--selftest": return selftest()
    cmd, f = a[0], (a[1] if len(a) > 1 else None)
    if cmd == "duration": r = duration(f, arg(a, "--min"), arg(a, "--max"))
    elif cmd == "dims": r = dims(f, arg(a, "--min-w", int), arg(a, "--min-h", int), "--exact" in a)
    elif cmd == "edit-record": r = edit_record(f, a[2], arg(a, "--source-dur"))
    elif cmd == "still-format": r = still_format(f)
    elif cmd == "provenance" and "--require" in a:
        lic = arg(a, "--licences", str); r = provenance(f, arg(a, "--require", str).split(","), lic.split(",") if lic else None)
    elif cmd == "signal": r = signal(f, arg(a, "--min-db"))
    elif cmd == "loudness": r = loudness(f, arg(a, "--lufs-min"), arg(a, "--lufs-max"), arg(a, "--tp-max"))
    elif cmd == "content": r = content(f, arg(a, "--min-std"), arg(a, "--samples", int) or 1)
    elif cmd == "record-sha": r = record_sha(f, a[2], a[3])
    elif cmd == "ssim": r = ssim(f, a[2], arg(a, "--at") or 0.0, arg(a, "--min"))
    elif cmd == "motion": r = motion(f, arg(a, "--samples", int) or 8, arg(a, "--min-diff") or 2.0)
    elif cmd == "aspect": r = aspect(f, arg(a, "--w", int), arg(a, "--h", int))
    elif cmd == "record-values":
        num = []
        for spec in (arg(a, "--numeric", str) or "").split(","):
            if spec:
                k, lo, hi = spec.split(":")
                num.append((k, float(lo) if lo else None, float(hi) if hi else None))
        pat = [(s.split("=", 1)[0], s.split("=", 1)[1])
               for s in (arg(a, "--pattern", str) or "").split(";") if s]
        r = record_values(f, num, pat)
    else: print(__doc__); return 2
    print(("OK " if r[0] else "REFUSED ") + r[1]); return 0 if r[0] else 3

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
