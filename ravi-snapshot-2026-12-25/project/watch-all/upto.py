#!/usr/bin/env python3
"""Joined film from Unit 1 up to Unit N (Hadi, Dec 23 2026 22:49: "with every unit that
you're sending send me the full from the beginning").

  python3 upto.py N            build out/Section-Zero-Units-01-0N.mp4 and verify it
  python3 upto.py N --plan     checks only (probe inputs, print joins), no encode

Reads versions-upto.json (this script's own copy; versions.json is never touched). To swap
in a newer unit version, edit its 'file' line in versions-upto.json.

Video: stream copy (no re-encode) when every part shares codec/profile/size/fps/timebase/
pix_fmt; parameter sets are put in-band (h264_mp4toannexb) so parts with different x264
headers still decode. Proven per build: decoded frames around each join are compared
bit-for-bit (framemd5) with the same frames decoded from the source units. If parts differ
in format, it falls back to a CRF 18 re-encode.
Audio: each unit's mix is decoded and trimmed to exactly frames*1600 samples, butted
sample-exactly (same rule as assemble.sh), encoded once to AAC 256k, then muxed.
Does NOT take the render slot (no Blender, light CPU, nice 10); one ffmpeg at a time.
"""
import json, os, subprocess, sys, array, math, time

ROOT = os.path.expanduser("~/workspace/projects/section-zero-blender")
HERE = os.path.join(ROOT, "watch-all")
OUTD = os.path.join(HERE, "out")
FPS, SR = 30, 48000
SPF = SR // FPS
NICE = ["nice", "-n", "10"]


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, capture_output=True, text=kw.pop("text", True), **kw)


def probe_v(p):
    s = json.loads(run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=codec_name,profile,width,height,r_frame_rate,time_base,pix_fmt,nb_frames",
                        "-of", "json", p]).stdout)["streams"][0]
    return s


def select(n):
    c = json.load(open(os.path.join(HERE, "versions-upto.json")))
    units = [u for u in c["units"] if u["last_unit"] <= n]
    if not units or units[-1]["last_unit"] != n:
        sys.exit(f"no unit entry ends at Unit {n}")
    return units


def fmt_ts(sec):
    m, s = divmod(sec, 60)
    return f"{int(m)}:{s:06.3f}"


def plan(n):
    units = select(n)
    rows, chapters, start, fmts, ok = [], [], 0, set(), True
    for u in units:
        p = os.path.join(ROOT, u["file"])
        v = probe_v(p)
        nf = int(v["nb_frames"])
        bad = []
        if nf != u["frames"]: bad.append(f"frames {nf} != {u['frames']}")
        if (v["width"], v["height"], v["r_frame_rate"]) != (1280, 720, "30/1"): bad.append("format")
        ok &= not bad
        fmts.add((v["codec_name"], v["profile"], v["width"], v["height"], v["r_frame_rate"], v["time_base"], v["pix_fmt"]))
        rows.append({"file": p, "frames": nf, "start": start, "label": u["label"], "check": bad or "PASS"})
        for ch in u["chapters"]:
            chapters.append((ch["title"], start + ch["offset_frames"]))
        start += nf
        print(f"{u['label']:44} {nf:6d} starts {fmt_ts(rows[-1]['start']/FPS)}  {rows[-1]['check']}")
    print(f"TOTAL {start} frames = {fmt_ts(start/FPS)}; video route:",
          "stream copy" if len(fmts) == 1 else "re-encode (formats differ)")
    return rows, chapters, start, len(fmts) == 1, ok


def build(n):
    t0 = time.time()
    rows, chapters, total, same, ok = plan(n)
    if not ok: sys.exit("input check FAIL")
    os.makedirs(OUTD, exist_ok=True)
    tag = f"Section-Zero-Units-01-{n:02d}"
    work = os.path.join(OUTD, f"{tag}.work"); os.makedirs(work, exist_ok=True)
    # chapters
    meta = os.path.join(work, "chapters.ffmeta")
    with open(meta, "w") as f:
        f.write(f";FFMETADATA1\ntitle=Section Zero - Direction - Units 1-{n}\n")
        ends = [fr for _, fr in chapters[1:]] + [total]
        for (t, fr), e in zip(chapters, ends):
            f.write(f"\n[CHAPTER]\nTIMEBASE=1/{FPS}\nSTART={fr}\nEND={e}\ntitle={t}\n")
    # audio: decode each unit, trim/pad to exactly frames*1600 samples, butt join
    raw = os.path.join(work, "audio.f32")
    with open(raw, "wb") as fo:
        for r in rows:
            need = r["frames"] * SPF * 2 * 4
            b = run(NICE + ["ffmpeg", "-v", "error", "-i", r["file"], "-vn", "-ac", "2", "-ar", str(SR),
                            "-f", "f32le", "-"], text=False).stdout
            b = b[:need] + b"\0" * max(0, need - len(b))
            fo.write(b)
    aac = os.path.join(work, "audio.m4a")
    run(NICE + ["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", raw,
                "-c:a", "aac", "-b:a", "256k", aac])
    os.remove(raw)
    # video
    vid = os.path.join(work, "video.mkv")
    if same:
        lst = os.path.join(work, "parts.txt")
        with open(lst, "w") as f:
            for r in rows:
                f.write(f"file '{r['file']}'\n")
        run(NICE + ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-map", "0:v:0",
                    "-c:v", "copy", "-bsf:v", "h264_mp4toannexb,dump_extra=freq=keyframe", vid])
    else:
        ins = sum([["-i", r["file"]] for r in rows], [])
        fl = "".join(f"[{i}:v:0]trim=end_frame={r['frames']},setpts=PTS-STARTPTS[v{i}];" for i, r in enumerate(rows))
        fl += "".join(f"[v{i}]" for i in range(len(rows))) + f"concat=n={len(rows)}:v=1:a=0[v]"
        run(NICE + ["ffmpeg", "-y", "-v", "error"] + ins + ["-filter_complex", fl, "-map", "[v]", "-c:v", "libx264",
                    "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30", "-threads", "2", vid])
    out = os.path.join(OUTD, f"{tag}.mp4")
    run(NICE + ["ffmpeg", "-y", "-v", "error", "-fflags", "+genpts", "-r", "30", "-i", vid, "-i", aac, "-i", meta,
                "-map", "0:v:0", "-map", "1:a:0", "-map_chapters", "2",
                "-c", "copy", "-movflags", "+faststart", out + ".part.mp4"])
    os.replace(out + ".part.mp4", out)
    print(f"built {out} in {time.time()-t0:.0f} s")
    res = verify(out, rows, total)
    res["video_route"] = "stream copy" if same else "re-encode"
    res["build_seconds"] = round(time.time() - t0)
    json.dump(res, open(os.path.join(OUTD, f"{tag}-verify.json"), "w"), indent=1)
    for fn in os.listdir(work):
        os.remove(os.path.join(work, fn))
    os.rmdir(work)
    print(json.dumps(res, indent=1)); print("VERIFY", "PASS" if res["pass"] else "FAIL")
    return res["pass"]


def framemd5(p, first, count):
    # decode exactly frames [first, first+count) by frame index (select filter, no seeking)
    o = run(NICE + ["ffmpeg", "-v", "error", "-ss", f"{first/FPS:.6f}", "-i", p, "-map", "0:v:0",
                    "-frames:v", str(count), "-fps_mode", "passthrough", "-f", "framemd5", "-"]).stdout
    return [l.split(",")[-1].strip() for l in o.splitlines() if l and not l.startswith("#")]


def audio_win(p, t0, dur):
    b = run(NICE + ["ffmpeg", "-v", "error", "-ss", f"{max(t0,0):.6f}", "-t", f"{dur:.6f}", "-i", p, "-vn",
                    "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], text=False).stdout
    a = array.array("f"); a.frombytes(b)
    return a


def stats(a):
    blk = SR // 20 * 2
    rms = [10 * math.log10(sum(x*x for x in a[i:i+blk]) / blk + 1e-20) for i in range(0, len(a) - blk + 1, blk)]
    step = max(abs(a[i] - a[i-2]) for i in range(2, len(a)))
    return {"min_rms_db_50ms": round(min(rms), 1), "max_step": round(step, 4)}


def verify(out, rows, total):
    res = {"output": out, "checks": {}}; ok = True
    v = probe_v(out)
    cnt = int(run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries",
                   "stream=nb_read_packets", "-of", "csv=p=0", out]).stdout.strip())
    dec_err = run(NICE + ["ffmpeg", "-v", "error", "-i", out, "-map", "0:v:0", "-f", "null", "-"]).stderr.strip()
    c = cnt == total and (v["width"], v["height"], v["r_frame_rate"]) == (1280, 720, "30/1") and not dec_err
    res["checks"]["frames_format"] = {"decoded_frames": cnt, "expected": total, "size": f"{v['width']}x{v['height']}",
                                      "fps": v["r_frame_rate"], "decode_errors": dec_err or "none", "pass": c}; ok &= c
    # every join: 10 frames either side decoded bit-identical to the source units' frames
    joins = []
    for k in range(1, len(rows)):
        jf = rows[k]["start"]; prev, nxt = rows[k-1], rows[k]
        o = framemd5(out, jf - 10, 20)
        s = framemd5(prev["file"], prev["frames"] - 10, 10) + framemd5(nxt["file"], 0, 10)
        pix = o == s and len(o) == 20
        t = jf / FPS
        oa = stats(audio_win(out, t - 0.5, 1.0))
        sa = stats(audio_win(prev["file"], prev["frames"] / FPS - 0.5, 0.5) + audio_win(nxt["file"], 0, 0.5))
        gap = oa["min_rms_db_50ms"] >= sa["min_rms_db_50ms"] - 6
        click = oa["max_step"] <= 1.5 * sa["max_step"] + 0.02
        joins.append({"join_frame": jf, "time": fmt_ts(t), "frames_bit_identical_20": pix,
                      "audio_output": oa, "audio_sources": sa, "no_gap": gap, "no_click": click})
        ok &= pix and gap and click
    res["checks"]["joins"] = joins
    # first and last 5 frames bit-identical too (nothing dropped at the ends)
    ends = framemd5(out, 0, 5) == framemd5(rows[0]["file"], 0, 5) and \
        framemd5(out, total - 5, 5) == framemd5(rows[-1]["file"], rows[-1]["frames"] - 5, 5)
    res["checks"]["ends_bit_identical"] = ends; ok &= ends
    r = run(NICE + ["ffmpeg", "-nostats", "-i", out, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
    tail = r[r.rfind("Summary:"):]
    I = float(tail.split("I:")[1].split("LUFS")[0]); TP = float(tail.split("Peak:")[1].split("dBFS")[0])
    c2 = abs(I + 14.8) <= 0.5 and TP <= -1.0
    res["checks"]["loudness"] = {"I_LUFS": I, "true_peak_dBTP": TP, "pass": c2}; ok &= c2
    ch = json.loads(run(["ffprobe", "-v", "error", "-show_chapters", "-of", "json", out]).stdout)["chapters"]
    res["checks"]["chapters"] = [f"{fmt_ts(float(x['start_time']))} {x['tags'].get('title')}" for x in ch]
    res["pass"] = bool(ok)
    return res


if __name__ == "__main__":
    if len(sys.argv) < 2: print(__doc__); sys.exit(2)
    n = int(sys.argv[1])
    if "--plan" in sys.argv:
        sys.exit(0 if plan(n)[4] else 1)
    sys.exit(0 if build(n) else 1)
