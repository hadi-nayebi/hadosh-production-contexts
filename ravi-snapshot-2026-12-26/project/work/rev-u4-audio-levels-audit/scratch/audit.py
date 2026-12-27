#!/usr/bin/env python3
"""Unit 4 audio levels audit (read-only prep).

Rules: music one continuous run, only volume may change; voice sits
clearly above the bed; joins seamless; no clipping. GEN inputs are
exactly u4-v2-voice.wav + u4-v2-effects.wav (voice-placement audit)
plus clean-music/units/u4-clean-bed.wav (music audit). Reference is
locked Unit 3: u3-gen.wav mix = voice + shutter + u3-clean-bed, so
reference voice = mix - bed with the shutter span masked.
Measure sample-level: peak/headroom, clipped samples, RMS, DC offset,
channel balance, per-beat voice RMS vs music RMS in speech and pause
windows, silence/low stretches, predicted GEN mix (voice+effects+bed)
peak, join levels either side (3->4 contiguous, 4->5 restart) and the
sample step across each join. Census universe: every .wav recursive
under unit4-ravi-v2/work/audio, clean-music/units, unit3-build/audio;
exact rel-path roles judged, everything else named do-not-use/other.
  audit.py --known-bad  plants through classify()+measure()+judge()
  audit.py              live Unit 4 + locked Unit 3 reference, CSVs
"""
import csv, json, math, os, re, sys
from collections import Counter
import numpy as np
from scipy.io import wavfile

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
SR, SPF = 48000, 1600
CLIP = 0.999          # sample magnitude at/above = clipped
DC_MAX = 0.002        # |mean| above = DC offset defect
RATIO_MIN = 12.0      # dB voice over bed in speech, floor (ref ~20+)
HEADROOM_MIN = 0.5    # dB below full scale for any bed/mix peak
LOW_DB = -55.0        # music segment RMS floor (music audit line)

ROLES = {
    "unit4-ravi-v2/work/audio/u4-v2-voice.wav": "gen-voice",
    "unit4-ravi-v2/work/audio/u4-v2-effects.wav": "gen-effects",
    "clean-music/units/u4-clean-bed.wav": "gen-music",
    "clean-music/units/u3-clean-bed.wav": "ref-join-music",
    "clean-music/units/u5-clean-bed.wav": "join-music",
    "unit3-build/audio/u3-gen.wav": "ref-mix",
    "unit3-build/audio/u3-gen-music-bed.wav": "ref-music-copy",
}
LOOSE = re.compile(r"voice|music|bed|mix|effect|shutter|score|joined|slice",
                   re.I)


def classify(rel):
    if rel in ROLES:
        return ROLES[rel]
    if LOOSE.search(os.path.basename(rel)):
        return "do-not-use"
    return "other"


def load(path):
    sr, x = wavfile.read(path)
    if x.dtype == np.int32:
        x = x.astype(np.float64) / 2147483648.0
    elif x.dtype == np.int16:
        x = x.astype(np.float64) / 32768.0
    elif x.dtype == np.uint8:
        x = (x.astype(np.float64) - 128.0) / 128.0
    else:
        x = x.astype(np.float64)
    if x.ndim == 1:
        x = x[:, None]
    return sr, x


def db(v):
    return 20.0 * math.log10(v) if v > 0 else -999.0


def rms_db(x):
    return db(float(np.sqrt((x ** 2).mean()))) if len(x) else -999.0


def measure(x):
    """Level metrics for one bed (n, ch) float in [-1, 1]."""
    peak = float(np.abs(x).max()) if len(x) else 0.0
    return {
        "samples": len(x), "channels": x.shape[1],
        "peak": peak, "peak_db": db(peak),
        "headroom_db": -db(peak),
        "clipped": int((np.abs(x) >= CLIP).sum()),
        "rms_db": rms_db(x),
        "dc_max": float(np.abs(x.mean(axis=0)).max()) if len(x) else 0.0,
        "chan_rms_db": [rms_db(x[:, c]) for c in range(x.shape[1])],
        "finite": bool(np.isfinite(x).all()),
    }


def judge(m, ratio_min=None):
    """Verdict for one measured bed (+ optional speech ratio floor)."""
    vals = [m["peak"], m["rms_db"], m["dc_max"]]
    if not m["finite"] or not all(math.isfinite(v) for v in vals):
        return "NONFINITE"
    if m["clipped"] > 0:
        return "CLIPPED"
    if m["headroom_db"] < HEADROOM_MIN:
        return "NO-HEADROOM"
    if m["dc_max"] > DC_MAX:
        return "DC-OFFSET"
    if ratio_min is not None:
        if not math.isfinite(ratio_min):
            return "NONFINITE"
        if ratio_min < RATIO_MIN:
            return "BED-TOO-LOUD"
    return "PASS"


def speech_windows(voice_mono, takes, frames):
    """Per beat: (id, beat_f, speech (a,b) samples or None, next_f).
    RMS hop 10 ms, threshold 3% of max hop RMS (placement audit)."""
    hop = SR // 100
    n = len(voice_mono) // hop
    rms = np.sqrt((voice_mono[:n * hop].reshape(n, hop) ** 2).mean(axis=1))
    speech = rms > rms.max() * 0.03
    out = []
    for i, t in enumerate(takes):
        bf = t["v2_frame"] if "v2_frame" in t else t["new"]
        nf = (takes[i + 1]["v2_frame"] if "v2_frame" in takes[i + 1]
              else takes[i + 1]["new"]) if i + 1 < len(takes) else frames + 1
        a = int(round((bf - 1) / 30 * 100))
        b = int(round((nf - 1) / 30 * 100))
        idx = np.flatnonzero(speech[a:b])
        win = ((a + idx[0]) * hop, (a + idx[-1] + 1) * hop) if len(idx) else None
        out.append((t.get("id", os.path.basename(t.get("take", "?"))[:-4]),
                    bf, win, nf))
    return out


def beat_levels(voice, music, takes, frames):
    rows = []
    for bid, bf, win, nf in speech_windows(voice.mean(axis=1), takes, frames):
        if win is None:
            rows.append({"beat": bid, "beat_f": bf, "verdict": "NO-SPEECH"})
            continue
        a, b = win
        v_db, m_db = rms_db(voice[a:b]), rms_db(music[a:b])
        pa, pb = b, (nf - 1) * SPF
        rows.append({
            "beat": bid, "beat_f": bf,
            "speech_s": (b - a) / SR,
            "voice_rms_db": v_db, "music_rms_db": m_db,
            "ratio_db": v_db - m_db,
            "pause_s": max(pb - pa, 0) / SR,
            "pause_music_rms_db": rms_db(music[pa:pb]) if pb > pa else -999.0,
            "pause_voice_rms_db": rms_db(voice[pa:pb]) if pb > pa else -999.0,
            "verdict": "PASS" if v_db - m_db >= RATIO_MIN else "BED-TOO-LOUD",
        })
    return rows


def low_stretches(x, seg_s=0.5):
    """Runs of 0.5 s segments with RMS below LOW_DB (music dip/silence)."""
    seg = int(seg_s * SR)
    n = len(x) // seg
    rms = np.array([rms_db(x[i * seg:(i + 1) * seg]) for i in range(n)])
    low = rms < LOW_DB
    runs, s = [], None
    for i, v in enumerate(list(low) + [False]):
        if v and s is None:
            s = i
        elif not v and s is not None:
            runs.append((s * seg_s, i * seg_s))
            s = None
    return rms, runs


def join_levels(tail, head):
    """RMS either side + sample step across the join vs typical step."""
    def win(x, secs, from_end):
        k = int(secs * SR)
        return rms_db(x[-k:] if from_end else x[:k])
    step = float(np.abs(head[0] - tail[-1]).max())
    typ = float(np.median(np.abs(np.diff(tail[-SR:], axis=0)).max(axis=1)))
    return {"tail_0.5s_db": win(tail, 0.5, True),
            "head_0.5s_db": win(head, 0.5, False),
            "tail_0.1s_db": win(tail, 0.1, True),
            "head_0.1s_db": win(head, 0.1, False),
            "join_step": step, "typical_step": typ}


def census():
    rows = []
    for d in ("unit4-ravi-v2/work/audio", "clean-music/units",
              "unit3-build/audio"):
        for root, _, files in os.walk(os.path.join(PROJ, d)):
            for f in sorted(files):
                if f.lower().endswith(".wav"):
                    rel = os.path.relpath(os.path.join(root, f), PROJ)
                    rows.append((rel, classify(rel)))
    return sorted(rows)


def fmt(m):
    return ("samples %d peak %.4f peak_db %.2f headroom_db %.2f "
            "clipped %d rms_db %.2f dc_max %.6f chan_rms_db %s"
            % (m["samples"], m["peak"], m["peak_db"], m["headroom_db"],
               m["clipped"], m["rms_db"], m["dc_max"],
               " ".join("%.2f" % c for c in m["chan_rms_db"])))


def constants():
    print("constants clip %.3f dc_max %.3f ratio_min_db %.1f "
          "headroom_min_db %.1f low_db %.1f sr %d spf %d"
          % (CLIP, DC_MAX, RATIO_MIN, HEADROOM_MIN, LOW_DB, SR, SPF))


def known_bad():
    constants()
    rng = np.random.default_rng(7)
    t = np.arange(SR * 4) / SR
    voice = (0.5 * np.sin(2 * np.pi * 220 * t))[:, None] * np.ones((1, 2))
    bed = (0.02 * np.sin(2 * np.pi * 110 * t))[:, None] * np.ones((1, 2))
    takes = [{"id": "B001", "v2_frame": 1}]
    cases = []
    cases.append(("control", voice, bed, "PASS"))
    cases.append(("clipped-voice", np.clip(voice * 4, -1, 1), bed, "CLIPPED"))
    cases.append(("no-headroom", voice * 1.9, bed, "NO-HEADROOM"))
    cases.append(("bed-louder-than-voice", voice, bed * 40, "BED-TOO-LOUD"))
    cases.append(("dc-offset", voice + 0.05, bed, "DC-OFFSET"))
    bad = voice.copy(); bad[100, 0] = np.nan
    cases.append(("nan-voice", bad, bed, "NONFINITE"))
    ok = True
    for name, v, b, want in cases:
        rows = beat_levels(v, b, takes, 121)
        ratio = rows[0].get("ratio_db")
        got_v, got_b = judge(measure(v), ratio), judge(measure(b))
        got = got_v if got_v != "PASS" else got_b
        print("plant %-22s ratio_db %s verdict %s want %s"
              % (name, "%.2f" % ratio if ratio is not None else "none",
                 got, want))
        ok &= got == want
    for rel, want in [
            ("unit4-ravi-v2/work/audio/u4-v2-voice.wav", "gen-voice"),
            ("unit4-ravi-v2/work/audio/U4-V2-VOICE.wav", "do-not-use"),
            ("unit4-ravi-v2/work/audio/u4-v2-voice-effects.wav", "do-not-use"),
            ("unit4-ravi-v2/work/audio/u4-v2-mix.wav", "do-not-use"),
            ("clean-music/units/pre-rollout/u4-clean-bed.wav", "do-not-use"),
            ("clean-music/units/u4-clean-bed.wav.bak.wav", "do-not-use"),
            ("unit3-build/audio/units-01-03-joined.wav", "do-not-use")]:
        got = classify(rel)
        print("classify %-55s %s want %s" % (rel, got, want))
        ok &= got == want
    print("KNOWN-BAD", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def live():
    constants()
    meta = json.load(open(f"{PROJ}/unit4-ravi-v2/work/audio/u4-v2.json"))
    _, voice = load(f"{PROJ}/unit4-ravi-v2/work/audio/u4-v2-voice.wav")
    _, effects = load(f"{PROJ}/unit4-ravi-v2/work/audio/u4-v2-effects.wav")
    _, music = load(f"{PROJ}/clean-music/units/u4-clean-bed.wav")
    _, u3mix = load(f"{PROJ}/unit3-build/audio/u3-gen.wav")
    _, u3bed = load(f"{PROJ}/clean-music/units/u3-clean-bed.wav")
    _, u5bed = load(f"{PROJ}/clean-music/units/u5-clean-bed.wav")
    u3meta = json.load(open(f"{PROJ}/unit3-build/audio/u3-gen.json"))

    rows = beat_levels(voice, music, meta["takes"], meta["frames"])
    ratios = [r["ratio_db"] for r in rows if "ratio_db" in r]
    for r in rows:
        print("beat %(beat)s f%(beat_f)d speech_s %(speech_s).2f "
              "voice_rms_db %(voice_rms_db).2f music_rms_db "
              "%(music_rms_db).2f ratio_db %(ratio_db).2f pause_s "
              "%(pause_s).2f pause_music_rms_db %(pause_music_rms_db).2f "
              "pause_voice_rms_db %(pause_voice_rms_db).2f %(verdict)s" % r)
    print("beats %d verdicts %s ratio_db min %.2f median %.2f max %.2f"
          % (len(rows), dict(Counter(r["verdict"] for r in rows)),
             min(ratios), float(np.median(ratios)), max(ratios)))

    # reference: locked Unit 3 voice = mix - bed, shutter span masked
    u3voice = u3mix - u3bed
    for e in u3meta["effects"]:
        a = e["sample_offset"]
        u3voice[a:a + e["samples"]] = 0.0
    ref = beat_levels(u3voice, u3bed, u3meta["takes"], u3meta["frames"])
    rr = [r["ratio_db"] for r in ref if "ratio_db" in r]
    print("U3-REF beats %d verdicts %s ratio_db min %.2f median %.2f max %.2f"
          % (len(ref), dict(Counter(r["verdict"] for r in ref)),
             min(rr), float(np.median(rr)), max(rr)))
    print("U3-REF voice_rms_db median %.2f music_rms_db median %.2f"
          % (float(np.median([r["voice_rms_db"] for r in ref])),
             float(np.median([r["music_rms_db"] for r in ref]))))
    print("U4 voice_rms_db median %.2f music_rms_db median %.2f"
          % (float(np.median([r["voice_rms_db"] for r in rows])),
             float(np.median([r["music_rms_db"] for r in rows]))))
    for tag, rr_ in (("U4", rows), ("U3-REF", ref)):
        print("%s pause_music_rms_db median %.2f pause_voice_rms_db "
              "median %.2f voice_rms_db range %.2f..%.2f"
              % (tag,
                 float(np.median([r["pause_music_rms_db"] for r in rr_])),
                 float(np.median([r["pause_voice_rms_db"] for r in rr_])),
                 min(r["voice_rms_db"] for r in rr_),
                 max(r["voice_rms_db"] for r in rr_)))

    beds = {"gen-voice": voice, "gen-effects": effects,
            "gen-music": music, "gen-mix-predicted": voice + effects + music,
            "ref-mix": u3mix, "ref-music": u3bed, "join-u5-music": u5bed}
    for name, x in beds.items():
        m = measure(x)
        print("bed %-18s %s verdict %s" % (name, fmt(m), judge(m)))

    # effects segment level vs voice/music under it
    nz = np.flatnonzero(np.abs(effects).max(axis=1) > 0)
    a, b = nz[0], nz[-1] + 1
    print("effects segment samples %d..%d frames %.2f..%.2f rms_db %.2f "
          "voice_rms_db %.2f music_rms_db %.2f"
          % (a, b, a / SPF + 1, b / SPF + 1, rms_db(effects[a:b]),
             rms_db(voice[a:b]), rms_db(music[a:b])))

    for name, x in (("gen-music", music), ("ref-music", u3bed)):
        seg_rms, runs = low_stretches(x)
        print("%s segments %d seg_rms_db min %.2f median %.2f "
              "low_stretches %d %s"
              % (name, len(seg_rms), seg_rms.min(),
                 float(np.median(seg_rms)), len(runs), runs))
    # voice silence: longest below -60 dB hop run inside the unit
    hop = SR // 100
    mono = voice.mean(axis=1)
    n = len(mono) // hop
    hr = np.sqrt((mono[:n * hop].reshape(n, hop) ** 2).mean(axis=1))
    quiet = hr < 10 ** (-60 / 20)
    runs, s = [], None
    for i, v in enumerate(list(quiet) + [False]):
        if v and s is None:
            s = i
        elif not v and s is not None:
            runs.append(((i - s) / 100.0, s / 100.0))
            s = None
    runs.sort(reverse=True)
    print("voice quiet_hops %d of %d longest_quiet_s %.2f at_s %.2f "
          "quiet_runs %d" % (quiet.sum(), n, runs[0][0], runs[0][1],
                             len(runs)))

    for name, tail, head in (("join 3->4", u3bed, music),
                             ("join 4->5", music, u5bed)):
        j = join_levels(tail, head)
        print("%s tail_0.5s_db %.2f head_0.5s_db %.2f tail_0.1s_db %.2f "
              "head_0.1s_db %.2f join_step %.6f typical_step %.6f"
              % (name, j["tail_0.5s_db"], j["head_0.5s_db"],
                 j["tail_0.1s_db"], j["head_0.1s_db"],
                 j["join_step"], j["typical_step"]))
    # 4->5 crossfade head: 100 ms RMS profile of U5 first second
    prof = [rms_db(u5bed[i * 4800:(i + 1) * 4800]) for i in range(10)]
    print("u5 head 100ms rms_db profile %s min %.2f"
          % (" ".join("%.2f" % p for p in prof), min(prof)))
    prof4 = [rms_db(music[i * 4800:(i + 1) * 4800]) for i in range(10)]
    print("u4 head 100ms rms_db profile %s min %.2f"
          % (" ".join("%.2f" % p for p in prof4), min(prof4)))

    cen = census()
    judged = [c for c in cen if c[1] in ROLES.values()]
    for rel, role in cen:
        print("file %s %s" % (rel, role))
    print("census files source_count %d judged_count %d "
          "named_unjudged_count %d roles %s"
          % (len(cen), len(judged), len(cen) - len(judged),
             dict(Counter(r for _, r in cen))))
    with open(os.path.join(OUT, "levels.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    with open(os.path.join(OUT, "files.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["rel_path", "role"]); w.writerows(cen)
    return 0


if __name__ == "__main__":
    sys.exit(known_bad() if "--known-bad" in sys.argv else live())
