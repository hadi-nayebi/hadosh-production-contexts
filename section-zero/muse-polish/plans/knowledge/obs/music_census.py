#!/usr/bin/env python3
"""Music-under-narration census for the Section Zero learning loop (topic 7).
Reads only the live JSON (pipeline/wt/system/scenes/section-zero-b001-035.final.json
+ the b001-040 fragments for voice-clip gains). No renders, no audio files.
Usage: python3 plans/knowledge/obs/music_census.py
"""
import glob, json, math, os

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
ROOT = os.path.join(BASE, "pipeline/wt/system/scenes/section-zero-b001-035.final.json")
FRAG = os.path.join(BASE, "pipeline/wt/system/scenes/section-zero")

def db(linear):
    return 20 * math.log10(linear) if linear > 0 else float("-inf")

def main():
    d = json.load(open(ROOT))
    m = d["music"]
    grid = m["grid"]
    print(f"score asset: {m['asset']}  gain: {m['gain']} (linear) = {db(m['gain']):.1f} dB")
    print(f"grid: {grid['bpm']} BPM, {grid['beats_per_bar']}/bar, bar {grid['bar_s']:.4f} s, "
          f"downbeat {grid['downbeat_s']} s, phrase {grid['phrase_bars']} bars, "
          f"sections at bars {grid['sections_at_bars']}")
    print(f"grid measured by: {grid['measured_by']}")
    # voice clip gains across live fragments
    vgains = []
    for f in sorted(glob.glob(os.path.join(FRAG, "b0*.json"))):
        fd = json.load(open(f))
        for run in fd.get("audio_runs", {}).values():
            for clip in run:
                if str(clip.get("id", "")).startswith("voice-") and clip.get("gain"):
                    vgains.append(clip["gain"])
    if vgains:
        lo, hi = min(vgains), max(vgains)
        print(f"voice clips: n={len(vgains)} gain linear {lo:.3f}..{hi:.3f} "
              f"({db(lo):.1f}..{db(hi):.1f} dB)")
        mid = sorted(vgains)[len(vgains) // 2]
        print(f"voice-vs-music static gap (median voice gain): "
              f"{db(mid) - db(m['gain']):.1f} dB")
    duck = m["duck"]
    print(f"duck: depth {duck['depth_db']} dB, attack {duck['attack_s']*1000:.0f} ms, "
          f"preroll {duck['preroll_s']*1000:.0f} ms, release {duck['release_s']*1000:.0f} ms, "
          f"hold {duck['hold_s']} s, rate {duck['rate_hz']} Hz")
    if vgains:
        print(f"ducked gap under speech (static gap + depth): "
              f"{db(mid) - db(m['gain']) + abs(duck['depth_db']):.1f} dB")
    # edits on bar lines?
    bar = grid["bar_s"]; down = grid["downbeat_s"]
    print(f"edits: n={len(m['edits'])}")
    for e in m["edits"]:
        at = e["at"]
        bars_from_down = (at - down) / bar
        on_bar = abs(bars_from_down - round(bars_from_down)) < 0.01
        print(f"  bars {e['bars']} at film {at:.4f} s = bar {bars_from_down:.2f} "
              f"({'ON bar line' if on_bar else 'OFF bar line'}) "
              f"xfade {e.get('xfade_beats', 0)} beat(s) seam {e.get('seam', '-')}")
    master = d.get("master", {})
    t = master.get("target", {})
    print(f"master: target {t.get('integrated_lufs')} LUFS integrated, "
          f"TP <= {t.get('true_peak_dbtp')} dBTP ({t.get('standard')}); "
          f"gain_db {master.get('gain_db')}, limiter ceiling "
          f"{master.get('limiter', {}).get('ceiling_db')} dB, "
          f"attack {master.get('limiter', {}).get('attack_ms')} ms, "
          f"release {master.get('limiter', {}).get('release_ms')} ms, "
          f"{master.get('limiter', {}).get('oversample')}x oversample")
    print(f"score end: {m['generated']['end_s']} s, closing downbeat "
          f"{m['generated']['closing_downbeat_s']} s")

if __name__ == "__main__":
    main()
