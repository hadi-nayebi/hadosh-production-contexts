---
id: LIVE-PROMOTION
row: LIVE-PROMOTION
family: GATE
owner: ravi
lane: main
status: parked
updated: "2026-12-14 17:35 EST"
tier: T0
target_file: plans/hq/BOTTLENECKS.md
claim_path: "Ravi-main curated promotion only; never claimed by a worker"
depends_on: "row 20555 LAYER-BG-U04 package in plans/context/reports/LAYER-BG-U04.md (ready) + Ravi-main curated promotion decision"
waiting_for: "LIVE-PROMOTION main curated live promotion decision (row 20555 package ready)"
---
# LIVE-PROMOTION — gate for curated staging-to-live promotion
STRUCTURAL (BOTTLENECKS registry, TLDR-1642-1214): only Ravi-main pushes live, after live_promote check + load_tree + frame check, decided the same hour. Never a Hadi gate. First held row: 20555 LAYER-BG-U04 (package in plans/context/reports/LAYER-BG-U04.md). Numeric companion row 55778.

- TLDR-1727-1214 17:36 EST: named waiting_for + depends_on (was UNNAMED:parked + ORDER-ONLY faults, same fix as 55778 TLDR-1700).
