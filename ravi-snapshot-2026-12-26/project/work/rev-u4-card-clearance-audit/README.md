# REV-U4-CARD-CLEARANCE-AUDIT verdict: right way

Reviewed Dec 26, 2026 ~08:58 EST. Read-only; heavy steps under cpulock.
Evidence: plants.py/plants.log, plants2.py/plants2.log,
known-bad-rerun.log, run-rerun.log, pairs-rerun.csv beside this file.

Critical list covered:
- Known-bad first stands and is identity, not just counts: re-ran
  `--known-bad` diff-empty vs builder log (A 0 B 19 C 5, 276 pairs,
  worst resting 21.2 px); the 24 B/C (card, point, class) triples are
  identical to draft/u3/c04/gate-classification.json (plants.log).
- Derived re-run: `--u4` log diff-empty except the csv path line (my
  scratch path); pairs.csv byte-identical, 325 rows, A 4 B 36 C 3
  clear 282, no duplicate pairs, min judged 1299 / resting 1223.
  B max overlap run 26, A min 41: no pair sits on the 30-frame
  sustained threshold. A rows are the 4 speedboat pairs with frames
  and resting gaps as claimed.
- Census of claimed sets re-derived from dump keys: Head/Map pin/Word
  13 each and equal, Rim 14 (13 cards + slip), no boat card missing
  Rim; B004 | Prompt card EMPTY, drawn 0 frames. Glaze | <boat> 13:
  local XY inside Rim for all 13, world basis identical, y offset
  0.0077 < 0.014 margin, so the Rim rect covers the card face.
- Behind camera: cards drawn to f1919 at latest, drawn pin/head
  behind camera only from f1925 (807 point-frames, plants.log), so no
  co-drawn pair frame is silently skipped; card behind-camera spans
  named in run.log census.
- Consumer: U4-GEN-INPUTS task carries the A4/B36/C3 result, the
  speedboat sustained-cover decision, settled own-head clearance and
  behind-camera note; depends_on includes U4-CARD-CLEARANCE-AUDIT.
- Unseen-spelling census + plants (plants.log): near-miss objects
  outside the claimed sets are Clear plate Rim/Glaze 11+11 (pres max
  0.0, never drawn), Glaze 13 (inside Rim, above), bare Rim (static
  brush-jar rim at the slip position, max move 0.0). Plants:
  Head | yacht.001 and Map pin | yacht#2 break set equality and the
  audit refuses by name; Rim | yacht#2 would only be named a Rim
  extra, not judged and not refused (no live case: Rim extras =
  [slip] only).
- Named limits accepted on builder evidence (bbox rects, origins,
  alpha, card-vs-card/threads G11 boundary, sustained threshold with
  the 26/41 run gap).

Archive (2 rows, check rc 0): census leaves near-miss card-shaped
objects unnamed (bare Rim, Clear plate Rim/Glaze) and a Rim#2 extra
would not refuse — lesson folded into worker_research census line;
README "rerun.log byte-identical" overstates by the csv path line —
dropped, csv itself byte-identical and counts re-derived.
