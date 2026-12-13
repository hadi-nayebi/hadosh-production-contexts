#!/usr/bin/env python3
"""Unit 4 desc v1: panels_v1.json (locked balloons + ASR spans + frame times) + what moves on screen (read from
our staging frames groundtruth/v1/raw, 24 renders 250.9-316.0 s) + one PROPOSED motion idea per beat (labelled,
sourced; nothing proposed is in the video). Keep-outs / balloon zones are panel fractions (x0,y0,x1,y1)."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(H, 'panels_v1.json')))
W = json.load(open(os.path.join(H, 'groundtruth', 'words.json')))
TOP = [(0.0, 0.0, 1.0, 0.24)]
# keep-out groups (props + on-screen words, measured on the 1280x720 frames)
K_TRAY_HI = [(0.05, 0.22, 0.99, 0.96), (0.0, 0.2, 0.09, 0.52)]
K_LIFT = [(0.0, 0.46, 1.0, 1.0)]
K_P03 = [(0.0, 0.18, 0.45, 0.44), (0.0, 0.26, 1.0, 0.44), (0.18, 0.44, 0.75, 1.0), (0.0, 0.6, 1.0, 1.0)]
K_RISE = [(0.0, 0.0, 0.42, 0.12), (0.0, 0.26, 1.0, 0.44), (0.18, 0.44, 0.75, 1.0), (0.0, 0.6, 1.0, 1.0)]
TAGS = [(0.225, 0.0, 0.40, 0.10), (0.075, 0.07, 0.235, 0.16), (0.375, 0.07, 0.555, 0.16), (0.505, 0.17, 0.615, 0.25), (0.615, 0.16, 0.755, 0.24),
        (0.55, 0.27, 0.70, 0.35), (0.645, 0.36, 0.78, 0.44), (0.675, 0.45, 0.81, 0.53), (0.215, 0.38, 0.33, 0.46), (0.28, 0.47, 0.39, 0.55),
        (0.255, 0.58, 0.385, 0.66), (0.18, 0.65, 0.36, 0.73), (0.33, 0.66, 0.44, 0.74)]   # the 13 tag boxes, measured on our frames (fresh check v1: dim tags were missed)
TAGS = [(a - 0.012, b - 0.015, c + 0.012, d + 0.015) for a, b, c, d in TAGS]
TAGS0 = list(TAGS)
TAGS = [t if t[0] < 0.66 else (t[0], t[1], t[2], t[3] + 0.01) for t in TAGS]   # fresh check v4: carrack/galleon bottoms need more clearance
FAN = [(0.20, 0.08, 0.62, 0.58)]   # dim arrow fan around the centre point (0.39, 0.33)
K_FLOWER = TAGS + FAN + [(0.15, 0.62, 0.50, 0.825)]   # fresh_check_v2/v3: houseboat/cutter tag bottoms + stem foot need clearance
K_BRACKET = K_FLOWER + [(0.20, 0.72, 0.52, 0.84)]   # handwritten [ size, history, speed ] on P14-P17 frames  # bracket text; rest of the 13-tag content found from the frame itself  # 13-tag frames: content found from the frame itself (occupancy mask in build_pdf_u04.place_zones)
K_PHOTO = TAGS + FAN + [(0.69, 0.48, 0.96, 0.76)]  # snapshot fills the frame: balloon may sit only on its blurred-window background (frame mask)
Z_FLOWER = [(0.565, 0.0, 0.99, 0.16), (0.82, 0.10, 0.995, 0.62)]
Z_PHOTO = [(0.66, 0.52, 0.97, 0.94)]
Z_RISE = [(0.42, 0.0, 1.0, 0.26), (0.0, 0.12, 0.42, 0.26), (0.75, 0.44, 0.995, 0.6)]
Z_BLACK = [(0.03, 0.03, 0.97, 0.97)]
MOVES = {
 1: ("Hinge-in from Unit 3: the camera still looks down on the tray from high above. Size/History axes, speedboat at [6, 2] with its "
     "orange-brown arrow, houseboat chip at right; readout card \"[6, 2]\". The camera drop starts right after \"again.\"", K_TRAY_HI, TOP),
 2: ("Camera drop 251-257 s: from overhead to a low view at table height (mid-drop frame 253.3 s shows the tray tilted and the "
     "readout already \"[6, 2, ...]\"). By 257.1 s the window behind is blurred, the grid has lifted off the tray as a floating teal-blue "
     "wireframe, a short vertical axis stands at the tray centre, readout \"[6, 2, 0]\". AUDIO OWED: today's take says the old line.", K_LIFT, TOP),
 3: ("The grid now floats high over the tray; the speedboat is already lifted above it (readout \"[6, 2, 3]\") and the houseboat hangs just "
     "below it; guide lines drop to the vertical axis, handwritten \"SPEED ↑\" beside it. Nothing moves on \"reference speed\" itself.", K_P03, Z_RISE),
 4: ("Speedboat above the grid, houseboat below it, both joined to the speed axis. Between 261.0 and 263.1 s the speedboat starts climbing "
     "toward the top edge (frames 261.0/263.1), so the rise begins about 1 s before \"Watch the speedboat rise\".", K_RISE, Z_RISE),
 5: ("Speedboat at the very top edge; a dashed orange drop-line ties it to a small orange foot ring on the tray floor (its mark), "
     "houseboat stays mid-air at the axis.", K_RISE, Z_RISE),
 6: ("Held: the speedboat stays high, the foot ring fades (faint by 272.2 s). No pulse on \"mark\" or \"stays put\" in this take. "
     "AUDIO OWED: today's take says the old two sentences.", K_RISE, Z_RISE),
 7: ("The boats and grid clear; a flower of arrows grows ray by ray from one point above the tray, each with a cream name tag "
     "(12 tags at 276.65 s; the 13th, \"cutter\", is in by 278.6 s).", K_FLOWER, Z_FLOWER),
 8: ("Camera-flash on \"picture\" (278.62 s); a cream-bordered snapshot of the 13-ray map fills the frame (278.6 s, groundtruth/v1/p08_peak.jpg), "
     "then shrinks toward the lower right; the panel shows it mid-shrink at 279.33 s, settled as a small keepsake card by 279.7 s.", K_PHOTO, Z_PHOTO),
 9: ("Held still: 13-ray flower, fixed camera, keepsake card lower right; a deliberate search silence follows the question.", K_FLOWER, Z_FLOWER),
 10: ("One focus ease 284.07-284.75 s: the other 11 rays and tags dim, houseboat + cutter rays turn dark green with light-green tags "
      "(tip rings peak 284.44 / 285.62 per JSON); the keepsake card departs 283.41-283.94 s.", K_FLOWER, Z_FLOWER),
 11: ("SKELETON: black screen with a white placeholder caption of the whole B043 line (286.2-291.7 s); no picture is built for B043 yet.", [(0.0, 0.0, 0.46, 0.08)], Z_BLACK),
 12: ("SKELETON: same black caption card held for the second sentence.", [(0.0, 0.0, 0.46, 0.08)], Z_BLACK),
 13: ("The flower returns in the selected-pair state (pair green, others dim), camera fixed; a white SKELETON placeholder caption with "
      "the beat's words sits over the middle of the picture. No hull/cabin light yet. AUDIO OWED: take says \"Where does that show up?\"", K_FLOWER, Z_FLOWER),
 14: ("Handwritten dark-green \"[ size, history, speed ]\" appears on the tray under the pair (present by 298.4 s). No arrow moves on "
      "\"this way\" / \"lift it\": the picture is held.", K_FLOWER, Z_FLOWER),
 15: ("Held, pixel-identical to the previous panel: no lift gesture on \"Lift it\".", K_FLOWER, Z_FLOWER),
 16: ("Held, pixel-identical: no slot opens for a fourth number.", K_FLOWER, Z_FLOWER),
 17: ("Held + white SKELETON placeholder caption over the middle; nothing searches for a fourth direction.", K_FLOWER, Z_FLOWER),
 18: ("Held flower + SKELETON caption; the bracket is gone. No camera move into the computer: frames 312.5 and 314.27 s are the same "
      "still; at 316.0 s B049 opens on a black skeleton caption card (\"Remember this photograph?...\").", K_FLOWER, Z_FLOWER),
}
SRC_W, SRC_A, SRC_13 = 'HADI_WALKTHROUGH_20261211-1352.md', 'HADI_ARC_20261211-1635.md', 'hadi-chat 2026-12-11 16:47 ARC-13ARROW'
PROPOSED = {
 'B036': (f"Keep the drop, but land it as Hadi's 'grid lift': the written grid peels up off the tray as a neon floating sheet while the window "
          f"racks out of focus, so the eye locks on the tabletop (walkthrough step 1; ARC-4 'above the tabletop, background blurs').", f"{SRC_W} §1; {SRC_A} ARC-4"),
 'B037': ("On \"reference speed\" pulse the floating grid once (one brightness breath) so the viewer knows THAT sheet is the zero; then the two "
          "similar arrows split, one up, one down, on their own words (walkthrough step 2).", f"{SRC_W} §2"),
 'B038': ("Hold the speedboat still until \"Watch\"; rise only on \"rise\" (today it starts ~1 s early), and pulse the foot ring once on "
          "\"tray\" while it stays put, so 'speed changes without touching size or history' is seen, not told.", f"{SRC_W} §2 'marks on the tray stay the same'; context/B038.md idea.tx_alt_tray_mark"),
 'B039': ("Grow exactly 13 rays one after another with a soft tick per ray and land on 13 labelled tags, the first full 13-arrow local view.",
          f"{SRC_W} §3 '13 new arrows'; {SRC_13}"),
 'B040': ("Shutter click + flash, the snapshot develops (warm fade-in) and slides next to the first photo from Unit 3 as a pair of cards, the two "
          "photos the computer will rebuild in Unit 5.", f"{SRC_W} §4 + §7-8; {SRC_A} ARC-5 'from the two photos'"),
 'B041': ("Search hold: the camera breathes in ~3% toward the flower and the 13 tags shimmer once in turn, inviting the viewer to find the pair "
          "before B042 names it.", "scene JSON beat B041 _why (deliberate 1.64 s search silence after the question)"),
 'B042': ("Dim the other 11 and let the houseboat and cutter tags slide a few px toward each other as their rays go green (closeness made visible).",
          f"{SRC_W} §5"),
 'B043': ("Build the picture (today black): on \"patrols the coast\" a tiny cutter wake streaks under its tag; on \"size, history, and speed\" "
          "the three numbers light in turn on both arrows.", f"{SRC_W} §5; context/B043.md PROPOSED pulse-strip-words"),
 'B044': ("On \"designed to be a home\" a warm cabin light glows in the houseboat; on \"Where does that purpose show up?\" the camera "
          "orbits slowly around the pair, looking for a direction that is not there.", f"{SRC_W} §5-6; context/B043.md handoff.proposed.strip-extinguish"),
 'B045': ("Act the three moves: the houseboat chip slides along size, then along history, then lifts on speed, each axis lighting as it moves, "
          "and returns; purpose has nowhere to go.", "scene JSON beat B045 visual why: 'Arrow-move gestures are later LAYER jobs'"),
 'B046': ("A fourth empty slot opens in the bracket: [ size, history, speed, _ ], blinking on \"fourth number\".",
          "context/B045.md asset.proposed-bracket-prim (slot opening 322→350 px)"),
 'B047': ("A ghost fourth arrow tries three directions and is pushed back each time by the three lit axes (perpendicular test fails), "
          "ending on \"all three\".", f"{SRC_A} ARC-4→5 (the limit of the room); {SRC_W} §12 'we had the limit'"),
 'B048': ("The cut's move: the camera pushes into the computer screen on the table; the warm room falls away to the dark void where the "
          "first photo starts to grow (hand-off to Unit 5).", f"{SRC_W} §6-7 'we zoom in the point in the computer'; {SRC_A} ARC-5"),
}
beats = {}
for p in P:
    b = beats.setdefault(p['beat'], {'t0': p['t0'], 't1': p['t1'], 'text': []})
    b['t1'] = p['t1']; b['text'] += p['balloons']
for b, v in beats.items():
    v['win'] = [v['t0'], v['t1']]; v['text'] = ' '.join(v['text']); v['proposed'], v['proposed_src'] = PROPOSED[b]
    v['audio_owed'] = b in ('B036', 'B038', 'B044')
beats['B036']['text'] = beats['B036']['text'].replace('You guessed it again. ', '(You guessed it again.) ')
JOIN = set()  # two short sentences of one beat lettered as one balloon (still <=20 words): two would not fit the still band
for p in P:
    if p['panel'] in JOIN: p['balloons'] = [' '.join(p['balloons'])]
    m, k, z = MOVES[p['panel']]; p['moves'] = m; p['keepout'] = k; p['zones'] = z
    if p['panel'] >= 7 and p['panel'] not in (11, 12): p['free_below'] = 0.825 if p['panel'] in (7, 8, 9, 10, 13, 18) else 0.76
    if p['panel'] in (14, 15, 16, 17): p['keepout'] = K_BRACKET
    if p['panel'] == 13:  # tight frame: right balloon sits just under carrack; clearance = 0.015 margin + 6 px pad
        p['keepout'] = [k for k in p['keepout'] if k not in TAGS] + TAGS0 + [(0.675, 0.45, 0.81, 0.548)]; p['pad'] = 6
    # skeleton placeholder captions are not drawn in the comic: free space is read from the frame the comic was drawn from
    p['occ_frame'] = {13: 10, 18: 10, 17: 14}.get(p['panel'], p['panel'])
    if p['panel'] == 17: p['keepout'] = p['keepout'] + [(0.36, 0.18, 0.43, 0.35)]   # right-angle test line
    p['img'] = f"p{p['panel']:02d}.jpg"; p['words'] = sum(len(x.split()) for x in p['balloons'])
    p['proposed'] = PROPOSED[p['beat']][0]
json.dump({'version': 'v1', 'panels': P, 'beats': beats}, open(os.path.join(H, 'desc_v1.json'), 'w'), indent=1)
print(len(P), 'panels', len(beats), 'beats')
