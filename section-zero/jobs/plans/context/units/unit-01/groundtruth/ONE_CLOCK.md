# Unit 1 — ONE CLOCK table (UPDF-CTX-CLOCK-1443, row 7078, 2026-12-12 ~14:52 EST)

Purpose: reconcile screen (scene) time vs JSON key (local) time for every Unit-1 line, so the
storyboard desc, beat files and JSON can be read on one clock. Sources, all existing files:
- plans/context/units/unit-01/groundtruth/TIMELINE.md:3 (film clock + per-event scene [local])
- plans/context/units/unit-01/groundtruth/captions.json (ASR speech t0-t1 per line)
- plans/context/units/unit-01/desc_v3.json (panel t0/t1/frame_t, v5 storyboard text)
- plans/context/units/unit-01/groundtruth/v1/INDEX.csv (panel frame times + anchor events)

## The mapping (recomputable)
Root `film` clock pairs are [scene, local]: [[0,0],[29.4,29.4],[31.35,29.78],[33.466333,31.333]]
(TIMELINE.md:3). So: scene = local up to 29.4; scene 29.4-31.35 maps local 29.4-29.78 (slow);
scene 31.35-33.466 maps local 29.78-31.333; after scene 33.466, scene = local + 2.133.
Per-group clocks retime further (examples below), so there is NO single offset before 33.47:
words-label local 2.205 shows at scene 1.72 (offset -0.49, TIMELINE.md B001 bullets);
b8-google local 29.488 shows at scene 31.73 (offset +2.24, TIMELINE.md:123);
tray-landing local 34.633 shows at scene 37.53 (offset +2.90, TIMELINE.md:147 — film +2.133
plus tray group retime +0.76); camera push local 36.6-38.967 shows scene 38.74-41.10
(offset +2.14/+2.13, TIMELINE.md:154-168 — pure film offset, camera clock).
Rule for builders: quote scene time for anything Hadi sees/hears; convert a JSON key with the
film mapping above, then check the node's group clock in TIMELINE.md before trusting ±0.1 s.

## Per line: speech (scene) vs panel vs anchor key (local -> scene)
| beat | speech scene t0-t1 (captions.json) | panels (desc_v3 t0-t1, frame_t) | anchor event local -> scene (TIMELINE.md) |
| B001 | 0.00-4.62 | P1 0.0-1.9 f1.9; P2 1.9-4.62 f4.0 | crt-llm 1.20->1.20; words-label 2.205->1.72; numbers-label 2.865->2.47 |
| B002 | 5.30-8.88 | P3 5.3-8.88 f8.0 | english-label 6.27-7.00 scene (INDEX.csv p03) |
| B003 | 9.37-13.99 | P4 9.37-10.65 f10.6; P5 10.65-13.99 f12.3 | count-label 9.60-10.45 scene; flash2 peak 12.31 scene (INDEX.csv p04/p05) |
| B004 | 14.57-15.39 | P6 14.57-15.39 f15.9 | card 14.71-15.01, mark 15.15-15.76 scene (INDEX.csv p06); frame 0.51 s after speech end |
| B005 | 16.67-19.67 | P7 16.67-19.67 f19.0 | junction-ring 16.72-18.04 scene (INDEX.csv p07) |
| B006 | 20.17-23.43 | P8 20.17-23.43 f22.8 | CRT fork diagram by 22.8 scene (INDEX.csv p08) |
| B007 | 23.57-31.51 | P9 23.57-26.89 f26.26; P10 26.89-29.95 f29.5; P11 29.95-31.50 f32.8 | b8-numbers pulse local 25.523->scene 26.09 peak 26.257 (TIMELINE.md:111); b8-transformer sign local 28.16->scene 28.73 (TIMELINE.md:119); bulb-lit peak scene 29.03 (TIMELINE.md:117); b8-google local 29.488->scene 31.73 (TIMELINE.md:123) — Google appears 0.22 s AFTER speech ends 31.51, P11 frame 32.8 is 1.29 s after speech end |
| B008 | 33.58-37.72 | P12 33.58-36.54 f35.0; P13 36.54-37.72 f38.3 | handoff-writing-set local 30.917->scene 33.82 (TIMELINE.md:129); tray-landing local 34.633->scene 37.53-38.08 (TIMELINE.md:147) — tray lands during "series" (speech ends 37.72), P13 frame 38.3 is 0.58 s after speech end |
| B009 hinge | 38.21-40.09 | P14 38.21-40.09 f39.9 | camera push local 36.6->scene 38.74, ends local 38.967->scene 41.10 (TIMELINE.md:154) — drop starts 0.53 s into the line, ends 1.01 s after it |

## Beat-file anchoring B001-B008 vs desc_v3 (spoken line)
- B001 desc = captions = beat file "Narration live" (plans/context/B001.md) — MATCH.
- B002 desc = captions = beat file "Narration live" (plans/context/B002.md) — MATCH.
- B003 desc = captions = beat file "Narration live" (plans/context/B003.md) — MATCH.
- B004 "Where would you begin?" captions 14.57-15.39; beat file voice-04 live 14.5666-15.6066
  file window, speech 14.6-15.5 level scan (plans/context/B004.md:43,50) — MATCH (file window
  includes tail silence; speech end differs by source, desc uses ASR).
- B005 desc = captions; beat file timeline sentence-05 same wording (plans/context/B005.md) — MATCH.
- B006 desc = captions; beat file narration same (plans/context/B006.md) — MATCH.
- B007 desc/captions play Hadi's 2026-12-11 02:35 revert "...the language model that
  researchers at Google built" (plans/context/B007.md:36 final-wording) — MATCH; known open
  item stays: no clean take, Ravi placeholder plays (B007.md:38), sign reads LANGUAGE MODELS.
- B008 desc = captions = hadi.promise_line (plans/context/B008.md:32) — MATCH.
No spoken-line mismatch found; no new OPEN gap needed. Timing notes above (P6/P11/P13 frames
after speech end; Google +0.22 s after line end) are storyboard/anchor facts for the builder,
not desc errors: desc t0/t1 equal captions speech times for all 14 panels (checked panel by
panel against captions.json lines; P1/P2 split B001 at 1.9 = "turns" onset, P4/P5 split B003
at 10.65, P9/P10/P11 split B007 at 26.89/29.95, P12/P13 split B008 at 36.54).

## What this moves
consolidation.json clock item (0.3, "documented in appendix; not yet reconciled in JSON"):
the reconciliation table now exists with recomputable mapping + per-line anchors; remaining
0.x is the JSON-side decision (re-key or keep film clock) which is the builder's/Hadi's, not
context's. Builder can recompute every number from TIMELINE.md + captions.json + desc_v3.json.
