# Unit 6 desc check — UPDF-CTX-0043 (row 10582) 2026-12-13 ~00:50 EST

Scope: desc_v1.json (landed 00:38, 21 panels) + desc_noema_v1.json (00:31, 10 beats),
vs TRANSCRIPT_LOCKED.md (Hadi 2026-12-12 23:53). Supersedes desc_check_0013.md
(row 10424), which covered panels_v1.json at 20 panels; panels_v1.json is now
21 panels (B058 split into panels 3/4/5, one sentence each).

## Gates (run this pass, exact output)

- `python3 context/transcript_check.py context/units/unit-06` → exit 0:
  "transcript_check unit-06: 22 sentences, 21 panels, 0 defects
  (TRANSCRIPT_LOCKED.md vs desc_v1.json)".
- `python3 context/consolidation_check.py context/units/unit-06` → exit 1:
  "1 defect(s), no consolidation*.json in unit-06 (no score to quote)".
  Usage: `consolidation_check.py [unit-dir]` (default unit-01). No Unit-6
  consolidation score exists yet — do not quote one. make_consol_v1.py is in
  the unit dir (builder in flight), but no consolidation*.json has landed.
- `python3 context/transcript_check.py context/units/unit-07` → exit 1:
  "transcript_check: missing desc in unit-07". TRANSCRIPT_vA2.md landed 00:43
  (flipped one-unit proposal, boundary undecided awaiting Hadi — NOT locked),
  but unit-07 has no desc_v*.json, so the gate refuses on the missing desc and
  says nothing about A2's wording. consolidation_check on unit-07 likewise
  exit 1, no consolidation*.json. A2 must not be treated as locked or gated.

## desc_v1.json structure (measured)

- 21 panels, beats B057×2 B058×3 B059×2 B059.1×1 B060×2 B061×3 B062×2
  B063×2 B064×2 B065×2 = all 10 locked beats, 22 locked sentences.
- Balloons: panel 14 (B062) carries 2, all others 1 (≤2 cap holds);
  balloons == balloon_text 21/21.
- keepout: present and non-empty 21/21, 39 boxes total, 0 invalid
  (every box 0≤x0<x1≤1, 0≤y0<y1≤1). This closes desc_check_0013's
  "keepout absent 20/20" blocker.
- moves: present and non-empty 21/21 (36–496 chars, median 228). This closes
  0013's "moves absent 20/20". Thinnest: panel 15 (B062 question, 36 chars
  "Held: nothing moves on the question.") and panel 19 (B064, 65 chars) —
  both are deliberate holds; builder to confirm the hold, not a missing move.
- desc/description/camera fields: absent 21/21. Motion and camera are merged
  into `moves`; there is no separate picture-description field per panel.
- note: empty 18/21; non-empty only panels 8 (B059.1 not built), 9–10
  (B060 audio owed, row 10372) — the right three.
- status: 15 built / 6 "new visual" (panels 8 B059.1, 9 B060, 16–17 B063,
  20–21 B065). audio_owed true on panels 8, 9, 10 only.
- t0/t1 null only panel 8 (B059.1, no take/window yet).

## 80% visual gate (every panel an actual visual)

- Every panel names an `img` (p01.jpg–p21.jpg) and a frame_t: 21/21 referenced.
- On disk at 00:50: panels_v1/ holds p01.jpg–p09.jpg only (9/21; p09 landed
  during this check, builder rendering live). Panels 10–21 img files do not
  exist yet — a PDF built from desc_v1.json right now would have 12 missing
  pictures. Recheck the directory at merge time; do not claim the 80%
  checkpoint until 21/21 img files exist AND a fresh panel check marks them.
- Panel 8's p08.jpg exists but is a staging-B060 placeholder (its own note
  says so; frame_t 390.8 sits inside B060's window, t0/t1 null) — referenced
  visual ≠ B059.1 slot-machine visual. Same class: panels 9, 16, 17, 20, 21
  are "new visual" (not in film); their pictures must be the created panels,
  labelled as such, per UNIT.md 80% gate.

## desc_v1 vs desc_noema_v1 coverage

- desc_v1: panel-level (21), real staging clock (t0/t1/frame_t), balloons,
  keepout, moves, img refs, per-beat `proposed` ideas (10/10 beats).
- desc_noema_v1: beat-level only (10 beats, same B057–B065+B059.1 coverage,
  narration = the 22 locked sentences), picture + motion prose per beat
  (picture 101–306 chars, all non-empty), labels/label_count, arrow_count 13,
  global_picture_rules. No panels, balloons, keepout, img, or frame_t;
  timings are estimates only (sum 72.8 s, explicitly not the staging clock).
- Noema plain `motion` field absent on B059.1 and B060 (8/10 present); those
  two carry nested `motion_proposed` instead — a merger reading `motion`
  gets nothing for the two beats that most need it.
- Gate blind spot: transcript_check picks desc_v1.json; desc_noema_v1.json
  is invisible to it (name does not match desc_v*). Noema's narration was
  verified by reading, not by the gate.
- Axis-label mismatch for builder to settle: desc_v1 panel 9 moves says the
  dials land on 'price', 'carrying', 'time on board' (desc_v1.json:300);
  desc_noema_v1 labels the same axis "can carry" (desc_noema_v1.json:112,123).
  Locked narration (TRANSCRIPT_LOCKED.md:14) is "how much a boat can carry" —
  neither short label is the spoken phrase; pick ONE label for dial + axis end.

## Exact defects for builder merge (file:panel)

1. desc_v1.json panels 10–21: img p10.jpg–p21.jpg missing on disk at 00:50
   (12 files). Merge blocker until rendered; recheck panels_v1/ at build.
2. desc_v1.json panel 8 (B059.1): placeholder picture + frame_t 390.8 inside
   B060 + null t0/t1; must stay labelled NOT BUILT in the PDF (note already
   says it — keep the label on the page, not only in JSON).
3. desc_v1.json panels 9–10 (B060): t0/t1 are the pre-lock take's timings,
   audio_owed true (row 10372); do not present timings as locked-line timings.
4. desc_v1.json panel 10 status "built" vs beats.B060 status "new visual":
   panel-level and beat-level status disagree for B060 (panel 9 new visual,
   panel 10 built, beat new visual). Pick one convention before scoring.
5. desc_v1.json panels 15, 19: moves are bare holds (36 / 65 chars) with no
   camera statement; confirm deliberate hold vs missing description.
6. desc_v1.json:300 vs desc_noema_v1.json:112: axis label 'carrying' vs
   'can carry' — settle one (see above).
7. desc_noema_v1.json B059.1, B060: no plain `motion` field
   (`motion_proposed` nested) — merger must read the nested field or Noema
   flattens it.
8. unit-06: no consolidation*.json → consolidation_check exit 1, no score
   quotable until the builder lands one and it passes.
9. unit-07: transcript_check exit 1 (missing desc) — A2 transcript ungated
   and unlocked; no desc/consolidation work should treat it as settled.

## Curiosity

Weakest landing: B060's three new axes are not parallel as labels
(price / carrying-or-can-carry / time on board), so the composite that must
sort by purpose reads as one noun, one verb phrase, one noun phrase.
PROPOSED row appended to context/B060.md (ARC-8): parallel short axis labels
(price / load / time aboard) on dials and axis ends, narration unchanged —
src: units/unit-06/TRANSCRIPT_LOCKED.md:14, desc_v1.json:300,
desc_noema_v1.json:112.
