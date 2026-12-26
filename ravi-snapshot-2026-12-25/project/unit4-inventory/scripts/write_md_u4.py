"""Write unit4-inventory.md (inventory + checks + critique + change list for Unit 4 Ravi v1) and logs/inventory_summary.json."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
inv = json.load(open(ROOT / 'logs/inventory_u4.json')); P = json.load(open(ROOT / 'logs/pauses_u4.json'))
M = json.load(open(ROOT / 'logs/music_u4.json'))
rows = inv['rows']; ver = inv['verdicts']; cats = inv['cats']
OFF = 8249
def ft(f): s = (OFF + f - 1) / 30; return '%d:%05.2f' % (s // 60, s % 60)
def lt(f): s = (f - 1) / 30; return '%d:%05.2f' % (s // 60, s % 60)
KIND = {'B036': ('idea shift (grid builds)', 1.1, 1.5), 'B037': ('sentence', 0.7, 0.95), 'B038': ('idea shift (question next)', 1.1, 1.5),
        'B039': ('rhetorical question', 1.5, 1.7), 'B040': ('idea shift (question next)', 0.8, 1.5), 'B041': ('rhetorical question', 1.5, 1.7),
        'B042': ('sentence', 0.7, 0.95), 'B043': ('sentence (turn: "But")', 0.7, 0.95), 'B044': ('rhetorical question', 1.5, 1.7),
        'B045': ('idea shift', 1.1, 1.5), 'B046': ('sentence', 0.7, 0.95), 'B047': ('section shift (into the computer)', 1.1, 1.5)}
LAST = {'B036': 'tray.', 'B037': 'below.', 'B038': 'history.', 'B039': 'speed?', 'B040': 'too.', 'B041': 'way?', 'B042': 'cutter.',
        'B043': 'speed.', 'B044': 'up?', 'B045': 'changes.', 'B046': 'number.', 'B047': 'three.'}
PLAN = {'B036': ('keep: the speed grid builds in it (no still frames)', 0), 'B037': ('hold +10 f (still 303-321)', 10),
        'B038': ('keep: arrows move through it (no still frames)', 0), 'B039': ('trim -27 f (still 640-685)', -27),
        'B040': ('hold +8 f (still 754-780)', 8), 'B043': ('hold +9 f (still 1150-1168)', 9),
        'B044': ('trim -9 f (still 1273-1281) and pull F1280-1348 keys 8 f earlier', -17), 'B045': ('hold +17 f (still 1513-1519)', 17),
        'B047': ('hold +20 f (still 1783-1788)', 20)}
prow = []
for p in P[:-1]:
    k, lo, hi = KIND[p['id']]; g = p['gap_after']
    st = 'OK' if lo - 0.05 <= g <= hi + 0.1 else ('LONG' if g > hi else 'SHORT')
    f = int(p['speech_off'] * 30) + 1
    prow.append((p['id'], LAST[p['id']], lt(f), ft(f), k, '%.2f' % g, '%.1f-%.2f' % (lo, hi), st, PLAN.get(p['id'], ('keep', 0))[0]))
net = sum(v[1] for v in PLAN.values())
L = []; A = L.append
A('# Section Zero · Unit 4 · Visual Inventory (Cut 16)\n')
A('Unit 4 "The third number" · scene `opening/Picture-04.blend` · 1,908 frames (1:03.60) at 30 fps · Cut 16 film frames 8,250-10,157 · **film time = local time + 4:34.97**. When Unit 3 v2 lands (61 frames shorter) every Unit 4 film time moves 2.03 s earlier (local + 4:32.93).\n')
A('Steps 1-2 of the unit upgrade only (inventory, reasons and critique), done overnight on Dec 23, 2026 from Hadi\'s 04:47 instruction. Nothing was rebuilt or published. Each "Keep but adjust" row says whether it is applied overnight (it matches a choice Hadi already accepted on Units 1-3) or left as Hadi\'s call.\n')
A('## Summary\n')
A(f'- **{len(rows)} visual changes** (rows U4-01 to U4-{len(rows):02d}), grouped the same way as Units 2-3 (a parent with its pins, captions and copies is one row).')
A(f'- Method: read all 1,657 F-curves in the scene (100 animated groups on screen), and compared every Cut 16 film frame of Unit 4 with the one before. **Every animated interval and every one of the {inv["video_changed_frames"]} changed frames maps to a row: 0 unexplained.**')
A(f'- Verdicts: **Keep {ver.get("Keep",0)}, Keep but adjust {ver.get("Keep but adjust",0)}, Candidate to remove {ver.get("Candidate to remove",0)}.** Of the adjusts, **{inv["overnight"].get("Apply overnight",0)} apply overnight** and **1 is Hadi\'s call** (plus the two pending film-wide label decisions).')
A('- Counts by type: ' + ', '.join(f'{k} {v}' for k, v in sorted(cats.items(), key=lambda x: -x[1])) + '.')
A('- Entries and exits counted by script: 115 entries, 118 exits. Exits are shrinks of 6-34 frames (kit: 14); 39 one-frame exits are hidden hand-offs (already faded, off-screen or inside the CRT; checked on frames 20/21, 1781 and 1809/1810). The ten tray names leave and return by **fading** - the only fades.')
A('- Source of truth for reasons: the approved storyboard `unit-04-APPROVED-v7.pdf` (Hadi, 18 panels), the opening README and the scene keys; the Units 1-3 consistency audit for the photo and shutter items.\n')
A('**Completeness score: 92 / 100.**')
A('- + Every curve read; every frame change explained; every row has frames, local and film times, words and its Blender driver.')
A('- + Blink, overshoot and exit-drift scans run on every curve and proven again on the known Unit 2 v1 bugs (canoe card blink, brass reader drift both found).')
A('- + Music measured every 0.5 s across both joins on the separated bed; shutter position measured in the bed.')
A('- - Small parts (grid lines, pins, copies, material keys) are grouped into their parent row.')
A('- - Glow and dim timings come from curves; the on-screen colour was checked on contact sheets only.')
A('- - Label sizes estimated on two frames, not measured per tag.')
A('- - The flicker heuristic is confounded by motion; the Cut 15/16 kit flicker flags in Unit 4 (film 8951-8956 = local 702-707) are the planned photo flash.\n')
A('## Objective checks\n')
A('**Blink scan**: **0 hits in Unit 4** (objects, materials, parent chains). Proof the scan works, re-run tonight: on the Unit 2 v1 scene it finds the canoe card blink (B013 | Card canoe).\n')
A('**Overshoot scan**: 19 curve hits, none real: 2 readout digits ("3" at F241 115 %, "4" at F368 117 %) are pop-ins with a swell - **adjusted** (U4 rows for the digits); the "4" pulse at F445 is an emphasis pulse (kept, like Unit 3\'s EARLIER pulse); 10 arrow head/length curves F492-612 are baked geometry; the grid light passes are intended glows; the houseboat tag hit is its arc; the camera settles 0.9° past its end at F1848 during the dive; the CRT dot shrinks to a point before Unit 5 (intended).')
A('**Exit-drift scan**: proof - finds the brass reader drift on Unit 2 v1 (x 1.349 -> 1.518 at F2411-2421). In Unit 4 it flags only the ten tray names at F20-21, which are moved while already invisible (frames 20 and 21 identical on screen). **0 real hits.**')
A('**Frame-diff checks**: no black frames; the kit flicker flags in Unit 4 are the planned photo flash (local F702-707).')
A(f'**LANGUAGE MODELS sign**: in view F48-1849 and present in the published Cut 14/16 frames. Splicing is OK; seam-check against Unit 3 v2\'s last frame first.')
A('**Phone legibility**: name plaques ~16-18 px capitals, high contrast; readout digits ~14 px. Pending Hadi\'s label decisions; no change.\n')
A('## Music and sound (Cut 16, measured on the separated bed)\n')
for k in ('3-4', '4-5'):
    j = M[k]; A(f'- Join {k} at film {j["join_s"]:.2f} s: kit join_music **{j["kit"][1]}** - {j["kit"][2]}. Levels every 0.5 s: ' + ', '.join(f'{t:.1f} s {d:.0f} dB' for t, d in j['steps']) + '.')
A(f'- Inside Unit 4 the bed runs {M["unit_bed_db"]["min"]} to {M["unit_bed_db"]["max"]} dB (median {M["unit_bed_db"]["median"]}); the only step below -55 dB is at local 61.5 s, the hand-over to Unit 5\'s score.')
A('- **Shutter defect**: the shutter click is baked into the Unit 4 music file. With Cut 16\'s earlier score start it now sounds at **local F642** (burst +36 dB at F642-647), 69 frames before the flash (F711), in the still after "...a number for speed?". Fix (Hadi 04:50): a clean copy of the Unit 4 music without the shutter, plus the shutter as its own sound on the moved flash; no volume dip or patch. Depends on the clean-music search (clean-music/FOUND.md or NOT-FOUND.md, not written yet at 05:02).\n')
A('## Pauses (measured from the voice takes, -45 dB edges)\n')
A('| After beat | Last word | Local | Film | Pause type | Measured (s) | Target (s) | Result | Plan |'); A('|---|---|---|---|---|---|---|---|---|')
for r in prow: A('| ' + ' | '.join(r) + ' |')
A(f'\nNet change from the overnight plan: **{net:+d} frames** ({net/30:+.2f} s); Unit 4 becomes {1908+net} frames. Holds and trims sit on frames where the picture is completely still (except the B044 key pull), the voice moves as whole takes, the music is not cut. Inside-take pause "Where could its arrow go?" (0.66 s) is Hadi\'s call (below).\n')
A('## Stills longer than 2.5 s\n')
for a, b, s, n in [(794, 908, 3.83, 'question search - keep'), (1035, 1172, 4.6, 'add a glow on "close"'), (1186, 1281, 3.2, 'question; shortened by the pause trim')]:
    A(f'- F{a}-{b} ({s} s), local {lt(a)}, film {ft(a)}: {n}')
A('\n## Word sync (±1 frame rule)\n')
A('On or within 4 frames: speedboat lift lands on "it." (F247/248), houseboat ends on "below." (F302), grid light on "grid" (+4), dim on "Look", cutter on "This cutter", windows on "home.", fourth slot on "fourth" (+4), trial arrow on "Where".')
A('Off: readout third slot appears 13 f before "third"; photo flash on "Let\'s" not "keep" (-7 f); SIZE/HISTORY/SPEED highlights 26-34 f before their words; the houseboat lift starts 18 f before "Lift". All in the overnight list.\n')
A('## Exits and the neighbourhood check (incl. the Unit 3->4 join)\n')
A('- Unit 3 v1/v2 exits are all kit 14-frame shrinks. Unit 4 starts by **fading** ten of the same name tags 0.1 s after the join, then fades them back in at F564-623. Same asset, across a join, different exit: change to shrink out / grow back from a dot.')
A('- Other Unit 4 exits are shrinks of 6-34 frames (12, 15, 20, 22, 25, 32, 34). Harmonise every visible exit to the kit 14 f in the same render passes (the 34-f ones end on "three." F1768).\n')
A('## Change list for Unit 4 · Ravi v1 (J2) - one worker per change, render proof chosen case by case\n')
CH = [
 ('C1', 'Ten tray names: kit 14-f shrink out (F3-16) and grow back from a 3 % dot at their tips in the same four groups (F564-623); leaders draw on with them.', 'F3-21, 563-623 (camera moves F1-97: Cycles-speed frames)', 80),
 ('C2', 'Readout: third slot widens and "0" grows in place on "number," (F29); digits "3" and "4" grow in place without overshoot, landing on "above" (F239) and the top of the rise (F368).', 'F8-35, 234-247, 361-375', 55),
 ('C3', 'Exit lengths to kit 14 f: axis tags/ink, leaders, compass cap, clean-up F466-533, projections, cutter, underlines, corner marks, the 32-34-f grid exits (end on "three.").', 'F20-47, 75-92, 466-533, 561-628, 1280-1301, 1380-1515, 1710-1783', 300),
 ('C4', 'Photo moment on "keep": all photo keys +7 f, re-run exposure.py/verify_print.py, photo exit 14 f.', 'F684-800', 120),
 ('C5', 'Shutter: swap in the clean Unit 4 music (no shutter, same track, one untouched run) and add the shutter as its own sound on the new flash (~F718). Needs clean-music FOUND.md; otherwise ask Hadi.', 'audio only', 0),
 ('C6', 'Glow-up-and-back (~12 f) on the houseboat and cutter arrows on "close" (F1067), Units 1-2 glow mechanism.', 'F1060-1075', 16),
 ('C7', 'Register highlights land on "size" (F1374), "history" (F1426), "speed" (F1480); houseboat lift starts on "Lift" (F1454).', 'F1324-1515', 190),
 ('C8', f'Pauses: holds +10, +8, +9, +17, +20; trims -27 and -17 (incl. an 8-f key pull at F1280-1348); net {net:+d} f.', 'still frames (+ F1280-1348)', 70),
]
A('| # | Change | Frames | Frames to render |'); A('|---|---|---|---|')
for c in CH: A(f'| {c[0]} | {c[1]} | {c[2]} | {c[3]} |')
tot = sum(c[3] for c in CH)
A(f'\n**Render estimate: about {tot} changed frames** (several overlap). Camera-move frames F1-97 cost ~5 s each on this scene (~80 frames, ~7 min); the still-camera frames ~0.1-0.3 s each (~3 min). **Estimate 10-15 min of rendering** at 2 threads, plus seam check, assemble, QA. If the seam check finds the set changed since Cut 14, a full Unit 4 re-render is ~8-18 min (sign audit).\n')
A('## Hadi\'s calls (not applied overnight; shown in the delivery)\n')
A('1. **Question pause inside a take** - Unit 4, local 0:55.4 (film 5:30.4 in Cut 16). Words: "Where could its arrow go? There\'s no direction left in this room that\'s perpendicular to all three." On screen: an orange trial arrow appears at the houseboat\'s corner and swings, looking for a free direction. Now: 0.66 s between "go?" and "There\'s". Option A (recommended): split this one voice take in its silence and move the second half 28 frames later, giving the ~1.6 s you set for rhetorical questions; no words are cut, only silence added, the trial arrow keeps swinging through the gap. Option B: leave it - Units 1-3 have only ever moved whole takes.')
A('2. **Label size (16 vs 24 px) and boat-name style** - film-wide decisions already in front of Hadi from Unit 3; Unit 4\'s name plaques follow whatever he picks.\n')
A('## Inventory\n')
A('| ID | Category | What happens | Where | Frames | Local | Film | Dur (s) | Words spoken | Blender driver |'); A('|---|---|---|---|---|---|---|---|---|---|')
esc = lambda s: str(s).replace('|', '/').replace('\n', ' ')
for r in rows:
    A(f"| {r['ID']} | {esc(r['Category'])} | {esc(r['What'])} | {esc(r['Where'])} | {r['Start']}-{r['End']} | {r['LocalStart']}-{r['LocalEnd']} | {r['FilmStart']}-{r['FilmEnd']} | {r['Dur']} | {esc(r['Words'])} | {esc(r['Driver'])} |")
A('\n## Reasons and critique\n')
A('| ID | Local | Film | What | Reason | Source | Critique | Verdict | Overnight |'); A('|---|---|---|---|---|---|---|---|---|')
for r in rows:
    A(f"| {r['ID']} | {r['LocalStart']} | {r['FilmStart']} | {esc(r['What'])} | {esc(r['Reason'])} | {esc(r['Source'])} | {esc(r['Critique'])} | {r['Verdict']} | {r['Overnight'] or '-'} |")
(ROOT / 'unit4-inventory.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
json.dump(dict(rows=len(rows), verdicts=ver, cats=cats, overnight=inv['overnight'], score=92, blink_hits=0, overshoot_real=0, exit_drift_real=0,
               scan_validation=dict(u2v1_blink='B013 | Card canoe', u2v1_drift='B019 | Brass reader x 1.349->1.518 F2411-2421'),
               pauses=prow, net_frames=net, changes=CH, render_frames=tot, shutter_local_frame=642), open(ROOT / 'logs/inventory_summary.json', 'w'), indent=1)
print('md lines', len(L), 'net', net, 'render frames', tot)
