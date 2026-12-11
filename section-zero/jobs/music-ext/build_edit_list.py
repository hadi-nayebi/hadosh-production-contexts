#!/usr/bin/env python3
"""MUSIC-EXT: write the proposed top-level `music` JSON (edit list in bars) for the root scene.
Grid from grid.json (measure_music_grid.py). Every edit starts on the running downbeat grid: at_k = downbeat_s + K*bar_s,
K = cumulative bars, so each join is exactly the downbeat that ends the previous segment (validator rule).
Usage: python3 build_edit_list.py grid.json > music_proposed.json
"""
import json, sys
g = json.load(open(sys.argv[1])); bar, d0, beat = g['bar_s'], g['downbeat_s'], g['beat_s']
# (bars, xfade_beats, unit, why)
plan = [
 ([1, 64], None, 'U01-U04', 'Score from its first bar, played straight (no edit) through B001-B034: the old joins at 30.3, 72.9, 121.5, 169.5 and 191.6 s were sub-bar retimes copied from the cut; whole-bar rounding of each is 0 bars, so they disappear.'),
 ([61, 68], 0.5, 'U04', 'One 4-bar phrase repeat (bars 61-64 again; loop seam 0.79, best phrase seam in section C) replaces the off-grid 4.73-bar jump-back at 212.2 s, so the section change at bar 65 lands on the B035/B036 boundary (240.052 vs 240.145 s).'),
 ([53, 68], 1, 'U04', 'Extension: 16-bar loop back to bar 53 (seam 0.76) carries U04 (camera lift, computer entry) to the U05 boundary.'),
 ([1, 4], 2, 'U05', 'New cue for "inside the computer": the score restarts from its opening (sparse intro texture, bar self-similarity 0.83).'),
 ([1, 6], 1, 'U05', 'Intro ostinato extended in place (seam 0.99).'),
 ([1, 56], 1, 'U05-U06', 'Opening -> section B -> section C (bar 45 = the map section, first heard at B025) arrives at the U06 concept-map boundary (k=142).'),
 ([59, 64], 1, 'U06', 'Skip bars 57-58 (seam 0.44) so U06 ends on the phrase end (bar 64) at the U07 boundary.'),
 ([13, 35], 2, 'U07', 'New cue for the dictionary / text calculator: section B from its second phrase.'),
 ([30, 36], 1, 'U07', 'Fit to U07 length (seam 0.59); ends on a phrase end.'),
 ([1, 12], 2, 'U08', 'Return to the workshop: the opening material again (story payoff of the workshop motif).'),
 ([69, 74], 1, 'U08-end', "The score's own outro (bars 69-73) and decay (bar 74 at -42 dB, file ends 262.03 s) close the film; seam 0.42."),
]
K = 0; edits = []; rows = []
for i, (bars, xf, unit, why) in enumerate(plan):
    at = round(d0 + K * bar, 4)
    e = {'bars': bars, 'at': at}
    if i == 0: e['pre_s'] = d0
    else: e['xfade_beats'] = xf
    e['unit'] = unit; e['why'] = why
    edits.append(e)
    n = bars[1] - bars[0] + 1
    rows.append((i + 1, bars, round(at, 3), round(d0 + (K + n) * bar, 3), n, xf, unit))
    K += n
music = {
 'asset': 'workshop-score',
 'gain': '<<EXECUTE: 0.0485 x loudness-match factor, see AUD-M row 4>>',
 'grid': dict(bpm=g['bpm'], beats_per_bar=g['beats_per_bar'], beat_s=g['beat_s'], bar_s=g['bar_s'], downbeat_s=g['downbeat_s'],
              phrase_bars=g['phrase_bars'], sections_at_bars=g['sections_at_bars'],
              measured_by='tools/measure_music_grid.py (spectral-flux onsets, autocorrelation tempo, least-squares bar-line fit; 63 bars, offset IQR -10.0..+3.6 ms, drift -6.3 ms)'),
 'edits': edits,
 'fadeOut': {'at': round(d0 + 67 * bar, 4), 'dur': round(bar, 6), 'why': 'TEMPORARY: the built film ends at 240.145 s (B035). One-bar equal-power fade from the downbeat at 236.523 s (bar 64, second time) to the bar-65 downbeat at 240.052 s. Delete when the duration extends past 240.145 s.'},
 'duck': {'source': 'audio clips (all; shutter lies inside voice-b033-01)', 'depth_db': -6, 'attack_s': 0.04, 'preroll_s': 0.12, 'release_s': 0.6, 'hold_s': 1.0, 'rate_hz': 100},
 'why': "ONE continuous score (Hadi 13:55): one bar grid for the whole film, edits only on downbeats (phrase boundaries preferred), short equal-power crossfades, auto-duck computed by the player from the voice clips (no hand-typed duck keys), a new cue only at a unit boundary. Replaces the 7 score clips score-1..7."
}
print(json.dumps({'music': music, 'table': rows, 'end_bar_time': round(d0 + K * bar, 3)}, indent=1))
