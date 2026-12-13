# CTX-C-B031 — row 0279 report

Beat first: rows pasted into `plans/context/B031.md` ## EVENTS (18 `pass: CTX-C-B031` lines incl. gap + method), then this report, then job status.

## Method
- Re-checked row 0279: `status: pending`, `owner: ravi`, 0 prior `pass: CTX-C-B031` rows — claimed (running, attempts 1), no duplicate.
- Read neighbours B030/B032 ## EVENTS first (NEIGHBOURS rule), CLOCK.md B031 row (speech 193.68–195.46, window 193.733–196.500).
- Cut frames from `review-cut-2e35928.mp4`: every 0.5 s 193.5–196.5, plus each predicted new-chip start ±0.1 s (coracle 194.733, longship 195.067, trireme 195.367, carrack 195.633, speedboat 196.0, houseboat 196.267, hovercraft 196.6 — predicted src B031 ## STABLE live nodes), plus 196.7/196.9/197.3 boundary frames. Live t = predicted cut t + 12.635 (## CLOCK clock_row); delta = observed − predicted.

## Findings (all in B031 ## EVENTS table, event | cut t | live t | delta | src)
- 193.5–194.0: 5 boat objects, no chips. 194.0–194.5: boats→5 chips cross-fade (CONFIRMED, matches B030 EVENTS cross-fade ~194.0) — NEW vs PICTURE.
- All 7 new chips OFF late vs predicted node times: coracle +0.10…+0.24, longship +0.10…+0.20, trireme +0.10…+0.36, carrack +0.27…+0.37, speedboat +0.10…+0.17, houseboat +0.23…+0.43, hovercraft +0.10…+0.30 s (fade-onset ranges from ±0.1 s frames).
- PICTURE radial accent re-trace of 12 pins: MISSING in cut 193.5–196.9.
- Hovercraft absent at 196.5 and 196.7, solid 196.9 → 12 labels complete ~196.9, not 196.5. Canoe/kayak green already faint 197.3 (B032: first clear 198.0).

## Gaps
- Opened 1 OPEN gap in B031 ## GAPS with src: labels-complete 196.5 claim (B032 EVENTS + B031 EVENTS row) conflicts with cut frames 196.5/196.7/196.9; correction owed in B032 (outside this row's target files).

## Counts
- `grep -c 'pass: CTX-C-B031' plans/context/B031.md` = 18 (≥4 required, rows under ## EVENTS + 1 gap line).
- json_writes: 0. No GitHub calls.
