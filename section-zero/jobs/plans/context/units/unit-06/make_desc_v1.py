#!/usr/bin/env python3
"""Unit 6 desc v1 (copied from unit-05/make_desc_v1.py): panels_v1.json (locked balloons + ASR spans + frame times) + what is on screen /
moving (read from our staging frames groundtruth/v1/raw + node 'why' fields of b056-060/b061-065, work/u06-pdf/node_whys.txt) +
NEW VISUAL panels (Hadi 00:23, UNIT.md § 80% GATE: where the film has no picture yet, a new panel in the established style, built by
code from our own frames + JSON geometry, newvis_u06.py) + one PROPOSED motion idea per beat (labelled, sourced; nothing proposed is in
the video). Keep-outs are panel fractions (x0,y0,x1,y1); balloon spots come from the occupancy mask of each panel's own picture."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(H, 'panels_v1.json')))
NEWV = set(json.load(open(os.path.join(H, 'newvis_panels_v1.json'))))
K_FAN = [(0.36, 0.08, 0.66, 0.72)]            # head-on 13-arrow fan round the centre (B057-B059), axis labels inside
K_CHIPS = [(0.20, 0.70, 0.64, 0.84)]          # houseboat / cutter name chips under the fan
K_SLOT = [(0.12, 0.02, 0.92, 0.20)]           # slot-machine strip (NEW VISUAL P8/P9)
K_PUR = [(0.02, 0.18, 0.97, 0.77)]            # purpose fan + four category words (B060/B061)
K_B062 = [(0.40, 0.18, 0.99, 0.95)]           # B062 fan, step, houseboat/boatness labels
K_B064 = [(0.03, 0.02, 0.24, 0.75), (0.08, 0.48, 0.99, 0.76), (0.62, 0.22, 0.99, 0.38), (0.55, 0.74, 0.92, 0.93)]   # house arrow+label, fan, houseboat label, boatness label
K_CLU = [(0.30, 0.10, 0.85, 1.0)]
NV = 'NEW VISUAL (not yet in film; built from our own frames + staging JSON geometry): '
MOVES = {
 1: ("B057 opens on the held head-on 13-arrow fan from Unit 5 in the dark computer void (b057-fan); no axis words or chips yet "
     "(they cue on their words). Camera locked; white placeholder caption over the middle (removed in the panel).", K_FAN),
 2: ("Name chips pop in on their words: salmon 'houseboat' (371.95 s) and lime 'cutter' (372.93 s) under the fan, joined by thin leaders "
     "to their tips; axis words 'size' (374.17), 'age' (374.41), 'speed' (374.91) fade in at the ends of the three thin grey axes.", K_FAN + K_CHIPS),
 3: ("B058: chips step aside; on \"home\" a pale-cyan wireframe houseboat swings in at the lower left on a wire from its tip with the "
     "salmon word 'home' (peak 377.23 s). Fan and axes hold still.", [(0.30, 0.08, 0.70, 0.62), (0.0, 0.55, 0.40, 1.0)]),
 4: ("On \"patrol\" the houseboat wire fades and a wireframe cutter swings in at the lower right with the lime word 'patrol' (peak 379.05 s).",
     [(0.30, 0.08, 0.70, 0.62), (0.62, 0.55, 1.0, 1.0)]),
 5: ("Wire boats gone; chips back under the fan. The picture holds completely still through the question (no move answers it).", K_FAN + K_CHIPS),
 6: ("B059: four dark '?' slot chips appear in a row along the top either side of 'speed' and pulse once on \"properties\" (385.08 s): "
     "more properties than the picture has room for.", K_FAN + K_CHIPS + [(0.25, 0.08, 0.68, 0.22)]),
 7: ("'?' chips gone; the three axes pulse together on \"dimensions\" (387.96 s): only three can be drawn at once.", K_FAN + K_CHIPS),
 8: (NV + "B059.1 slot machine. A dark three-window slot strip with a lever slides in along the top (where the '?' chips sat); the old "
     "axis words fade; all three dials spin for ~2 s through other properties (no narration after the line), while the 13 arrows begin "
     "to swing toward their new pose (faint ghosts). Film today: no B059.1 slot; at this moment staging shows the B060 start (axes "
     "fading, fan glow) under the old take.", K_FAN + K_CHIPS + K_SLOT),
 9: (NV + "B060 sentence 1. The dials stop one by one, in narration order: 'price', 'carrying', 'time on board'; the same three words "
     "replace speed/size/age at the axis ends. Purpose is never one axis: it comes out of the three together. Film today: the fan "
     "is mid-regroup with the chips overlapping, axes already faded, no new axis names.", K_FAN + K_CHIPS + K_SLOT),
 10: ("Film (built): the tips regroup and recolour 391.20-392.90 s into four bundles (blue up-left, pink left, green down-right, one "
      "long yellow up-right); chips ride their tips apart ('cutter' top left, 'houseboat' top right); four category words with leaders "
      "enter 393.00-393.40 s: Patrol, Staying aboard, Sport, Transport. Whole fan pulses on \"boats\", rays on \"directions\" (old take).", K_PUR + [(0.40, 0.0, 0.80, 0.22)]),
 11: ("B061: Transport word pulses on \"goods\" (397.21 s). Same purpose fan, chips still riding their tips.", K_PUR + [(0.40, 0.0, 0.80, 0.22)]),
 12: ("Chips exit; Sport pulses on \"sport\" (398.71), Patrol on \"patrol\" (399.42); the cruise ship swaps into the 13 for the runabout and "
      "a ceramic cruise ship starts to fade in at the top right.", K_PUR + [(0.50, 0.0, 0.86, 0.20)]),
 13: ("Ceramic cruise ship and ceramic houseboat side by side at the top right, each pulsing on its name (400.26 / 401.04 s); "
      "'Staying aboard' pulses on \"stay\" (402.93 s); then words and ceramics dissolve and the fan morphs into the B062 fan.", [(0.02, 0.18, 0.97, 0.66), (0.36, 0.6, 0.97, 0.78), (0.55, 0.0, 1.0, 0.2)]),   # P13: Sport/Patrol words + fan, Transport tips, ceramics top right; free = lower left + bottom

 14: ("B062: thicker purpose fan from a glowing origin left of centre; the white-pink boatness arrow (their average) with label "
      "'boatness'; a white dashed step from the boatness tip to the houseboat tip, label 'houseboat'. Held still.", K_B062),
 15: ("Held: nothing moves on the question.", K_B062),
 16: (NV + "B063. A copy of the dashed step slides back from the boatness tip to the common origin (two faint in-between copies "
      "show the slide). Film today: B063 is the empty computer void (LAYER-B063-2 fan not built).", K_B062),
 17: (NV + "The copy grows from the origin into a long cream-white arrow, parallel to the step (same direction, ~1.75x its length); "
      "a faint dashed copy marks where it started. Film today: empty void.", K_B062 + [(0.40, 0.0, 0.75, 0.30)]),
 18: ("B064 (built): the camera framing changes (origin lower left, bundle nearly flat to the right); the grown copy at the common origin "
      "becomes the solid yellow house arrow, label 'house' top left; boatness / houseboat labels and the small step at the bundle's end. "
      "It fades in because B063 has no fan.", K_B064),
 19: ("Held to the end of B064; the bundle fades out at 425.66-426.02 s.", K_B064),
 20: (NV + "B065. Flying toward the tip of the house arrow: up close it resolves into a cluster of 13 thin house arrows around the thick "
      "one (13-arrow rule). Film today: empty void (cluster not built).", K_CLU),
 21: (NV + "The 13 house arrows spread out around the thick arrow, which sits in their middle: the direction we followed is their "
      "average (same average idea as boatness). Film today: empty void.", K_CLU),
}
SRC_W = 'HADI_WALKTHROUGH_20261211-1352.md'
SRC_PR = 'assets-intake/computer/purpose_return.py'
PROPOSED = {
 'B057': ("Callback: the houseboat and cutter tips glow together on \"came close\" so the closeness is seen, not only said.", 'context/B057.md:78 (curiosity line)'),
 'B058': ("The two wire boats overlap at nearly the same tip for a beat before the question, making 'no room on three axes' visible.", 'context/B058.md:88/103'),
 'B059': ("The '?' chips become blank dial windows on \"chose three\", planting the slot machine one beat early.", 'context/B059.md:71; ' + SRC_W + ' §13'),
 'B059.1': ("Slot machine as drawn on P8: three dials roll ~2 s through other properties (weight, colour, crew, engine, hull, age...) "
            "while the arrows swing with every candidate trio, then land one dial at a time. Silent after the line.", SRC_W + ' §13 ("scrolling three choice slot machine ... these arrows they change"); TRANSCRIPT_LOCKED.md B059.1; context/B059.1.md:30'),
 'B060': ("Each dial clicks in on its spoken word (price / carry / on board) and the arrows settle into the purpose groups only after the "
          "third: similar uses, similar directions. Purpose is never a dial.", SRC_PR + ' (groups sport/patrol/transport/home; purpose_depth from all axes); context/B060.md:79/107; Hadi 23:29'),
 'B061': ("Category words pulse in narration order (already built); add the sport/patrol/transport vessels as small ceramics like the "
          "cruise ship/houseboat pair, one per word.", SRC_PR + ' lines 97/207-209 (cutter, speedboat, galleon per group)'),
 'B062': ("The step brightens on \"little step\" and draws itself from the boatness tip to the houseboat tip.", 'context/B062.md:74'),
 'B063': ("Copy and grow as drawn on P16/P17, then the fan from B062 stays so B064 does not pop in.", 'context/B063.md:67/77; LAYER-B063-2 owed'),
 'B064': ("The grown copy keeps one continuous camera from B063 (no re-framing), so 'toward the idea of a house' reads as the same arrow.", 'context/B064.md:73/110; ' + SRC_W + ' §14'),
 'B065': ("Fly-in along the house arrow (log zoom); the cluster resolves by geometry and the average arrow brightens on \"average\" "
          "(as drawn on P20/P21).", 'context/B065.md:69/89; plans/B061-065.md flight F 430.00-434.60; ' + SRC_PR + ' house_plane spread'),
}
beats = {}
for p in P:
    p['moves'], p['keepout'] = MOVES[p['panel']]
    p['img'] = f"p{p['panel']:02d}.jpg"
    if p['panel'] in NEWV:
        p['status'] = 'new visual'
    p['words'] = sum(len(b.split()) for b in p['balloons'])
    b = beats.setdefault(p['beat'], {'t0': p['t0'], 't1': p['t1'], 'text': [], 'status': p['status']})
    if p['t0'] is not None:
        if b['t0'] is None: b['t0'] = p['t0']
        b['t1'] = p['t1']
    b['text'] += p['balloons']; b['audio_owed'] = b.get('audio_owed', False) or p['audio_owed']
for b, v in beats.items():
    v['text'] = ' '.join(v['text']) if v['text'] else '(silent: picture only)'
    v['proposed'], v['proposed_src'] = PROPOSED[b]
SLOT = {'B059.1': (389.35, 391.35)}
for b, (a, z) in SLOT.items(): beats[b]['proposed_slot'] = [a, z]
for b, v in beats.items():
    v['win'] = [v['t0'], v['t1']] if v['t0'] is not None else None
D = {'unit': 'unit-06', 'version': 'v1', 'panels': P, 'beats': beats}
# fresh_check_v1 fixes (balloons): extra keep-outs per panel, film px / 1280x720
XK = {6: [(0.26, 0.08, 0.39, 0.22), (0.59, 0.08, 0.74, 0.22), (0.64, 0.44, 0.84, 0.60)],   # + size label and yellow tip (recheck v1b)          # the four '?' chips (P06 balloon clipped chip 4)
      9: [(0.30, 0.08, 0.73, 0.72), (0.16, 0.52, 0.30, 0.60), (0.76, 0.50, 0.84, 0.58)],  # fan incl. yellow tip + time on board / carrying ends
      18: [(0.03, 0.02, 0.37, 0.75)], 19: [(0.03, 0.02, 0.37, 0.75)]}   # house arrow runs to x 0.33 (P19 balloon hit its head)
for p in D['panels']: p['keepout'] = p['keepout'] + [list(b) for b in XK.get(p['panel'], [])]
json.dump(D, open(os.path.join(H, 'desc_v1.json'), 'w'), indent=1, ensure_ascii=False)
print(len(P), 'panels', len(beats), 'beats', 'new visual', sorted(NEWV))
