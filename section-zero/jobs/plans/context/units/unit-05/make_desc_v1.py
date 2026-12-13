#!/usr/bin/env python3
"""Unit 5 desc v1: panels_v1.json (locked balloons + ASR spans + frame times) + what is on screen / moving (read from our staging
frames groundtruth/v1/raw + survey renders 315.5-369.5 s every 4.5 s) + one PROPOSED motion idea per beat (labelled, sourced;
nothing proposed is in the video). Keep-outs / balloon zones are panel fractions (x0,y0,x1,y1)."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(H, 'panels_v1.json')))
K_FAN = [(0.30, 0.18, 0.80, 0.80)]          # head-on fan + origin glow (B052, B056)
K_BUNDLE = [(0.0, 0.10, 1.0, 0.30), (0.15, 0.56, 0.95, 0.70)]   # wire-boat procession + side bundle (B054)
K_FLOWER = [(0.0, 0.0, 0.80, 0.80)]         # hinge flower over the tray (Unit 4 last frame)
K_NONE = []
SK = 'SKELETON on screen: '
MOVES = {
 1: ("Hinge-in (Unit 4's last frame): the 13-ray flower still stands over the tray in the warm room, houseboat + cutter pair green, "
     "white placeholder caption over the middle. No push into the computer: the next frame of the film (315.0 s) is black.", K_FLOWER),
 2: (SK + "black card, white placeholder caption of the whole old B049 line (315.0-323.1 s) and a tiny grey skeleton tag top-left. "
     "No photograph appears on \"Remember this photograph?\".", K_NONE),
 3: (SK + "the same black card held, nothing moves.", K_NONE),
 4: (SK + "the same black card held to the end of B049 (323.1 s).", K_NONE),
 5: ("NOT BUILT: B049.1 (silent arrow lift) has no slot on staging; at its proposed moment (322.9 s) the film still shows the B049 black card.", K_NONE),
 6: (SK + "cut to the dark computer void (soft navy haze, b050-void) with the B050 placeholder caption centred; no axis, arrows or "
     "speed lift on screen.", K_NONE),
 7: (SK + "void + caption held still through \"above the plane and sent others below it\" (329.7 s).", K_NONE),
 8: (SK + "black card again for B051 (329.7-336.6 s), placeholder caption of the old line.", K_NONE),
 9: (SK + "black card held; no tip-to-tip reading, no question pause in the picture.", K_NONE),
 10: ("The void returns with the head-on 13-arrow fan (b052-fan, tagless, colours pink/teal/grey/lavender/yellow/orange) round a soft "
      "yellow origin glow at the centre; placeholder caption over the fan. Tips are fixed from here on.", K_FAN),
 11: ("Origin glow starts to drift up-left as the shared origin recedes in depth (spaces.b052 o052 keys from 336.58 s); "
       "shafts swing slightly, tips stay put.", K_FAN),
 12: ("Recede continues: glow smaller and further up-left, shafts lean toward it. This IS the picture B052.1 narrates (tips kept, "
       "arrows followed back), but on staging it plays under the old B052 take with no ~3 s hold.", K_FAN),
 13: ("Glow now well up-left of the arrow crossing, shrinking (b052-halo shrinks as the origin recedes).", K_FAN),
 14: ("End of the B052 recede (340.8 s): small glow far up-left, the fan's shafts now converge toward it. The camera stays head-on: "
       "there is no pull-back reveal of a far origin.", K_FAN),
 15: (SK + "black card for B053 (341.1-347.7 s): no side view, the turn to the side is not built.", K_NONE),
 16: ("BORROWED from B054 (349.0 s): side view, the 13 shafts run left-to-right almost together from a far origin at left; a row of pale "
       "cyan wireframe boats scrolls left across the top. Only the 'straight lines from the distant origin' half of B053.1 exists.", K_BUNDLE),
 17: ("NOT BUILT: no curved arrows into a local origin anywhere on staging; the borrowed B054 side view (same frame as P16) is shown.", K_BUNDLE),
 18: ("BORROWED from B054 (349.6 s): back on the straight side view; the boat row keeps scrolling.", K_BUNDLE),
 19: ("B054 side view: 13 shafts travel together from the far left; arrowheads pulse 1.10x on \"arrowheads\" (JSON peak 347.01 s, "
       "before this frame); boat procession scrolling left across the top. No tray memory inset on \"On the tray\".", K_BUNDLE),
 20: ("Held side view, boats still scrolling; nothing extra marks \"pointing the same way all along\".", K_BUNDLE),
 21: (SK + "void + B055 placeholder caption (354.7-363.0 s). No middle arrow drawn, no average highlight. Staging also has Noema's "
       "LAYER-B055-4 boatness-ray pulse (e27f304, peak 360.99 s), not in this measurement copy.", K_NONE),
 22: (SK + "void + caption held; the word \"boatness\" has no picture.", K_NONE),
 23: (SK + "void + caption held (old take says \"a word you rarely hear\").", K_NONE),
 24: ("NEW lines (no take): at the proposed slot the film still shows the B055 void + caption.", K_NONE),
 25: ("NEW lines (no take): same void + caption; no 'made-up word' side note on screen (proposal only).", K_NONE),
 26: ("B056: head-on 13-arrow fan round the shared origin (b056-fan) in the void, placeholder caption over it; held still, no look-back "
       "move along the arrow.", K_FAN),
 27: ("Held head-on fan to the end of B056 (369.8 s); the second photograph's pattern is not overlaid.", K_FAN),
}
SRC_W, SRC_A = 'HADI_WALKTHROUGH_20261211-1352.md', 'HADI_ARC_20261211-1635.md'
SRC_R = '~/workspace/section-zero/assets-intake/computer/reveal.py + review-cut-2e35928.mp4 309-352 s (groundtruth/cutref)'
PROPOSED = {
 'B048': ("(Unit 4 hinge) push into the computer: the room falls away to the void where the first photograph waits.", f"{SRC_W} §6"),
 'B049': ("The first photograph grows out of the void as a small card to full frame (the cut, 309-314 s); its tray arrows are redrawn as "
          "flat colourful arrows on the photo.", f"{SRC_W} §7; cutref cut_309/cut_314"),
 'B049.1': ("Silent ~2 s: the colourful arrows lift off the photo into the void, the photo fades, arrows stay flat (2D) - picture only, "
           "no narration (Hadi 22:19).", f"{SRC_W} §7; TRANSCRIPT_LOCKED.md B049.1; cutref cut_320"),
 'B050': ("Rotate the flat arrows into 3D; the speed axis grows and on \"above\"/\"below\" some tips rise and some sink; the second photo "
          "overlays and its background dissolves, arrows stay.", f"{SRC_W} §8; cutref cut_326"),
 'B051': ("Boats sit at their tips (small wire boats); a light passes tip-to-tip on \"differs from the next\", then stillness on "
          "\"what makes them all boats?\".", f"{SRC_W} §9; {SRC_A} ARC-5"),
 'B052': ("A faint fourth axis glints perpendicular to all three on \"one more direction\"; on \"In here, there is\" the void opens up "
          "(space breathes). Pays off Unit 4 B047.", f"{SRC_A} ARC-6; TRANSCRIPT_LOCKED.md B052"),
 'B052.1': ("\"Look closer.\" then ~3 s slow hold while the camera pulls back along the arrows (today's recede, slowed); tips stay "
           "locked; the origin is revealed far, far back - a controlled climax.", f"Hadi 22:18/22:20 (TRANSCRIPT_v9/v11 headers); {SRC_W} §10; {SRC_R}"),
 'B053': ("Camera orbits to the side: long near-parallel shafts fill the frame, tips spread only a little at the far end (cut 340-346 s).",
          f"{SRC_R}; cutref cut_343/cut_346"),
 'B053.1': ("Two forms of the same arrows: straight from the distant origin (default), then a brief local view where they curve steeply "
           "into a nearby local origin ('flower bunch', exponential curves) and differ only at the tips; back to straight.",
           f"{SRC_W} §10 'exponential growth for the local angle'; {SRC_A} ARC-6; Hadi 22:19"),
 'B054': ("On \"On the tray\" a small memory inset of the tray photo with tips far apart; cut back to the side view travelling together "
          "on \"the same way all along\".", f"TRANSCRIPT_LOCKED.md B054; {SRC_W} §10"),
 'B055': ("The middle (average) arrow brightens on \"average\"; label \"boatness\" written by the arrow on its name; a small handwritten "
          "'made-up word' side note (proposal); a gentle pulse on \"Hold on to that word\".", f"{SRC_A} ARC-7; {SRC_W} §11; TRANSCRIPT_LOCKED.md B055"),
 'B056': ("Look back down the boatness arrow toward the local origin: shafts line up end-on and the second photograph's 13-ray pattern "
          "fades in over them (registered projection).", f"{SRC_W} §12; context/B056.md (cut 366.9-370.9)"),
}
N = json.load(open(os.path.join(H, 'desc_noema_v1.json')))
NK = {p['beat']: p['keepout'] for p in N['panels']}
NOEMA_CREDIT = ('Noema desc_noema_v1.json (11 panels, against TRANSCRIPT_LOCKED.md) cross-checked panel by panel: her 11 picture keep-out '
                'rules are carried into every beat below (noema_keepout) and all 11 hold on the staging frames (mostly because the pictures are '
                'not built yet). One wording note: her B055 rule "no -ness generalisation" is a PICTURE rule; the locked narration does say '
                '"Ness usually goes on qualities...", so it applies to on-screen labels only.')
beats = {}
for p in P:
    p['moves'], p['keepout'] = MOVES[p['panel']]
    p['img'] = f"p{p['panel']:02d}.jpg"
    if p['panel'] == 1:  # hinge: same moment as Unit 4 P18 -> reuse its tag keep-outs, free_below and occupancy frame
        u4 = json.load(open(os.path.join(H, '..', 'unit-04', 'desc_v1.json')))['panels'][-1]
        p['keepout'], p['free_below'], p['occ_path'] = u4['keepout'] + [[0.30, 0.30, 0.47, 0.86], [0.0, 0.86, 1.0, 1.0], [0.0, 0.55, 0.30, 0.86], [0.84, 0.15, 1.0, 0.62]], None, os.path.expanduser('~/workspace/section-zero/polish/work/u05-pdf/flat_occ.png')  # fresh check: balloon only on the empty tray surface right of the stem; keep-outs = 13 tags, flower, stem + foot, tray front rim, book, vase
    p['words'] = sum(len(b.split()) for b in p['balloons'])
    b = beats.setdefault(p['beat'], {'t0': p['t0'], 't1': p['t1'], 'text': [], 'status': p['status']})
    if p['t0'] is not None:
        if b['t0'] is None: b['t0'] = p['t0']
        b['t1'] = p['t1']
    b['text'] += p['balloons']; b['audio_owed'] = b.get('audio_owed', False) or p['audio_owed']
for b, v in beats.items():
    v['text'] = ' '.join(v['text']) if v['text'] else '(silent: picture only)'
    v['proposed'], v['proposed_src'] = PROPOSED[b]
    v['noema_keepout'] = NK.get(b, '(hinge, not in her file)')
# proposed slots for beats with no take (screen clock, before the new takes shift everything)
SLOT = {'B049.1': (322.6, 324.6), 'B052.1': (340.5, 349.0), 'B053.1': (348.0, 362.0)}
for b, (a, z) in SLOT.items(): beats[b]['proposed_slot'] = [a, z]
for b, v in beats.items():
    v['win'] = [v['t0'], v['t1']] if v['t0'] is not None else None
D = {'unit': 'unit-05', 'version': 'v1', 'panels': P, 'beats': beats,
     'credit': NOEMA_CREDIT}
json.dump(D, open(os.path.join(H, 'desc_v1.json'), 'w'), indent=1, ensure_ascii=False)
print(len(P), 'panels', len(beats), 'beats')
