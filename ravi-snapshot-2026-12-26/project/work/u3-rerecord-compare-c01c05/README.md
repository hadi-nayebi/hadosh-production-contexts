# U3-RERECORD-COMPARE-C01C05 — re-record compare c01–c05, finish DAILY-U3-C5 delivery

## Re-record (new reviewed pin, script daad52b4…)
From PROJ, each under `render-slot/cpulock --job U3-RERECORD-COMPARE-C01C05 -- nice -n 15`:
`python3 draft/film_gate.py record u3 cNN every-frame-compare` (no caller command).
All honest PASS, fails 0 (record-c01.log … record-c05.log):
- c01 frames 1–842, camera worst 0.0278 px (cpulock queue wait 433.8 s behind review suites)
- c02 frames 813–1330, camera worst 0.0105 px
- c03 frames 1273–2218, camera worst 0.0122 px
- c04 frames 2159–2978, camera worst 3.55e-05 px
- c05 frames 2919–3491, camera worst 3.55e-05 px
No pin hand-edited, no film changed, c06 untouched (U3-GEN-C6 building beside).

## Delivery (DAILY-U3-C5 assembled files, no re-assembly)
- Chunk: `python3 draft/film_gate.py deliver work/daily-u3-c5/Unit-03-C5-draft.mp4.report.json ~/workspace/your_files/unit3-c5/Unit-03-C5-draft.mp4`
  → FILM GATE OK, sha256 b31cc73c… (deliver-c05.log).
- Joined first attempt REFUSED rc 4 (deliver-joined.log): c04 classified unit-gate FAIL
  stale — concurrent U3-GATE-G11-TRUNCATION edited gate_u3_gen.py (message completeness
  only; before/after gate JSON differ only in the G11 msg, same 19 failing + 5 flagged
  pairs) after classification. Waited for REV-U3-GATE-G11-TRUNCATION verdict "right way",
  then reclassified through the tool, same reviewed pairs (c04-pairs.json extracted from
  the standing classification, 19 B + 5 C):
  `python3 draft/film_gate.py classify u3 c04 --by U3-CARD-CLEARANCE-C4 --review REV-U3-CARD-CLEARANCE-C4 --pairs work/u3-rerecord-compare-c01c05/c04-pairs.json`
  → CLASSIFIED, judgment pending-hadi (classify-c04.log; classify re-runs the gate fresh
  and requires exact pair coverage).
- Joined retry → FILM GATE OK, 5 chunks PASS, locked U1/U2 matched by SHA, classified
  FAIL carried openly (deliver-joined2.log), sha256 e3131006….
- Still copied: Unit-03-C5-still-f2968.png (1280×720, sha256 bd0e7da9…, viewed by
  DAILY-U3-C5: overlapping pairs visible, no Z spindle).

## Verify
From PROJ `python3 work/daily-u3-c5/verify.py` → PASS (verify.log): C5 513 frames/17.1 s,
joined 7,565 frames/252.167 s, audio = video both, still 1280×720, c04 classification
19 B + 5 C pending-hadi carried in joined, c05 checks draft-frames/every-frame-compare/
unit-gate/photo-apply all PASS.

## Flags for Hadi (open, not decided)
Q4 overlapping arrows built recommendation A (canoe/kayak ×0.826, houseboat/speedboat
×0.627); fleet houseboat/speedboat shapes return f3246/f3274 with threads + 12 labels
kept, keep/drop his judgment; joined carries c04 classified FAIL 19 B + 5 C pending-hadi.

Nothing sent to Hadi, dailies.json untouched (Ravi sends + logs after REV-DAILY-U3-C5).
