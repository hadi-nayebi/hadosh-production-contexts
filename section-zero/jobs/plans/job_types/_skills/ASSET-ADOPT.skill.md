# ASSET-ADOPT skill — adoption craft (picker injects by convention, skill_sha pinned at claim)
- decision: An asset that already exists and was approved or used is adopted into the registry, never remade; adoption records provenance, it does not rebuild bytes. source: Hadi 2026-12-19 15:22 reuse-existing-assets ruling.
- floor: Never adopt when an entry with the same plan_row or asset_path already exists in the target registry — a second adoption is a duplicate, not a variant; refuse and report. Cite: ASSET-ADOPT type §1 duplicate-adoption refusal.
- floor: Evidence must name the asset_path verbatim and hash to evidence_sha; an evidence file that merely exists proves nothing. Bad: adopting on existence alone. Cite: ASSET-ADOPT type §3 step 2.
- floor: measured is recomputed from the asset bytes, never claimed: pdf exactly {pages, bytes}, image exactly {width, height}; {pages, panels} refuses. Cite: r-1260 divergence, ASSET-ADOPT type §3 step 3.
- floor: The entry carries the exact key set only — no producer_instance, no placement or look fields, no approval; status stays registered until ASSET-PACK-REVIEW approves. Cite: ASSET-ADOPT type §4 done-check.
- floor: Test rounds write only registry-test-<side>.json and never touch the canonical registry; production writes the canonical registry only. Cite: r-1230, ASSET-ADOPT type §1.
- floor: may_create_paths names /entries/* (append pointer /entries/<index>); /entries/<plan_row> refuses every append. Cite: ASSET-ADOPT-U2-ravi-T1 BLOCKED defect.
