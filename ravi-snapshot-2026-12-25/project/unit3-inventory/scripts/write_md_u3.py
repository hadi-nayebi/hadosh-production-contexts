"""Write unit3-inventory.md (inventory + checks + critique + v1 change list) and logs/inventory_summary.json."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
OUT = Path.home() / 'workspace/your_files/section-zero-unit-3-visual-inventory'
inv = json.load(open(ROOT / 'logs/inventory_u3.json'))
P = json.load(open(ROOT / 'logs/pauses_u3.json'))
rows = inv['rows']; ver = inv['verdicts']; cats = inv['cats']
def ft(f): s = 4104 / 30 + (f - 1) / 30; return '%d:%05.2f' % (s // 60, s % 60)
def lt(f): s = (f - 1) / 30; return '%d:%05.2f' % (s // 60, s % 60)

# pause classification (by hand from the words; targets from kit/timing.py)
KIND = {'B021': ('idea shift', 1.1, 1.5), 'B022': ('rhetorical question', 1.5, 1.7), 'B023': ('idea shift', 1.1, 1.5),
        'B024': ('rhetorical question', 1.5, 1.7), 'B025': ('idea shift', 1.1, 1.5), 'B026': ('idea shift (camera rises)', 1.1, 1.5),
        'B027': ('idea shift', 1.1, 1.5), 'B028': ('rhetorical question', 1.5, 1.7), 'B029': ('idea shift', 1.1, 1.5),
        'B030': ('sentence', 0.7, 0.95), 'B031': ('sentence (words arrive)', 0.7, 0.95), 'B032': ('idea shift', 1.1, 1.5),
        'B033': ('question (search)', 1.5, 1.7), 'B034': ('rhetorical question', 1.5, 1.7), 'B035': ('idea shift', 1.1, 1.5),
        'B035.1': ('rhetorical question', 1.5, 1.7)}
LAST = {'B021': 'plane.', 'B022': 'history?', 'B023': 'designs.', 'B024': 'go?', 'B025': 'boats.', 'B026': 'history.', 'B027': 'value.',
        'B028': 'point?', 'B029': 'way.', 'B030': 'history.', 'B031': 'words.', 'B032': 'boats.', 'B033': 'directions?', 'B034': 'faster?',
        'B035': 'changes.', 'B035.1': 'it?'}
PLAN = {'B022': ('trim −9 f (still 395–451)', -9), 'B024': ('trim −12 f (still 825–894)', -12), 'B025': ('add +11 f hold (still 1088–1105)', 11),
        'B026': ('keep: the camera rise fills it', 0), 'B027': ('trim −10 f (still 1643–1660)', -10), 'B033': ('trim −8 f (still 3068–3256)', -8),
        'B034': ('trim −16 f (still 3318–3505)', -16), 'B035.1': ('trim −17 f (still 3894–4110)', -17), 'B021': ('keep: camera still landing', 0), 'B031': ('keep: the seven new words arrive in it', 0)}
prow = []
for p in P[:-1]:
    k, lo, hi = KIND[p['id']]; g = p['gap_after']
    st = 'OK' if lo - 0.05 <= g <= hi + 0.1 else ('LONG' if g > hi else 'SHORT')
    prow.append((p['id'], LAST[p['id']], lt(int(p['speech_off'] * 30) + 1), ft(int(p['speech_off'] * 30) + 1), k, '%.2f' % g, '%.1f–%.2f' % (lo, hi), st,
                 PLAN.get(p['id'], ('keep', 0))[0] if st != 'OK' or p['id'] in PLAN else 'keep'))
net = sum(v[1] for v in PLAN.values())

L = []
A = L.append
A('# Section Zero · Unit 3 · Visual Inventory (Cut 15)\n')
A('Unit 3 "The plane" · scene `opening/Picture-03.blend` · 4,145 frames (2:18.17) at 30 fps · Cut 15 film frames 4,105–8,249 · **film time = local time + 2:16.80**.\n')
A('Steps 1–2 of the unit upgrade only (inventory, reasons and critique). Nothing was rebuilt or published. Prepared by Ravi, Dec 23, 2026.\n')
A('## Summary\n')
A(f'- **{len(rows)} visual changes** (rows U3-01 to U3-{len(rows):02d}), grouped the same way as Unit 2 (a parent and its pins, captions and copies count as one row).')
A(f'- Method: read all 1,586 F-curves in the scene (1,229 of them change; 728 animated intervals on 184 objects plus material colour keys), and compared every Cut 15 film frame of Unit 3 with the one before. **Every animated interval and every one of the {inv["video_changed_frames"]} changed frames maps to a row: 0 unexplained.**')
A(f'- Verdicts: **Keep {ver.get("Keep",0)}, Keep but adjust {ver.get("Keep but adjust",0)}, Candidate to remove {ver.get("Candidate to remove",0)}.**')
A('- Counts by type: ' + ', '.join(f'{k} {v}' for k, v in sorted(cats.items(), key=lambda x: -x[1])) + '.')
A('- Entries and exits counted by script: 164 objects grow in, 101 shrink out (all exits are shrinks; no fades, no cuts except 1-frame hand-offs that are not visible).')
A('- Source of truth for reasons: the approved storyboard `unit-03-APPROVED-v5.pdf` (Hadi FINAL, sha256 verified), the build notes README and the build code (transition.py, placement.py, plane.py, maproom.py).\n')
A('**Completeness score: 93 / 100.**')
A('- + Every curve read; every frame change explained; every row has frames, local and film times, words and its Blender driver.')
A('- + Blink, overshoot and exit-drift scans run on every curve and proven on the two known Unit 2 bugs.')
A('- − Small parts (pins, studs, copies, material colour keys) are grouped into their parent row, not one row each.')
A('- − Material dims and highlights were timed from curves; the on-screen colour was checked by eye only.')
A('- − Screen positions are described in words, not pixels; label sizes were measured on one frame.')
A('- − Music continuity inside Unit 3 was not measured in this pass (it belongs to the v1 audio step).\n')

A('## Objective checks\n')
A('**Blink scan** (any scale, alpha or visibility curve that hits zero and comes back within 15 frames, including materials and parent chains): **0 hits in Unit 3.** Proof the scan works: on the Unit 2 v1 scene it finds the canoe card blink (scale 0 at F1101–1102, back at F1105) and on Unit 2 FINAL it finds nothing.\n')
A('**Overshoot scan** (any motion that passes its end key and comes back): **0 hits past an end key in Unit 3.** Three curves dip slightly *before* moving (anticipation, not overshoot): the speedboat tether at F3759 and the speedboat arrow head/length on the return slide at F3870 (0.005 units, 18 % of a tiny move). Not visible; keep.')
A('**Exit-drift scan** (an object slides while it shrinks away): proof - it finds the brass reader overshoot on Unit 2 v1 (x 1.349 → 1.518 during F2411–2421) and not on Unit 2 FINAL. In Unit 3 it flags only the walnut cover and order register (F85–113), which deliberately slide into the centre to become the size axis. **0 real hits.**')
A('**Entry overshoot**: the only entries that grow past full size are the accent rings at F1231–1247 (10.5 %) and the RECENT tag at F576–599 (2 %).')
A('**Frame-diff blink check**: no frame-to-frame flash outside the planned photograph flash (F2970–2983, two cream frames by design).')
A('**LANGUAGE MODELS sign**: the sign object exists and is not hidden, but no frame of Unit 3 shows it. Its box touches the very top edge only from F162 to F1321 (0.5 % of frame height); the 720p frames show the sideboard there, not the sign. This matches the earlier check that Units 2–3 never show the back bench. No action.')
A('**Workshop look**: same props as Units 1–2 (dictionary, red book, CRT, sideboard); render path is the Cut 13/14 one (Cycles for camera moves, fast tray path). Unit 2→3 join tone step ~1.2/255 stays an open item.')
A('**Phone legibility** (measured at F3000, 720p): word tags have ~16 px capitals on ~28 px plates, high contrast (dark on cream). "smaller" ink on the axis is ~8 px and the readout digits ~14 px. Same family as Unit 2\'s flag; no change proposed without Hadi.\n')

A('## Pauses (measured from the voice takes, −45 dB edges)\n')
A('| After beat | Last word | Local | Film | Pause type | Measured (s) | Target (s) | Result | Proposal |')
A('|---|---|---|---|---|---|---|---|---|')
for r in prow: A('| ' + ' | '.join(r) + ' |')
A(f'\nNet change if all proposals are taken: **{net:+d} frames** ({net/30:+.2f} s); Unit 3 becomes {4145+net} frames. Every trim and the one hold fall inside frames where the picture is completely still, so they need no new render; the voice moves, the music is not cut (its run ends earlier).\n')

A('## Stills longer than 2.5 s\n')
for a, b, s in [(820, 901, 2.73), (1443, 1664, 7.4), (1820, 1914, 3.17), (2319, 2425, 3.57), (2608, 2753, 4.87), (2780, 2923, 4.8), (3067, 3258, 6.4), (3318, 3511, 6.47), (3893, 4145, 8.43)]:
    A(f'- F{a}–{b} ({s} s), local {lt(a)}, film {ft(a)}')
A('\nThe 8.43 s end hold (B035.1 + "You guessed it again.") and the 7.4 s hold under "Unlike a single number…" are the two that matter; both are flagged in the storyboard itself (WEAK 4; P13).\n')

A('## Word sync (±1 frame rule)\n')
A('On the word within 1 frame: "−5" on "number" (F31→F32), arrows start on "center" (F1385), canoe lands on "canoe" (F1717), "Slide" (F3749).')
A('Close (within 10 frames, motion ends on or just after the word): yacht on "yacht?" (F693), runabout on "runabout?" (F911), kayak, yacht highlight, camera landing on "plane." (+10).')
A('Off: GALLEON tag appears 27 f after "galleon"; canoe/kayak size drop lands 19 f before "size" (F2454) and the EARLIER pulse ends 26 f before "history" (F2475); photograph flash 14 f before "Let\'s" and 32 f before "picture".\n')

A('## Exits and the neighbourhood check (incl. the Unit 2→3 join)\n')
A('Unit 2 FINAL exits: seven groups shrink with the kit 14-frame curve; the size-guide bracket shrinks in place. Unit 3 exits are all shrinks too, but lengths vary by group:')
A('- Unit 2 props (era ticket, leaf/key cards, bookmark): 19 f at F72–91 - 2.4 s after the join, same props as Unit 2. **Harmonise to 14 f.**')
A('- Word plaques: 16 f (F73–96). Readout [8, −5]: 15 f. Shelf canoe/yacht: 19 f. Era ticket fold: 22 f. 3D boats: 21–22 f (F2462–2502). Houseboat/speedboat models: 18 f. **Harmonise these to 14 f.**')
A('- Accent rings 10 f, projections 11 f, labels 12 f, photograph 11 f: each type is consistent inside Unit 3 - keep.\n')

A('## Top recommendations\n')
TOP = [
 'Word tags appear in place from nothing (GALLEON F247, YACHT F680, RUNABOUT F905, CANOE F1706, KAYAK F1730, and seven vessel words F2526–2599 under "Let\'s add a few more vessel words"). Unit 2 FINAL cards fly from the dictionary on 16-frame arcs, grow from a 3 % dot and bounce three times. Same asset type, next unit: do the same.',
 'Pauses after questions run long: "Where could we move it to show its history?" 1.91 s (local 0:13.1, film 2:29.9); "Where would it go?" 2.01 s (0:27.6, 2:44.4); "Which one would you expect to move faster?" 2.12 s (1:55.2, 3:52.0); "Can you find it?" 2.17 s (2:15.0, 4:31.8). Target ~1.6 s.',
 'One pause is too short: "…toward the smaller boats." → "On the line…" is 0.44 s (local 0:36.4, film 2:53.2), below even a sentence pause (0.7 s). Add ~11 frames of hold.',
 'Exit lengths vary (15–22 f) where Unit 2 settled on 14 f; first case is 2.4 s after the Unit 2→3 join.',
 'Canoe/kayak projections in B030 lead the words "in size and in history" by 19–26 f (local 1:20.6, film 3:37.4). Shift by ~20 f.',
 'Accent rings pop 10.5 % past full size at F1231–1247 ("compare both size and history", local 0:41.0) - the only overshooting entry. Ease them to land exactly.',
 'Hadi\'s calls (not applied without his word): motion during the 8.4 s end hold (storyboard proposal: faint shimmer on "perpendicular", F3976, local 2:12.5, film 4:29.3); a small accent on "direction" during the 7.4 s hold (F1518, local 0:50.6); matching arrowhead colours on "Yet both are boats" (F2906–2936, local 1:36.9); flash on "keep" (F2990) instead of F2970; [6, 2] digits from the CRT; label size.',
]
for i, t in enumerate(TOP, 1): A(f'{i}. {t}')

A('\n## Proposed change list for Unit 3 · Ravi v1\n')
CH = [
 ('C1', 'Word tags fly from the dictionary: 12 tags on 16-frame ballistic arcs, grow from a 3 % dot to full at the apex, three-bounce landing, landing on their word (same kit curves as Unit 2 FINAL).', 'F240–270, 675–700, 900–925, 1700–1750, 2515–2615', 300),
 ('C2', 'Exit lengths to the kit 14-frame shrink for Unit 2 props, plaques, shelf boats, era ticket fold, 3D boats and the houseboat/speedboat models.', 'F72–96, 177–193, 200–226, 584–606, 2462–2502, 3671–3689', 160),
 ('C3', 'Accent rings land without the 10.5 % pop.', 'F1231–1247', 20),
 ('C4', 'Canoe/kayak size drop starts ~F2440 (lands on "size"), EARLIER pulse moved to ~F2455 (ends on "history").', 'F2419–2475', 60),
 ('C5', f'Pauses: trims of 9, 12, 10, 8, 16, 17 frames after the questions/idea shift and +11 frames hold before "On the line"; net {net:+d} f. Picture is still in all these frames: no render, voice moves only, the music stays one uncut run.', 'still frames only', 0),
 ('C6', 'Rebuild Unit 3 audio on the kit audio builder (one continuous music run, only volume changes) and check the Unit 2→3 music join for a drop like the one found at Unit 1→2.', 'audio only', 0),
]
A('| # | Change | Frames | Frames to render |'); A('|---|---|---|---|')
for c in CH: A(f'| {c[0]} | {c[1]} | {c[2]} | {c[3]} |')
tot = sum(c[3] for c in CH)
A(f'\n**Render estimate: about {tot} frames.** Unit 2 v1 measured ~0.08 s/frame on the fast tray path and ~1.8 s/frame where full Cycles was needed. Frames 72–226 sit in the camera move and may need Cycles (~155 × 1.8 s ≈ 5 min); the rest on the tray path ≈ 1 min. **Estimate: 6–10 minutes of rendering** at one thread, plus assemble and QA. The Hadi taste items (7th recommendation) are not in this estimate.\n')

A('## Inventory\n')
A('| ID | Category | What happens | Where | Frames | Local | Film | Dur (s) | Words spoken | Blender driver |')
A('|---|---|---|---|---|---|---|---|---|---|')
esc = lambda s: str(s).replace('|', '/').replace('\n', ' ')
for r in rows:
    A(f"| {r['ID']} | {esc(r['Category'])} | {esc(r['What'])} | {esc(r['Where'])} | {r['Start']}–{r['End']} | {r['LocalStart']}–{r['LocalEnd']} | {r['FilmStart']}–{r['FilmEnd']} | {r['Dur']} | {esc(r['Words'])} | {esc(r['Driver'])} |")
A('\n## Reasons and critique\n')
A('| ID | Local | Film | What | Reason | Source | Critique | Verdict |'); A('|---|---|---|---|---|---|---|---|')
for r in rows:
    A(f"| {r['ID']} | {r['LocalStart']} | {r['FilmStart']} | {esc(r['What'])} | {esc(r['Reason'])} | {esc(r['Source'])} | {esc(r['Critique'])} | {r['Verdict']} |")
(OUT / 'unit3-inventory.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
json.dump(dict(rows=len(rows), verdicts=ver, cats=cats, score=93, blink_hits=0, overshoot_hits=0, exit_drift_real_hits=0,
               scan_validation=dict(u2v1_blinks='B013 | Card canoe F1101-1105', u2v1_drift='B019 | Brass reader x 1.349->1.518 F2411-2421', u2final='0 / 0'),
               pauses=prow, net_frames=net, changes=CH, render_frames=tot, top=TOP), open(ROOT / 'logs/inventory_summary.json', 'w'), indent=1)
print('md lines', len(L), 'net', net, 'render frames', tot)
