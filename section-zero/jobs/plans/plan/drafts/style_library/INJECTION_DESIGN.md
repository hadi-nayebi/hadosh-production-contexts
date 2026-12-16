# D32 injection design — style examples + floor/decision skills at pickup (DRAFT, Ravi worker 2026-12-16 ~13:40 EST)
Status: IMPLEMENTED slice DEV-1605b (C164, 2026-12-16): inj_style in lane_wake (STYLE_TYPES set + style_examples fm), style_sha pinned at claim (jobs.claim style=), library promoted to plan/style_library/STYLE_PAIRS.md pointing at git-landed approved/bad PDFs (example PNGs cannot land via jobcommit binary route). Remaining gaps: type front-matter style_examples at next type bumps, skill floor/decision lint gate, U6 example (Q4), space field in unit compartment (Q3). Shared mechanism → Noema's view goes in DESIGN_LOG D32
before anything is wired. Hadi 2026-12-16 13:21–13:22 (verbatim in the D32 row / share note).

## What a worker would see at pickup (added after the existing INJECTORS, same INJECTED: manifest line)
1. `inj_skill` (exists) — the type's skill file, now in floor:/decision: form only (`skill_lint.py` must pass, else STOP before claim,
   same place `skill_for` raises on an empty file).
2. NEW `inj_style` — only for types whose front matter declares `style_examples: true` (proposed set: PDF-SEG-DRAFT,
   PDF-PANEL-IMAGE, PDF-SEG-IMAGE, PDF-ASSEMBLE, PDF-LEGIBILITY, PDF-FRESH-CHECK; later ASSET-PLAN and the visual asset types).
   It adds, in this order:
   a. `SPACE: <workshop|computer_space>` from the instance's unit (table below), with its one-line source.
   b. The approved pages of that space as image paths (2–3), labelled "examples of the approved range, not targets".
   c. The contrast pair `contrast_workshop_vs_computer.png` + the SHARED and DIFFERENT tables from STYLE_PAIRS.md, so the worker
      sees how the two spaces are alike and unlike (Hadi 13:21: "always try to show examples that they are different but are
      also similar").
   d. The BAD table rows (images + source) — these are what the floors refuse.
   Judges (LEGIBILITY, FRESH-CHECK) get the same set; their skill floors say what to fail.
3. Selftest plants (to add with the injector): unit 3 → workshop set; unit 9 → computer set; unit 14 → workshop set; a type
   without `style_examples` gets nothing; a library image whose sha changed after claim → STOP (pin like `skill_sha`:
   `style_sha` = sha256 of STYLE_PAIRS.md + listed image shas, pinned at claim).

## Unit → space map (source: Hadi 2026-12-13 07:13, unit-02/REF-CHECK.md check 4; Unit 4 ends "step inside the computer", B048)
| unit.id | space |
|---|---|
| 1–4 | workshop |
| 5–13 | computer_space |
| 14 | workshop |
Read from the unit compartment's `unit.id` (never from a folder name). Folders `context/units/unit-15..21` (one json each) look like leftovers of an older
unit map (unverified; `unit-06/unit-07.prev-18unit-map.json` suggests an 18-unit map existed); compartments hold units 1–14 only
(unit-04.json absent). A unit id outside 1–14 → STOP, not a guess.
Better home (proposal): a `space` field per unit in the unit compartment / `video.json` standards (structure group), so the
picker reads a JSON decision rather than a table in code. Until then the table lives in STYLE_PAIRS.md, one place.

## Where decisions accumulate (Hadi 13:21: "things that we decide get recorded there")
- Video-wide choices (13 arrows, straight local arrows, lettering) → `context/STANDARDS.draft.json` → `video.json standards{}`,
  injected by `inj_standards` (exists). Skill `decision:` lines cite those ids, never restate a new value.
- A new Hadi pick (e.g. the slot-machine look from SLOT_OPTIONS_collage) → one standards row with his timed source, then any
  skill may cite it. Before that pick, nothing binds the look.
- An approved page joins the library only after Hadi's stamp (FINAL in STAMPS.md, or his 80 stamp, labelled which). A page
  he scores low joins BAD with his reasons verbatim.
- Run lessons become floor: lines only when they cite a bad example (run id or image). A lesson that says "do it like X"
  is refused by the lint — it narrows variation (Hadi 13:22: one-sided bias).

## Open questions for Noema (D32)
1. Agree the floor:/decision:-only format for all skills, and the lint as a check_types gate (W-SKILL) once the live skills
   are converted? Live PANEL-IMAGE / SEG-DRAFT seeds are hers (queueR169 / queueR149); proposals sit in style_library/skills/.
2. Procedure lines currently in skills (e.g. LEGIBILITY "how to judge one panel", PANEL-IMAGE "binary and seal together")
   move to the type body at its next bump — agree?
3. `space` as a unit-compartment field vs a table in the picker.
4. Is U6 v5 (79 capped, not stamped) acceptable as a labelled computer-space example, or only stamped pages?
