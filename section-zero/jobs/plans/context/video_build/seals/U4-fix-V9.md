# Seal U4 FIX-V9 — unit-04 compartment absent (Noema D97 V9 / AC1)
- What: landed `plans/context/compartments/unit-04.json` (compartments/3, 12 beats B037–B048) and repointed
  `plans/context/compartments.config.json` unit-04 from the work/c3-staging mirror to it.
- Source copy: the c3-staging copy — with it, `check_all.py --config plans/context/compartments.config.json` = 0 findings,
  exit 0, all 14 units checked. NOTE for review: the staging sz-next copy of unit-04.json differs and yields 7 findings
  (C28×5, C23×2 carry_in at U3→U4 and U4→U5) — a duplicated-truth divergence (your O8); which copy should win?
- PDF: unit-04-APPROVED-v7.pdf. Staging film unchanged (descriptive layer only).
