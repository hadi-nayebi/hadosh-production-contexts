#!/usr/bin/env python3
"""Watch-all film (Units 1-6) planner and verifier.

Modes
  --dry-run   ffprobe only: check every input in versions.json (frames, 1280x720, 30 fps,
              48 kHz stereo audio, audio length vs video), print the join table, write
              chapters.txt + chapters.ffmeta. No decoding.
  --plan      write out/plan.json (inputs, frame counts, join frames) for assemble.sh.
  --full      after assemble.sh: check the output (frame count = sum, format, loudness about
              -14.8 LUFS, true peak, and no audio gap or click at any join: samples +-0.5 s
              around each join, compared with the same window taken from the source units).
              One ffmpeg decode at a time.

Join rule: units are concatenated without re-timing. Each unit's own mixed audio already
carries its music join (1-2 continuous, 2->3 restart crossfade inside Unit 3's first second,
3->4 seamless, 4->5 restart crossfade inside Unit 5's first second, 5->6 seamless), so a
sample-exact butt join is correct; nothing is crossfaded here.
"""
import json, os, subprocess, sys, math

ROOT = os.path.expanduser("~/workspace/projects/section-zero-blender")
HERE = os.path.join(ROOT, "watch-all")
FPS = 30
SR = 48000
SPF = SR // FPS  # 1600 samples per frame


def cfg():
    with open(os.path.join(HERE, "versions.json")) as f:
        return json.load(f)


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                          "stream=index,codec_type,codec_name,width,height,r_frame_rate,nb_frames,sample_rate,channels,duration",
                          "-of", "json", path], capture_output=True, text=True, check=True).stdout
    return json.loads(out)["streams"]


def fmt_ts(sec):
    m, s = divmod(sec, 60)
    return f"{int(m)}:{s:06.3f}"


def dry_run(write=True):
    c = cfg()
    ok = True
    rows, chapters, start = [], [], 0
    for u in c["units"]:
        p = os.path.join(ROOT, u["file"])
        if not os.path.exists(p):
            print(f"FAIL missing {u['file']}"); ok = False; continue
        st = probe(p)
        v = [s for s in st if s["codec_type"] == "video"]
        a = [s for s in st if s["codec_type"] == "audio"]
        checks = []
        if len(v) != 1 or len(a) != 1:
            checks.append("stream count"); v = v or [{}]; a = a or [{}]
        v, a = v[0], a[0]
        n = int(v.get("nb_frames", 0))
        if n != u["frames"]: checks.append(f"frames {n} != {u['frames']}")
        if (v.get("width"), v.get("height")) != (1280, 720): checks.append(f"size {v.get('width')}x{v.get('height')}")
        if v.get("r_frame_rate") != "30/1": checks.append(f"fps {v.get('r_frame_rate')}")
        if a.get("sample_rate") != "48000" or a.get("channels") != 2: checks.append(f"audio {a.get('sample_rate')}/{a.get('channels')}")
        vd, ad = float(v.get("duration", 0)), float(a.get("duration", 0))
        if abs(ad - n / FPS) > 0.05: checks.append(f"audio {ad:.3f}s vs video {n/FPS:.3f}s")
        status = "PASS" if not checks else "FAIL " + "; ".join(checks)
        ok &= not checks
        rows.append((u["label"], u["file"], n, start, status))
        for ch in u["chapters"]:
            chapters.append((ch["title"], start + ch["offset_frames"]))
        start += n
    total = start
    print(f"{'unit':48} {'frames':>6} {'starts at':>11}  check")
    for lab, f, n, s, st in rows:
        print(f"{lab:48} {n:6d} {fmt_ts(s/FPS):>11}  {st}")
    print(f"TOTAL frames {total} = {fmt_ts(total/FPS)}  ({total/FPS:.3f} s)")
    print("Joins (film frame / time): " + ", ".join(f"{r[0].split(' (')[0]} @ {r[3]} ({fmt_ts(r[3]/FPS)})" for r in rows[1:]))
    if write:
        with open(os.path.join(HERE, "chapters.txt"), "w") as f:
            for t, fr in chapters:
                f.write(f"{fmt_ts(fr/FPS)}  {t}\n")
        with open(os.path.join(HERE, "chapters.ffmeta"), "w") as f:
            f.write(";FFMETADATA1\ntitle=Section Zero - Direction - Units 1-6 (watch-all)\n")
            ends = [fr for _, fr in chapters[1:]] + [total]
            for (t, fr), e in zip(chapters, ends):
                f.write(f"\n[CHAPTER]\nTIMEBASE=1/{FPS}\nSTART={fr}\nEND={e}\ntitle={t}\n")
        plan = {"inputs": [os.path.join(ROOT, r[1]) for r in rows], "frames": [r[2] for r in rows],
                "join_frames": [r[3] for r in rows[1:]], "total_frames": total,
                "output": os.path.join(ROOT, c["output"]), "crf": c.get("crf", 18)}
        os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
        with open(os.path.join(HERE, "out", "plan.json"), "w") as f:
            json.dump(plan, f, indent=1)
    print("DRY-RUN", "PASS" if ok else "FAIL")
    return ok


def ffmpeg_args():
    """Print the ffmpeg input + filter args for assemble.sh (one per line)."""
    dry_run(write=True)
    with open(os.path.join(HERE, "out", "plan.json")) as f:
        plan = json.load(f)
    parts, labels = [], []
    for i, n in enumerate(plan["frames"]):
        parts.append(f"[{i}:v:0]trim=end_frame={n},setpts=PTS-STARTPTS[v{i}]")
        # sample-exact audio: exactly n*1600 samples per unit, no re-timing
        parts.append(f"[{i}:a:0]aresample={SR},apad,atrim=end_sample={n*SPF},asetpts=N/SR/TB[a{i}]")
        labels.append(f"[v{i}][a{i}]")
    parts.append("".join(labels) + f"concat=n={len(plan['frames'])}:v=1:a=1[v][a]")
    with open(os.path.join(HERE, "out", "filter.txt"), "w") as f:
        f.write(";\n".join(parts))


def decode_window(path, t0, dur):
    """Return mono-max float samples (list of (L,R)) for a window, via one ffmpeg call."""
    out = subprocess.run(["nice", "-n", "10", "ffmpeg", "-v", "error", "-ss", f"{max(t0,0):.6f}", "-t", f"{dur:.6f}",
                          "-i", path, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    import array
    a = array.array("f"); a.frombytes(out)
    return list(zip(a[0::2], a[1::2]))


def window_stats(s):
    if not s: return None
    rms_blocks, step = [], 0.0
    blk = SR // 20  # 50 ms
    for i in range(0, len(s) - blk + 1, blk):
        b = s[i:i+blk]
        e = sum(l*l + r*r for l, r in b) / (2*len(b))
        rms_blocks.append(10*math.log10(e + 1e-20))
    for i in range(1, len(s)):
        step = max(step, abs(s[i][0]-s[i-1][0]), abs(s[i][1]-s[i-1][1]))
    return {"min_rms_db_50ms": round(min(rms_blocks), 1), "max_rms_db_50ms": round(max(rms_blocks), 1), "max_step": round(step, 4)}


def full():
    with open(os.path.join(HERE, "out", "plan.json")) as f:
        plan = json.load(f)
    out = plan["output"]; res = {"checks": {}}; ok = True
    st = probe(out)
    v = [s for s in st if s["codec_type"] == "video"][0]
    cnt = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries",
                          "stream=nb_read_packets", "-of", "csv=p=0", out], capture_output=True, text=True).stdout.strip()
    n = int(cnt or 0)
    c1 = n == plan["total_frames"] and (v["width"], v["height"]) == (1280, 720) and v["r_frame_rate"] == "30/1"
    res["checks"]["frames_format"] = {"frames": n, "expected": plan["total_frames"], "pass": c1}; ok &= c1
    # loudness: one decode of the whole output
    r = subprocess.run(["nice", "-n", "10", "ffmpeg", "-nostats", "-i", out, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    tail = r[r.rfind("Summary:"):]
    I = float(tail.split("I:")[1].split("LUFS")[0]); TP = float(tail.split("Peak:")[1].split("dBFS")[0])
    c2 = abs(I - (-14.8)) <= 0.5 and TP <= -1.0
    res["checks"]["loudness"] = {"I_LUFS": I, "true_peak_dBTP": TP, "pass": c2}; ok &= c2
    # joins: +-0.5 s around each join in the output vs the same audio from the source units
    joins = []
    for k, jf in enumerate(plan["join_frames"]):
        t = jf / FPS
        o = window_stats(decode_window(out, t - 0.5, 1.0))
        prev, nxt = plan["inputs"][k], plan["inputs"][k+1]
        src = decode_window(prev, plan["frames"][k]/FPS - 0.5, 0.5) + decode_window(nxt, 0, 0.5)
        s = window_stats(src)
        # pass: no gap (no 50 ms block more than 6 dB quieter than the sources' own quietest block),
        # no click (largest sample step not more than 1.5x the sources' own largest step + 0.02)
        gap_ok = o["min_rms_db_50ms"] >= s["min_rms_db_50ms"] - 6
        click_ok = o["max_step"] <= 1.5 * s["max_step"] + 0.02
        joins.append({"join": k + 1, "frame": jf, "time": fmt_ts(t), "output": o, "sources": s,
                      "no_gap": gap_ok, "no_click": click_ok})
        ok &= gap_ok and click_ok
    res["checks"]["joins"] = joins
    res["pass"] = bool(ok)
    with open(os.path.join(HERE, "out", "verify-full.json"), "w") as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1)); print("FULL", "PASS" if ok else "FAIL")
    return ok


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--upto":  # joined-film input check (upto.py)
        os.execv(sys.executable, [sys.executable, os.path.join(HERE, "upto.py"), sys.argv[2], "--plan"])
    m = sys.argv[1] if len(sys.argv) > 1 else "--dry-run"
    if m == "--dry-run": sys.exit(0 if dry_run() else 1)
    if m == "--plan": ffmpeg_args(); sys.exit(0)
    if m == "--full": sys.exit(0 if full() else 1)
    print(__doc__); sys.exit(2)
