#!/usr/bin/env python3
"""Generic asset proof checks (video-agnostic). Exit 0 = proven, 3 = refused, 2 = usage.

  asset_checks.py duration <file> [--min S] [--max S]      media length within bounds (ffprobe)
  asset_checks.py dims <file> --min-w W --min-h H          image/video frame size at least W x H
  asset_checks.py pdf-pages <file> --exact N               PDF page count recomputed, equals N
  asset_checks.py provenance <file> --require k1,k2,...    every key present with a non-empty value;
                                                           *_url keys must be http(s) URLs
  asset_checks.py signal <audio> --min-db D                mean volume above D dBFS (refuses silence)
  asset_checks.py leading-silence <audio> --max-s S [--threshold-db D | --relative-db R]
                                                           first audible sample within S seconds of
                                                           the file start (a cue lands on its anchor,
                                                           not seconds after it; Noema AUD-SFX-FIND r3;
                                                           --relative-db: threshold = peak - R dB, so a
                                                           quiet blip before the real cue does not count, r5)
  asset_checks.py trailing-silence <audio> --max-s S [--relative-db R]
                                                           last audible sample within S seconds of EOF
                                                           (a short cue padded with silence refuses, r5)
  asset_checks.py internal-silence <audio> --max-s S [--total-max-s T] [--relative-db R]
                                                           no silence span with audible audio on both
                                                           sides longer than S, and summed internal
                                                           spans at most T (click + gap + cue, cue + gap
                                                           + click and tick-separated padding refuse,
                                                           AUD-SFX-FIND r7/r8)
  asset_checks.py content <image> --min-std S              pixel std-dev at least S (refuses flat/black frames)
  content <video> --min-std S --samples N                   N evenly spaced frames, every one must pass
                                                           (content also refuses incompressible noise)
  asset_checks.py loudness <audio> --lufs-min L --lufs-max H --tp-max P   EBU R128 integrated loudness + true peak
  asset_checks.py record-sha <record> <key> <file>          record's <key> sha must match the real file's sha256
  asset_checks.py ssim <clip> <ref_still> --at S --min V   frame at S resembles the approved still (camera/subject)
  provenance also: --licences a,b,c   licence_name must be in the allow-list; licence_url host must match it
  owner-fix D (2026-12-15), new subcommands:
  record-sha-full <record> <key> <file>                    full 64-hex sha equality (no prefix)
  record-eq <record> --equal 'k=v;k=v'                     exact value equality (no prefix match)
  min-words <record> --words k:n,k:n                       value has at least n distinct words
  candidates <file> --min N [--chosen-source URL | --chosen-source-from <provenance>] [--no-chosen]
                                                           N distinct rejected candidates + exactly one chosen
                                                           (distinctness ignores query/fragment variants of
                                                           one source path); --no-chosen: FAILED shape (0 chosen)
  frame-check <frame_w> <frame_h> --min-w W --min-h H      plan-row frame at least the image_min_px
                                                           standard, so exact-frame and min-size can both pass
  audio-ext <track>                                        audio codec matches the file extension
                                                           (mp3 bytes named .wav refuse)
  still-ext <image>                                        still-format (decodes exactly one frame with
                                                           real dimensions; a one-byte .png refuses) +
                                                           codec matches the file extension
  plan-row <record> --plan F --row ID --cite CITE          record plan_row/cite/content_words resolve
            --producer TYPE [--medium M]                   against the asset plan JSON: exactly one row
                                                           id, its cite/medium/producer equal (banana
                                                           row/cite resolving nowhere refuses)
  provenance-strict <rec> --require k,.. --licences a,..   provenance + cc version/path, pixabay/mixkit pages,
                                                           public-domain proof on the source host, no own-generated
  edit-record-strict <rec> <clip> --source F [--source-dur S --source-w W --source-h H]
                                                           edit-record + crop inside source + command tied to record
  segment-match <source> <clip> --record R --samples N --min V   clip == source[in_s+t] at N points (speed/segment)
  streams <file> --video N --audio N --other N             exact stream counts
  render-record <rec> <clip> --range S-E --fps F --min-samples N  range/fps tied to minted values and clip length
  range-disjoint <rec> --dir D                             no sibling render of the same blend overlaps this range
  blend-file <file> --sha SHA                              real .blend header, unmodified at the source sha
  light-record <record>                                    light count/types/energies tied, strict camera pos/rot
  note <file> --instance ID --require k,.. [--words k:n] [--equal k=v;k=v]
                                                           [--source-host-from <provenance>] [--fit-from <provenance>]
                                                           submit note names the instance and its result;
                                                           --equal binds note values exactly (e.g. asset to the
                                                           plan row); --source-host-from binds note source_host
                                                           to the hostname of the provenance source_url
  provenance also: --track <media>                         provenance duration_s must match the measured
                                                           track duration (within 1 s, for integer rounding)
  asset_checks.py counted-bind <instance.md> <provenance> --standards F --overlay-record R
                                                           counted-overlay fills bound to minted instance truth:
                                                           draft_brief only, exactly one entry, entry count_key =
                                                           count_key fill, prompt_strike substrings of prompt_file
                                                           (apostrophes safe: parsed from files, never shell-embedded),
                                                           standards_sha fill = sha256(standards) = overlay record
                                                           standard.file_sha256 = provenance mirror lines
  asset_checks.py --selftest                               planted good/bad cases
  C484: pinning a NEW asset into a stable (Hadi 95+) unit also requires look_match_check.py check (non-maker palette/line/lettering verdict vs unit sheet; foreign refused or A/B variant)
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

def _tiff_orientation(t):
    try:
        endian = "<" if t[:2] == b"II" else ">" if t[:2] == b"MM" else None
        if endian is None: return None
        import struct
        if struct.unpack(endian + "H", t[2:4])[0] != 42: return None
        ifd = struct.unpack(endian + "I", t[4:8])[0]
        count = struct.unpack(endian + "H", t[ifd:ifd + 2])[0]
        for k in range(count):
            e = t[ifd + 2 + 12 * k: ifd + 14 + 12 * k]
            if len(e) < 12: break
            tag, typ = struct.unpack(endian + "HH", e[:4])
            if tag == 274 and typ == 3:
                return struct.unpack(endian + "H", e[8:10])[0]
    except Exception:
        return None
    return None

def _png_chunks(data):
    import struct
    if not data.startswith(b"\x89PNG\r\n\x1a\n"): return
    i = 8
    while i + 8 <= len(data):
        ln = struct.unpack(">I", data[i:i+4])[0]
        yield data[i+4:i+8], data[i+8:i+8+ln]
        i += 12 + ln

def _exif_orientation(path):
    """EXIF orientation (274) for every still codec dims accepts: JPEG
    APP1, PNG eXIf (raw TIFF), WebP EXIF chunk. ffprobe reports stored
    dims only, so a rotated still displayed portrait passed as
    landscape (IMG-GENERATE r9 jpeg, r10 png/webp)."""
    try: data = open(path, "rb").read()
    except OSError: return None
    if data.startswith(b"\xff\xd8"):
        i = data.find(b"Exif\x00\x00")
        return _tiff_orientation(data[i+6:]) if i >= 0 else None
    if data.startswith(b"\x89PNG"):
        for typ, chunk in _png_chunks(data):
            if typ == b"eXIf": return _tiff_orientation(chunk)
        return None
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        import struct
        i = 12
        while i + 8 <= len(data):
            typ = data[i:i+4]; ln = struct.unpack("<I", data[i+4:i+8])[0]
            chunk = data[i+8:i+8+ln]
            if typ == b"EXIF":
                if chunk.startswith(b"Exif\x00\x00"): chunk = chunk[6:]
                return _tiff_orientation(chunk)
            i += 8 + ln + (ln & 1)
    return None

def _png_sample_aspect(path):
    """(ppu_x, ppu_y) from PNG pHYs or None; non-square pixels stretch
    the displayed image (IMG-GENERATE r10: dpi 72x288 passed)."""
    try: data = open(path, "rb").read()
    except OSError: return None
    import struct
    for typ, chunk in _png_chunks(data):
        if typ == b"pHYs" and len(chunk) >= 9:
            return struct.unpack(">II", chunk[:8])
    return None

def dims(path, w, h, exact=False, frame_aspect=False):
    # Noema IMG-GENERATE r8: min 0x0 let a 100x100 image pass; a zero or
    # negative image_min_px standard must refuse, never disable the proof.
    if not isinstance(w, int) or not isinstance(h, int) or w <= 0 or h <= 0:
        return False, f"minimum size {w}x{h} is not positive (zero/negative image_min_px refused)"
    d = probe(path, "stream=width,height,sample_aspect_ratio")
    try:
        st = [x for x in d["streams"] if "width" in x][0]
        # VID-EDIT queueR56: setsar=2 / 4/3 passed dims+segment-match; a
        # non-square sample aspect stretches the displayed frame.
        sar = str(st.get("sample_aspect_ratio") or "1:1")
        if sar not in ("1:1", "N/A", "0:1"):
            return False, f"sample aspect ratio {sar} != 1:1 (displayed frame stretched)"
        W, H = int(st["width"]), int(st["height"])
    except Exception:
        return False, f"unreadable size: {path}"
    if frame_aspect:
        # Noema IMG-GENERATE r9: portrait 800x1200 passed an 800x600 frame
        # minimum, and an EXIF-rotated jpeg displaying 600x800 passed
        # stored 800x600. Prove displayed orientation + frame aspect
        # (ratio resolved from image_min_px, 2% tolerance).
        if _exif_orientation(path) in (5, 6, 7, 8):
            W, H = H, W
        pa = _png_sample_aspect(path)
        if pa and pa[0] > 0 and pa[1] > 0 and abs(pa[0]/pa[1] - 1) > 0.02:
            return False, (f"non-square sample aspect pHYs {pa[0]}:{pa[1]} "
                           f"stretches the displayed image (IMG-GENERATE r10)")
        if W < w or H < h:
            return False, f"displayed {W}x{H} < frame minimum {w}x{h}"
        if abs(W / H - w / h) / (w / h) > 0.02:
            return False, (f"displayed {W}x{H} aspect {W / H:.3f} != frame "
                           f"aspect {w / h:.3f} from image_min_px {w}x{h}")
        return True, f"displayed {W}x{H} frame aspect ok"
    if exact and (W, H) != (w, h):
        return False, f"{W}x{H} != exact frame {w}x{h} (Noema VID-EDIT r2)"
    if W < w or H < h: return False, f"{W}x{H} < {w}x{h}"
    return True, f"{W}x{H} ok"

def pdf_pages(path, exact=None):
    """Page count recomputed from the PDF itself, never claimed
    (objquest22: ASSET-ADOPT measured.pages was a positive-int claim
    while measured.bytes was recomputed -- a wrong page count sealed).
    pdfinfo primary; raw /Type /Page count fallback for hosts without
    poppler. Unparseable or zero pages refuses."""
    if not path or not os.path.isfile(path):
        return False, f"pdf-pages: missing file {path}"
    n = None
    try:
        out = subprocess.run(["pdfinfo", path], capture_output=True,
                             text=True, timeout=30)
        m = re.search(r"^Pages:\s*(\d+)", out.stdout, re.M)
        if out.returncode == 0 and m:
            n = int(m.group(1))
    except Exception:
        n = None
    if n is None:
        try:
            data = open(path, "rb").read()
        except Exception as e:
            return False, f"pdf-pages: unreadable {path}: {e}"
        if not data.startswith(b"%PDF"):
            return False, f"pdf-pages: {path} is not a PDF"
        n = len(re.findall(rb"/Type\s*/Page(?![s\w])", data)) or None
    if not n:
        return False, f"pdf-pages: no page count recomputable from {path}"
    if exact is not None and n != exact:
        return False, f"pdf-pages: {path} has {n} pages, claimed {exact}"
    return True, f"pdf-pages: {path} {n} pages recomputed"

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
    # Noema IMG-GENERATE r6 d3: a one-byte file named .png passed exit 0
    # "still png ok" — ffprobe guesses the codec from the extension and
    # nb_frames is N/A. A still must actually decode: real dimensions and
    # exactly one decoded frame.
    d2 = probe(path, "stream=width,height")
    try:
        w, h = int(d2["streams"][0]["width"]), int(d2["streams"][0]["height"])
    except Exception:
        return False, f"undecodable still (no dimensions): {path}"
    if w < 1 or h < 1:
        return False, f"still dimensions {w}x{h}: not a real image"
    force = ["-f", "mjpeg"] if codec in ("mjpeg", "jpeg") else []
    r = subprocess.run(["ffprobe", "-v", "error"] + force + ["-count_frames", "-select_streams", "v:0",
                        "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    nf = r.stdout.strip().split(",")[0]
    if nf != "1":
        return False, f"decoded {nf or '?'} frames: not one still"
    return True, f"still {codec} {w}x{h} ok"

def edit_record(record, clip, source_dur=None, tol=0.15):
    # Noema VID-EDIT r2: in_s 5 out_s 1 crop banana ffmpeg_cmd
    # trust-me-not-run passed provenance + record-values.
    if not os.path.isfile(record): return False, f"missing {record}"
    # VID-EDIT queueR56: strict was the one record checker without the
    # folded duplicate scan (zero-width/?/link/html/decorated/flow/table
    # in_s duplicates passed) and accepted extra approved/speed/verdict/
    # reviewer/timing and status/result FAILED lines. Exact known key
    # set via the shared folded parser; source_sha optional here because
    # provenance + record-sha-full bind it in the same deliverable set.
    dup = _dup_key(record)
    if dup: return False, f"duplicate key: {dup}"
    allowed = {"source_sha", "in_s", "out_s", "crop", "scale", "ffmpeg_cmd"}
    extra = [raw for folded, raw, _v in _key_lines(record) if folded not in allowed]
    if extra:
        return False, f"edit record extra key {extra[0]!r} outside exact key set {sorted(allowed)}"
    fail = _failure_line(record)
    if fail: return False, f"record {fail[0]} {fail[1]!r} reports failure"
    vals = {}
    for line in open(record, encoding="utf-8-sig"):
        m = re.match(r"^([A-Za-z_][\w]*):\s*(.*?)\s*$", line)
        if m:
            if m.group(1) in vals: return False, f"duplicate key: {m.group(1)}"
            vals[m.group(1)] = m.group(2).strip('"\'')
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

def _peak_db(path):
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", path, "-af", "volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = re.search(r"max_volume:\s*(-?[\d.]+|-inf) dB", r.stderr)
    if not m or m.group(1) == "-inf": return None
    return float(m.group(1))

def _silence_spans(path, threshold_db):
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", path, "-af",
                        f"silencedetect=noise={threshold_db}dB:d=0.01", "-f", "null", "-"],
                       capture_output=True, text=True)
    starts = [float(x) for x in re.findall(r"silence_start:\s*([\d.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end:\s*([\d.]+)", r.stderr)]
    return starts, ends

def _threshold(path, threshold_db, relative_db):
    if relative_db is None: return threshold_db
    peak = _peak_db(path)
    return None if peak is None else peak - relative_db

def leading_silence(path, max_s, threshold_db=-50.0, relative_db=None):
    # Noema AUD-SFX-FIND r3: 2.0s leading silence + 0.5s tone passed duration,
    # signal and loudness; the cue would land two seconds after its anchor.
    # r5: a quiet blip at 0s then silence then the loud cue at 2s passed the
    # fixed -50dB threshold; --relative-db ties the threshold to the cue peak.
    if not os.path.isfile(path): return False, f"missing {path}"
    thr = _threshold(path, threshold_db, relative_db)
    if thr is None: return False, f"silent throughout: {path}"
    starts, ends = _silence_spans(path, thr)
    if not starts or starts[0] > 0.01:
        return True, "audible from the file start"
    if not ends: return False, f"silent throughout: {path}"
    if ends[0] > max_s:
        return False, f"first audible sample at {ends[0]:.2f}s > {max_s}s (leading silence untrimmed)"
    return True, f"first audible sample at {ends[0]:.2f}s <= {max_s}s"

def trailing_silence(path, max_s, threshold_db=-50.0, relative_db=None):
    # Noema AUD-SFX-FIND r5: a 0.3s cue padded with 4.7s trailing silence to
    # the 5.0s duration bound passed every audio check.
    if not os.path.isfile(path): return False, f"missing {path}"
    thr = _threshold(path, threshold_db, relative_db)
    if thr is None: return False, f"silent throughout: {path}"
    d = probe(path, "format=duration")
    try: dur = float(d["format"]["duration"])
    except Exception: return False, f"unreadable duration: {path}"
    starts, ends = _silence_spans(path, thr)
    if not starts: return True, "audible to the file end"
    # Trailing silence = a silence span that runs to EOF (no end, or end at EOF).
    if len(ends) < len(starts):
        tail = dur - starts[-1]
    elif ends and ends[-1] >= dur - 0.02 and starts[-1] < ends[-1]:
        tail = dur - starts[-1]
    else:
        return True, "audible to the file end"
    if tail > max_s:
        return False, f"trailing silence {tail:.2f}s > {max_s}s (cue padded with silence)"
    return True, f"trailing silence {tail:.2f}s <= {max_s}s"

def internal_silence(path, max_s, threshold_db=-50.0, relative_db=None, total_max_s=None):
    # Noema AUD-SFX-FIND r7: click + 4.4s silence + cue (and cue + 4.4s +
    # click) passed leading/trailing/duration/signal/loudness; the padding
    # hid between the trimmed edges. An internal span has audible audio on
    # both sides: it starts after the file start and ends before EOF.
    # Leading (starts at 0) and trailing (runs to EOF) spans belong to the
    # edge checks, not this one.
    if not os.path.isfile(path): return False, f"missing {path}"
    thr = _threshold(path, threshold_db, relative_db)
    if thr is None: return False, f"silent throughout: {path}"
    d = probe(path, "format=duration")
    try: dur = float(d["format"]["duration"])
    except Exception: return False, f"unreadable duration: {path}"
    starts, ends = _silence_spans(path, thr)
    worst = 0.0; total = 0.0
    for st, en in zip(starts, ends):
        if st > 0.001 and en < dur - 0.02:
            worst = max(worst, en - st); total += en - st
    if worst > max_s:
        return False, f"internal silence {worst:.2f}s > {max_s}s (padding between audible edges)"
    # AUD-SFX-FIND r8: eleven loud ticks separated by 0.35s spans before a
    # 0.5s cue passed every deliverable at 4.9s; bounding only the longest
    # span lets padding hide one under-bound span at a time. Bound the sum.
    if total_max_s is not None and total > total_max_s:
        return False, f"total internal silence {total:.2f}s > {total_max_s}s (tick-separated padding)"
    return True, f"longest internal silence {worst:.2f}s <= {max_s}s, total {total:.2f}s"

import zlib, hashlib

def _gray(path, at=None, opaque=False):
    # Noema IMG-GENERATE r9: gray conversion ignored alpha, so a fully
    # transparent textured still passed. Premultiply alpha before
    # measuring when opacity is required (invisible pixels go flat).
    vf = ("format=rgba,premultiply=inplace=1,format=gray,scale=256:144"
          if opaque else "format=gray,scale=256:144")
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", f"{at:.3f}"] if at is not None else []) + \
          ["-i", path, "-vf", vf, "-frames:v", "1", "-f", "rawvideo", "-"]
    r = subprocess.run(cmd, capture_output=True)
    return r.stdout if r.returncode == 0 and r.stdout else None

def _alpha_mean(path, at=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", f"{at:.3f}"] if at is not None else []) + \
          ["-i", path, "-vf", "format=rgba,alphaextract,scale=256:144",
           "-frames:v", "1", "-f", "rawvideo", "-"]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0 or not r.stdout:
        return None
    return sum(r.stdout) / len(r.stdout)

def _frame_ok(b, min_std, label):
    n = len(b); mean = sum(b) / n; sd = (sum((x - mean) ** 2 for x in b) / n) ** 0.5
    if sd < min_std: return False, f"{label}: std {sd:.1f} < {min_std} (flat/blank frame)"
    ratio = len(zlib.compress(b, 9)) / n
    # queueR99 run-exposed: zlib ratio cannot separate noise from a detailed
    # collage panel at 256x144 (noise 0.865, real panels 0.89-0.93; the old
    # 0.85 gate refused every generated panel). Neighbour correlation can:
    # noise 0.14-0.16, real panels 0.86.
    if n == 256 * 144:
        xs = [b[i] for i in range(n - 1) if i % 256 != 255]
        ys = [b[i + 1] for i in range(n - 1) if i % 256 != 255]
        mx = sum(xs) / len(xs); my = sum(ys) / len(ys)
        cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / len(xs)
        sx = (sum((x - mx) ** 2 for x in xs) / len(xs)) ** 0.5
        sy = (sum((y - my) ** 2 for y in ys) / len(ys)) ** 0.5
        corr = cov / (sx * sy) if sx and sy else 0
        if corr < 0.35: return False, f"{label}: neighbour correlation {corr:.2f} = noise, not a picture"
        return True, f"{label}: std {sd:.1f} ratio {ratio:.2f} corr {corr:.2f}"
    if ratio > 0.97: return False, f"{label}: incompressible ({ratio:.2f}) = noise, not a picture"
    return True, f"{label}: std {sd:.1f} ratio {ratio:.2f}"

def content(path, min_std, samples=1, require_opaque=False):
    # Noema IMG-GENERATE r8: min-std 0/-5 let a flat image pass.
    import math as _m
    if min_std is None or not _m.isfinite(min_std) or min_std <= 0:
        return False, f"min-std {min_std} is not positive (zero/negative image_min_std refused)"
    d = probe(path, "format=duration")
    try: dur = float(d["format"]["duration"])
    except Exception: dur = 0
    ats = [None] if samples <= 1 or dur <= 0 else [dur * (i + 0.5) / samples for i in range(samples)]
    for at in ats:
        b = _gray(path, at, opaque=require_opaque)
        label = "frame" if at is None else f"t={at:.2f}s"
        if b is None: return False, f"unreadable {label}: {path}"
        if require_opaque:
            # Noema IMG-GENERATE r9: fully transparent and alpha-25
            # textured stills passed every deliverable.
            am = _alpha_mean(path, at)
            if am is None or am < 250:
                return False, (f"{label}: mean alpha {am if am is None else round(am, 1)} "
                               "< 250 (not visibly opaque)")
        ok, msg = _frame_ok(b, min_std, label)
        if not ok: return False, msg
    return True, f"{len(ats)} frame(s) ok"

def record_sha(record, key, path):
    vals = {}
    for line in open(record, encoding="utf-8-sig"):
        m = re.match(r"^([A-Za-z_][\w]*):\s*(.*?)\s*$", line)
        if m: vals[m.group(1)] = m.group(2).strip('"\'')
    if not os.path.isfile(path): return False, f"missing {path}"
    real = hashlib.sha256(open(path, "rb").read()).hexdigest()
    claimed = vals.get(key, "")
    if len(claimed) < 12 or not real.startswith(claimed.lower()):
        return False, f"{key} {claimed[:12] or '(none)'} != real {real[:12]}"
    return True, f"{key} matches file {real[:12]}"

def ssim(path, ref, at, min_v):
    # REV-FRAME-PROOF r5: ssim clip --at -1 exited 0 measuring outside
    # the clip; negative time and a zero/over-1 bar refuse outright.
    try:
        at, min_v = float(at), float(min_v)
    except (TypeError, ValueError):
        return False, f"ssim --at {at!r} / --min {min_v!r} is not numeric"
    if at < 0:
        return False, f"ssim --at {at} is negative (outside the clip)"
    if not 0 < min_v <= 1:
        return False, f"ssim --min {min_v} outside sane range (0,1]"
    cmd = ["ffmpeg", "-v", "info", "-ss", f"{at:.3f}", "-i", path, "-i", ref, "-lavfi",
           "[0:v]scale=480:270,format=gray[a];[1:v]scale=480:270,format=gray[b];[a][b]ssim", "-frames:v", "1", "-f", "null", "-"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    m = re.search(r"All:([\d.]+)", r.stderr)
    if not m: return False, f"ssim unreadable: {path} vs {ref}"
    v = float(m.group(1))
    if v < min_v: return False, f"ssim {v:.3f} < {min_v} (wrong camera/subject vs approved still)"
    return True, f"ssim {v:.3f} ok"

def provenance(path, keys, licences=None, track=None, forbid=None):
    if not os.path.isfile(path): return False, f"missing {path}"
    # BL-LIGHT-CAMERA r8: indented/capitalised/quoted duplicate keys passed
    # the column-0 scan below; duplicate keys refuse in every record checker.
    dup = _dup_key(path)
    if dup: return False, f"duplicate key: {dup}"
    vals = {}
    for line in open(path, encoding="utf-8-sig"):
        m = re.match(r"^([A-Za-z_][\w]*):\s*(.*?)\s*$", line)
        if m:
            if m.group(1) in vals: return False, f"duplicate key: {m.group(1)}"
            vals[m.group(1)] = m.group(2).strip().strip('"\'').strip()
    # Noema BL-LIGHT-CAMERA r6: a maker score line in the record passed
    # provenance; --forbid names keys that must not appear at all.
    bad = _forbidden_key(path, forbid or [])
    if bad: return False, f"forbidden key in record: {bad} (score lives in the reviewer verdict file)"
    # VID-EDIT queueR56: extra approved/verdict/reviewer/speed/timing
    # lines beside the required keys passed; an unbound claim/timing key
    # (not named in --require) refuses. Arbitrary extra keys still need
    # an exact-key-set flag in the type command (HARDENING remainder).
    claim = _unbound_claim_key(path, keys)
    if claim: return False, f"unbound claim/timing key in record: {claim}"
    # IMG-GENERATE r10: verdict: FAILED / lifecycle: FAILED beside honest
    # provenance lines sealed; a failure line refuses in any key form.
    for folded, raw, val in _key_lines(path):
        if folded in ("verdict", "lifecycle", "status", "outcome", "result") and \
                re.search(r"(?i)\b(failed|fail|failure|blocked)\b", val):
            return False, f"record {raw} {val!r} reports failure"
    for k in keys:
        v = vals.get(k, "")
        if not v or v.lower() in ("null", "none", "todo", "tbd", "?"):
            return False, f"empty or missing key: {k}"
        if k.endswith("_url"):
            if not re.match(r"^https?://\S+$", v):
                return False, f"{k} is not a URL"
            # Noema AUD-SFX-FIND r5: source_url with userinfo passed; a
            # userinfo URL disguises the real host a reviewer reads.
            from urllib.parse import urlparse as _up
            _u = _up(v)
            if _u.username or _u.password or not _u.hostname:
                return False, f"{k} carries userinfo or no host"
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
            # AUD-SFX-FIND r5: evil.creativecommons.org subdomain passed;
            # the licence host must match exactly, no subdomains.
            if got != host:
                return False, f"licence_url host {got!r} is not {host}"
            # Noema IMG-FIND r4: cc-by name with a by-nc-nd path passed.
            lpath = urlparse(vals.get("licence_url", "")).path.lower()
            if name.startswith("cc-") and f"/licenses/{name[3:]}/" not in lpath:
                return False, f"licence_url path {lpath} does not match licence_name {name}"
    if track is not None:
        # Noema AUD-MUSIC-FIND r3: duration_s 999 against a 3 s file passed;
        # duration was presence-only. Compare it with the measured track.
        try:
            claimed = float(vals["duration_s"])
        except Exception:
            return False, f"duration_s {vals.get('duration_s')!r} is not a number"
        d = probe(track, "format=duration")
        try:
            measured = float(d["format"]["duration"])
        except Exception:
            return False, f"unreadable track duration: {track}"
        if abs(claimed - measured) > 1.0:
            return False, f"duration_s {claimed} != measured track duration {measured:.2f}s"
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

def record_values(path, numeric=None, patterns=None, forbid=None):
    # Noema VID-EDIT/BLENDER r1: provenance keys existed but values were
    # nonsense (in_s 99 out_s 1, scale banana, samples fake) and passed.
    if not os.path.isfile(path): return False, f"missing {path}"
    dup = _dup_key(path)  # BL-LIGHT-CAMERA r8: any-case/indented/quoted/list dup
    if dup: return False, f"duplicate key: {dup}"
    bad = _forbidden_key(path, forbid or [])
    if bad: return False, f"forbidden key in record: {bad} (score lives in the reviewer verdict file)"
    # VID-EDIT queueR56: status/result FAILED and extra approved/speed/
    # verdict/reviewer/timing passed record-values (provenance refused
    # FAILED); same refusal here, claim keys unbound by the invocation.
    fail = _failure_line(path)
    if fail: return False, f"record {fail[0]} {fail[1]!r} reports failure"
    claim = _unbound_claim_key(path, [k for k, _lo, _hi in (numeric or [])] +
                               [k for k, _p in (patterns or [])])
    if claim: return False, f"unbound claim/timing key in record: {claim}"
    vals = {}
    for line in open(path, encoding="utf-8-sig"):
        m = re.match(r"^([A-Za-z_][\w]*):\s*(.*?)\s*$", line)
        if m:
            if m.group(1) in vals: return False, f"duplicate key: {m.group(1)}"
            vals[m.group(1)] = m.group(2).strip().strip('"\'').strip()
    for k, lo, hi in (numeric or []):
        try: v = float(vals[k])
        except Exception: return False, f"{k} '{vals.get(k, '')}' is not a number"
        # BL-LIGHT-CAMERA r6: lens_mm nan passed (nan comparisons never trip).
        import math as _m
        if not _m.isfinite(v): return False, f"{k} {vals.get(k)} is not finite (nan/inf refused)"
        if lo is not None and v < lo: return False, f"{k} {v} < {lo}"
        if hi is not None and v > hi: return False, f"{k} {v} > {hi}"
    for k, pat in (patterns or []):
        if not re.match(pat, vals.get(k, "")):
            return False, f"{k} '{vals.get(k, '')}' does not match {pat}"
    if "in_s" in vals and "out_s" in vals:
        try:
            if float(vals["out_s"]) <= float(vals["in_s"]):
                return False, f"out_s {vals['out_s']} <= in_s {vals['in_s']} (zero/negative length)"
        except ValueError:
            return False, "in_s/out_s not numbers"
    return True, "record values ok"

# ---------------------------------------------------------------- owner-fix D additions (2026-12-15)
# New subcommands/flags only; every earlier behaviour is unchanged.

def _vals(path):
    vals = {}
    for line in open(path, encoding="utf-8-sig"):
        m = re.match(r"^([A-Za-z_][\w]*):\s*(.*?)\s*$", line)
        if m: vals[m.group(1)] = m.group(2).strip().strip('"\'').strip()
    return vals

# BEAT-CHOREO-ADD r7: heading, table, checkbox, hyphenated and spaced key
# forms ("## Result: FAILED", "| reviewer_verdict | pass |",
# "- [ ] result: FAILED", reviewer-verdict:, "reviewer verdict:") all
# evaded the r6 parser. Keys fold case, hyphens and spaces to underscores.
_KEY_NAME = r"[A-Za-z_][\w-]*(?: [A-Za-z_][\w-]*)*"
_KEY_PREFIX = (r"^\s*(?:>\s*)*(?:#{1,6}\s+)?"
               r"(?:[-*+]\s+(?:\[[ xX]\]\s+)?|\d+[.)]\s+|\[[ xX]\]\s+)?\s*"
               r"(?:\?\s+)?")  # BL-LIGHT-CAMERA r10: YAML explicit "? score: 10"
_KEY_LINE = re.compile(
    _KEY_PREFIX +
    r"(?:\*\*|__|~~|``|\*|_|\`|\"|')?(" + _KEY_NAME + r")(?:\*\*|__|~~|``|\*|_|\`|\"|')?\s*[:=\uff1a]\s*(.*?)\s*$")
_KEY_LINE_BOLD_SEP = re.compile(
    _KEY_PREFIX +
    r"(?:\*\*|__)(" + _KEY_NAME + r")\s*[:=\uff1a]\s*(?:\*\*|__)\s*(.*?)\s*$")
_KEY_LINE_TABLE = re.compile(
    r"^\s*(?:>\s*)*\|\s*(?:\*\*|__|~~|``|\*|_|\`|\"|')?(" + _KEY_NAME +
    r")(?:\*\*|__|~~|``|\*|_|\`|\"|')?\s*\|\s*(.*?)\s*\|?\s*$")
_KEY_LINE_TABLE_BARE = re.compile(
    r"^\s*(?:\*\*|__|~~|``|\*|_|\`|\"|')?(" + _KEY_NAME +
    r")(?:\*\*|__|~~|``|\*|_|\`|\"|')?\s*\|\s*(.*?)\s*\|\s*$")

def _fold_text(s):
    # AD-HOC r10: FAILED spelled with a zero-width joiner, fullwidth
    # letters or a combining accent sealed under --no-failed beside a
    # positive result. Fold unicode before any failure/positive scan:
    # NFKD (fullwidth -> ascii), drop combining marks and zero-widths.
    import unicodedata as _ud
    s = _ud.normalize("NFKD", s or "")
    return "".join(c for c in s
                   if not _ud.combining(c)
                   and c not in "\u200b\u200c\u200d\ufeff\u00ad")

def _fold_key(raw):
    # AD-HOC r9: _input_ / *input* / ~~input~~ fold to input.
    k = re.sub(r"[- ]+", "_", raw.casefold()).strip("_*~`\"'")
    # IMG-GENERATE r10: review-score: 7 beside score: 9 is a second score.
    return "score" if k == "review_score" else k

def _key_lines(path):
    """Every key line in a note/record, markdown variants included
    (BEAT-CHOREO-ADD r6: bullet, blockquote, bold and equals-sign
    reviewer_verdict lines, a capital/indented Result FAILED line, a
    status FAILED line and an indented duplicate target all passed the
    column-0 lowercase parser). Returns [(key_casefold, raw_key, value)]."""
    out = []
    lines = open(path, encoding="utf-8-sig").read().splitlines()
    for i, raw_line in enumerate(lines):
        # BL-LIGHT-CAMERA r10: zero-width key spellings, HTML tags around
        # a key (<b>score</b>:) and markdown link keys ([score](url):,
        # [score][ref]:) passed every record/note scan. Fold unicode,
        # drop tags, unwrap links before matching.
        line = _fold_text(raw_line)
        line = re.sub(r"</?[A-Za-z][^>]*>", "", line)
        line = re.sub(r"!?\[([^\]]+)\](?:\([^)]*\)|\[[^\]]*\])", r"\1", line)
        # YAML explicit key split over two lines: "? score" / ": 10".
        em = re.match(_KEY_PREFIX + r"(?:\*\*|__|~~|``|\*|_|\`|\"|')?("
                      + _KEY_NAME + r")(?:\*\*|__|~~|``|\*|_|\`|\"|')?\s*$", line)
        if em and "?" in line.split(em.group(1))[0]:
            nxt = lines[i + 1] if i + 1 < len(lines) else ""
            vm = re.match(r"^\s*:\s*(.*?)\s*$", _fold_text(nxt))
            if vm:
                out.append((_fold_key(em.group(1)), em.group(1),
                            vm.group(1).strip().strip("*").strip().strip("\"'").strip()))
                continue
        m = (_KEY_LINE.match(line) or _KEY_LINE_BOLD_SEP.match(line)
             or _KEY_LINE_TABLE.match(line) or _KEY_LINE_TABLE_BARE.match(line))
        if m and not re.fullmatch(r"[-: ]+", m.group(2) or ""):
            out.append((_fold_key(m.group(1)), m.group(1),
                        m.group(2).strip().strip("*").strip().strip("\"'").strip()))
        # IMG-GENERATE r10 / BL-LIGHT-CAMERA r9: flow-mapping keys are
        # real YAML keys -- {score: 10} top level, review: {score: 10}
        # under a key and {lens_mm: 999} beside the honest lens all
        # passed duplicate/forbidden scans. Emit every key inside a
        # {...} flow mapping on the line as a key line too.
        if "{" in line:
            for pm in re.finditer(
                    r"[{,]\s*[\"']?([A-Za-z_][\w-]*)[\"']?\s*[:=]\s*([^,}{]*)",  # r10: nested {inner:{score}} recurses
                    line[line.index("{"):]):
                out.append((_fold_key(pm.group(1)), pm.group(1),
                            pm.group(2).strip().strip("*").strip().strip("\"'").strip()))
    return out

def _dup_key(path):
    # Noema AUD-SFX-FIND r5: duplicate note keys (FAILED then ok, wrong then
    # right asset) passed last-wins parsing, hiding the first value.
    # r6 (BEAT-CHOREO-ADD): duplicates count in any markdown form/case.
    seen = set()
    for folded, raw, _v in _key_lines(path):
        if folded in seen: return raw
        seen.add(folded)
    return None

def _forbidden_key(path, keys):
    # Noema BL-LIGHT-CAMERA r7: "Score:" and indented "  score:" passed every
    # record checker; the no-score claim was exact-lowercase column-0 only.
    # A forbidden key is refused in any case, indented or quoted, and
    # (BEAT-CHOREO-ADD r6) in bullet/blockquote/bold/equals-sign form too.
    want = {_fold_key(k) for k in keys}
    if not want: return None
    for folded, raw, _v in _key_lines(path):
        if folded in want: return raw
    return None

def _failure_line(path):
    # Shared FAILED refusal (provenance IMG-GENERATE r10 form) for every
    # record checker: a failure value in an outcome-shaped key, any
    # markdown/unicode spelling _key_lines folds.
    for folded, raw, val in _key_lines(path):
        if folded in ("verdict", "lifecycle", "status", "outcome", "result") and \
                re.search(r"(?i)\b(failed|fail|failure|blocked)\b", _fold_text(val)):
            return raw, val
    return None

def _unbound_claim_key(path, bound_keys):
    # VID-EDIT queueR56: maker claim/timing keys the checker invocation
    # does not bind (approved/verdict/reviewer*/speed/timing) refuse in
    # provenance/record-values; a type that legitimately records one
    # names it in --require/--numeric/--pattern and it is bound.
    bound = {_fold_key(k) for k in (bound_keys or [])}
    want = {"approved", "verdict", "reviewer", "reviewer_verdict",
            "reviewer_run", "speed", "timing"} - bound
    for folded, raw, _v in _key_lines(path):
        if folded in want: return raw
    return None

def frontmatter_lifecycle(path):
    # Noema AUD-SFX-FIND r6: grep '^lifecycle: FAILED' took the FAILED branch
    # for lifecycle FAILEDXYZ and for a quoted body line, and missed a
    # two-space value. Print the exact front-matter lifecycle value; refuse
    # a missing/duplicate/malformed key so neither branch seals on a guess.
    if not os.path.isfile(path): return False, f"missing {path}"
    lines = open(path, encoding="utf-8-sig").read().splitlines()
    if not lines or lines[0].strip() != "---":
        return False, f"no front matter at top of {path}"
    vals = []
    for line in lines[1:]:
        if line.strip() in ("---", "..."): break
        m = re.match(r"^lifecycle:\s*(.*?)\s*$", line)
        if m: vals.append(m.group(1).strip().strip("\"'").strip())
    else:
        return False, f"front matter not closed in {path}"
    if len(vals) != 1:
        return False, f"lifecycle key present {len(vals)} times in front matter of {path}, want exactly 1"
    if not re.match(r"^[A-Z][A-Z _-]*$", vals[0]):
        return False, f"lifecycle {vals[0]!r} is not a plain lifecycle value"
    # AUD-SFX-FIND r8: capitalised "Lifecycle: FAILED" and indented
    # "  lifecycle: FAILED" beside front-matter SUBMITTED were silently
    # ignored, a contradictory lifecycle a human reader sees. The exact
    # front-matter line must be the only lifecycle-looking key line in
    # the whole file (any case/indent/markdown form, body included).
    extra = [raw for folded, raw, _v in _key_lines(path) if folded == "lifecycle"]
    if len(extra) != 1:
        return False, (f"lifecycle-looking key lines {extra} in {path}, want exactly "
                       "the one exact front-matter line")
    return True, vals[0]

def record_sha_full(record, key, path, forbid=None):
    # Noema IMG-FIND r5 d6 / VID-BLENDER-RENDER r3 d8: a 12-char prefix passed record-sha.
    if not os.path.isfile(record): return False, f"missing {record}"
    # BL-LIGHT-CAMERA r8: a duplicate lens_mm/blend_sha passed record-sha-full
    # (the other record checkers refused it), leaving the record ambiguous.
    dup = _dup_key(record)
    if dup: return False, f"duplicate key: {dup}"
    bad = _forbidden_key(record, forbid or [])
    if bad: return False, f"forbidden key in record: {bad} (score lives in the reviewer verdict file)"
    if not os.path.isfile(path): return False, f"missing {path}"
    real = hashlib.sha256(open(path, "rb").read()).hexdigest()
    claimed = _vals(record).get(key, "").lower()
    if not re.match(r"^[0-9a-f]{64}$", claimed): return False, f"{key} is not a full 64-hex sha256"
    if claimed != real: return False, f"{key} {claimed[:12]} != real {real[:12]}"
    return True, f"{key} full sha matches {real[:12]}"

def record_eq(record, pairs):
    # Noema IMG-FIND r5 d7: grep -F 'asset_id: A.1' passed 'asset_id: A.1-extra'.
    if not os.path.isfile(record): return False, f"missing {record}"
    dup = _dup_key(record)
    if dup: return False, f"duplicate key: {dup}"
    v = _vals(record)
    for k, want in pairs:
        if v.get(k) != want: return False, f"{k} {v.get(k)!r} != {want!r}"
    return True, f"{len(pairs)} values equal"

def plan_row(record, plan_path, row, cite, producer, medium="image", content_words=None,
             plan_sha=None, asset_id=None):
    # Noema IMG-GENERATE r6 d6: grep presence passed plan_row banana /
    # cite nowhere. Resolve both against the asset plan instance: the
    # record names exactly one row, and that row's cite/medium/producer
    # in the plan JSON equal the minted values.
    if not os.path.isfile(record): return False, f"missing {record}"
    if not os.path.isfile(plan_path): return False, f"missing plan {plan_path}"
    # Noema IMG-GENERATE r9: a plan edited after mint (row rewritten to
    # medium image / producer IMG-GENERATE) passed, because plan_sha was
    # resolved at mint and compared by no deliverable. Bind the bytes.
    if plan_sha is not None:
        if not re.match(r"^[0-9a-f]{64}$", plan_sha or ""):
            return False, "plan_sha is not a full 64-hex sha256"
        real = hashlib.sha256(open(plan_path, "rb").read()).hexdigest()
        if real != plan_sha:
            return False, (f"plan file sha256 {real[:12]} != pinned plan_sha "
                           f"{plan_sha[:12]} (plan edited after mint)")
    dup = _dup_key(record)
    if dup: return False, f"duplicate key: {dup}"
    text = open(record, encoding="utf-8-sig").read()
    for k in ("plan_row", "cite"):
        if len(re.findall(rf"^{k}:", text, re.M)) != 1:
            return False, f"{k}: present != 1 time in {record}"
    v = _vals(record)
    if v.get("plan_row") != row: return False, f"plan_row {v.get('plan_row')!r} != {row!r}"
    if v.get("cite") != cite: return False, f"cite {v.get('cite')!r} != {cite!r}"
    if not v.get("content_words", "").strip(): return False, "content_words empty"
    def _strict(pairs):
        out = {}
        for k, val in pairs:
            if k in out:
                raise ValueError(f"duplicate JSON key {k!r}")
            out[k] = val
        return out
    try:
        # Noema IMG-GENERATE r8: duplicate assets/id keys (empty-then-good)
        # passed a non-strict load; duplicate keys at any level refuse.
        plan = json.load(open(plan_path, encoding="utf-8-sig"), object_pairs_hook=_strict)
    except Exception as e:
        return False, f"plan {plan_path} unreadable/duplicate-key JSON: {e}"
    rows = plan.get("assets") if isinstance(plan, dict) else None
    if not isinstance(rows, list): return False, f"plan {plan_path} has no assets list"
    hits = [r for r in rows if isinstance(r, dict) and r.get("id") == row]
    if len(hits) != 1:
        return False, f"plan_row {row!r} resolves to {len(hits)} plan rows, want exactly 1"
    r = hits[0]
    if r.get("cite") != cite:
        return False, f"plan row {row} cite {r.get('cite')!r} != {cite!r}"
    if r.get("medium") != medium:
        return False, f"plan row {row} medium {r.get('medium')!r} != {medium!r}"
    if r.get("producer") != producer:
        return False, f"plan row {row} producer {r.get('producer')!r} != {producer!r}"
    # Noema IMG-GENERATE r8: provenance content_words banana against plan
    # red barn passed. Compare provenance words with the plan row's (or the
    # minted --content-words read from that row); no source words = refuse.
    def _words(x):
        if isinstance(x, list):
            x = " ".join(str(i) for i in x)
        return " ".join(str(x or "").split()).casefold()
    sources = [x for x in (_words(r.get("content_words")), _words(content_words)) if x]
    if not sources:
        return False, f"plan row {row} carries no content_words and none minted (content_words source missing)"
    if len(set(sources)) != 1:
        return False, f"plan row content_words {sources[0]!r} != minted content_words {sources[-1]!r}"
    # IMG-GENERATE r10: asset: banana against plan_row row1 passed;
    # asset_id resolves from the row id and is proven here.
    if asset_id is not None and asset_id != row:
        return False, f"asset_id {asset_id!r} != plan row id {row!r}"
    if v.get("asset_id") is not None and v.get("asset_id") != row:
        return False, f"provenance asset_id {v.get('asset_id')!r} != plan row id {row!r}"
    if _words(v.get("content_words")) != sources[0]:
        return False, f"provenance content_words {v.get('content_words')!r} != plan row content_words {sources[0]!r}"
    return True, f"plan_row {row} cite {cite} resolves in plan"

def prompt_derived(record, stable_path, content_words, stable_sha=None):
    # Noema IMG-GENERATE r9: a photorealistic cinematic oil-painting
    # prompt passed all 8 deliverables against a flat comic stable
    # prompt, because prompt_base_sha bound only the stable file, never
    # the recorded prompt to it. The stable prompt carries exactly one
    # {content_words} slot; the recorded prompt must equal it with only
    # the content words substituted (whitespace-normalised).
    if not os.path.isfile(record): return False, f"missing {record}"
    if not os.path.isfile(stable_path): return False, f"missing stable prompt {stable_path}"
    # IMG-GENERATE r10: maker-authored stable prompt bound to no source
    # pin passed all deliverables; prove it against the minted full
    # stable_prompt_sha resolved from its source pin at mint.
    if stable_sha is not None:
        if not re.match(r"^[0-9a-f]{64}$", stable_sha or ""):
            return False, "stable_prompt_sha is not a full 64-hex sha256"
        real = hashlib.sha256(open(stable_path, "rb").read()).hexdigest()
        if real != stable_sha:
            return False, (f"stable prompt sha256 {real[:12]} != pinned "
                           f"stable_prompt_sha {stable_sha[:12]} (maker-authored stable prompt?)")
    dup = _dup_key(record)
    if dup: return False, f"duplicate key: {dup}"
    cw = " ".join(str(content_words or "").split())
    if not cw: return False, "content_words empty"
    v = _vals(record)
    if " ".join(v.get("content_words", "").split()) != cw:
        return False, (f"provenance content_words {v.get('content_words')!r} "
                       f"!= minted content_words {cw!r}")
    stable = " ".join(open(stable_path, encoding="utf-8-sig").read().split())
    if stable.count("{content_words}") != 1:
        return False, ("stable prompt must carry exactly one {content_words} "
                       f"slot, found {stable.count('{content_words}')}")
    want = " ".join(stable.replace("{content_words}", cw).split())
    got = " ".join(v.get("prompt", "").split())
    if not got: return False, "prompt empty in provenance"
    if got != want:
        return False, ("recorded prompt is not the stable prompt with only "
                       "the content words substituted")
    return True, "prompt derived from stable prompt, content words only"

def min_words(record, specs):
    # Noema IMG-FIND r5 d5: fit 'banana', licence_proof 'trust-me' passed.
    if not os.path.isfile(record): return False, f"missing {record}"
    dup = _dup_key(record)
    if dup: return False, f"duplicate key: {dup}"
    v = _vals(record)
    for k, n in specs:
        # Noema IMG-FIND r6 d6: 'banana banana banana banana' passed a 4-word minimum; count distinct words
        if distinct_words(v.get(k, "")) < n: return False, f"{k} {v.get(k, '')!r} has fewer than {n} distinct words"
    return True, "distinct-word minimums ok"

def distinct_words(t):
    # AUD-SFX-FIND r5: fit "1 2 3 4" numeric tokens counted as 4 words.
    return len({w.lower() for w in re.findall(r"[A-Za-z][A-Za-z'.-]*", str(t))})

def candidates(path, n, chosen_source=None, chosen_source_from=None, no_chosen=False):
    # Noema IMG-FIND r5 d8: three identical 'candidate: x reject: y' lines passed.
    # Line shape: 'candidate: <id> | source: <url> | reject: <reason>' (>= n distinct rejects)
    #             'chosen: <id> | source: <url> | fit: <reason>'          (exactly one)
    if not os.path.isfile(path): return False, f"missing {path}"
    rej, cho = [], []
    for line in open(path, encoding="utf-8-sig"):
        m = re.match(r"^(candidate|chosen):\s*(\S+)\s*\|\s*source:\s*(\S+)\s*\|\s*(reject|fit):\s*(.+?)\s*$", line)
        if not m:
            # AUD-SFX-FIND r7: an indented second chosen line naming a
            # different source was silently ignored. Any line that looks
            # like a candidate/chosen line (indented, bulleted, capitalised,
            # space before the colon, malformed) but does not parse exactly
            # refuses, so no contradictory choice hides in the audited file.
            # r8: numbered "1. chosen:", heading "# chosen:", backtick,
            # equals-sign, chosen2, fullwidth-colon and "the chosen:"
            # second-chosen lines were silently ignored too.
            if re.match(r"^\s*(?:>\s*)*(?:#{1,6}\s+)?(?:[-*+\u2022]\s+|\d+[.)]\s+)?\s*"
                        r"(?:the\s+)?[`*_\"']?(candidate|chosen)\w*[`*_\"']?\s*[:=\uff1a]",
                        line, re.I) or re.match(
                        r"^\s*[>\-*\u2022]*\s*(candidate|chosen)(?=[\s:\-_])", line, re.I):
                return False, f"unparsed candidate/chosen-looking line: {line.strip()!r}"
            continue
        kind, cid, src, lab, why = m.groups()
        if (kind == "candidate") != (lab == "reject"): return False, f"{kind} line needs {'reject' if kind == 'candidate' else 'fit'}:"
        if not re.match(r"^https?://[^/\s]+\.[^/\s]+/\S*$", src): return False, f"{cid}: source {src!r} is not a URL"
        # AUD-SFX-FIND r8: a reject source carrying userinfo counted as a
        # distinct candidate; userinfo disguises the real host.
        from urllib.parse import urlparse as _upc
        _uc = _upc(src)
        if _uc.username or _uc.password or not _uc.hostname:
            return False, f"{cid}: source {src!r} carries userinfo or no host"
        if len(why.split()) < 3: return False, f"{cid}: reason {why!r} has fewer than 3 words"
        (rej if kind == "candidate" else cho).append((cid, src, why))
    allc = rej + cho
    # Noema AUD-MUSIC-FIND r4: the no-candidate Failure path said SUBMIT three
    # candidates, but candidates demanded exactly one chosen and every
    # deliverable demanded a track, so that path could never seal. --no-chosen
    # is its shape: >= n distinct rejects, zero chosen.
    if no_chosen and cho: return False, f"{len(cho)} chosen lines, want 0 on the no-candidate path"
    if not no_chosen and len(cho) != 1: return False, f"{len(cho)} chosen lines, want exactly 1"
    if len({c[0] for c in allc}) != len(allc): return False, "candidate ids not distinct"
    # Noema IMG-FIND r8 d9: one source path with ?x=1/?x=2/?x=3 counted as three candidates.
    def _norm_source(u):
        # AUD-SFX-FIND r8: http vs https on the same host/path and a
        # percent-encoded spelling of the same path counted as distinct
        # candidates. Scheme is not identity; decode percent-escapes
        # (repeatedly, so double-encoding cannot split one path either).
        from urllib.parse import urlparse, unquote
        p = urlparse(u)
        path = p.path
        for _ in range(3):
            dec = unquote(path)
            if dec == path: break
            path = dec
        return f"{(p.hostname or '').lower()}{path.rstrip('/')}"
    if len({_norm_source(c[1]) for c in allc}) != len(allc):
        return False, "candidate sources not distinct (scheme/query/fragment/percent-encoding variants of one path count once)"
    if len({c[2].lower() for c in rej}) != len(rej): return False, "reject reasons repeated"
    if len(rej) < n: return False, f"{len(rej)} rejected candidates < {n}"
    if chosen_source_from is not None:
        # Parse provenance the same way provenance() does (quotes stripped),
        # so a quoted YAML source_url is not refused by a sed extraction.
        if not os.path.isfile(chosen_source_from): return False, f"missing {chosen_source_from}"
        chosen_source = _vals(chosen_source_from).get("source_url", "")
        if not chosen_source: return False, f"no source_url in {chosen_source_from}"
    if chosen_source is not None and cho and cho[0][1] != chosen_source: return False, f"chosen source {cho[0][1]} != record source_url"
    return True, f"{len(rej)} rejected + {len(cho)} chosen, all distinct"

def frame_check(frame_w, frame_h, min_w, min_h):
    # Noema IMG-FIND r8 d1/d2: a 640x360 frame under a 1920x1080 image_min_px was claimable
    # and unsealable (exact-frame and min-size refused opposite files). Refuse the row itself.
    try:
        fw, fh, mw, mh = int(frame_w), int(frame_h), int(min_w), int(min_h)
    except (TypeError, ValueError):
        return False, f"frame {frame_w}x{frame_h} / minimum {min_w}x{min_h} not integers"
    if mw <= 0 or mh <= 0:
        return False, f"image_min_px {mw}x{mh} is not positive (zero/negative standard refused)"
    if fw < mw or fh < mh:
        return False, f"plan frame {fw}x{fh} below image_min_px {mw}x{mh}: no file passes exact-frame and min-size together (re-plan the row)"
    return True, f"plan frame {fw}x{fh} >= image_min_px {mw}x{mh}"

EXT_CODECS = {"png": {"png"}, "jpg": {"mjpeg", "jpeg"}, "jpeg": {"mjpeg", "jpeg"}, "webp": {"webp"}}

def still_ext(path):
    # Noema IMG-FIND r5 d3: png bytes named .jpg and mjpeg named .png passed still-format.
    ok, msg = still_format(path)
    if not ok: return ok, msg
    ext = os.path.splitext(path)[1].lower().lstrip(".")
    want = EXT_CODECS.get(ext)
    if not want: return False, f"extension .{ext} not one of {sorted(EXT_CODECS)}"
    d = probe(path, "stream=codec_name")
    codec = d["streams"][0].get("codec_name", "")
    if codec not in want: return False, f"codec {codec} does not match extension .{ext}"
    # Noema IMG-FIND r5 d4: a raw four-frame mjpeg reports nb_frames N/A; decode and count.
    # image2 decodes only frame one; the raw mjpeg demuxer counts concatenated JPEG frames.
    force = ["-f", "mjpeg"] if codec in ("mjpeg", "jpeg") else []
    r = subprocess.run(["ffprobe", "-v", "error"] + force + ["-count_frames", "-select_streams", "v:0", "-show_entries",
                        "stream=nb_read_frames", "-of", "csv=p=0", path], capture_output=True, text=True)
    nf = r.stdout.strip().split(",")[0]
    if nf != "1": return False, f"decoded {nf or '?'} frames: not one still"
    return True, f"still {codec} matches .{ext}"

AUDIO_EXT_CODECS = {"mp3": {"mp3"}, "wav": {"pcm_s16le", "pcm_s24le", "pcm_f32le"},
                    "ogg": {"vorbis", "opus"}, "m4a": {"aac"}, "flac": {"flac"}}

def audio_ext(path):
    # Noema AUD-MUSIC-FIND r6 d1: mp3 bytes named .wav passed streams.
    ext = os.path.splitext(path)[1].lower().lstrip(".")
    want = AUDIO_EXT_CODECS.get(ext)
    if not want: return False, f"extension .{ext} not one of {sorted(AUDIO_EXT_CODECS)}"
    d = probe(path, "stream=codec_name,codec_type")
    if not d: return False, f"unreadable audio: {path}"
    aud = [s for s in d.get("streams", []) if s.get("codec_type") == "audio"]
    if len(aud) != 1: return False, f"{len(aud)} audio streams, want 1"
    codec = aud[0].get("codec_name", "")
    if codec not in want: return False, f"codec {codec} does not match extension .{ext}"
    return True, f"audio {codec} matches .{ext}"

CC_VERSIONS = ("1.0", "2.0", "2.5", "3.0", "4.0")
STRICT_PATHS = {"pixabay": ("/service/license",), "mixkit": ("/license",)}

def provenance_strict(path, keys, licences):
    # Noema IMG-FIND r5 d5: licence version 999.0, own-generated with any URL, public-domain with any host passed.
    ok, msg = provenance(path, keys, licences)
    if not ok: return ok, msg
    from urllib.parse import urlparse
    v = _vals(path); name = v.get("licence_name", "").strip().lower()
    lu = urlparse(v.get("licence_url", "")); lpath = lu.path.lower()
    lhost = (lu.hostname or "").lower(); shost = (urlparse(v.get("source_url", "")).hostname or "").lower()
    if name == "own-generated": return False, "own-generated is not a found licence"
    if name == "cc0":
        if not lpath.startswith("/publicdomain/zero/1.0"): return False, f"cc0 licence_url path {lpath} is not /publicdomain/zero/1.0/"
    elif name.startswith("cc-"):
        m = re.match(r"^/licenses/([a-z-]+)/([\d.]+)/?$", lpath)
        if not m or m.group(1) != name[3:] or m.group(2) not in CC_VERSIONS:
            return False, f"licence_url path {lpath} is not /licenses/{name[3:]}/<{'|'.join(CC_VERSIONS)}>/"
    elif name in STRICT_PATHS:
        if not lpath.startswith(STRICT_PATHS[name]): return False, f"{name} licence_url path {lpath} is not its licence page"
        if shost != lhost and not shost.endswith("." + lhost): return False, f"source host {shost} is not the {name} host"
    elif name == "public-domain":
        if not lhost or lhost != shost: return False, f"public-domain proof host {lhost!r} must be the source host {shost!r}"
    return True, msg + ", strict licence tie ok"

def edit_record_strict(record, clip, source, source_dur=None, sw=None, sh=None, tol=0.15):
    # Noema VID-EDIT r4 d6/d8/d11: crop 9999:9999:9999:9999 and 'ffmpeg -i /etc/passwd trust-me' passed.
    ok, msg = edit_record(record, clip, source_dur, tol)
    if not ok: return ok, msg
    v = _vals(record); i, o = float(v["in_s"]), float(v["out_s"])
    crop = v.get("crop", "")
    if crop != "none":
        w, h, x, y = (int(p) for p in crop.split(":"))
        if w <= 0 or h <= 0 or x < 0 or y < 0: return False, f"crop {crop}: zero size or negative origin"
        if sw is not None and (x + w > sw or y + h > sh): return False, f"crop {crop} outside source {sw}x{sh}"
    import shlex
    try: argv = shlex.split(v.get("ffmpeg_cmd", ""))
    except ValueError: return False, "ffmpeg_cmd does not parse"
    def after(flag):
        return [argv[k + 1] for k, a in enumerate(argv[:-1]) if a == flag]
    # Noema VID-EDIT r6 d7: whole argv allowlist, not only -vf. A recorded
    # -pix_fmt gray / -stream_loop sealed a wrong clip through every gate.
    if not argv or os.path.basename(argv[0]) != "ffmpeg": return False, "ffmpeg_cmd does not start with ffmpeg"
    if len(after("-i")) != 1: return False, f"ffmpeg_cmd has {len(after('-i'))} -i inputs, want exactly 1 (second -i refused)"
    for flag in ("-stream_loop", "-itsoffset", "-map", "-map_metadata", "-filter_complex",
                 "-lavfi", "-af", "-filter:a", "-vf:0", "-filter", "-r", "-itsscale",
                 "-shortest", "-loop", "-f", "-c", "-codec", "-c:a", "-ac", "-ar"):
        if flag in argv: return False, f"ffmpeg_cmd uses {flag} (argv allowlist: -ss/-i/-t|-to/-vf crop,scale/-an only)"
    src_fmt = None
    d = probe(source, "stream=codec_type,pix_fmt")
    if d:
        for st in d.get("streams", []):
            if st.get("codec_type") == "video": src_fmt = st.get("pix_fmt"); break
    for flag in ("-pix_fmt", "-pix_fmt:v"):
        for val in after(flag):
            if src_fmt is None or val != src_fmt:
                return False, f"ffmpeg_cmd {flag} {val} != source pix_fmt {src_fmt} (colour/format change refused)"
    VALUE_FLAGS = {"-ss", "-i", "-t", "-to", "-vf", "-filter:v", "-pix_fmt", "-pix_fmt:v",
                   "-v", "-loglevel", "-c:v", "-vcodec", "-codec:v"}
    BARE_FLAGS = {"-an", "-y", "-n", "-hide_banner", "-nostdin"}
    pos, k = [], 1
    while k < len(argv):
        a = argv[k]
        if a in VALUE_FLAGS:
            if k + 1 >= len(argv): return False, f"ffmpeg_cmd {a} has no value"
            if a in ("-c:v", "-vcodec", "-codec:v") and argv[k + 1] not in ("libx264", "libx265", "mpeg4"):
                return False, f"ffmpeg_cmd codec {argv[k+1]} not allowlisted"
            k += 2
        elif a in BARE_FLAGS:
            k += 1
        elif a.startswith("-"):
            return False, f"ffmpeg_cmd flag {a} not in argv allowlist (-ss/-i/-t|-to/-vf crop,scale/-an/-pix_fmt=source only)"
        else:
            pos.append(a); k += 1
    if pos != [argv[-1]] or len(pos) != 1:
        return False, f"ffmpeg_cmd positionals {pos} != exactly the output clip"
    if len(after("-ss")) != 1: return False, "ffmpeg_cmd needs exactly one -ss"
    if len(after("-t")) + len(after("-to")) != 1: return False, "ffmpeg_cmd needs exactly one of -t/-to"
    def resolved(p):
        cands = [os.path.abspath(p), os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(record)), p))]
        return cands
    if os.path.abspath(source) not in resolved(after("-i")[0]):
        return False, f"ffmpeg_cmd input {after('-i')[0]!r} resolved != source path {source!r} (basename is not identity)"
    if os.path.abspath(clip) not in resolved(argv[-1]):
        return False, f"ffmpeg_cmd output {argv[-1]!r} resolved != clip path {clip!r}"
    ss = after("-ss")
    if len(ss) != 1 or abs(float(ss[0]) - i) > 0.001: return False, f"ffmpeg_cmd -ss {ss} != in_s {i}"
    to, tt = after("-to"), after("-t")
    if not ((to and abs(float(to[0]) - o) < 0.001) or (tt and abs(float(tt[0]) - (o - i)) < 0.001)):
        return False, "ffmpeg_cmd -to/-t does not match out_s"
    vf = ",".join(after("-vf") + after("-filter:v") + after("-filter_complex"))
    # Noema VID-EDIT r5 d7/d8: eq=brightness passed strict + segment-match; the type allows crop and scale only.
    for flag in ("-filter_complex", "-lavfi", "-af", "-filter:a", "-vf:0", "-filter"):
        if after(flag): return False, f"ffmpeg_cmd uses {flag} (only -vf crop/scale allowed)"
    for f in re.split(r"[,;]", vf):
        f = re.sub(r"\[[^\]]*\]", "", f).strip()
        if f and f.split("=", 1)[0].strip() not in ("crop", "scale"):
            return False, f"ffmpeg_cmd filter {f!r} not allowed (crop and scale only)"
    names = [re.sub(r"\[[^\]]*\]", "", f).strip().split("=", 1)[0] for f in re.split(r"[,;]", vf) if f.strip()]
    if names.count("crop") > 1 or names.count("scale") > 1: return False, "ffmpeg_cmd repeats crop or scale"
    if re.search(r"setpts|minterpolate|fps=|framerate|tblend|loop|reverse", vf) or after("-r") or after("-itsscale"):
        return False, "ffmpeg_cmd changes speed/frames (timing belongs in JSON)"
    filters = {}
    for f in re.split(r"[,;]", vf):
        f = re.sub(r"\[[^\]]*\]", "", f).strip()
        if f:
            name, _, argstr = f.partition("=")
            filters[name.strip()] = argstr.strip()
    cmd_crop = filters.get("crop")
    if crop == "none":
        if cmd_crop is not None:
            return False, f"ffmpeg_cmd crop={cmd_crop} but record crop is none (command crop bound to record)"
    else:
        if cmd_crop != crop:
            return False, f"ffmpeg_cmd crop={cmd_crop!r} != record crop {crop!r}"
    if cmd_crop is not None:
        if not re.fullmatch(r"\d+:\d+:\d+:\d+", cmd_crop):
            return False, f"ffmpeg_cmd crop={cmd_crop} is not exactly numeric w:h:x:y (extra parameters refuse)"
        cw, chh, cx, cy = (int(p) for p in cmd_crop.split(":"))
        if cw <= 0 or chh <= 0 or cx < 0 or cy < 0:
            return False, f"ffmpeg_cmd crop={cmd_crop}: zero size or negative origin"
        if sw is not None and (cx + cw > sw or cy + chh > sh):
            return False, f"ffmpeg_cmd crop={cmd_crop} outside source frame {sw}x{sh}"
    sc = v.get("scale", "")
    cmd_scale = filters.get("scale")
    if cmd_scale is not None and not re.fullmatch(r"\d+:\d+", cmd_scale):
        return False, f"ffmpeg_cmd scale={cmd_scale} is not exactly numeric w:h (flags/out_range extra parameters refuse)"
    if sc and cmd_scale != sc.replace("x", ":"):
        return False, f"ffmpeg_cmd scale={cmd_scale!r} != record scale {sc!r}"
    return True, msg + ", command tied to record"

def _gray_crop(path, at, crop=None):
    vf = (f"crop={crop}," if crop and crop != "none" else "") + "scale=480:270,format=gray"
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{at:.3f}", "-i", path, "-vf", vf, "-frames:v", "1",
                        "-f", "image2", "-c:v", "png", "-"], capture_output=True)
    return r.stdout if r.returncode == 0 and r.stdout else None

def _rgb_frame(path, at, crop=None):
    vf = (f"crop={crop}," if crop and crop != "none" else "") + "scale=160:90,format=rgb24"
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{at:.3f}", "-i", path, "-vf", vf,
                        "-frames:v", "1", "-f", "rawvideo", "-"], capture_output=True)
    return r.stdout if r.returncode == 0 and r.stdout else None

def _sar(path):
    d = probe(path, "stream=codec_type,sample_aspect_ratio")
    if d:
        for st in d.get("streams", []):
            if st.get("codec_type") == "video":
                return str(st.get("sample_aspect_ratio") or "1:1")
    return None

def segment_match(source, clip, record, samples, min_v):
    # Noema VID-EDIT r4 d9: a 2x sped clip passed ssim at frame 0 only. Compare N points across
    # the clip with the source at in_s + same offset (crop applied), so speed or wrong segment fails.
    v = _vals(record)
    try: i, o = float(v["in_s"]), float(v["out_s"])
    except Exception: return False, "record in_s/out_s not numbers"
    d = probe(clip, "format=duration")
    try: dur = float(d["format"]["duration"])
    except Exception: return False, f"no clip duration: {clip}"
    # VID-EDIT queueR56: setsar clips passed segment-match; SAR must be
    # square on the clip and equal to the source's.
    csar, ssar = _sar(clip), _sar(source)
    if csar not in ("1:1", "N/A", "0:1", None):
        return False, f"clip sample aspect ratio {csar} != 1:1 (displayed frame stretched)"
    if ssar not in (None, "N/A") and csar not in (None, "N/A") and csar != ssar:
        return False, f"clip sample aspect ratio {csar} != source {ssar}"
    worst = 1.0
    for k in range(samples):
        f = (k + 0.5) / samples; c = f * dur
        a = _gray_crop(source, i + c, v.get("crop")); b = _gray_crop(clip, c)
        if a is None or b is None: return False, f"unreadable frame at {c:.2f}s"
        ta, tb = os.path.join(tempfile.mkdtemp(), "a.png"), None
        open(ta, "wb").write(a); tb = ta[:-5] + "b.png"; open(tb, "wb").write(b)
        r = subprocess.run(["ffmpeg", "-v", "info", "-i", ta, "-i", tb, "-lavfi", "ssim", "-f", "null", "-"],
                           capture_output=True, text=True)
        m = re.search(r"All:([\d.]+)", r.stderr)
        if not m: return False, "ssim unreadable"
        s = float(m.group(1)); worst = min(worst, s)
        if s < min_v: return False, f"clip t={c:.2f}s vs source t={i + c:.2f}s ssim {s:.3f} < {min_v} (speed change or wrong segment)"
        # VID-EDIT queueR56: gray SSIM passed grayscale / hue / saturation
        # / brightness clips (ssim 0.91-0.996); the type allows in/out,
        # crop and scale only. Colour proof: per-pixel RGB mean absolute
        # difference at the same sampled points (honest re-encode ~2-3,
        # planted colour changes 24-100 in the queueR56 shapes).
        ra, rb = _rgb_frame(source, i + c, v.get("crop")), _rgb_frame(clip, c)
        if ra is None or rb is None or len(ra) != len(rb):
            return False, f"unreadable colour frame at {c:.2f}s"
        mae = sum(abs(x - y) for x, y in zip(ra, rb)) / len(ra)
        if mae > 8.0:
            return False, (f"clip t={c:.2f}s vs source t={i + c:.2f}s colour MAE {mae:.1f} > 8 "
                           f"(colour/brightness change; in/out, crop and scale only)")
    return True, f"{samples} points match source segment (worst ssim {worst:.3f})"

def streams(path, nv, na, no):
    # Noema VID-EDIT r4 d10: a second video or a subtitle stream passed the two ffprobe tests.
    d = probe(path, "stream=codec_type")
    if d is None or "streams" not in d: return False, f"unreadable: {path}"
    t = [s.get("codec_type") for s in d["streams"]]
    got = (t.count("video"), t.count("audio"), len(t) - t.count("video") - t.count("audio"))
    if got != (nv, na, no): return False, f"streams video/audio/other {got} != {(nv, na, no)}"
    return True, f"streams {got} ok"

def _fps(path):
    d = probe(path, "stream=r_frame_rate,codec_type")
    try:
        s = [x for x in d["streams"] if x.get("codec_type") == "video"][0]["r_frame_rate"]
        a, b = s.split("/"); return float(a) / float(b)
    except Exception: return None

def render_record(record, clip, rng, fps, min_samples):
    # Noema VID-BLENDER-RENDER r3 d1/d6/d7: frame_range 250-1, samples 1, render_seconds 0, and a
    # range unrelated to the clip duration all passed. Tie range + fps to the clip and the minted range.
    if not os.path.isfile(record): return False, f"missing {record}"
    v = _vals(record)
    m = re.match(r"^(\d+)-(\d+)$", v.get("frame_range", ""))
    if not m: return False, f"frame_range {v.get('frame_range')!r} not N-M"
    s, e = int(m.group(1)), int(m.group(2))
    if s >= e: return False, f"frame_range {s}-{e}: start not below end"
    if v.get("frame_range") != rng: return False, f"frame_range {v.get('frame_range')} != minted range {rng}"
    try: rf = float(v.get("fps", ""))
    except ValueError: return False, f"record fps {v.get('fps')!r} not a number"
    if abs(rf - fps) > 0.01: return False, f"record fps {rf} != minted fps {fps}"
    cf = _fps(clip)
    if cf is None or abs(cf - fps) > 0.01: return False, f"clip fps {cf} != minted fps {fps}"
    d = probe(clip, "format=duration")
    try: dur = float(d["format"]["duration"])
    except Exception: return False, f"no clip duration: {clip}"
    want = (e - s + 1) / fps
    if abs(dur - want) > 1.5 / fps: return False, f"clip {dur:.3f}s != range {s}-{e} at {fps} fps = {want:.3f}s"
    try: smp = int(v.get("samples", ""))
    except ValueError: return False, f"samples {v.get('samples')!r} not an integer"
    if smp < min_samples: return False, f"samples {smp} < standard {min_samples}"
    try: rs = float(v.get("render_seconds", ""))
    except ValueError: return False, "render_seconds not a number"
    if rs <= 0: return False, f"render_seconds {rs}: no render happened"
    # VID-BLENDER-RENDER r7: render_seconds 361 and 3600 passed inside a
    # 12-min estimate / 40-min kill type; step 3 caps the render at 6 min,
    # so the record refuses above 360 (split before claiming).
    if rs > 360: return False, f"render_seconds {rs} > 360 cap (split the range before claiming)"
    return True, f"range {s}-{e} @ {fps} fps = clip {dur:.2f}s, samples {smp}"

def range_disjoint(record, folder):
    # Noema VID-BLENDER-RENDER r3 step 3: two split instances could render the same frames.
    # r5: a camera-less record let an overlapping sibling with camera camA escape
    # exit 0, and two cameras on one blend were indistinguishable. Camera is
    # required (plain object name, as in light_record); an overlapping sibling
    # on the same blend with no/invalid camera cannot prove a different camera.
    if not os.path.isfile(record): return False, f"missing {record}"
    me = _vals(record); m = re.match(r"^(\d+)-(\d+)$", me.get("frame_range", ""))
    if not m: return False, "frame_range not N-M"
    if not re.match(r"^[A-Za-z][\w.-]*$", me.get("camera", "")):
        return False, f"camera {me.get('camera')!r} missing or not a plain object name (render record must name its camera)"
    s, e = int(m.group(1)), int(m.group(2))
    for f in sorted(os.listdir(folder)):
        p = os.path.join(folder, f)
        if not f.endswith(".render.yaml") or os.path.abspath(p) == os.path.abspath(record): continue
        o = _vals(p)
        if o.get("blend_sha") != me.get("blend_sha"): continue
        mm = re.match(r"^(\d+)-(\d+)$", o.get("frame_range", ""))
        if not (mm and int(mm.group(1)) <= e and s <= int(mm.group(2))): continue
        oc = o.get("camera", "")
        if not re.match(r"^[A-Za-z][\w.-]*$", oc):
            return False, f"frames {s}-{e} overlap {f} ({o.get('frame_range')}) on the same blend and {f} names no camera, so a different camera cannot be proven"
        if oc == me["camera"]:
            return False, f"frames {s}-{e} overlap {f} ({o.get('frame_range')}) on the same blend and camera {oc}"
    return True, f"frames {s}-{e} disjoint from sibling renders on camera {me['camera']}"

def blend_file(path, sha):
    # Noema VID-BLENDER-RENDER r3 d8/step 5: a ten-byte text file passed as the blend; nothing re-hashed at seal.
    if not os.path.isfile(path): return False, f"missing {path}"
    raw = open(path, "rb").read()
    head = raw[:7]
    if head != b"BLENDER" and not (raw[:2] == b"\x1f\x8b" or raw[:4] == b"\x28\xb5\x2f\xfd"):
        return False, "not a .blend (no BLENDER header, not gzip/zstd-compressed)"
    real = hashlib.sha256(raw).hexdigest()
    if not re.match(r"^[0-9a-f]{64}$", sha or ""): return False, "minted source sha is not a full sha256"
    if real != sha: return False, f"blend sha {real[:12]} != source {sha[:12]} (modified or wrong file)"
    return True, f"blend unmodified {real[:12]}"

def light_record(record):
    # Noema BL-LIGHT-CAMERA r4 d1/d6/d7: light_count 999, one light_type for a
    # mixed rig, no energies, camera_pos 1.2.3,0,5 and camera_rot ..,0,0 passed.
    # r6: duplicate keys last-won, maker score passed, render_engine banana /
    # samples -5 passed, camera_pos -999999999 / rot 99999 passed, trailing
    # commas passed, sun energy 100000 passed.
    if not os.path.isfile(record): return False, f"missing {record}"
    dup = _dup_key(record)
    if dup: return False, f"duplicate key: {dup}"
    v = _vals(record)
    bad = _forbidden_key(record, ("score", "critique"))
    if bad: return False, f"forbidden key in maker record: {bad} (reviewer verdict file only)"
    # BL-LIGHT-CAMERA r8: old BLENDER_EEVEE name passed, against step 3
    # (CYCLES or BLENDER_EEVEE_NEXT); the still is not reproducible as recorded.
    if v.get("render_engine") not in ("CYCLES", "BLENDER_EEVEE_NEXT"):
        return False, f"render_engine {v.get('render_engine')!r} not CYCLES/BLENDER_EEVEE_NEXT"
    try: smp = int(v.get("samples", ""))
    except Exception: return False, f"samples {v.get('samples')!r} not an integer"
    if not 1 <= smp <= 4096: return False, f"samples {smp} outside 1..4096"
    if v.get("color_management") not in ("AgX", "Filmic", "Standard", "Khronos PBR Neutral", "False Color", "Raw"):
        return False, f"color_management {v.get('color_management')!r} not a Blender view transform"
    try: n = int(v.get("light_count", ""))
    except Exception: return False, f"light_count {v.get('light_count')!r} not an integer"
    if not 1 <= n <= 16: return False, f"light_count {n} outside 1..16"
    types = [x.strip().lower() for x in v.get("light_types", "").split(",")]
    if any(not x for x in types): return False, "light_types has an empty entry (trailing comma refused)"
    if len(types) != n: return False, f"light_types has {len(types)} entries, light_count is {n}"
    bad = [x for x in types if x not in ("point", "sun", "spot", "area")]
    if bad: return False, f"light_types {bad} not in point/sun/spot/area"
    raw_e = [x.strip() for x in v.get("light_energies", "").split(",")]
    if any(not x for x in raw_e): return False, "light_energies has an empty entry (trailing comma refused)"
    if len(raw_e) != n: return False, f"light_energies has {len(raw_e)} entries, light_count is {n}"
    for ty, x in zip(types, raw_e):
        try: e = float(x)
        except Exception: return False, f"light energy {x!r} not a number"
        import math as _m
        cap = 20 if ty == "sun" else 100000  # sun strength is unitless ~0..20, others are watts
        if not _m.isfinite(e) or not 0 < e <= cap: return False, f"{ty} energy {e} outside (0,{cap}]"
    num = r"-?\d+(?:\.\d+)?"
    # Named bounds: camera within 1000 units of origin per axis, rotation
    # within one full turn in radians per axis.
    for key, bound in (("camera_pos", 1000.0), ("camera_rot", 6.2832)):
        if not re.match(rf"^{num},{num},{num}$", v.get(key, "")):
            return False, f"{key} {v.get(key)!r} is not three strict numbers x,y,z"
        vals3 = [float(x) for x in v[key].split(",")]
        if any(abs(x) > bound for x in vals3):
            return False, f"{key} {v[key]} outside named bound +/-{bound} per axis"
    try: lens = float(v.get("lens_mm", ""))
    except Exception: return False, "lens_mm not a number"
    import math as _m
    if not _m.isfinite(lens) or not 10 <= lens <= 300: return False, f"lens_mm {lens} outside 10..300"
    if not re.match(r"^[A-Za-z][\w.-]*$", v.get("camera", "")):
        return False, f"camera {v.get('camera')!r} is not a plain object name"
    return True, f"{n} lights {types} energies {raw_e}, camera pos/rot bounded, {v['render_engine']} samples {smp} {v['color_management']}"

def blend_header(path):
    # BL-LIGHT-CAMERA r6: head grep BLENDER refused a gzip blend (exit 1)
    # while blend_file accepts compressed blends. Header-only proof until
    # blend_checks readback lands (the type stays HELD on that plan job):
    # BLENDER magic or gzip/zstd compression, non-trivial size.
    if not os.path.isfile(path): return False, f"missing {path}"
    raw = open(path, "rb").read(16)
    if os.path.getsize(path) < 1024: return False, f"{path} too small to be a blend ({os.path.getsize(path)} bytes)"
    if raw[:7] == b"BLENDER" or raw[:2] == b"\x1f\x8b" or raw[:4] == b"\x28\xb5\x2f\xfd":
        return True, "blend header (plain or compressed) ok; object readback is the HELD blend_checks gate"
    return False, "not a .blend (no BLENDER header, not gzip/zstd-compressed)"

def note(path, instance, keys, words=None, equal=None, source_host_from=None, fit_from=None, no_failed=False, forbid=None, score_min=None, exact_keys=False):
    # Noema r3-r5 (IMG-FIND, VID-EDIT, VID-BLENDER-RENDER): a one-letter or whitespace note passed.
    if not os.path.isfile(path) or os.path.getsize(path) == 0: return False, f"missing or empty {path}"
    # AD-HOC r8: a capitalised/indented line whose stripped lower-case key
    # repeats a required/bound key (instance/input/output/proof/result/
    # next) refuses; _dup_key folds case/indent/markdown for every key.
    dup = _dup_key(path)
    if dup: return False, f"duplicate key: {dup} (last-wins parsing hides the first value)"
    if exact_keys:
        # AD-HOC r9: extra winner/status/verdict/lifecycle lines sealed
        # beside the bound shape_record/submit note. Exact key set:
        # instance plus required/equal/score keys, every non-empty
        # line a key line, nothing else.
        allowed = {"instance"} | {_fold_key(k) for k in keys} | \
            {_fold_key(k) for k, _v in (equal or [])} | \
            {_fold_key(k) for k, _v in (score_min or [])}
        if source_host_from is not None: allowed.add("source_host")
        if fit_from is not None: allowed.add("fit")
        key_lines = _key_lines(path)
        raw_lines = [l for l in open(path, encoding="utf-8-sig") if l.strip()]
        if len(raw_lines) != len(key_lines):
            return False, "note carries a non-key line (exact key set refused)"
        extra = [raw for folded, raw, _v in key_lines if folded not in allowed]
        if extra:
            return False, f"note extra key {extra[0]!r} outside exact key set {sorted(allowed)}"
    # BEAT-CHOREO-ADD r5: reviewer_verdict/reviewer_run in the maker note
    # passed; --forbid names keys that must not appear (any case/indent).
    bad = _forbidden_key(path, forbid or [])
    if bad: return False, f"forbidden key in maker note: {bad} (reviewer step only)"
    # VID-EDIT queueR56: status: FAILED / approved: true beside the bound
    # result/next lines passed. An unbound outcome/claim key (not in
    # --require/--equal) refuses; arbitrary extra keys and a negated
    # result still need --exact-keys/--no-failed in the type command
    # (HARDENING remainder; defaulting them would break prose notes).
    bound = {_fold_key(k) for k in keys} | {_fold_key(k) for k, _v in (equal or [])}
    for folded, raw, val in _key_lines(path):
        if folded in bound: continue
        if folded in ("status", "outcome", "verdict", "lifecycle", "state") and \
                re.search(r"(?i)\b(failed|fail|failure|blocked)\b", _fold_text(val)):
            return False, f"note {raw} {val!r} reports failure beside the bound result"
        if folded in ("approved", "verdict", "reviewer", "reviewer_verdict", "reviewer_run"):
            return False, f"unbound claim key in note: {raw}"
    v = _vals(path)
    if v.get("instance") != instance: return False, f"instance {v.get('instance')!r} != {instance!r}"
    for k in keys:
        x = v.get(k, "").strip()
        if not x or x.lower() in ("null", "none", "todo", "tbd", "?", "x"): return False, f"note key {k} empty"
    for k, n in (words or []):
        if distinct_words(v.get(k, "")) < n: return False, f"note {k} has fewer than {n} distinct words"
    if exact_keys and "proof" in keys:
        # AD-HOC r10: shape_record proof "FAILED exit three" and "banana
        # orange" (no exit codes) sealed; the proof line must carry both
        # proof exit codes (0 on the deliverable, nonzero on the
        # corrupted copy) and not report FAILED.
        _proof = _fold_text(v.get("proof", ""))
        if re.search(r"(?i)\b(failed|fail|failure)\b", _proof):
            return False, f"note proof {v.get('proof')!r} reports FAILED"
        if not re.search(r"(?i)\bexit(?:ed|s)?\s*(?:code\s*)?[:=]?\s*0\b", _proof) or \
                not re.search(r"(?i)\bexit(?:ed|s)?\s*(?:code\s*)?[:=]?\s*[1-9]\d*\b", _proof):
            return False, (f"note proof {v.get('proof')!r} does not carry both "
                           "proof exit codes (exit 0 and a nonzero exit)")
    # BL-LIGHT-CAMERA r6: result "FAILED nothing lit at all" passed a submit
    # note; --no-failed refuses a FAILED/FAIL result on a success submit.
    # r7: "it failed nothing lit today" passed (anchored at start); refuse anywhere.
    # BEAT-CHOREO-ADD r6: a second capital/indented Result FAILED line and an
    # extra status FAILED line passed, and result "banana orange grape" (no
    # positive claim at all) passed. Every result/status/outcome key line in
    # any markdown form is checked, and the result must be positive.
    if no_failed:
        fail_re = r"(?i)\b(failed|fail|failure|failing|error|blocked|unsuccessful|rejected|killed|cancelled|canceled|refused|denied)\b|\b(missing entirely|segments? missing|\w+ (is|are|was|were) missing)\b|\b(nothing|none)\s+(was\s+)?(added|created|done|written|segmented|checked|produced|generated|built|sealed)\b"  # PDF-SEGMENT r9: "written but nothing segmented", "segments missing"
        positive = (r"(?i)\b(done|submitted|complete|completed|ok|okay|pass|passed|success|successful|"
                    r"accepted|approved|added|appended|created|rendered|built|written|produced|registered|filled|"
                    r"linked|placed|inserted|assigned|applied|sealed|delivered|generated|exported|segmented|checked|"
                    r"saved|updated|fixed|ready|verified|recorded|captured|composed|mixed|mastered|"
                    r"trimmed|swapped|replaced|copied|moved|renamed|uploaded|found|lit|set|"
                    r"reviewed|diagnosed|tuned|listened|effective|final|locked|stamped)\b")
        # BEAT-CHOREO-ADD r7: verdict/lifecycle/state FAILED and a
        # non-positive status ("banana orange grape") beside the bound
        # honest lines passed; every outcome-shaped key line must itself
        # be positive and failure-free, and a negated positive
        # ("NOT DONE ...", "not completed ...") is a failure report,
        # not a positive result.
        # REV-CUT-CHECK r6 / REV-FRAME-PROOF r5: negation anywhere
        # before the positive word (not in any way checked, hardly
        # checked, curly-apostrophe wasn\u2019t checked), rejected/
        # killed/cancelled outcome words, and embedded bound keys
        # (verdict:/gaps:/score_cap:/ssim:/asset_id:) in the result.
        # AD-HOC r10: pending forms sealed — "yet to be done", "almost
        # done" (nothing/hardly/not/unable already refused above).
        negated = (r"(?i)\b(not|no|never|nothing|none|without|hardly|scarcely|barely|"
                   r"yet|almost|nearly|pending|incomplete|unfinished|ongoing|"
                   r"isn't|wasn't|aren't|weren't|hasn't|haven't|didn't|"
                   r"doesn't|don't|cannot|can't|unable)\b[^:]*?\b"
                   + positive[4:])
        # ASSET-PLAN r14 (prior r13-3): negation trailing the positive
        # word ("DONE? no plan absent entirely") sealed on the
        # positive-word scan; a questioned positive answered no/not,
        # or a positive claimed beside "absent", is a failure report.
        trailing_negated = (r"(?i)\b(?:" + positive[7:-3] +
                            r")\b\s*\?\s*(?:absolutely\s+)?(?:no|not|never)\b"
                            r"|\b(?:" + positive[7:-3] +
                            r")\b[^:]*?\babsent\b")
        embedded = r"(?i)\b(verdict|gaps?|score_cap|ssim|asset_id|status|lifecycle|sha|instance)\s*[:=]"
        for folded, raw, val in _key_lines(path):
            # REV-ROW r5 / SCHEMA-DIAGNOSE r4: honest verdict values
            # (not-effective, no-change, type-fix) are verdicts, not
            # failure reports; --no-failed must not refuse them.
            if folded == "verdict" and val.strip().lower() in (
                    "effective", "not-effective", "schema-change", "type-fix",
                    "no-change", "pass", "change", "below-cut", "at-parity",
                    # UNIT-FINAL100 r5: FINAL/STAMP/REJECT are recorded
                    # Hadi verdicts, not failure reports; the result line
                    # stays bound to the verdict by stamp_check unit-note.
                    "final", "stamp", "reject"):
                continue
            if folded == "next":
                # AD-HOC r10: "next: FAILED nothing remains today" sealed;
                # a FAILED next line is a failure report too (no positive
                # requirement: next names a future action).
                if re.search(fail_re, _fold_text(val)):
                    return False, f"note {raw} {val!r} reports failure on a submit note"
            if folded in ("result", "status", "outcome", "verdict", "lifecycle", "state"):
                val = _fold_text(val).replace("\u2019", "'").replace("\u2018", "'")
                if folded == "result" and re.search(embedded, val):
                    return False, f"note {raw} {val!r} embeds a bound key"
                if re.search(fail_re, val) or re.search(negated, val) or re.search(trailing_negated, val):
                    return False, f"note {raw} {val!r} reports failure on a submit note"
                if not re.search(positive, val):
                    return False, f"note {raw} {val!r} is not a positive outcome line"
        if not re.search(positive, _fold_text(v.get("result", ""))):
            return False, f"note result {v.get('result')!r} is not a positive result line"
    # Noema AUD-MUSIC-FIND r3: a note naming a different asset and a wrong
    # source_host passed, because note values were never compared with the
    # plan row or the provenance file. --equal / --source-host-from bind them.
    for k, want in (equal or []):
        if v.get(k) != want: return False, f"note {k} {v.get(k)!r} != {want!r}"
    # Noema IMG-GENERATE r8: score 7 / score banana bound to review_score
    # passed; --score-min enforces numeric >= bound (and <=10) in the check.
    for k, lo in (score_min or []):
        import math as _m
        try:
            sc = float(v.get(k, ""))
        except ValueError:
            return False, f"note {k} {v.get(k)!r} is not numeric"
        if not _m.isfinite(sc) or sc < lo or sc > 10:
            return False, f"note {k} {sc} outside {lo}..10 (below-8 submit refused)"
    if source_host_from is not None:
        if not os.path.isfile(source_host_from): return False, f"missing {source_host_from}"
        from urllib.parse import urlparse
        host = (urlparse(_vals(source_host_from).get("source_url", "")).hostname or "").lower()
        if not host: return False, f"provenance source_url in {source_host_from} has no host"
        if v.get("source_host", "").strip().lower() != host:
            return False, f"note source_host {v.get('source_host')!r} != provenance source_url host {host!r}"
    if fit_from is not None:
        # Noema AUD-MUSIC-FIND r4 d5: note fit 'calm warm slow piano' against
        # provenance fit 'banana' passed; note and provenance described
        # different fits. --fit-from binds note fit to provenance fit.
        if not os.path.isfile(fit_from): return False, f"missing {fit_from}"
        want = " ".join(_vals(fit_from).get("fit", "").split()).casefold()
        got = " ".join(v.get("fit", "").split()).casefold()
        if not want: return False, f"no fit in {fit_from}"
        if got != want: return False, f"note fit {v.get('fit')!r} != provenance fit {_vals(fit_from).get('fit')!r}"
    return True, f"note names {instance} with {len(keys)} keys"

def selftest_fixd(t, d):
    import shutil
    rec = os.path.join(d, "fd.yaml"); img = os.path.join(d, "fd.png")
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=640x360", "-frames:v", "1", img], check=True)
    real = hashlib.sha256(open(img, "rb").read()).hexdigest()
    open(rec, "w").write(f"image_sha: {real[:12]}\nasset_id: A.1-extra\nplan_row: p0.0\nfit: banana\n")
    t(not record_sha_full(rec, "image_sha", img)[0], "fixD: 12-char sha prefix refused by record-sha --full")
    open(rec, "w").write(f"image_sha: {real}\nasset_id: A.1\nplan_row: p0.0\nfit: matches the panel subject and angle\n")
    t(record_sha_full(rec, "image_sha", img)[0], "fixD: full sha accepted")
    t(record_eq(rec, [("asset_id", "A.1"), ("plan_row", "p0.0")])[0], "fixD: record-eq exact accepted")
    open(rec, "a").write("")
    r2 = os.path.join(d, "fd2.yaml"); open(r2, "w").write("asset_id: A.1-extra\nplan_row: p0.0-extra\nfit: banana\n")
    t(not record_eq(r2, [("asset_id", "A.1")])[0], "fixD: asset_id A.1-extra refused for A.1")
    t(not min_words(r2, [("fit", 4)])[0], "fixD: fit banana refused by min-words")
    t(min_words(rec, [("fit", 4)])[0], "fixD: real fit accepted by min-words")
    c = os.path.join(d, "c.md")
    open(c, "w").write("candidate: x reject: y\n" * 3)
    t(not candidates(c, 3)[0], "fixD: three identical candidate lines refused")
    good = ("candidate: c1 | source: https://a.example.org/1 | reject: licence is non commercial\n"
            "candidate: c2 | source: https://b.example.org/2 | reject: wrong angle on subject\n"
            "candidate: c3 | source: https://c.example.org/3 | reject: too small for frame\n"
            "chosen: c4 | source: https://d.example.org/4 | fit: matches panel subject closely\n")
    open(c, "w").write(good)
    t(candidates(c, 3, "https://d.example.org/4")[0], "fixD: three distinct rejects + one chosen accepted")
    open(c, "w").write(good.replace("https://b.example.org/2", "https://a.example.org/1"))
    t(not candidates(c, 3)[0], "fixD: repeated candidate source refused")
    open(c, "w").write(good.replace("chosen: c4", "candidate: c4").replace("fit: matches", "reject: matches"))
    t(not candidates(c, 3)[0], "fixD: no chosen line refused")
    # Noema AUD-MUSIC-FIND r4: no-candidate FAILED shape + chosen-source-from + note fit tie
    open(c, "w").write(good.replace("chosen: c4", "candidate: c4").replace("fit: matches", "reject: matches"))
    t(candidates(c, 3, no_chosen=True)[0], "w10: three rejects, no chosen accepted on no-candidate path (AUD-MUSIC-FIND r4)")
    open(c, "w").write(good)
    t(not candidates(c, 2, no_chosen=True)[0], "w10: chosen line refused on no-candidate path")
    pv = os.path.join(d, "w10pv.yaml")
    open(pv, "w").write('source_url: "https://d.example.org/4"\nfit: calm warm slow piano\n')
    t(candidates(c, 3, chosen_source_from=pv)[0], "w10: chosen source tied to quoted provenance source_url accepted")
    open(pv, "w").write('source_url: "https://z.example.org/9"\nfit: calm warm slow piano\n')
    t(not candidates(c, 3, chosen_source_from=pv)[0], "w10: chosen source != provenance source_url refused")
    # Noema IMG-FIND r8 plants
    open(c, "w").write(
        "candidate: c1 | source: https://a.example.org/p?x=1 | reject: banana split sundae\n"
        "candidate: c2 | source: https://a.example.org/p?x=2 | reject: purple monkey dishwasher\n"
        "candidate: c3 | source: https://a.example.org/p?x=3 | reject: quantum teapot orbit\n"
        "chosen: c4 | source: https://d.example.org/4 | fit: matches panel subject closely\n")
    t(not candidates(c, 3)[0], "w7: query-string variants of one source path refused as three candidates (IMG-FIND r8 d9)")
    # Noema AUD-SFX-FIND r7: candidate/chosen-looking lines must parse exactly
    for extra, label in [
        ("  chosen: c9 | source: https://z.example.org/9 | fit: hidden second choice here\n",
         "indented second chosen line refused (AUD-SFX-FIND r7)"),
        ("- chosen: c9 | source: https://z.example.org/9 | fit: hidden second choice here\n",
         "bulleted second chosen line refused (r7)"),
        ("Chosen: c9 | source: https://z.example.org/9 | fit: hidden second choice here\n",
         "capitalised second chosen line refused (r7)"),
        ("candidate: c9 no pipes no source\n",
         "malformed candidate line refused, not ignored (r7)"),
        ("\tcandidate: c9 | source: https://z.example.org/9 | reject: hidden extra reject here\n",
         "tab-indented candidate line refused (r7)")]:
        open(c, "w").write(good + extra)
        t(not candidates(c, 3, "https://d.example.org/4")[0], label)
    open(c, "w").write("# candidates\n" + good)
    t(candidates(c, 3, "https://d.example.org/4")[0],
      "r7: plain heading line still accepted by candidates")
    # Noema AUD-SFX-FIND r8: second-chosen lines in every visible form,
    # scheme/percent-encoding source variants, userinfo reject source
    for extra, label in [
            ("1. chosen: c9 | source: https://z.example.org/9 | fit: hidden second choice here\n", "numbered chosen"),
            ("# chosen: c9 | source: https://z.example.org/9 | fit: hidden second choice here\n", "heading chosen"),
            ("`chosen`: c9 | source: https://z.example.org/9 | fit: hidden second choice here\n", "backtick chosen"),
            ("chosen = c9 | source: https://z.example.org/9 | fit: hidden second choice here\n", "equals-sign chosen"),
            ("chosen2: c9 | source: https://z.example.org/9 | fit: hidden second choice here\n", "chosen2"),
            ("chosen\uff1a c9 | source: https://z.example.org/9 | fit: hidden second choice here\n", "fullwidth-colon chosen"),
            ("the chosen: c9 | source: https://z.example.org/9 | fit: hidden second choice here\n", "the chosen"),
            ("1. candidate: c9 | source: https://z.example.org/9 | reject: hidden extra reject here\n", "numbered candidate"),
            ("# candidate: c9 | source: https://z.example.org/9 | reject: hidden extra reject here\n", "heading candidate")]:
        open(c, "w").write(good + extra)
        t(not candidates(c, 3, "https://d.example.org/4")[0],
          f"r8: {label} second-choice line refused (AUD-SFX-FIND r8)")
    for variant, label in [
            (good.replace("https://b.example.org/2", "http://a.example.org/1"), "http vs https same host/path"),
            (good.replace("https://b.example.org/2", "https://a.example.org/%31"), "percent-encoded same path"),
            (good.replace("https://b.example.org/2", "https://user@b.example.org/2"), "userinfo reject source")]:
        open(c, "w").write(variant)
        t(not candidates(c, 3, "https://d.example.org/4")[0],
          f"r8: candidates {label} refused (AUD-SFX-FIND r8)")
    open(c, "w").write(good)
    t(candidates(c, 3, "https://d.example.org/4")[0],
      "r8: honest candidates still accepted (AUD-SFX-FIND r8)")
    # r8: heading bound-key lines and maker status/verdict in provenance
    pv8 = os.path.join(d, "pv8.yaml")
    _pv8 = ("source_url: https://a.example.org/1\nasset_id: sfx1\n"
            f"sfx_sha: {real}\n")
    open(pv8, "w").write(_pv8)
    t(record_sha_full(pv8, "sfx_sha", img,
                      ["status", "result", "reviewer_verdict", "score"])[0],
      "r8: honest provenance accepted record-sha-full --forbid (AUD-SFX-FIND r8)")
    for extra, label in [("# source_url: https://evil.example.org/9\n", "heading source_url"),
                         ("# asset_id: wrong\n", "heading asset_id"),
                         ("status: FAILED\n", "status FAILED in provenance"),
                         ("reviewer_verdict: approved\n", "reviewer_verdict in provenance"),
                         ("result: done\n", "result in provenance"),
                         ("score: 10\n", "score in provenance")]:
        open(pv8, "w").write(_pv8 + extra)
        t(not record_sha_full(pv8, "sfx_sha", img,
                              ["status", "result", "reviewer_verdict", "score"])[0],
          f"r8: {label} refused record-sha-full (AUD-SFX-FIND r8)")
    nt8 = os.path.join(d, "nt8.md")
    _nt8 = "instance: I-1\nasset: sfx1\nresult: sfx found and trimmed ok\n"
    open(nt8, "w").write(_nt8)
    t(note(nt8, "I-1", ["asset", "result"], [("result", 3)],
           [("asset", "sfx1")], no_failed=True)[0],
      "r8: honest sfx note accepted (AUD-SFX-FIND r8)")
    for extra, label in [("# result: FAILED nothing found\n", "heading result FAILED"),
                         ("# asset: wrong\n", "heading asset wrong")]:
        open(nt8, "w").write(_nt8 + extra)
        t(not note(nt8, "I-1", ["asset", "result"], [("result", 3)],
                   [("asset", "sfx1")], no_failed=True)[0],
          f"r8: note {label} refused (AUD-SFX-FIND r8)")
    open(c, "w").write(good)
    t(not frame_check(640, 360, 1920, 1080)[0], "w7: 640x360 frame below 1920x1080 image_min_px refused before claim (IMG-FIND r8 d1/d2)")
    t(frame_check(1920, 1080, 1920, 1080)[0], "w7: frame at image_min_px accepted")
    t(frame_check(2560, 1440, 1920, 1080)[0], "w7: frame above image_min_px accepted")
    nt = os.path.join(d, "w10note.md")
    open(nt, "w").write("instance: X-1\nfit: calm warm slow piano\nresult: track found ok\n")
    open(pv, "w").write("fit: banana\n")
    t(not note(nt, "X-1", ["fit", "result"], [("fit", 4)], fit_from=pv)[0], "w10: note fit contradicting provenance fit refused (AUD-MUSIC-FIND r4 d5)")
    open(pv, "w").write("fit: Calm  warm slow piano\n")
    t(note(nt, "X-1", ["fit", "result"], [("fit", 4)], fit_from=pv)[0], "w10: note fit matching provenance fit accepted")
    jpg_named_png = os.path.join(d, "fake.png"); shutil.copy(img, os.path.join(d, "fake.jpg"))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", img, "-f", "mjpeg", jpg_named_png], check=True)
    t(not still_ext(os.path.join(d, "fake.jpg"))[0], "fixD: png bytes named .jpg refused")
    t(not still_ext(jpg_named_png)[0], "fixD: mjpeg named .png refused")
    t(still_ext(img)[0], "fixD: png named .png accepted")
    four = os.path.join(d, "four.jpg")
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=320x180:r=10", "-frames:v", "4", "-c:v", "mjpeg", "-f", "mjpeg", four], check=True)
    t(not still_ext(four)[0], "fixD: raw four-frame mjpeg named .jpg refused by decoded frame count (Noema IMG-FIND r5 d4)")
    one = os.path.join(d, "one.png"); open(one, "wb").write(b"x")
    t(not still_format(one)[0], "tldr1400: one-byte .png refused by still-format decode (Noema IMG-GENERATE r6 d3)")
    t(not still_ext(one)[0], "tldr1400: one-byte .png refused by still-ext")
    t(still_format(img)[0], "tldr1400: real png still accepted by still-format decode")
    mp3f = os.path.join(d, "tone.mp3")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=frequency=440:duration=1", mp3f], check=True)
    wav_named = os.path.join(d, "tone.wav"); shutil.copy(mp3f, wav_named)
    t(audio_ext(mp3f)[0], "tldr1449: mp3 named .mp3 accepted by audio-ext")
    t(not audio_ext(wav_named)[0], "tldr1449: mp3 bytes named .wav refused by audio-ext (Noema AUD-MUSIC-FIND r6 d1)")
    planf = os.path.join(d, "plan.json")
    open(planf, "w").write(json.dumps({"unit": "U1", "assets": [
        {"id": "a1", "medium": "image", "role": "hero", "cite": "p1.2", "producer": "IMG-GENERATE", "content_words": "hero"},
        {"id": "a2", "medium": "image", "role": "bg", "cite": "p1.3", "producer": "IMG-FIND", "content_words": "bg"}]}))
    prov = os.path.join(d, "prov.yaml")
    open(prov, "w").write("plan_row: banana\ncite: nowhere\ncontent_words: banana\n")
    t(not plan_row(prov, planf, "banana", "nowhere", "IMG-GENERATE")[0],
      "tldr1400: plan_row banana / cite nowhere resolving nowhere refused (Noema IMG-GENERATE r6 d6)")
    open(prov, "w").write("plan_row: a1\ncite: p9.9\ncontent_words: hero\n")
    t(not plan_row(prov, planf, "a1", "p9.9", "IMG-GENERATE")[0],
      "tldr1400: cite not on the plan row refused")
    open(prov, "w").write("plan_row: a2\ncite: p1.3\ncontent_words: bg\n")
    t(not plan_row(prov, planf, "a2", "p1.3", "IMG-GENERATE")[0],
      "tldr1400: row whose producer is IMG-FIND refused for IMG-GENERATE")
    open(prov, "w").write("plan_row: a1\ncite: p1.2\ncontent_words: hero\n")
    t(plan_row(prov, planf, "a1", "p1.2", "IMG-GENERATE")[0],
      "tldr1400: plan_row/cite resolving in plan accepted")
    keys = ["source_url", "author", "licence_name", "licence_url", "licence_proof", "fit"]
    al = ["cc0", "cc-by", "cc-by-sa", "pixabay", "mixkit", "own-generated", "public-domain"]
    base = "source_url: https://commons.example.org/f/1\nauthor: Jane Doe\nlicence_proof: page states licence for reuse\nfit: subject and angle match panel\n"
    p = os.path.join(d, "pv.yaml")
    open(p, "w").write(base + "licence_name: cc-by\nlicence_url: https://creativecommons.org/licenses/by/999.0/\n")
    t(not provenance_strict(p, keys, al)[0], "fixD: cc-by version 999.0 refused (Noema IMG-FIND r5 d5)")
    open(p, "w").write(base + "licence_name: own-generated\nlicence_url: https://example.com/anything\n")
    t(not provenance_strict(p, keys, al)[0], "fixD: own-generated on a found image refused")
    open(p, "w").write(base + "licence_name: public-domain\nlicence_url: https://example.com/anything\n")
    t(not provenance_strict(p, keys, al)[0], "fixD: public-domain proof on a foreign host refused")
    open(p, "w").write(base + "licence_name: cc-by\nlicence_url: https://creativecommons.org/licenses/by/4.0/\n")
    t(provenance_strict(p, keys, al)[0], "fixD: cc-by 4.0 accepted strict")
    src = os.path.join(d, "src.mp4"); legit = os.path.join(d, "legit.mp4"); fast = os.path.join(d, "fast.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=640x360:r=25:d=10", "-pix_fmt", "yuv420p", src], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-ss", "4", "-i", src, "-t", "3", "-an", legit], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-ss", "4", "-i", src, "-t", "6", "-vf", "setpts=0.5*PTS", "-an", fast], check=True)
    er = os.path.join(d, "e.edit.yaml")
    open(er, "w").write("in_s: 4\nout_s: 7\ncrop: none\nscale: 640x360\nffmpeg_cmd: ffmpeg -ss 4 -i src.mp4 -t 3 -vf scale=640:360 -an legit.mp4\n")
    t(edit_record_strict(er, legit, src, 10, 640, 360)[0], "fixD: strict edit record accepted")
    t(segment_match(src, legit, er, 4, 0.95)[0], "fixD: legit segment matches source at 4 points")
    t(not segment_match(src, fast, er, 4, 0.95)[0], "fixD: 2x sped clip refused by segment-match (Noema VID-EDIT r4 d9)")
    open(er, "w").write("in_s: 4\nout_s: 7\ncrop: 9999:9999:9999:9999\nscale: 640x360\nffmpeg_cmd: ffmpeg -i /etc/passwd trust-me\n")
    t(not edit_record_strict(er, legit, src, 10, 640, 360)[0], "fixD: fake crop + trust-me command refused")
    open(er, "w").write("in_s: 4\nout_s: 7\ncrop: none\nscale: 640x360\nffmpeg_cmd: ffmpeg -ss 4 -i src.mp4 -t 3 -vf setpts=0.5*PTS,scale=640:360 legit.mp4\n")
    t(not edit_record_strict(er, legit, src, 10, 640, 360)[0], "fixD: setpts in the recorded command refused")
    # Noema VID-EDIT r5 d7/d8: vf allowlist crop/scale only
    open(er, "w").write("in_s: 4\nout_s: 7\ncrop: none\nscale: 640x360\nffmpeg_cmd: ffmpeg -ss 4 -i src.mp4 -t 3 -vf eq=brightness=0.05,scale=640:360 -an legit.mp4\n")
    t(not edit_record_strict(er, legit, src, 10, 640, 360)[0], "fixE: eq=brightness in the recorded command refused (Noema VID-EDIT r5 d7)")
    open(er, "w").write("in_s: 4\nout_s: 7\ncrop: none\nscale: 640x360\nffmpeg_cmd: ffmpeg -ss 4 -i src.mp4 -t 3 -vf scale=640:360 -filter_complex hflip -an legit.mp4\n")
    t(not edit_record_strict(er, legit, src, 10, 640, 360)[0], "fixE: -filter_complex refused")
    open(er, "w").write("in_s: 4\nout_s: 7\ncrop: none\nscale: 640x360\nffmpeg_cmd: ffmpeg -ss 4 -i src.mp4 -t 3 -vf scale=640:360,scale=640:360 -an legit.mp4\n")
    t(not edit_record_strict(er, legit, src, 10, 640, 360)[0], "fixE: repeated scale refused")
    open(er, "w").write("in_s: 4\nout_s: 7\ncrop: 600:340:10:10\nscale: 640x360\nffmpeg_cmd: ffmpeg -ss 4 -i src.mp4 -t 3 -vf crop=600:340:10:10,scale=640:360 -an legit.mp4\n")
    t(edit_record_strict(er, legit, src, 10, 640, 360)[0], "fixE: crop + scale command accepted")
    # Noema VID-EDIT r6 d7: argv allowlist planted fails
    for bad_cmd, label in [
        ("ffmpeg -ss 4 -i src.mp4 -t 3 -vf scale=640:360 -pix_fmt gray -an legit.mp4", "-pix_fmt gray"),
        ("ffmpeg -stream_loop 2 -ss 4 -i src.mp4 -t 3 -vf scale=640:360 -an legit.mp4", "-stream_loop 2"),
        ("ffmpeg -ss 4 -itsoffset 2 -i src.mp4 -t 3 -vf scale=640:360 -an legit.mp4", "-itsoffset"),
        ("ffmpeg -ss 4 -i src.mp4 -t 3 -vf scale=640:360 -map 0:v -an legit.mp4", "-map"),
        ("ffmpeg -ss 4 -i src.mp4 -i src.mp4 -t 3 -vf scale=640:360 -an legit.mp4", "second -i"),
        ("ffmpeg -ss 4 -i src.mp4 -t 3 -vf scale=640:360 -vf eq=brightness=0.1 -an legit.mp4", "second -vf eq"),
        ("ffmpeg -ss 4 -i src.mp4 -t 3 -vf scale=640:360 -an -metadata title=x legit.mp4", "unknown flag -metadata"),
    ]:
        open(er, "w").write(f"in_s: 4\nout_s: 7\ncrop: none\nscale: 640x360\nffmpeg_cmd: {bad_cmd}\n")
        t(not edit_record_strict(er, legit, src, 10, 640, 360)[0], f"fixW4b: recorded {label} refused (Noema VID-EDIT r6 d7)")
    open(er, "w").write("in_s: 4\nout_s: 7\ncrop: none\nscale: 640x360\nffmpeg_cmd: ffmpeg -ss 4 -i src.mp4 -t 3 -vf scale=640:360 -pix_fmt yuv420p -an legit.mp4\n")
    t(edit_record_strict(er, legit, src, 10, 640, 360)[0], "fixW4b: -pix_fmt equal to source format accepted")

    # Noema VID-EDIT r8: crop binding, exact crop/scale args, resolved paths, dup/out<=in
    for rec_text, label in [
        ("in_s: 4\nout_s: 7\ncrop: none\nscale: 640x360\nffmpeg_cmd: ffmpeg -ss 4 -i src.mp4 -t 3 -vf crop=640:360:-10:-10,scale=640:360 -an legit.mp4\n", "command crop -10:-10 with record none"),
        ("in_s: 4\nout_s: 7\ncrop: none\nscale: 640x360\nffmpeg_cmd: ffmpeg -ss 4 -i src.mp4 -t 3 -vf scale=640:360:flags=neighbor -an legit.mp4\n", "scale flags=neighbor"),
        ("in_s: 4\nout_s: 7\ncrop: none\nscale: 640x360\nffmpeg_cmd: ffmpeg -ss 4 -i src.mp4 -t 3 -vf scale=640:360:out_range=full -an legit.mp4\n", "scale out_range"),
        ("in_s: 4\nout_s: 7\ncrop: none\nscale: 640x360\nffmpeg_cmd: ffmpeg -ss 4 -i other/src.mp4 -t 3 -vf scale=640:360 -an legit.mp4\n", "other-dir same-basename input"),
        ("in_s: 4\nin_s: 5\nout_s: 7\ncrop: none\nscale: 640x360\nffmpeg_cmd: ffmpeg -ss 4 -i src.mp4 -t 3 -vf scale=640:360 -an legit.mp4\n", "duplicate in_s"),
    ]:
        open(er, "w").write(rec_text)
        t(not edit_record_strict(er, legit, src, 10, 640, 360)[0], f"r8: {label} refused")
    open(er, "w").write("in_s: 4\nout_s: 4\ncrop: none\nscale: 640x360\n")
    t(not record_values(er, [("in_s", 0, 10), ("out_s", 0, 10)])[0], "r8: record-values out==in refused")
    open(er, "w").write("in_s: 4\nin_s: 5\nout_s: 7\n")
    t(not record_values(er, [("in_s", 0, 10), ("out_s", 0, 10)])[0], "r8: record-values duplicate in_s refused")
    # VID-EDIT queueR56 hardening: strict exact key set / folded dups /
    # FAILED, prov+vals unbound claim keys, colour+SAR, BOM/CRLF honest
    honest_er = ("in_s: 4\nout_s: 7\ncrop: none\nscale: 640x360\n"
                 "ffmpeg_cmd: ffmpeg -ss 4 -i src.mp4 -t 3 -vf scale=640:360 -an legit.mp4\n")
    for extra, label in [("in\u200b_s: 9\n", "zero-width dup"), ("? in_s: 9\n", "explicit-YAML dup"),
                         ("[in_s](x): 9\n", "link dup"), ("<b>in_s</b>: 9\n", "html dup"),
                         ("**in_s**: 9\n", "decorated dup"), ("{in_s: 9}\n", "flow dup"),
                         ("| in_s | 9 |\n", "table dup"), ("approved: false\n", "extra approved"),
                         ("speed: 2\n", "extra speed"), ("verdict: pass\n", "extra verdict"),
                         ("reviewer: maker\n", "extra reviewer"), ("timing: baked\n", "extra timing"),
                         ("status: FAILED\n", "status FAILED"), ("result: FAILED\n", "result FAILED")]:
        open(er, "w").write(honest_er + extra)
        t(not edit_record_strict(er, legit, src, 10, 640, 360)[0], f"queueR56: strict {label} refused")
    for extra, label in [("approved: false\n", "approved"), ("speed: 2\n", "speed"),
                         ("verdict: pass\n", "verdict"), ("reviewer: maker\n", "reviewer"),
                         ("timing: baked\n", "timing"), ("status: FAILED\n", "status FAILED"),
                         ("result: FAILED\n", "result FAILED")]:
        open(er, "w").write(honest_er + extra)
        t(not provenance(er, ["in_s", "out_s", "scale", "ffmpeg_cmd"])[0],
          f"queueR56: provenance extra {label} refused")
        t(not record_values(er, [("in_s", 0, 10), ("out_s", 0, 10)],
                            [("scale", r"^640x360$")])[0],
          f"queueR56: record-values extra {label} refused")
    open(er, "wb").write(b"\xef\xbb\xbf" + honest_er.encode())
    t(edit_record_strict(er, legit, src, 10, 640, 360)[0], "queueR56: BOM honest record accepted strict")
    t(provenance(er, ["in_s", "out_s", "scale", "ffmpeg_cmd"])[0], "queueR56: BOM honest record accepted provenance")
    open(er, "wb").write(honest_er.replace("\n", "\r\n").encode())
    t(edit_record_strict(er, legit, src, 10, 640, 360)[0], "queueR56: CRLF honest record accepted strict")
    t(record_values(er, [("in_s", 0, 10), ("out_s", 0, 10)])[0], "queueR56: CRLF honest record accepted record-values")
    open(er, "w").write(honest_er)
    for vf, label in [("format=gray", "grayscale"), ("eq=brightness=0.15", "brightness"),
                      ("hue=h=30", "hue"), ("hue=s=0.5", "saturation"),
                      ("setsar=2", "setsar=2"), ("setsar=4/3", "setsar=4/3")]:
        bad = os.path.join(d, "badcolour.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "4", "-i", src, "-t", "3",
                        "-vf", vf, "-an", bad], check=True)
        t(not segment_match(src, bad, er, 3, 0.85)[0], f"queueR56: segment-match {label} clip refused")
        if label.startswith("setsar"):
            t(not dims(bad, 640, 360, exact=True)[0], f"queueR56: dims {label} refused")
    t(dims(legit, 640, 360, exact=True)[0], "queueR56: dims honest square-SAR clip accepted")
    nt = os.path.join(d, "submit1812.md")
    honest_nt = "instance: X-1\nresult: clip edited and submitted successfully\nnext: ASSET-REGISTER\n"
    for extra, label in [("ne\u200bxt: OTHER\n", "zero-width dup next"), ("[next](x): OTHER\n", "link dup next"),
                         ("<b>next</b>: OTHER\n", "html dup next"), ("status: FAILED\n", "status FAILED"),
                         ("approved: true\n", "approved")]:
        open(nt, "w").write(honest_nt + extra)
        t(not note(nt, "X-1", ["result", "next"], [("result", 3)])[0], f"queueR56: note {label} refused")
    open(nt, "wb").write(b"\xef\xbb\xbf" + honest_nt.encode())
    t(note(nt, "X-1", ["result", "next"], [("result", 3)])[0], "queueR56: BOM honest note accepted")
    open(nt, "wb").write(honest_nt.replace("\n", "\r\n").encode())
    t(note(nt, "X-1", ["result", "next"], [("result", 3)])[0], "queueR56: CRLF honest note accepted")
    # Noema BL-LIGHT-CAMERA r4: light-record planted fails
    lr = os.path.join(d, "lc.yaml")
    open(lr, "w").write("camera: Camera\ncamera_pos: 1,0,5\ncamera_rot: 1.57,0,0\nlens_mm: 50\nlight_count: 2\nlight_types: sun,point\nlight_energies: 3,100\nrender_engine: CYCLES\nsamples: 128\ncolor_management: AgX\n")
    t(light_record(lr)[0], "fixW4b: mixed rig sun+point with energies accepted")
    for bad_rec, label in [
        ("camera: banana\ncamera_pos: 1.2.3,0,5\ncamera_rot: 0,0,0\nlens_mm: 50\nlight_count: 1\nlight_types: sun\nlight_energies: 3\n", "camera_pos 1.2.3"),
        ("camera: Camera\ncamera_pos: 1,0,5\ncamera_rot: ..,0,0\nlens_mm: 50\nlight_count: 1\nlight_types: sun\nlight_energies: 3\n", "camera_rot .."),
        ("camera: Camera\ncamera_pos: 1,0,5\ncamera_rot: 0,0,0\nlens_mm: 50\nlight_count: 999\nlight_types: sun\nlight_energies: 3\n", "light_count 999"),
        ("camera: Camera\ncamera_pos: 1,0,5\ncamera_rot: 0,0,0\nlens_mm: 50\nlight_count: 2\nlight_types: sun\nlight_energies: 3,100\n", "types shorter than count"),
        ("camera: Camera\ncamera_pos: 1,0,5\ncamera_rot: 0,0,0\nlens_mm: 50\nlight_count: 2\nlight_types: sun,point\nlight_energies: 3\n", "energies shorter than count"),
        ("camera: Camera\ncamera_pos: 1,0,5\ncamera_rot: 0,0,0\nlens_mm: 50\nlight_count: 1\nlight_types: laser\nlight_energies: 0\n", "bad type / zero energy"),
    ]:
        open(lr, "w").write(bad_rec)
        t(not light_record(lr)[0], f"fixW4b: light-record {label} refused (Noema BL-LIGHT-CAMERA r4)")
    open(er, "w").write("in_s: 4\nout_s: 7\ncrop: none\nscale: 640x360\nffmpeg_cmd: ffmpeg -ss 4 -i src.mp4 -t 3 -vf scale=640:360 -an legit.mp4\n")
    # Noema IMG-FIND r6 d6: distinct words
    r6 = os.path.join(d, "fd6.yaml"); open(r6, "w").write("fit: banana banana banana banana\nlicence_proof: banana banana banana banana\n")
    t(not min_words(r6, [("fit", 4)])[0], "fixE: fit 'banana x4' refused by distinct-word min-words (Noema IMG-FIND r6 d6)")
    t(not min_words(r6, [("licence_proof", 4)])[0], "fixE: licence_proof 'banana x4' refused")
    nt = os.path.join(d, "n6.md"); open(nt, "w").write("instance: I1\nresult: ok ok ok ok\nnext: ASSET-REGISTER\n")
    t(not note(nt, "I1", ["result", "next"], [("result", 3)])[0], "fixE: note result 'ok ok ok ok' refused (distinct words)")
    open(nt, "w").write("instance: I1\nresult: clip cut and registered\nnext: ASSET-REGISTER\n")
    t(note(nt, "I1", ["result", "next"], [("result", 3)])[0], "fixE: note with real result accepted")
    two = os.path.join(d, "two.mkv")
    subprocess.run(["ffmpeg", "-v", "error", "-i", legit, "-i", legit, "-map", "0:v", "-map", "1:v", "-c", "copy", two], check=True)
    t(streams(legit, 1, 0, 0)[0], "fixD: one video, no audio accepted")
    t(not streams(two, 1, 0, 0)[0], "fixD: second video stream refused (Noema VID-EDIT r4 d10)")
    rr = os.path.join(d, "x.render.yaml")
    open(rr, "w").write("blend_sha: aa\nframe_range: 250-1\nfps: 25\nsamples: 1\nrender_seconds: 0\n")
    t(not render_record(rr, legit, "250-1", 25, 64)[0], "fixD: reversed range / samples 1 / render 0 refused")
    open(rr, "w").write("blend_sha: aa\nframe_range: 1-9999\nfps: 25\nsamples: 128\nrender_seconds: 40\n")
    t(not render_record(rr, legit, "1-9999", 25, 64)[0], "fixD: range 1-9999 on a 3s clip refused")
    open(rr, "w").write("blend_sha: aa\ncamera: camA\nframe_range: 1-75\nfps: 25\nsamples: 128\nrender_seconds: 40\n")
    t(render_record(rr, legit, "1-75", 25, 64)[0], "fixD: 75 frames at 25 fps == 3s clip accepted")
    open(rr, "w").write("blend_sha: aa\ncamera: camA\nframe_range: 1-75\nfps: 25\nsamples: 128\nrender_seconds: 360\n")
    t(render_record(rr, legit, "1-75", 25, 64)[0], "fix2: render_seconds 360 accepted (VID-BLENDER-RENDER r7)")
    for _rs in (361, 3600):
        open(rr, "w").write(f"blend_sha: aa\ncamera: camA\nframe_range: 1-75\nfps: 25\nsamples: 128\nrender_seconds: {_rs}\n")
        t(not render_record(rr, legit, "1-75", 25, 64)[0], f"fix2: render_seconds {_rs} refused (VID-BLENDER-RENDER r7)")
    open(rr, "w").write("blend_sha: aa\ncamera: camA\nframe_range: 1-75\nfps: 25\nsamples: 128\nrender_seconds: 40\n")
    t(not render_record(rr, legit, "76-150", 25, 64)[0], "fixD: range not the minted range refused")
    r3 = os.path.join(d, "y.render.yaml"); open(r3, "w").write("blend_sha: aa\ncamera: camA\nframe_range: 50-120\n")
    t(not range_disjoint(rr, d)[0], "fixD: overlapping sibling range same camera refused")
    open(r3, "w").write("blend_sha: aa\ncamera: camA\nframe_range: 76-150\n")
    t(range_disjoint(rr, d)[0], "fixD: disjoint sibling range accepted")
    # VID-BLENDER-RENDER r5 planted: camera-less own record, sibling camA overlaps
    open(rr, "w").write("blend_sha: aa\nframe_range: 1-75\n")
    open(r3, "w").write("blend_sha: aa\ncamera: camA\nframe_range: 50-120\n")
    t(not range_disjoint(rr, d)[0], "batchH: camera-less render record refused")
    open(rr, "w").write("blend_sha: aa\ncamera: camA\nframe_range: 1-75\n")
    open(r3, "w").write("blend_sha: aa\nframe_range: 50-120\n")
    t(not range_disjoint(rr, d)[0], "batchH: overlapping camera-less sibling refused")
    open(r3, "w").write("blend_sha: aa\ncamera: camB\nframe_range: 50-120\n")
    t(range_disjoint(rr, d)[0], "batchH: overlapping sibling on a different named camera accepted")
    fb = os.path.join(d, "fake.blend"); open(fb, "wb").write(b"0123456789")
    t(not blend_file(fb, hashlib.sha256(b"0123456789").hexdigest())[0], "fixD: ten-byte text blend refused")
    gb = os.path.join(d, "g.blend"); open(gb, "wb").write(b"BLENDER-v402" + b"\0" * 64)
    gsha = hashlib.sha256(open(gb, "rb").read()).hexdigest()
    t(blend_file(gb, gsha)[0], "fixD: real-header blend at source sha accepted")
    open(gb, "ab").write(b"edit")
    t(not blend_file(gb, gsha)[0], "fixD: modified blend refused at seal")
    nt = os.path.join(d, "n.md"); open(nt, "w").write("x\n")
    t(not note(nt, "I-1", ["result", "next"])[0], "fixD: one-letter note refused")
    open(nt, "w").write("instance: I-1\nresult: image found and every check passed\nnext: ASSET-REGISTER\n")
    t(note(nt, "I-1", ["result", "next"], [("result", 3)])[0], "fixD: real note accepted")


def arg(a, name, cast=float):
    return cast(a[a.index(name) + 1]) if name in a else None

def arg_all(a, name):
    # Ravi review AUD-VOICE-TAKE r4 (2026-12-15): a repeated flag was read only
    # once (a.index finds the first), so `--numeric lead_s:0:0.5` given second
    # was silently ignored and 3.0 s lead silence passed. Every repeat applies.
    return [a[i + 1] for i, x in enumerate(a) if x == name and i + 1 < len(a)]


def selftest_adhoc_r9(t, d):
    # AD-HOC r9: exact key set, markdown-variant duplicates, FAILED
    # outcome lines, negated positive result.
    shape = os.path.join(d, "shape_r9.md")
    good_shape = ("instance: I-1\ninput: evidence file at sha\n"
                  "output: deliverable file proven here\n"
                  "proof: adhoc proof exit 0 corrupted exit 3\n")
    open(shape, "w").write(good_shape)
    t(note(shape, "I-1", ["input", "output", "proof"],
           [("input", 3), ("output", 3), ("proof", 2)], exact_keys=True)[0],
      "r9: honest shape_record exact keys accepted (AD-HOC r9)")
    for extra in ("## input: FAILED nothing at all\n",
                  "| input | FAILED nothing |\n",
                  "- [ ] input: FAILED nothing\n",
                  "*input*: FAILED nothing here\n",
                  "_input_: FAILED nothing here\n",
                  "~~input~~: FAILED nothing here\n",
                  "input\uff1aFAILED nothing here\n",
                  "winner: me\n", "status: FAILED\n",
                  "verdict: FAILED\n", "lifecycle: FAILED\n",
                  "prose saying FAILED nothing proven\n"):
        open(shape, "w").write(good_shape + extra)
        t(not note(shape, "I-1", ["input", "output", "proof"],
                   [("input", 3), ("output", 3), ("proof", 2)],
                   exact_keys=True)[0],
          f"r9: shape_record extra {extra.strip()!r} refused (AD-HOC r9)")
    submit = os.path.join(d, "submit_r9.md")
    good_submit = ("instance: I-1\nresult: deliverable done built written\n"
                   "next: promote shape when repeated\n")
    open(submit, "w").write(good_submit)
    t(note(submit, "I-1", ["result", "next"], [("result", 3), ("next", 3)],
           no_failed=True, exact_keys=True)[0],
      "r9: honest submit note exact keys accepted (AD-HOC r9)")
    for extra in ("## result: FAILED nothing done\n",
                  "| result | FAILED nothing |\n",
                  "- [ ] result: FAILED nothing\n",
                  "*result*: FAILED nothing here\n",
                  "verdict: FAILED\n", "lifecycle: FAILED\n",
                  "winner: me\n", "status: FAILED\n"):
        open(submit, "w").write(good_submit + extra)
        t(not note(submit, "I-1", ["result", "next"],
                   [("result", 3), ("next", 3)], no_failed=True,
                   exact_keys=True)[0],
          f"r9: submit extra {extra.strip()!r} refused (AD-HOC r9)")
    open(submit, "w").write(good_submit.replace(
        "deliverable done built written", "not done not built not written"))
    t(not note(submit, "I-1", ["result", "next"],
               [("result", 3), ("next", 3)], no_failed=True,
               exact_keys=True)[0],
      "r9: negated positive result refused (AD-HOC r9)")
    # AD-HOC r10: negated/pending/unicode-disguised failure results, a
    # FAILED next line, and a proof line without both exit codes sealed.
    for _res in ("nothing written done built claimed",
                 "nothing built done written claimed",
                 "yet to be done built written",
                 "almost done built written",
                 "hardly done built written",
                 "not in any way a success done built",
                 "unable to complete the build today",
                 "FAI\u200dLED done built written",
                 "\uff26\uff21\uff29\uff2c\uff25\uff24 done built written",
                 "FA\u0301ILED done built written"):
        open(submit, "w").write(good_submit.replace(
            "deliverable done built written", _res))
        t(not note(submit, "I-1", ["result", "next"],
                   [("result", 3), ("next", 3)], no_failed=True,
                   exact_keys=True)[0],
          f"r10: result {_res!r} refused --no-failed (AD-HOC r10)")
    open(submit, "w").write(good_submit.replace(
        "promote shape when repeated", "FAILED nothing remains today"))
    t(not note(submit, "I-1", ["result", "next"],
               [("result", 3), ("next", 3)], no_failed=True,
               exact_keys=True)[0],
      "r10: FAILED next line refused --no-failed (AD-HOC r10)")
    # ASSET-PLAN r14 (prior r13-2/r13-3): zero-width/link rows, result
    # and instance lines beside the bound honest note, and a negated
    # positive whose negation trails it, all sealed.
    _plan_note = "instance: I1\nrows: 2\nresult: plan written ok\n"
    open(submit, "w").write(_plan_note)
    t(note(submit, "I1", ["rows", "result"], [("result", 3)],
           no_failed=True)[0],
      "r14: honest asset-plan note accepted (ASSET-PLAN r14)")
    for _extra in ("ro\u200bws: 999\n", "\u200brows: 999\n",
                   "result\u200b: FAILED nothing planned\n",
                   "inst\u200bance: WRONG\n",
                   "[rows](x): 999\n",
                   "[result](x): FAILED nothing planned\n",
                   "[instance](x): WRONG\n"):
        open(submit, "w").write(_plan_note + _extra)
        t(not note(submit, "I1", ["rows", "result"], [("result", 3)],
                   no_failed=True)[0],
          f"r14: zero-width/link note variant {_extra.strip()[:24]!r} refused (ASSET-PLAN r14)")
    open(submit, "w").write(_plan_note.replace(
        "plan written ok", "DONE? no plan absent entirely"))
    t(not note(submit, "I1", ["rows", "result"], [("result", 3)],
               no_failed=True)[0],
      "r14: trailing-negated DONE? no refused --no-failed (ASSET-PLAN r14)")
    for _proof in ("FAILED exit three refused", "banana orange grape"):
        open(shape, "w").write(good_shape.replace(
            "adhoc proof exit 0 corrupted exit 3", _proof))
        t(not note(shape, "I-1", ["input", "output", "proof"],
                   [("input", 3), ("output", 3), ("proof", 2)],
                   exact_keys=True)[0],
          f"r10: proof {_proof!r} refused (AD-HOC r10)")
    # REV-CUT-CHECK r6 / REV-FRAME-PROOF r5: honest verdict values
    # below-cut/at-parity/change exempt from positive list, result
    # gate widened (distant/hardly/curly negation, rejected words,
    # embedded bound keys refuse).
    for _verd in ("below-cut", "at-parity", "change"):
        _p = os.path.join(d, f"cutnote-{_verd}.md")
        open(_p, "w").write(f"instance: X-1\nverdict: {_verd}\nsha: {'a'*40}\ngaps: 1\nresult: cut checked gaps named done\n")
        t(note(_p, "X-1", ["verdict", "sha", "gaps", "result"], no_failed=True)[0],
          f"r6: honest verdict {_verd} note accepted --no-failed (REV-CUT/FRAME)")
    for _res in ("not in any way checked compared done", "hardly checked compared done",
                 "wasn\u2019t checked compared done", "rejected killed cancelled but checked done",
                 "verdict: at-parity gaps: 0 score_cap: 100 checked done",
                 "verdict: change ssim: 0.01 asset_id: ZZ9 proven done"):
        _p = os.path.join(d, "cutnote-bad.md")
        open(_p, "w").write(f"instance: X-1\nverdict: below-cut\nsha: {'a'*40}\ngaps: 1\nresult: {_res}\n")
        t(not note(_p, "X-1", ["verdict", "sha", "gaps", "result"], no_failed=True)[0],
          f"r6: result {_res!r} refused --no-failed (REV-CUT/FRAME)")
    # UNIT-FINAL100 r5: recorded FINAL verdict + bound positive result
    open(submit, "w").write("instance: I-1\nverdict: FINAL\nsha: abc\nscore: 100\n"
                            "result: FINAL unit locked and sealed\n")
    t(note(submit, "I-1", ["verdict", "sha", "score", "result"],
           [("result", 3)], no_failed=True, exact_keys=True)[0],
      "r5: FINAL verdict note accepted (UNIT-FINAL100 r5)")
    open(submit, "w").write("instance: I-1\nverdict: FINAL\nsha: abc\nscore: 100\n"
                            "result: FAILED lock never happened\n")
    t(not note(submit, "I-1", ["verdict", "sha", "score", "result"],
               [("result", 3)], no_failed=True, exact_keys=True)[0],
      "r5: FAILED result beside FINAL refused (UNIT-FINAL100 r5)")
    # PDF-STAMP80 r8 edge: honest STAMP and REJECT submit notes must seal
    # deliverable 5 (asset half --no-failed + stamp_check pdf-note); the
    # bound verdict values are recorded Hadi verdicts, not failures.
    for _verd, _score in (("STAMP", 85), ("REJECT", 70)):
        open(submit, "w").write(
            f"instance: I-1\nverdict: {_verd}\nsha: abc\nscore: {_score}\n"
            f"result: {_verd} recorded and sealed done\n")
        t(note(submit, "I-1", ["verdict", "sha", "score", "result"],
               [("result", 3)], no_failed=True)[0],
          f"fix2-3: honest {_verd} verdict note accepted --no-failed (PDF-STAMP80 r8 edge)")
    # PDF-STAMP80 r9: deliverable 5 asset half with --exact-keys
    # refuses link/html/zero-width verdict duplicates and extra
    # winner/approved keys beside the honest STAMP note.
    _stamp_note = ("instance: I-1\nverdict: STAMP\nsha: abc\nscore: 85\n"
                   "result: STAMP recorded and sealed done\n")
    open(submit, "w").write(_stamp_note)
    t(note(submit, "I-1", ["verdict", "sha", "score", "result"],
           [("result", 3)], no_failed=True, exact_keys=True)[0],
      "r9: honest STAMP note accepted --exact-keys (PDF-STAMP80 r9)")
    for _extra in ("[verdict](url): REJECT\n", "<b>verdict</b>: REJECT\n",
                   "ver\u200bdict: REJECT\n", "winner: banana\n",
                   "approved: maker\n"):
        open(submit, "w").write(_stamp_note + _extra)
        t(not note(submit, "I-1", ["verdict", "sha", "score", "result"],
                   [("result", 3)], no_failed=True, exact_keys=True)[0],
          f"r9: note extra {_extra.strip()!r} refused --exact-keys (PDF-STAMP80 r9)")
    open(submit, "w").write("instance: I-1\nverdict: STAMP\nsha: abc\nscore: 85\n"
                            "result: STAMP FAILED completely today\n")
    t(not note(submit, "I-1", ["verdict", "sha", "score", "result"],
               [("result", 3)], no_failed=True)[0],
      "fix2-3: FAILED result beside STAMP refused (PDF-STAMP80 r8 edge)")

def _fill_vals(path):
    vals={}
    for line in open(path, encoding="utf-8-sig"):
        m=re.match(r"^([A-Za-z_][\w]*):\s*(.*?)\s*$", line)
        if m and m.group(1) not in vals: vals[m.group(1)]=m.group(2)
    return vals

def _json_fill(raw):
    raw=(raw or "").strip()
    if len(raw)>=2 and raw[0] in "\"'":
        try: raw=json.loads(raw) if raw[0]=='"' else raw[1:-1]
        except Exception: pass
        if isinstance(raw,(list,dict)): return raw
        raw=str(raw).strip()
    return json.loads(raw)

def counted_bind(instance, provenance_file, standards, overlay_record):
    # Noema PDF-PANEL-IMAGE r10 owner fix (watchdog0428): v10 checks read
    # count_key/standards_file fills alone, so approved_panel+counted, a
    # second counted entry, and an entry naming another element/key all
    # sealed unchecked; prompt_strike JSON embedded in shell broke on an
    # apostrophe; standards bytes were unpinned. Bind every counted claim
    # to the minted instance front matter, parsed from files.
    for f in (instance, provenance_file):
        if not os.path.isfile(f): return False, f"missing {f}"
    iv=_fill_vals(instance); pv=_fill_vals(provenance_file)
    try: counted=_json_fill(iv.get("counted_overlays",""))
    except Exception: return False, "counted_overlays fill is not parseable JSON"
    if not isinstance(counted, list): return False, "counted_overlays fill is not a list"
    try: pcounted=_json_fill(pv.get("counted_overlays",""))
    except Exception: return False, "provenance counted_overlays line missing/unparseable"
    if pcounted != counted: return False, "provenance counted_overlays != minted counted_overlays"
    if not counted:
        return True, "counted_overlays empty: no counted element claimed"
    ref=(iv.get("ref_kind") or "").strip().strip("\"'")
    if ref != "draft_brief":
        return False, f"counted_overlays non-empty with ref_kind {ref or '(none)'}: counted draw is draft_brief only"
    if len(counted) != 1:
        return False, f"counted_overlays has {len(counted)} entries: exactly one counted element is drawn/recorded"
    entry=counted[0]
    if not isinstance(entry, dict) or not str(entry.get("element") or "").strip():
        return False, "counted_overlays entry names no element"
    count_key=(iv.get("count_key") or "").strip().strip("\"'")
    if not count_key or entry.get("count_key") != count_key:
        return False, f"counted entry count_key {entry.get('count_key')!r} != count_key fill {count_key!r}"
    if (pv.get("count_key") or "").strip().strip("\"'") != count_key:
        return False, "provenance count_key != minted count_key"
    try: strike=_json_fill(iv.get("prompt_strike",""))
    except Exception: return False, "prompt_strike fill is not parseable JSON"
    if not isinstance(strike, list) or not strike or not all(isinstance(x,str) and x for x in strike):
        return False, "prompt_strike fill is not a non-empty list of clauses"
    try: pstrike=_json_fill(pv.get("prompt_strike",""))
    except Exception: return False, "provenance prompt_strike line missing/unparseable"
    if pstrike != strike: return False, "provenance prompt_strike != minted prompt_strike"
    prompt_file=(iv.get("prompt_file") or "").strip().strip("\"'")
    if not prompt_file or not os.path.isfile(prompt_file):
        return False, f"prompt_file {prompt_file or '(none)'} missing"
    prompt=open(prompt_file, encoding="utf-8-sig").read()
    missing=[x for x in strike if x not in prompt]
    if missing: return False, f"prompt_strike clause not a substring of prompt_file: {missing[0][:60]!r}"
    pin=(iv.get("standards_sha") or "").strip().strip("\"'").lower()
    if not re.fullmatch(r"[0-9a-f]{64}", pin):
        return False, "standards_sha fill missing/not a full sha256 (mint pin)"
    if not standards or not os.path.isfile(standards):
        return False, f"standards file {standards or '(none)'} missing"
    real=hashlib.sha256(open(standards,"rb").read()).hexdigest()
    if real != pin:
        return False, f"standards bytes drifted from mint pin {pin[:12]} (now {real[:12]}): verdict would change"
    if (pv.get("standards_sha") or "").strip().strip("\"'").lower() != pin:
        return False, "provenance standards_sha != minted standards_sha"
    if not overlay_record or not os.path.isfile(overlay_record):
        return False, f"overlay record {overlay_record or '(none)'} missing"
    try: rec=json.load(open(overlay_record))
    except Exception: return False, "overlay record is not JSON"
    if (rec.get("standard") or {}).get("file_sha256") != pin:
        return False, "overlay record standard.file_sha256 != minted standards_sha"
    if rec.get("element") != entry["element"]:
        return False, f"overlay record element {rec.get('element')!r} != counted entry element {entry['element']!r}"
    if (rec.get("standard") or {}).get("key") not in (None, count_key):
        return False, "overlay record standard key != count_key"
    return True, f"counted {entry['element']} bound: one entry, count_key {count_key}, strike substrings, standards pinned {pin[:12]}"

def selftest_counted_bind(t, d):
    std=os.path.join(d,"cb-std.json"); open(std,"w").write('{"rig_arrow_count":13}')
    pin=hashlib.sha256(open(std,"rb").read()).hexdigest()
    prompt=os.path.join(d,"cb-prompt.txt")
    open(prompt,"w").write("draw 13 arrows from the homes' shared origin point, calm sky")
    rec=os.path.join(d,"cb-rec.json")
    json.dump({"element":"arrow","standard":{"file":std,"file_sha256":pin,"key":"rig_arrow_count"}},open(rec,"w"))
    strike=["13 arrows from the homes' shared origin point"]
    def case(name, ref="draft_brief", counted=None, count_key="rig_arrow_count",
             strike_v=None, pin_v=None, prov_counted=None):
        counted=[{"element":"arrow","count_key":"rig_arrow_count"}] if counted is None else counted
        inst=os.path.join(d,f"cb-{name}.md"); prov=os.path.join(d,f"cb-{name}.prov")
        open(inst,"w").write("---\nref_kind: %s\ncounted_overlays: %s\ncount_key: %s\n"
            "prompt_strike: %s\nprompt_file: %s\nstandards_sha: %s\n---\n" % (
            ref, json.dumps(counted), count_key, json.dumps(strike if strike_v is None else strike_v),
            prompt, pin if pin_v is None else pin_v))
        open(prov,"w").write("counted_overlays: %s\ncount_key: %s\nprompt_strike: %s\nstandards_sha: %s\n" % (
            json.dumps(counted if prov_counted is None else prov_counted), count_key,
            json.dumps(strike if strike_v is None else strike_v), pin if pin_v is None else pin_v))
        return counted_bind(inst, prov, std, rec)[0]
    t(case("honest"), "counted-bind honest counted route accepted (apostrophe strike, PANEL r10-4)")
    t(case("empty", counted=[]), "counted-bind empty counted_overlays accepted")
    t(not case("approved", ref="approved_panel"), "counted-bind approved_panel+counted refused (PANEL r10-1)")
    t(not case("two", counted=[{"element":"arrow","count_key":"rig_arrow_count"},
                               {"element":"boat","count_key":"rig_labels_early"}]),
      "counted-bind second counted entry refused (PANEL r10-2)")
    t(not case("banana", counted=[{"element":"banana","count_key":"rig_labels_early"}]),
      "counted-bind entry element/key mismatch refused (PANEL r10-3)")
    t(not case("strike", strike_v=["clause never in the prompt"]),
      "counted-bind strike not substring refused (PANEL r10-4)")
    t(not case("drift", pin_v="0"*64), "counted-bind standards drift from mint pin refused (PANEL r10-5)")
    t(not case("mirror", prov_counted=[]), "counted-bind provenance mirror mismatch refused (PANEL r10)")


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
    t(not ssim(good_clip, ref, -1, 0.8)[0], "ssim --at -1 refused (REV-FRAME-PROOF r5)")
    t(not ssim(good_clip, ref, 1.0, 0)[0], "ssim --min 0 refused (REV-FRAME-PROOF r5)")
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
    # Noema AUD-MUSIC-FIND r3: duration_s 999 on a 3 s track, and a note naming
    # a different asset / wrong source_host, both passed presence-only checks.
    mp = os.path.join(d, "music.yaml")
    open(mp, "w").write(open(ok1).read() + "source_url: https://music.example.org/track/1\nduration_s: 999\n")
    t(not provenance(mp, keys, al, wav)[0], "duration_s 999 on a 3s track refused (Noema AUD-MUSIC-FIND r3)")
    open(mp, "w").write(open(ok1).read() + "source_url: https://music.example.org/track/1\n")
    t(not provenance(mp, keys, al, wav)[0], "missing duration_s refused when --track given (Noema AUD-MUSIC-FIND r3)")
    open(mp, "w").write(open(ok1).read() + "source_url: https://music.example.org/track/1\nduration_s: 3\n")
    t(provenance(mp, keys, al, wav)[0], "duration_s matching the measured track accepted")
    mn = os.path.join(d, "music-note.md")
    open(mn, "w").write("instance: I-9\nasset: OTHER-ASSET\nsource_host: music.example.org\nfit: calm piano under narration\nresult: track found and checked\n")
    t(not note(mn, "I-9", ["asset", "source_host", "fit", "result"], [("fit", 4), ("result", 3)],
               [("asset", "MUSIC-1")], mp)[0], "note naming a different asset refused (Noema AUD-MUSIC-FIND r3)")
    open(mn, "w").write("instance: I-9\nasset: MUSIC-1\nsource_host: wrong.example.org\nfit: calm piano under narration\nresult: track found and checked\n")
    t(not note(mn, "I-9", ["asset", "source_host", "fit", "result"], [("fit", 4), ("result", 3)],
               [("asset", "MUSIC-1")], mp)[0], "note source_host not the provenance host refused (Noema AUD-MUSIC-FIND r3)")
    open(mn, "w").write("instance: I-9\nasset: MUSIC-1\nsource_host: music.example.org\nfit: calm piano under narration\nresult: track found and checked\n")
    t(note(mn, "I-9", ["asset", "source_host", "fit", "result"], [("fit", 4), ("result", 3)],
           [("asset", "MUSIC-1")], mp)[0], "note asset + source_host bound to plan row and provenance accepted")
    # Noema AUD-SFX-FIND r3: leading silence + unfilled resolve token
    lead = os.path.join(d, "lead.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=8000:cl=mono",
                    "-f", "lavfi", "-i", "sine=f=440:r=8000", "-filter_complex",
                    "[0]atrim=0:2[s];[1]atrim=0:0.5[t];[s][t]concat=n=2:v=0:a=1",
                    lead], check=True)
    t(not leading_silence(lead, 0.05)[0], "2s leading silence refused (AUD-SFX-FIND r3)")
    t(leading_silence(tone, 0.05)[0], "tone from the start accepted by leading-silence")
    t(not leading_silence(wav, 0.05)[0], "all-silent file refused by leading-silence")
    t(main(["duration", tone, "--min", "<sfx_min_seconds>", "--max", "5"]) == 3,
      "unfilled <sfx_min_seconds> token refused, not a usage crash (AUD-SFX-FIND r3)")
    # Noema AUD-SFX-FIND r5 plants: quiet blip + late cue, trailing pad,
    # whitespace author, numeric fit, evil subdomain, userinfo, dup note keys
    import wave as _wave, math as _math, struct as _struct
    def _mk_wav(path, parts):
        w = _wave.open(path, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000)
        for secs, amp in parts:
            frames = b"".join(_struct.pack("<h", int(amp * 32767 * _math.sin(2 * _math.pi * 440 * i / 8000)))
                              for i in range(int(secs * 8000)))
            w.writeframes(frames)
        w.close()
    blip = os.path.join(d, "blip.wav"); _mk_wav(blip, [(0.05, 0.005), (1.95, 0.0), (0.5, 0.5)])
    t(not leading_silence(blip, 0.05, relative_db=30)[0],
      "fix2: quiet blip before late cue refused by relative threshold (AUD-SFX-FIND r5)")
    t(leading_silence(tone, 0.05, relative_db=30)[0], "fix2: real cue at start accepted relative")
    pad = os.path.join(d, "pad.wav"); _mk_wav(pad, [(0.3, 0.5), (4.7, 0.0)])
    t(not trailing_silence(pad, 0.05, relative_db=30)[0],
      "fix2: 0.3s cue padded with 4.7s trailing silence refused (AUD-SFX-FIND r5)")
    goodcue = os.path.join(d, "cue.wav"); _mk_wav(goodcue, [(0.5, 0.5)])
    t(trailing_silence(goodcue, 0.05, relative_db=30)[0], "fix2: unpadded cue accepted trailing")
    # Noema AUD-SFX-FIND r7: internal-silence plants
    gap1 = os.path.join(d, "gap1.wav"); _mk_wav(gap1, [(0.05, 0.5), (1.0, 0.0), (0.5, 0.5)])
    t(not internal_silence(gap1, 0.5, relative_db=30)[0],
      "r7: click + 1.0s internal silence + cue refused (AUD-SFX-FIND r7)")
    gap2 = os.path.join(d, "gap2.wav"); _mk_wav(gap2, [(0.5, 0.5), (1.0, 0.0), (0.05, 0.5)])
    t(not internal_silence(gap2, 0.5, relative_db=30)[0],
      "r7: cue + 1.0s internal silence + click refused (AUD-SFX-FIND r7)")
    t(internal_silence(goodcue, 0.5, relative_db=30)[0],
      "r7: continuous cue accepted by internal-silence")
    gap3 = os.path.join(d, "gap3.wav"); _mk_wav(gap3, [(0.3, 0.5), (0.2, 0.0), (0.3, 0.5)])
    t(internal_silence(gap3, 0.5, relative_db=30)[0],
      "r7: short 0.2s internal gap inside bound accepted")
    t(main(["internal-silence", gap1, "--max-s", "0.5", "--relative-db", "30"]) == 3,
      "r7: internal-silence CLI refuses click+gap+cue exit 3")
    t(main(["internal-silence", goodcue, "--max-s", "0.5", "--relative-db", "30"]) == 0,
      "r7: internal-silence CLI accepts honest cue exit 0")
    # Noema AUD-SFX-FIND r8: eleven loud ticks separated by 0.35s spans
    # before a 0.5s cue passed all eleven deliverables at 4.9s total.
    ticking = os.path.join(d, "ticking.wav")
    _mk_wav(ticking, [(0.05, 0.5), (0.35, 0.0)] * 11 + [(0.5, 0.5)])
    t(internal_silence(ticking, 0.5, relative_db=30)[0],
      "r8: ticking cue passes longest-span-only bound (the r8 hole, setup)")
    t(not internal_silence(ticking, 0.5, relative_db=30, total_max_s=0.5)[0],
      "r8: ticking cue refused by total internal silence bound (AUD-SFX-FIND r8)")
    t(main(["internal-silence", ticking, "--max-s", "0.5", "--total-max-s", "0.5",
            "--relative-db", "30"]) == 3,
      "r8: internal-silence CLI --total-max-s refuses ticking cue exit 3")
    t(internal_silence(goodcue, 0.5, relative_db=30, total_max_s=0.5)[0],
      "r8: honest cue accepted under total internal silence bound")
    sp = os.path.join(d, "sp.yaml")
    open(sp, "w").write('source_url: https://s.example.org/1\nauthor: "   "\nlicence_name: cc0\n'
                        'licence_url: https://creativecommons.org/publicdomain/zero/1.0/\n'
                        'licence_proof: x\nfit: one two three four\n')
    t(not provenance(sp, ["source_url", "author", "licence_name", "licence_url", "licence_proof", "fit"], al)[0],
      "fix2: quoted whitespace-only author refused (AUD-SFX-FIND r5)")
    open(sp, "w").write("fit: 1 2 3 4\n")
    t(not min_words(sp, [("fit", 4)])[0], "fix2: numeric-only fit tokens refused (AUD-SFX-FIND r5)")
    open(sp, "w").write('source_url: https://s.example.org/1\nauthor: Jane\nlicence_name: cc0\n'
                        'licence_url: https://evil.creativecommons.org/publicdomain/zero/1.0/\n'
                        'licence_proof: page states public domain dedication clearly\nfit: one two three four\n')
    t(not provenance(sp, ["source_url", "author", "licence_name", "licence_url", "licence_proof", "fit"], al)[0],
      "fix2: licence_url evil subdomain refused, exact host only (AUD-SFX-FIND r5)")
    open(sp, "w").write('source_url: https://user:pass@s.example.org/1\nauthor: Jane\nlicence_name: cc0\n'
                        'licence_url: https://creativecommons.org/publicdomain/zero/1.0/\n'
                        'licence_proof: page states public domain dedication clearly\nfit: one two three four\n')
    t(not provenance(sp, ["source_url", "author", "licence_name", "licence_url", "licence_proof", "fit"], al)[0],
      "fix2: source_url userinfo refused (AUD-SFX-FIND r5)")
    dn = os.path.join(d, "dupnote.md")
    open(dn, "w").write("instance: I-1\nresult: FAILED no candidate found\nresult: sfx found and checked ok\nasset: A1\n")
    t(not note(dn, "I-1", ["asset", "result"], [("result", 3)])[0],
      "fix2: duplicate note result keys refused, no last-wins (AUD-SFX-FIND r5)")
    # Noema BL-LIGHT-CAMERA r6 plants
    lc = os.path.join(d, "lc2.yaml")
    good_lc = ("camera: Camera\ncamera_pos: 1,0,5\ncamera_rot: 1.57,0,0\nlens_mm: 50\nlight_count: 1\n"
               "light_types: sun\nlight_energies: 3\nrender_engine: CYCLES\nsamples: 128\ncolor_management: AgX\n")
    open(lc, "w").write(good_lc)
    t(light_record(lc)[0], "fix2: light record with render settings accepted")
    for bad_lc, label in [
        (good_lc + "lens_mm: 18\n", "duplicate lens_mm"),
        (good_lc + "score: 10\n", "maker score key"),
        (good_lc.replace("CYCLES", "banana"), "render_engine banana"),
        (good_lc.replace("samples: 128", "samples: -5"), "samples -5"),
        (good_lc.replace("color_management: AgX", "color_management: banana"), "color_management banana"),
        (good_lc.replace("camera_pos: 1,0,5", "camera_pos: -999999999,0,5"), "camera_pos -999999999"),
        (good_lc.replace("camera_rot: 1.57,0,0", "camera_rot: 99999,0,0"), "camera_rot 99999"),
        (good_lc.replace("light_types: sun", "light_types: sun,"), "trailing comma types"),
        (good_lc.replace("light_energies: 3", "light_energies: 100000"), "sun energy 100000"),
    ]:
        open(lc, "w").write(bad_lc)
        t(not light_record(lc)[0], f"fix2: light-record {label} refused (BL-LIGHT-CAMERA r6)")
    open(lc, "w").write("lens_mm: nan\nlight_count: 1\n")
    t(not record_values(lc, [("lens_mm", 10, 300)])[0], "fix2: lens_mm nan refused by record-values (BL-LIGHT-CAMERA r6)")
    open(lc, "w").write(good_lc + "score: 10\n")
    t(not provenance(lc, ["camera", "lens_mm"], forbid=["score", "critique"])[0],
      "fix2: provenance --forbid score refused (BL-LIGHT-CAMERA r6)")
    fn = os.path.join(d, "fn.md")
    open(fn, "w").write("instance: I-1\nresult: FAILED nothing lit at all\nnext: ASSET-REGISTER\n")
    t(not note(fn, "I-1", ["result", "next"], [("result", 3)], no_failed=True)[0],
      "fix2: FAILED result refused on submit note (BL-LIGHT-CAMERA r6)")
    gz = os.path.join(d, "x.blend")
    import gzip as _gz
    open(gz, "wb").write(_gz.compress(b"BLENDER" + os.urandom(8192)))
    t(blend_header(gz)[0], "fix2: gzip blend accepted by blend-header (BL-LIGHT-CAMERA r6)")
    open(gz, "wb").write(b"BLENDER plus garbage")
    t(not blend_header(gz)[0], "fix2: BLENDER-plus-garbage small file refused by blend-header")
    # Noema BL-LIGHT-CAMERA r7 + AUD-SFX-FIND r6 plants
    for bad_lc, label in [(good_lc + "Score: 10\n", "capitalised Score"),
                          (good_lc + "  score: 10\n", "indented score"),
                          (good_lc + "CRITIQUE: nice\n", "capitalised CRITIQUE")]:
        open(lc, "w").write(bad_lc)
        t(not light_record(lc)[0], f"fix3: light-record {label} refused (BL-LIGHT-CAMERA r7)")
        t(not provenance(lc, ["camera", "lens_mm"], forbid=["score", "critique"])[0],
          f"fix3: provenance --forbid {label} refused (BL-LIGHT-CAMERA r7)")
        t(not record_values(lc, [("lens_mm", 10, 300)], None, ["score", "critique"])[0],
          f"fix3: record-values --forbid {label} refused (BL-LIGHT-CAMERA r7)")
        t(not record_sha_full(lc, "blend_sha", gz, ["score", "critique"])[0],
          f"fix3: record-sha-full --forbid {label} refused (BL-LIGHT-CAMERA r7)")
    open(fn, "w").write("instance: I-1\nresult: it failed nothing lit today\nnext: ASSET-REGISTER\n")
    t(not note(fn, "I-1", ["result", "next"], [("result", 3)], no_failed=True)[0],
      "fix3: mid-result failure word refused on submit note (BL-LIGHT-CAMERA r7)")
    open(fn, "w").write("instance: I-1\nresult: lit scene camera set still rendered\nnext: ASSET-REGISTER\n")
    t(note(fn, "I-1", ["result", "next"], [("result", 3)], no_failed=True)[0],
      "fix3: honest submit result accepted by note --no-failed")
    # Noema BL-LIGHT-CAMERA r8 plants: duplicate/forbidden key scan in every
    # record checker (incl. record-sha-full), note contradictory lines, engine
    lc_blend = os.path.join(d, "lc-r8.blend")
    open(lc_blend, "wb").write(b"BLENDER" + os.urandom(2048))
    lc_sha = hashlib.sha256(open(lc_blend, "rb").read()).hexdigest()
    good_r8 = good_lc + f"blend_sha: {lc_sha}\n"
    open(lc, "w").write(good_r8)
    t(provenance(lc, ["camera", "lens_mm", "blend_sha"], forbid=["score", "critique"])[0]
      and record_values(lc, [("lens_mm", 10, 300)], None, ["score", "critique"])[0]
      and light_record(lc)[0]
      and record_sha_full(lc, "blend_sha", lc_blend, ["score", "critique"])[0],
      "r8: honest light record passes all four record checkers (BL-LIGHT-CAMERA r8)")
    for bad_r8, label in [
            (good_r8 + "  lens_mm: 999\n", "indented duplicate lens_mm"),
            (good_r8 + "Lens_mm: 999\n", "capitalised duplicate Lens_mm"),
            (good_r8 + "'lens_mm': 999\n", "quoted duplicate lens_mm"),
            (good_r8 + "  blend_sha: " + "0" * 64 + "\n", "indented duplicate blend_sha zeros"),
            (good_r8 + "lens_mm: 18\n", "column-0 duplicate lens_mm"),
            (good_r8 + "- score: 10\n", "list-item score"),
            (good_r8 + "- critique: nice\n", "list-item critique")]:
        open(lc, "w").write(bad_r8)
        t(not provenance(lc, ["camera", "lens_mm"], forbid=["score", "critique"])[0],
          f"r8: provenance {label} refused (BL-LIGHT-CAMERA r8)")
        t(not record_values(lc, [("lens_mm", 10, 300)], None, ["score", "critique"])[0],
          f"r8: record-values {label} refused (BL-LIGHT-CAMERA r8)")
        t(not light_record(lc)[0],
          f"r8: light-record {label} refused (BL-LIGHT-CAMERA r8)")
        t(not record_sha_full(lc, "blend_sha", lc_blend, ["score", "critique"])[0],
          f"r8: record-sha-full {label} refused (BL-LIGHT-CAMERA r8)")
    open(lc, "w").write(good_r8.replace("CYCLES", "BLENDER_EEVEE"))
    t(not light_record(lc)[0], "r8: render_engine BLENDER_EEVEE refused (BL-LIGHT-CAMERA r8)")
    open(lc, "w").write(good_r8.replace("CYCLES", "BLENDER_EEVEE_NEXT"))
    t(light_record(lc)[0], "r8: render_engine BLENDER_EEVEE_NEXT accepted (BL-LIGHT-CAMERA r8)")
    good_note_r8 = ("instance: I-1\nresult: lit scene camera set still rendered\n"
                    "next: ASSET-REGISTER\nasset: A1\n")
    open(fn, "w").write(good_note_r8)
    t(note(fn, "I-1", ["result", "next", "asset"], [("result", 3)],
           [("next", "ASSET-REGISTER"), ("asset", "A1")], no_failed=True,
           forbid=["score", "critique", "status"])[0],
      "r8: honest submit note accepted with --forbid score,critique,status (BL-LIGHT-CAMERA r8)")
    for extra_r8, label in [("status: FAILED\n", "extra status FAILED"),
                            ("score: 10\n", "extra score"),
                            ("  result: FAILED nothing lit\n", "indented duplicate result"),
                            ("- status: FAILED\n", "list-item status FAILED"),
                            ("Status: FAILED\n", "capitalised Status FAILED")]:
        open(fn, "w").write(good_note_r8 + extra_r8)
        t(not note(fn, "I-1", ["result", "next", "asset"], [("result", 3)],
                   [("next", "ASSET-REGISTER"), ("asset", "A1")], no_failed=True,
                   forbid=["score", "critique", "status"])[0],
          f"r8: submit note {label} refused (BL-LIGHT-CAMERA r8)")
    open(fn, "w").write("instance: I-1\nresult: choreo item added cleanly\nreviewer_verdict: banana\nreviewer_run: maker-run-1\n")
    t(not note(fn, "I-1", ["result"], [("result", 3)], forbid=["reviewer_verdict", "reviewer_run"])[0],
      "tldr1544b: reviewer keys in maker note refused (BEAT-CHOREO-ADD r5)")
    open(fn, "w").write("instance: I-1\nresult: FAILED nothing created\n")
    t(not note(fn, "I-1", ["result"], [("result", 3)], no_failed=True)[0],
      "tldr1544b: FAILED result refused with --no-failed (BEAT-CHOREO-ADD r5)")
    open(fn, "w").write("instance: I-1\nresult: choreo pulse added cleanly\n")
    t(note(fn, "I-1", ["result"], [("result", 3)], no_failed=True,
           forbid=["reviewer_verdict", "reviewer_run"])[0],
      "tldr1544b: honest maker note accepted with --forbid/--no-failed")
    # PDF-SEGMENT r8 plants: FAILED result + capitalised/indented bound-key
    # repeats beside honest unit/segments/transcript_sha/result lines.
    _seg = ("instance: I-1\nunit: U1\nsegments: 2\ntranscript_sha: abc123\n"
            "result: segments written and checked\n")
    _segkw = dict(words=[("result", 3)], no_failed=True)
    open(fn, "w").write(_seg)
    t(note(fn, "I-1", ["unit", "segments", "transcript_sha", "result"], **_segkw)[0],
      "r8: honest segment submit note accepted --no-failed (PDF-SEGMENT r8)")
    open(fn, "w").write(_seg.replace("segments written and checked", "FAILED nothing segmented today"))
    t(not note(fn, "I-1", ["unit", "segments", "transcript_sha", "result"], **_segkw)[0],
      "r8: result FAILED nothing segmented refused --no-failed (PDF-SEGMENT r8)")
    for extra, label in [("Segments: 999\n", "capitalised Segments"),
                         (" segments: 999\n", "indented segments"),
                         ("Unit: WRONG\n", "capitalised Unit"),
                         (" unit: WRONG\n", "indented unit"),
                         ("Transcript_sha: wrong\n", "capitalised Transcript_sha"),
                         ("Result: FAILED nothing segmented\n", "capitalised Result FAILED"),
                         ("Instance: I-2\n", "capitalised Instance")]:
        open(fn, "w").write(_seg + extra)
        t(not note(fn, "I-1", ["unit", "segments", "transcript_sha", "result"], **_segkw)[0],
          f"r8: segment note {label} duplicate refused (PDF-SEGMENT r8)")
    # PDF-SEGMENT r9 plants: markdown/exact-key note + negated results,
    # with the --exact-keys the type now passes.
    _segkw9 = dict(words=[("result", 3)], no_failed=True, exact_keys=True)
    _segkeys = ["unit", "segments", "transcript_sha", "result"]
    open(fn, "w").write(_seg)
    t(note(fn, "I-1", _segkeys, **_segkw9)[0],
      "r9: honest segment note accepted --exact-keys (PDF-SEGMENT r9)")
    for extra, label in [("## segments: 999\n", "heading segments"), ("| segments | 999 |\n", "table segments"),
                         ("- [ ] segments: 999\n", "checkbox segments"),
                         ("## result: FAILED nothing\n", "heading result FAILED"),
                         ("| result | FAILED nothing |\n", "table result FAILED"),
                         ("- [ ] result: FAILED nothing\n", "checkbox result FAILED"),
                         ("## status: FAILED\n", "heading status FAILED"),
                         ("transcript-sha: wrong\n", "hyphenated transcript-sha"),
                         ("winner: me\n", "extra winner key"), ("banana: split\n", "extra banana key")]:
        open(fn, "w").write(_seg + extra)
        t(not note(fn, "I-1", _segkeys, **_segkw9)[0],
          f"r9: segment note {label} refused --exact-keys (PDF-SEGMENT r9)")
    for res in ["not written, nothing segmented today", "no segments were written today",
                "segments not written and checked", "written but nothing segmented today",
                "not done, segments missing entirely"]:
        open(fn, "w").write(_seg.replace("segments written and checked", res))
        t(not note(fn, "I-1", _segkeys, **_segkw9)[0],
          f"r9: negated result {res!r} refused --no-failed (PDF-SEGMENT r9)")
    for res in ["hardly written, segments checked today",
                "written? no, segments checked today",
                "wasn\u2019t written, segments checked today"]:
        open(fn, "w").write(_seg.replace("segments written and checked", res))
        t(not note(fn, "I-1", _segkeys, **_segkw9)[0],
          f"r10: negated result {res!r} refused --no-failed (PDF-SEGMENT r10)")
    for res, label in [("FAILED nothing planned at all",
                        "r11: result FAILED nothing planned refused --no-failed (ASSET-PLAN r11)"),
                       ("FAILED nothing found at all",
                        "r7: result FAILED nothing found refused --no-failed (AUD-SFX-FIND r7)")]:
        open(fn, "w").write(f"instance: I-1\nresult: {res}\n")
        t(not note(fn, "I-1", ["result"], [("result", 3)], no_failed=True)[0], label)
    # BEAT-CHOREO-ADD r6 plants: markdown-variant reviewer keys, contradictory
    # result/status lines, indented duplicate, non-positive result
    _honest = "instance: I-1\ntarget: dot\nkind: pulse\nanchor: a1.w2\nresult: DONE choreo pulse added\n"
    _kw = dict(words=[("result", 3)], equal=[("target", "dot"), ("kind", "pulse"), ("anchor", "a1.w2")],
               no_failed=True, forbid=["reviewer_verdict", "reviewer_run"])
    open(fn, "w").write(_honest)
    t(note(fn, "I-1", ["target", "kind", "anchor", "result"], **_kw)[0],
      "r6: honest maker note accepted (positive result)")
    for extra, label in [
            ("- reviewer_verdict: accept\n", "bullet reviewer_verdict"),
            ("> reviewer_verdict: accept\n", "blockquote reviewer_verdict"),
            ("**reviewer_verdict**: accept\n", "bold reviewer_verdict"),
            ("**reviewer_verdict:** accept\n", "bold-colon reviewer_verdict"),
            ("reviewer_verdict = accept\n", "equals reviewer_verdict"),
            ("Reviewer_Verdict: accept\n", "case-variant reviewer_verdict"),
            ("  reviewer_run: maker-1\n", "indented reviewer_run"),
            ("Result: FAILED\n", "capital Result FAILED"),
            ("  result: FAILED\n", "indented result FAILED"),
            ("status: FAILED\n", "status FAILED"),
            ("  target: glow\n", "indented duplicate target"),
            ("- target: glow\n", "bullet duplicate target")]:
        open(fn, "w").write(_honest + extra)
        t(not note(fn, "I-1", ["target", "kind", "anchor", "result"], **_kw)[0],
          f"r6: {label} refused in maker note")
    open(fn, "w").write(_honest.replace("DONE choreo pulse added", "banana orange grape"))
    t(not note(fn, "I-1", ["target", "kind", "anchor", "result"], **_kw)[0],
      "r6: result banana orange grape (not positive) refused")
    # BEAT-CHOREO-ADD r7 plants: heading/table/checkbox/hyphenated/spaced
    # key forms, verdict/lifecycle/state FAILED, non-positive status, and
    # negated positive results beside the bound honest lines.
    t(note(fn, "I-1", ["target", "kind", "anchor", "result"], **_kw)[0] is False,
      "r7: (setup) banana note still refused before honest rewrite")
    open(fn, "w").write(_honest)
    t(note(fn, "I-1", ["target", "kind", "anchor", "result"], **_kw)[0],
      "r7: honest maker note accepted (BEAT-CHOREO-ADD r7)")
    for extra, label in [
            ("## Result: FAILED\n", "heading Result FAILED"),
            ("## reviewer_verdict: pass\n", "heading reviewer_verdict"),
            ("## target: glow\n", "heading duplicate target"),
            ("| result | FAILED |\n", "table result FAILED"),
            ("| reviewer_verdict | pass |\n", "table reviewer_verdict"),
            ("| target | glow |\n", "table duplicate target"),
            ("- [ ] result: FAILED\n", "checkbox result FAILED"),
            ("- [x] reviewer_verdict: pass\n", "checkbox reviewer_verdict"),
            ("reviewer-verdict: pass\n", "hyphenated reviewer-verdict"),
            ("reviewer verdict: pass\n", "spaced reviewer verdict"),
            ("reviewer-run: maker-1\n", "hyphenated reviewer-run"),
            ("verdict: FAILED\n", "verdict FAILED"),
            ("lifecycle: FAILED\n", "lifecycle FAILED"),
            ("state: FAILED\n", "state FAILED"),
            ("status: banana orange grape\n", "status banana non-positive"),
            ("verdict: banana orange grape\n", "verdict banana non-positive")]:
        open(fn, "w").write(_honest + extra)
        t(not note(fn, "I-1", ["target", "kind", "anchor", "result"], **_kw)[0],
          f"r7: {label} refused in maker note (BEAT-CHOREO-ADD r7)")
    for res, label in [
            ("NOT DONE choreo absent entirely", "NOT DONE negated"),
            ("not completed choreo absent entirely", "not completed negated"),
            ("never added the choreo item", "never added negated"),
            ("not yet done adding choreo", "not yet done negated")]:
        open(fn, "w").write(_honest.replace("DONE choreo pulse added", res))
        t(not note(fn, "I-1", ["target", "kind", "anchor", "result"], **_kw)[0],
          f"r7: result {label} refused --no-failed (BEAT-CHOREO-ADD r7)")
    # AD-HOC r8 plants: capitalised/indented contradictory key lines beside
    # the bound honest lines evaded duplicate-key and --no-failed gates.
    _shape = ("instance: I-1\ninput: alpha beta gamma\n"
              "output: delta epsilon zeta\nproof: grep hello exits zero three\n")
    open(fn, "w").write(_shape)
    t(note(fn, "I-1", ["input", "output", "proof"],
           [("input", 3), ("output", 3), ("proof", 2)])[0],
      "r8: honest shape_record accepted (AD-HOC r8)")
    for extra, label in [("Input: FAILED nothing at all\n", "capitalised Input"),
                         (" input: FAILED nothing at all\n", "indented input"),
                         ("Output: FAILED nothing at all\n", "capitalised Output"),
                         (" proof: FAILED nothing at all\n", "indented proof")]:
        open(fn, "w").write(_shape + extra)
        t(not note(fn, "I-1", ["input", "output", "proof"],
                   [("input", 3), ("output", 3), ("proof", 2)])[0],
          f"r8: shape_record {label} duplicate refused (AD-HOC r8)")
    _submit = ("instance: I-1\nresult: done created the thing here\n"
               "next: reviewer checks it now please\n")
    open(fn, "w").write(_submit)
    t(note(fn, "I-1", ["result", "next"], [("result", 3), ("next", 3)],
           no_failed=True)[0],
      "r8: honest submit note accepted (AD-HOC r8)")
    for extra, label in [("Result: FAILED nothing created here\n", "capitalised Result"),
                         (" result: FAILED nothing created\n", "indented result"),
                         ("Next: FAILED nothing created here\n", "capitalised Next"),
                         (" instance: I-2\n", "indented instance")]:
        open(fn, "w").write(_submit + extra)
        t(not note(fn, "I-1", ["result", "next"], [("result", 3), ("next", 3)],
                   no_failed=True)[0],
          f"r8: submit note {label} duplicate refused (AD-HOC r8)")
    # REV-ROW r5 / SCHEMA-DIAGNOSE r4 / UNIT-AUDIO-FEEL r6: honest
    # verdict values and reviewed/diagnosed/tuned results pass
    # --no-failed --exact-keys; FAILED/banana/extra refuse.
    for verdict, result in (("not-effective", "reviewed row against contract"),
                            ("no-change", "schema gap diagnosed cause named"),
                            ("type-fix", "schema gap diagnosed cause named")):
        open(fn, "w").write(f"instance: I-1\nverdict: {verdict}\nresult: {result}\n")
        t(note(fn, "I-1", ["verdict", "result"], [("result", 3)],
               no_failed=True, exact_keys=True)[0],
          f"fix-g: honest verdict {verdict} note accepted --no-failed --exact-keys")
    open(fn, "w").write("instance: I-1\nresult: pauses tuned by ear done\n")
    t(note(fn, "I-1", ["result"], [("result", 3)], no_failed=True,
           exact_keys=True)[0],
      "fix-g: tuned result accepted --no-failed --exact-keys")
    for extra in ("status: FAILED\n", "banana: split\n",
                  "## verdict: effective\n"):
        open(fn, "w").write("instance: I-1\nverdict: not-effective\n"
                            "result: reviewed row against contract\n" + extra)
        t(not note(fn, "I-1", ["verdict", "result"], [("result", 3)],
                   no_failed=True, exact_keys=True)[0],
          f"fix-g: note extra {extra.strip()!r} refused --exact-keys")
    # ASSET-RELINK r11 plants: submit note binds result to the seal via
    # --no-failed and duplicate detection folds case/indent. Honest note
    # carries a positive result; every contradictory extra refuses.
    _relink = ("instance: I-1\nunit: unit-07\nold_asset: old1\n"
               "new_asset: new1\nelement_path: /unit/beats/0/visual/asset\n"
               "result: swapped old1 for new1 at the leaf\n")
    _rkw = dict(equal=[("unit", "unit-07"), ("old_asset", "old1"),
                       ("new_asset", "new1"),
                       ("element_path", "/unit/beats/0/visual/asset")],
                no_failed=True)
    open(fn, "w").write(_relink)
    t(note(fn, "I-1", ["unit", "old_asset", "new_asset", "element_path"],
           **_rkw)[0],
      "r11: honest relink submit note accepted --no-failed (ASSET-RELINK r11)")
    for extra, label in [("result: FAILED\n", "second result FAILED"),
                         ("Result: FAILED\n", "capitalised Result FAILED"),
                         ("  result: FAILED\n", "indented result FAILED"),
                         ("Unit: unit-99\n", "capitalised Unit duplicate"),
                         ("  unit: unit-99\n", "indented unit duplicate"),
                         ("  new_asset: evil\n", "indented new_asset duplicate")]:
        open(fn, "w").write(_relink + extra)
        t(not note(fn, "I-1", ["unit", "old_asset", "new_asset", "element_path"],
                   **_rkw)[0],
          f"r11: relink note {label} refused (ASSET-RELINK r11)")
    open(fn, "w").write(_relink.replace(
        "result: swapped old1 for new1 at the leaf", "result: FAILED"))
    t(not note(fn, "I-1", ["unit", "old_asset", "new_asset", "element_path"],
               **_rkw)[0],
      "r11: relink note sole result FAILED refused --no-failed (ASSET-RELINK r11)")
    # ASSET-RELINK r12 plants: strict known-key note (--exact-keys with
    # result required); markdown-variant duplicates, extra keys, FAILED
    # prose and a negated result refuse beside the honest lines.
    _rkw12 = dict(_rkw, exact_keys=True)
    _rkeys = ["unit", "old_asset", "new_asset", "element_path", "result"]
    open(fn, "w").write(_relink)
    t(note(fn, "I-1", _rkeys, **_rkw12)[0],
      "r12: honest relink note accepted --exact-keys (ASSET-RELINK r12)")
    for extra, label in [("# unit: unit-99\n", "heading unit duplicate"),
                         ("| unit | unit-99 |\n", "table unit duplicate"),
                         ("- [ ] new_asset: evil\n", "checkbox new_asset duplicate"),
                         ("new-asset: evil\n", "hyphenated new-asset duplicate"),
                         ("# result: FAILED\n", "heading result FAILED"),
                         ("| status | FAILED |\n", "table status FAILED"),
                         ("banana: yes\n", "extra banana key"),
                         ("the swap FAILED\n", "FAILED prose")]:
        open(fn, "w").write(_relink + extra)
        t(not note(fn, "I-1", _rkeys, **_rkw12)[0],
          f"r12: relink note {label} refused (ASSET-RELINK r12)")
    open(fn, "w").write(_relink.replace(
        "result: swapped old1 for new1 at the leaf",
        "result: not swapped, never done, no replacement made"))
    t(not note(fn, "I-1", _rkeys, **_rkw12)[0],
      "r12: relink note negated result refused (ASSET-RELINK r12)")
    inst = os.path.join(d, "inst.md")
    open(inst, "w").write("---\nlifecycle: FAILED\n---\nbody\n")
    t(frontmatter_lifecycle(inst) == (True, "FAILED"), "fix3: front-matter FAILED read exact (AUD-SFX-FIND r6)")
    open(inst, "w").write("---\nlifecycle:  FAILED\n---\n")
    t(frontmatter_lifecycle(inst) == (True, "FAILED"), "fix3: two-space lifecycle FAILED read exact (AUD-SFX-FIND r6)")
    open(inst, "w").write("---\nlifecycle: FAILEDXYZ\n---\n")
    t(frontmatter_lifecycle(inst) == (True, "FAILEDXYZ"), "fix3: FAILEDXYZ is not FAILED (AUD-SFX-FIND r6)")
    open(inst, "w").write("---\nlifecycle: SUBMITTED\n---\nquoted example:\nlifecycle: FAILED\n")
    t(not frontmatter_lifecycle(inst)[0],
      "r8: body lifecycle line beside front-matter SUBMITTED refused (AUD-SFX-FIND r8)")
    for extra, label in [("Lifecycle: FAILED\n", "capitalised Lifecycle FAILED"),
                         ("  lifecycle: FAILED\n", "indented lifecycle FAILED"),
                         ("# lifecycle: FAILED\n", "heading lifecycle FAILED")]:
        open(inst, "w").write("---\nlifecycle: SUBMITTED\n" + extra + "---\nbody\n")
        t(not frontmatter_lifecycle(inst)[0],
          f"r8: {label} beside front-matter SUBMITTED refused (AUD-SFX-FIND r8)")
    open(inst, "w").write("---\nlifecycle: SUBMITTED\n---\nbody text only\n")
    t(frontmatter_lifecycle(inst) == (True, "SUBMITTED"),
      "r8: sole exact lifecycle line still accepted (AUD-SFX-FIND r8)")
    open(inst, "w").write("---\nlifecycle: FAILED\nlifecycle: SUBMITTED\n---\n")
    t(not frontmatter_lifecycle(inst)[0], "fix3: duplicate lifecycle refused (AUD-SFX-FIND r6)")
    open(inst, "w").write("lifecycle: FAILED\n")
    t(not frontmatter_lifecycle(inst)[0], "fix3: no front matter refused (AUD-SFX-FIND r6)")
    # fix-3 IMG-GENERATE r8 plants
    t(not dims(png, 0, 0)[0], "fix-3: dims min 0x0 refused (IMG-GENERATE r8)")
    t(not dims(png, -5, 360)[0], "fix-3: dims negative min refused (IMG-GENERATE r8)")
    t(not content(png, 0)[0], "fix-3: content min-std 0 refused on flat image (IMG-GENERATE r8)")
    t(not content(png, -5)[0], "fix-3: content min-std -5 refused (IMG-GENERATE r8)")
    t(content(noise, 10)[0], "fix-3: honest content still accepted (IMG-GENERATE r8)")
    sn = os.path.join(d, "score.md")
    open(sn, "w").write("instance: I-1\nasset: A1\nresult: red barn generated ok\nscore: 7\n")
    t(not note(sn, "I-1", ["asset", "result", "score"], [("result", 3)],
               [("asset", "A1"), ("score", "7")], score_min=[("score", 8)])[0],
      "fix-3: note score 7 refused by --score-min (IMG-GENERATE r8)")
    open(sn, "w").write("instance: I-1\nasset: A1\nresult: red barn generated ok\nscore: banana\n")
    t(not note(sn, "I-1", ["asset", "result", "score"], [("result", 3)],
               [("asset", "A1"), ("score", "banana")], score_min=[("score", 8)])[0],
      "fix-3: note score banana refused by --score-min (IMG-GENERATE r8)")
    open(sn, "w").write("instance: I-1\nasset: A1\nresult: red barn generated ok\nscore: 9\n")
    t(note(sn, "I-1", ["asset", "result", "score"], [("result", 3)],
           [("asset", "A1"), ("score", "9")], score_min=[("score", 8)])[0],
      "fix-3: honest note score 9 accepted (IMG-GENERATE r8)")
    prov = os.path.join(d, "prov.yaml"); planf = os.path.join(d, "plan.json")
    open(planf, "w").write(json.dumps({"assets": [{"id": "r1", "cite": "p1.1",
        "medium": "image", "producer": "IMG-GENERATE", "content_words": "red barn"}]}))
    open(prov, "w").write("plan_row: r1\ncite: p1.1\ncontent_words: red barn\n")
    t(plan_row(prov, planf, "r1", "p1.1", "IMG-GENERATE")[0],
      "fix-3: plan-row honest content_words accepted (IMG-GENERATE r8)")
    open(prov, "w").write("plan_row: r1\ncite: p1.1\ncontent_words: banana\n")
    t(not plan_row(prov, planf, "r1", "p1.1", "IMG-GENERATE")[0],
      "fix-3: provenance content_words banana vs plan red barn refused (IMG-GENERATE r8)")
    open(prov, "w").write("plan_row: r1\ncite: p1.1\ncontent_words: red\n")
    t(not plan_row(prov, planf, "r1", "p1.1", "IMG-GENERATE")[0],
      "fix-3: provenance content_words subset refused (IMG-GENERATE r8)")
    open(planf, "w").write('{"assets": [], "assets": [{"id": "r1", "cite": "p1.1",'
        ' "medium": "image", "producer": "IMG-GENERATE", "content_words": "red barn"}]}')
    open(prov, "w").write("plan_row: r1\ncite: p1.1\ncontent_words: red barn\n")
    t(not plan_row(prov, planf, "r1", "p1.1", "IMG-GENERATE")[0],
      "fix-3: duplicate assets JSON key refused in plan-row (IMG-GENERATE r8)")
    open(planf, "w").write('{"assets": [{"id": "banana", "id": "r1", "cite": "p1.1",'
        ' "medium": "image", "producer": "IMG-GENERATE", "content_words": "red barn"}]}')
    t(not plan_row(prov, planf, "r1", "p1.1", "IMG-GENERATE")[0],
      "fix-3: duplicate id JSON key refused in plan-row (IMG-GENERATE r8)")
    # fix-2 IMG-GENERATE r9 plants
    open(planf, "w").write(json.dumps({"assets": [{"id": "r1", "cite": "p1.1",
        "medium": "image", "producer": "IMG-GENERATE", "content_words": "red barn"}]}))
    open(prov, "w").write("plan_row: r1\ncite: p1.1\ncontent_words: red barn\n")
    psha = hashlib.sha256(open(planf, "rb").read()).hexdigest()
    t(plan_row(prov, planf, "r1", "p1.1", "IMG-GENERATE",
               content_words="red barn", plan_sha=psha)[0],
      "fix-2: plan-row honest plan_sha accepted (IMG-GENERATE r9)")
    open(planf, "a").write("\n")
    t(not plan_row(prov, planf, "r1", "p1.1", "IMG-GENERATE",
                   content_words="red barn", plan_sha=psha)[0],
      "fix-2: plan edited after mint refused by plan_sha (IMG-GENERATE r9)")
    stable = os.path.join(d, "stable.txt")
    open(stable, "w").write("flat comic panel of {content_words}, bold outlines")
    open(prov, "w").write("prompt: flat comic panel of red barn, bold outlines\n"
                          "content_words: red barn\nmodel: m1\nseed_or_id: 7\n"
                          "plan_row: r1\ncite: p1.1\nbanana: yes\n")
    hard = ["banana", "prompt", "model", "seed_or_id", "plan_row", "cite"]
    t(prompt_derived(prov, stable, "red barn")[0],
      "fix-2: prompt derived from stable prompt accepted (IMG-GENERATE r9)")
    t(provenance(prov, hard)[0],
      "fix-2: provenance hard keys accepted (IMG-GENERATE r9)")
    open(prov, "w").write("prompt: photorealistic cinematic red barn at night oil painting\n"
                          "content_words: red barn\nbanana: yes\n")
    t(not prompt_derived(prov, stable, "red barn")[0],
      "fix-2: oil-painting prompt vs flat comic stable refused (IMG-GENERATE r9)")
    t(not provenance(prov, hard)[0],
      "fix-2: provenance_keys banana without model/seed refused by hard keys (IMG-GENERATE r9)")
    open(prov, "w").write("prompt: flat comic panel of red barn, bold outlines\n"
                          "content_words: red barn\nmodel: m1\nModel: m2\n"
                          "seed_or_id: 7\nplan_row: r1\ncite: p1.1\n")
    t(not provenance(prov, hard[1:])[0],
      "fix-2: capitalised duplicate Model provenance key refused (IMG-GENERATE r9)")
    open(prov, "w").write("prompt: flat comic panel of red barn, bold outlines\n"
                          "  Prompt: other\ncontent_words: red barn\nmodel: m1\n"
                          "seed_or_id: 7\nplan_row: r1\ncite: p1.1\n")
    t(not prompt_derived(prov, stable, "red barn")[0],
      "fix-2: indented duplicate Prompt key refused (IMG-GENERATE r9)")
    frame = os.path.join(d, "frame.png"); portrait = os.path.join(d, "portrait.png")
    transp = os.path.join(d, "transp.png"); alpha25 = os.path.join(d, "alpha25.png")
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                    "gradients=s=800x600:c0=red:c1=blue:c2=green:c3=yellow",
                    "-frames:v", "1", frame], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                    "gradients=s=800x1200:c0=red:c1=blue:c2=green:c3=yellow",
                    "-frames:v", "1", portrait], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-i", frame, "-vf",
                    "format=rgba,colorchannelmixer=aa=0", "-frames:v", "1", transp],
                   check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-i", frame, "-vf",
                    "format=rgba,colorchannelmixer=aa=0.098", "-frames:v", "1", alpha25],
                   check=True)
    t(dims(frame, 800, 600, frame_aspect=True)[0],
      "fix-2: honest 800x600 frame aspect accepted (IMG-GENERATE r9)")
    t(not dims(portrait, 800, 600, frame_aspect=True)[0],
      "fix-2: portrait 800x1200 vs 800x600 frame refused (IMG-GENERATE r9)")
    t(content(frame, 5, require_opaque=True)[0],
      "fix-2: opaque textured still accepted (IMG-GENERATE r9)")
    t(not content(transp, 5, require_opaque=True)[0],
      "fix-2: fully transparent textured still refused (IMG-GENERATE r9)")
    t(not content(alpha25, 5, require_opaque=True)[0],
      "fix-2: alpha-25 textured still refused (IMG-GENERATE r9)")
    rotjpg = os.path.join(d, "rot.jpg")
    subprocess.run(["ffmpeg", "-v", "error", "-i", frame, "-frames:v", "1", rotjpg],
                   check=True)
    jpg = open(rotjpg, "rb").read()
    import struct as _st
    tiff = (b"MM\x00*\x00\x00\x00\x08\x00\x01\x01\x12\x00\x03\x00\x00\x00\x01"
            b"\x00\x06\x00\x00\x00\x00\x00\x00")
    app1 = b"\xff\xe1" + _st.pack(">H", len(tiff) + 8) + b"Exif\x00\x00" + tiff
    open(rotjpg, "wb").write(jpg[:2] + app1 + jpg[2:])
    t(not dims(rotjpg, 800, 600, frame_aspect=True)[0],
      "fix-2: EXIF-rotated jpeg displaying 600x800 refused (IMG-GENERATE r9)")
    open(sn, "w").write("instance: I-1\nasset: A1\nresult: FAILED nothing generated at all\nscore: 9\n")
    t(not note(sn, "I-1", ["asset", "result", "score"], [("result", 3)],
               [("asset", "A1"), ("score", "9")], no_failed=True,
               score_min=[("score", 8)])[0],
      "fix-2: result FAILED refused by note --no-failed (IMG-GENERATE r9)")
    open(sn, "w").write("instance: I-1\nasset: A1\nresult: red barn generated ok\nscore: 9\n  Score: 7\n")
    t(not note(sn, "I-1", ["asset", "result", "score"], [("result", 3)],
               [("asset", "A1"), ("score", "9")], no_failed=True,
               score_min=[("score", 8)])[0],
      "fix-2: indented capitalised duplicate score refused (IMG-GENERATE r9)")
    # IMG-GENERATE r10 plants
    import binascii as _ba
    def _png_chunk(typ, data):
        return (_st.pack(">I", len(data)) + typ + data +
                _st.pack(">I", _ba.crc32(typ + data) & 0xffffffff))
    pngb = open(frame, "rb").read()
    exif_png = os.path.join(d, "exif.png")
    open(exif_png, "wb").write(pngb[:33] + _png_chunk(b"eXIf", tiff) + pngb[33:])
    t(not dims(exif_png, 800, 600, frame_aspect=True)[0],
      "r10: PNG eXIf orientation 6 displaying 600x800 refused (IMG-GENERATE r10)")
    phys_png = os.path.join(d, "phys.png")
    open(phys_png, "wb").write(pngb[:33] + _png_chunk(b"pHYs", _st.pack(">IIB", 2835, 11339, 1)) + pngb[33:])
    t(not dims(phys_png, 800, 600, frame_aspect=True)[0],
      "r10: PNG pHYs 2835:11339 non-square sample aspect refused (IMG-GENERATE r10)")
    sq_png = os.path.join(d, "sq.png")
    open(sq_png, "wb").write(pngb[:33] + _png_chunk(b"pHYs", _st.pack(">IIB", 2835, 2835, 1)) + pngb[33:])
    t(dims(sq_png, 800, 600, frame_aspect=True)[0],
      "r10: PNG square pHYs accepted (IMG-GENERATE r10)")
    webp = os.path.join(d, "rot.webp")
    subprocess.run(["ffmpeg", "-v", "error", "-i", frame, "-frames:v", "1", webp], check=True)
    wb = open(webp, "rb").read()
    exif_chunk = b"EXIF" + _st.pack("<I", len(tiff)) + tiff + (b"\x00" if len(tiff) % 2 else b"")
    wb2 = wb[:4] + _st.pack("<I", len(wb) - 8 + len(exif_chunk)) + wb[8:] + exif_chunk
    open(webp, "wb").write(wb2)
    t(not dims(webp, 800, 600, frame_aspect=True)[0],
      "r10: WebP EXIF orientation 6 displaying 600x800 refused (IMG-GENERATE r10)")
    honest_note = "instance: I-1\nasset: A1\nresult: red barn generated ok\nscore: 9\n"
    _nkw = dict(words=[("result", 3)], equal=[("asset", "A1"), ("score", "9")],
                no_failed=True, score_min=[("score", 8)])
    for extra, label in [("## Score: 7\n", "heading score"), ("| score | 7 |\n", "table score"),
                         ("- [ ] score: 7\n", "checkbox score"), ("review-score: 7\n", "hyphenated review-score"),
                         ("{score: 7, result: FAILED}\n", "flow-mapping score/result"),
                         ("## Result: FAILED\n", "heading result FAILED"),
                         ("| result | FAILED |\n", "table result FAILED"),
                         ("- [ ] result: FAILED\n", "checkbox result FAILED"),
                         ("verdict: FAILED\n", "verdict FAILED"), ("lifecycle: FAILED\n", "lifecycle FAILED")]:
        open(sn, "w").write(honest_note + extra)
        t(not note(sn, "I-1", ["asset", "result", "score"], **_nkw)[0],
          f"r10: note {label} beside honest lines refused (IMG-GENERATE r10)")
    for res in ("image not generated at all", "no image generated yet today"):
        open(sn, "w").write(f"instance: I-1\nasset: A1\nresult: {res}\nscore: 9\n")
        t(not note(sn, "I-1", ["asset", "result", "score"], **_nkw)[0],
          f"r10: negated result {res!r} refused (IMG-GENERATE r10)")
    honest_prov = ("prompt: flat comic panel of red barn, bold outlines\ncontent_words: red barn\n"
                   "model: m1\nseed_or_id: 7\nplan_row: r1\ncite: p1.1\n")
    for extra, label in [("## Model: other\n", "heading model"), ("| model | other |\n", "table model"),
                         ("- [ ] model: other\n", "checkbox model"), ("seed-or-id: 999\n", "hyphenated seed-or-id"),
                         ("{model: other, seed_or_id: 999}\n", "flow-mapping model/seed"),
                         ("verdict: FAILED\n", "verdict FAILED"), ("lifecycle: FAILED\n", "lifecycle FAILED")]:
        open(prov, "w").write(honest_prov + extra)
        t(not provenance(prov, hard[1:])[0],
          f"r10: provenance {label} beside honest lines refused (IMG-GENERATE r10)")
    open(prov, "w").write(honest_prov)
    ssha = hashlib.sha256(open(stable, "rb").read()).hexdigest()
    t(prompt_derived(prov, stable, "red barn", stable_sha=ssha)[0],
      "r10: stable prompt matching pinned stable_prompt_sha accepted (IMG-GENERATE r10)")
    maker = os.path.join(d, "maker-stable.txt")
    open(maker, "w").write("photorealistic cinematic oil painting of {content_words} at night")
    open(prov, "w").write("prompt: photorealistic cinematic oil painting of red barn at night\n"
                          "content_words: red barn\n")
    t(not prompt_derived(prov, maker, "red barn", stable_sha=ssha)[0],
      "r10: maker-authored stable prompt vs pinned sha refused (IMG-GENERATE r10)")
    t(not prompt_derived(prov, stable, "red barn", stable_sha=ssha[:12])[0],
      "r10: 12-char stable_prompt_sha prefix refused (IMG-GENERATE r10)")
    open(planf, "w").write(json.dumps({"assets": [{"id": "r1", "cite": "p1.1",
        "medium": "image", "producer": "IMG-GENERATE", "content_words": "red barn"}]}))
    psha = hashlib.sha256(open(planf, "rb").read()).hexdigest()
    open(prov, "w").write("plan_row: r1\ncite: p1.1\ncontent_words: red barn\nasset_id: r1\n")
    t(plan_row(prov, planf, "r1", "p1.1", "IMG-GENERATE", content_words="red barn",
               plan_sha=psha, asset_id="r1")[0],
      "r10: asset_id equal to plan row id accepted (IMG-GENERATE r10)")
    t(not plan_row(prov, planf, "r1", "p1.1", "IMG-GENERATE", content_words="red barn",
                   plan_sha=psha, asset_id="banana")[0],
      "r10: minted asset_id banana vs plan_row r1 refused (IMG-GENERATE r10)")
    open(prov, "w").write("plan_row: r1\ncite: p1.1\ncontent_words: red barn\nasset_id: banana\n")
    t(not plan_row(prov, planf, "r1", "p1.1", "IMG-GENERATE", content_words="red barn",
                   plan_sha=psha, asset_id="r1")[0],
      "r10: provenance asset_id banana vs plan row r1 refused (IMG-GENERATE r10)")
    # BL-LIGHT-CAMERA r9 plants: flow-mapping score/lens and
    # verdict/state/lifecycle FAILED beside honest bound lines.
    _blrec = os.path.join(d, "bl.yaml")
    _blhonest = "lens_mm: 35\ncamera: Cam\n"
    open(_blrec, "w").write(_blhonest)
    t(_dup_key(_blrec) is None and _forbidden_key(_blrec, ["score", "critique"]) is None,
      "r9: honest light record accepted (BL-LIGHT-CAMERA r9)")
    for extra, label in [("review: {score: 10}\n", "flow review {score}"),
                         ("{score: 10}\n", "top-level flow {score}"),
                         ("{lens_mm: 999}\n", "flow {lens_mm} duplicate"),
                         ("review: {lens_mm: 999}\n", "flow review {lens_mm} duplicate")]:
        open(_blrec, "w").write(_blhonest + extra)
        t(_dup_key(_blrec) is not None
          or _forbidden_key(_blrec, ["score", "critique"]) is not None,
          f"r9: {label} refused in record scan (BL-LIGHT-CAMERA r9)")
    _blnote = os.path.join(d, "bl-note.md")
    _bln = "instance: I-1\nasset: A1\nresult: lit scene done ok\nnext: ASSET-REGISTER\n"
    open(_blnote, "w").write(_bln)
    _blkw = dict(words=[("result", 3)], no_failed=True,
                 forbid=["score", "critique", "status"])
    t(note(_blnote, "I-1", ["asset", "result", "next"], **_blkw)[0],
      "r9: honest light submit note accepted (BL-LIGHT-CAMERA r9)")
    for extra, label in [("verdict: FAILED\n", "verdict FAILED"),
                         ("state: FAILED\n", "state FAILED"),
                         ("lifecycle: FAILED\n", "lifecycle FAILED"),
                         ("review: {score: 10}\n", "flow review {score} in note")]:
        open(_blnote, "w").write(_bln + extra)
        t(not note(_blnote, "I-1", ["asset", "result", "next"], **_blkw)[0],
          f"r9: note {label} refused (BL-LIGHT-CAMERA r9)")
    # BL-LIGHT-CAMERA r10 plants: decorated score/duplicate lens and
    # decorated status/result FAILED passed every record/note checker.
    for extra, label in [("review: {inner: {score: 10}}\n", "nested flow {inner:{score}}"),
                         ("| score | 10 |\n", "table score"),
                         ("[score](http://x): 10\n", "link score"),
                         ("_score_: 10\n", "underscore score"),
                         ("sc\u200bore: 10\n", "zero-width score"),
                         ("<b>score</b>: 10\n", "html score"),
                         ("~~score~~: 10\n", "strikethrough score"),
                         ("? score\n: 10\n", "explicit-question score"),
                         ("``score``: 10\n", "double-code-span score"),
                         ("| lens_mm | 999 |\n", "table lens_mm duplicate"),
                         ("[lens_mm](http://x): 999\n", "link lens_mm duplicate"),
                         ("_lens_mm_: 999\n", "underscore lens_mm duplicate"),
                         ("lens\u200b_mm: 999\n", "zero-width lens_mm duplicate"),
                         ("<b>lens_mm</b>: 999\n", "html lens_mm duplicate"),
                         ("? lens_mm\n: 999\n", "explicit-question lens_mm duplicate")]:
        open(_blrec, "w").write(_blhonest + extra)
        t(_dup_key(_blrec) is not None
          or _forbidden_key(_blrec, ["score", "critique"]) is not None,
          f"r10: {label} refused in record scan (BL-LIGHT-CAMERA r10)")
    for extra, label in [("| status | FAILED |\n", "table status FAILED"),
                         ("[status](http://x): FAILED\n", "link status FAILED"),
                         ("_status_: FAILED\n", "underscore status FAILED"),
                         ("sta\u200btus: FAILED\n", "zero-width status FAILED"),
                         ("<b>status</b>: FAILED\n", "html status FAILED"),
                         ("~~status~~: FAILED\n", "strikethrough status FAILED"),
                         ("? status\n: FAILED\n", "explicit-question status FAILED"),
                         ("``status``: FAILED\n", "double-code-span status FAILED"),
                         ("| score | 10 |\n", "table score in note"),
                         ("[result](http://x): FAILED\n", "link result FAILED"),
                         ("res\u200bult: FAILED\n", "zero-width result FAILED"),
                         ("<b>result</b>: FAILED\n", "html result FAILED")]:
        open(_blnote, "w").write(_bln + extra)
        t(not note(_blnote, "I-1", ["asset", "result", "next"], **_blkw)[0],
          f"r10: note {label} refused (BL-LIGHT-CAMERA r10)")
    selftest_fixd(t, d)
    selftest_counted_bind(t, d)
    selftest_adhoc_r9(t, d)
    # Ravi AUD-VOICE-TAKE r4: repeated --numeric / --pattern flags must all apply
    rv = os.path.join(d, "take.rec")
    open(rv, "w").write("lufs: -16\nlead_s: 3.0\nvoice: ravi\n")
    t(main(["record-values", rv, "--numeric", "lufs:-20:-12", "--numeric", "lead_s:0:0.5"]) != 0,
      "second --numeric applied: lead silence 3.0 s vs 0.5 s refused (AUD-VOICE-TAKE r4)")
    t(main(["record-values", rv, "--pattern", "voice=^ravi$", "--pattern", "lufs=^x$"]) != 0,
      "second --pattern applied and refused")
    open(rv, "w").write("lufs: -16\nlead_s: 0.2\nvoice: ravi\n")
    t(main(["record-values", rv, "--numeric", "lufs:-20:-12", "--numeric", "lead_s:0:0.5",
            "--pattern", "voice=^ravi$"]) == 0, "all repeated flags in bounds accepted")

    # objquest22: measured.pages recomputed, never claimed
    _pdf = os.path.join(d, "two.pdf")
    open(_pdf, "wb").write(b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n"
        b"2 0 obj<</Type/Pages/Kids[3 0 R 4 0 R]/Count 2>>endobj\n"
        b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]>>endobj\n"
        b"4 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]>>endobj\n%%EOF\n")
    t(pdf_pages(_pdf, 2)[0], "pdf-pages honest count accepted (objquest22)")
    t(not pdf_pages(_pdf, 16)[0], "pdf-pages claimed 16 vs real 2 refused (objquest22)")
    t(not pdf_pages(png, 1)[0], "pdf-pages non-PDF refused (objquest22)")
    t(not pdf_pages(os.path.join(d, "none.pdf"), 1)[0], "pdf-pages missing refused (objquest22)")
    print(f"selftest {ok}/{n}"); return 0 if ok == n else 3

def main(a):
    if not a: print(__doc__); return 2
    if a[0] == "--selftest": return selftest()
    # Noema AUD-SFX-FIND r3: a bound no standard supplied and no resolve filled
    # reached the checker as a literal <token>. Refuse it by name (exit 3),
    # never crash or silently pass.
    unfilled = [x for x in a if re.search(r"<[A-Za-z_][\w]*>", x)]
    if unfilled:
        print(f"REFUSED unfilled resolve token(s) {unfilled}: instance_fill did not supply a value")
        return 3
    cmd, f = a[0], (a[1] if len(a) > 1 else None)
    if cmd == "duration": r = duration(f, arg(a, "--min"), arg(a, "--max"))
    elif cmd == "dims": r = dims(f, arg(a, "--min-w", int), arg(a, "--min-h", int), "--exact" in a, "--frame-aspect" in a)
    elif cmd == "edit-record": r = edit_record(f, a[2], arg(a, "--source-dur"))
    elif cmd == "still-format": r = still_format(f)
    elif cmd == "pdf-pages": r = pdf_pages(f, arg(a, "--exact", int))
    elif cmd == "provenance" and "--require" in a:
        lic = arg(a, "--licences", str); fb = arg(a, "--forbid", str)
        r = provenance(f, arg(a, "--require", str).split(","), lic.split(",") if lic else None, arg(a, "--track", str), fb.split(",") if fb else None)
    elif cmd == "signal": r = signal(f, arg(a, "--min-db"))
    elif cmd == "leading-silence":
        r = leading_silence(f, arg(a, "--max-s"), arg(a, "--threshold-db") or -50.0, arg(a, "--relative-db"))
    elif cmd == "trailing-silence":
        r = trailing_silence(f, arg(a, "--max-s"), arg(a, "--threshold-db") or -50.0, arg(a, "--relative-db"))
    elif cmd == "internal-silence":
        r = internal_silence(f, arg(a, "--max-s"), arg(a, "--threshold-db") or -50.0, arg(a, "--relative-db"), arg(a, "--total-max-s"))
    elif cmd == "loudness": r = loudness(f, arg(a, "--lufs-min"), arg(a, "--lufs-max"), arg(a, "--tp-max"))
    elif cmd == "content": r = content(f, arg(a, "--min-std"), arg(a, "--samples", int) or 1, "--require-opaque" in a)
    elif cmd == "prompt-derived":
        r = prompt_derived(f, arg(a, "--stable", str), arg(a, "--content-words", str),
                           arg(a, "--stable-sha", str))
    elif cmd == "counted-bind":
        r = counted_bind(f, a[2], arg(a, "--standards", str), arg(a, "--overlay-record", str))
    elif cmd == "record-sha": r = record_sha(f, a[2], a[3])
    elif cmd == "ssim": r = ssim(f, a[2], arg(a, "--at") or 0.0, arg(a, "--min"))
    elif cmd == "motion": r = motion(f, arg(a, "--samples", int) or 8, arg(a, "--min-diff") or 2.0)
    elif cmd == "aspect": r = aspect(f, arg(a, "--w", int), arg(a, "--h", int))
    elif cmd == "record-values":
        num = []
        for spec in ",".join(arg_all(a, "--numeric")).split(","):
            if spec:
                k, lo, hi = spec.split(":")
                num.append((k, float(lo) if lo else None, float(hi) if hi else None))
        pat = [(s.split("=", 1)[0], s.split("=", 1)[1])
               for s in ";".join(arg_all(a, "--pattern")).split(";") if s]
        fb = arg(a, "--forbid", str)
        r = record_values(f, num, pat, fb.split(",") if fb else None)
    elif cmd == "record-sha-full":
        fb = arg(a, "--forbid", str)
        r = record_sha_full(f, a[2], a[3], fb.split(",") if fb else None)
    elif cmd == "frontmatter-lifecycle":
        ok, msg = frontmatter_lifecycle(f)
        print(msg if ok else "REFUSED " + msg); return 0 if ok else 3
    elif cmd == "record-eq":
        r = record_eq(f, [tuple(x.split("=", 1)) for x in (arg(a, "--equal", str) or "").split(";") if x])
    elif cmd == "min-words":
        r = min_words(f, [(x.split(":")[0], int(x.split(":")[1])) for x in (arg(a, "--words", str) or "").split(",") if x])
    elif cmd == "candidates": r = candidates(f, arg(a, "--min", int) or 3, arg(a, "--chosen-source", str), arg(a, "--chosen-source-from", str), "--no-chosen" in a)
    elif cmd == "frame-check": r = frame_check(f, a[2] if len(a) > 2 else None, arg(a, "--min-w", int), arg(a, "--min-h", int))
    elif cmd == "still-ext": r = still_ext(f)
    elif cmd == "audio-ext": r = audio_ext(f)
    elif cmd == "plan-row":
        r = plan_row(f, arg(a, "--plan", str), arg(a, "--row", str), arg(a, "--cite", str),
                     arg(a, "--producer", str), arg(a, "--medium", str) or "image",
                     arg(a, "--content-words", str), arg(a, "--plan-sha", str),
                     arg(a, "--asset-id", str))
    elif cmd == "provenance-strict":
        r = provenance_strict(f, arg(a, "--require", str).split(","), arg(a, "--licences", str).split(","))
    elif cmd == "edit-record-strict":
        r = edit_record_strict(f, a[2], arg(a, "--source", str), arg(a, "--source-dur"), arg(a, "--source-w", int), arg(a, "--source-h", int))
    elif cmd == "segment-match": r = segment_match(f, a[2], arg(a, "--record", str), arg(a, "--samples", int) or 4, arg(a, "--min"))
    elif cmd == "streams": r = streams(f, arg(a, "--video", int), arg(a, "--audio", int), arg(a, "--other", int))
    elif cmd == "render-record": r = render_record(f, a[2], arg(a, "--range", str), arg(a, "--fps"), arg(a, "--min-samples", int))
    elif cmd == "range-disjoint": r = range_disjoint(f, arg(a, "--dir", str))
    elif cmd == "blend-file": r = blend_file(f, arg(a, "--sha", str))
    elif cmd == "light-record": r = light_record(f)
    elif cmd == "blend-header": r = blend_header(f)
    elif cmd == "note":
        r = note(f, arg(a, "--instance", str), [k for k in (arg(a, "--require", str) or "").split(",") if k],
                 [(x.split(":")[0], int(x.split(":")[1])) for x in (arg(a, "--words", str) or "").split(",") if x],
                 [tuple(x.split("=", 1)) for x in (arg(a, "--equal", str) or "").split(";") if x],
                 arg(a, "--source-host-from", str), arg(a, "--fit-from", str), "--no-failed" in a,
                 [k for k in (arg(a, "--forbid", str) or "").split(",") if k],
                 [(x.split(":")[0], float(x.split(":")[1])) for x in (arg(a, "--score-min", str) or "").split(",") if x],
                 exact_keys="--exact-keys" in a)
    else: print(__doc__); return 2
    print(("OK " if r[0] else "REFUSED ") + r[1]); return 0 if r[0] else 3

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
