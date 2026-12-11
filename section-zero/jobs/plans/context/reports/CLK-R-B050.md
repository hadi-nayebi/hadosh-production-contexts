# CLK-R-B050 — re-verify B050 cut clock (HQ order hq-20261211-1254)
Start 12:56:55 EST, end 12:58 EST, ~2 min, inside 5-min cap. OBSERVE only. json_writes=0.

## Task
Spec says B050 starts 314.267; CLK-ALL/CLK-2 measured 317.62–323.60; final_clock says 317.633. Re-verify with a fresh independent ASR check.

## Method
Cut audio 313–328 s and (shifted window) 314–328 s from review-cut-2e35928.mp4 → faster-whisper base.en (~/workspace/tools/whisper-venv, audio as array), +0.10 s offset per CTX.md. Raw words: plans/jobs/CLK-R-B050/words.json (37 words) and words2.json (36 words).

## Findings
- "Then" onset: CLK-2 317.62; fresh run 1 317.60; fresh run 2 (shifted window) 317.66. Mean of fresh runs 317.63. All within 0.06 s. Measured cut start 317.62 stands — no CLOCK.md number changed.
- "it." end: 323.60 in CLK-2 and in BOTH fresh runs. Cut end 323.60 stands.
- B051 "Those" onset: CLK-2 324.90; fresh runs 324.88 / 324.92, mean 324.90. final_clock "51" start 324.900 = exact match.
- final_clock "50" start 317.633 = mean of the two fresh "Then" runs (317.60+317.66)/2 = 317.63 to 0.00 s.
- spec "50" start 5:14.267 = 314.267, i.e. −3.35 s vs measured — spec is early, as on every B036–B050 beat. CLOCK.md spec note was already correct; not changed.
- CLOCK.md B050 method column updated only: now cites the two-run mean (317.60/317.66) and both-runs "it." end; plus a CLK-R-B050 paragraph appended. No numbers changed.

## STATS
STATS new_items=0 sourced_items=5 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

## CLAIMS
1. "Then" onset fresh run 1 (313 s window) = 317.60 — src: plans/jobs/CLK-R-B050/words.json ('Then' 317.60-318.10)
2. "Then" onset fresh run 2 (314 s shifted window) = 317.66 — src: plans/jobs/CLK-R-B050/words2.json ('Then' 317.66-318.12)
3. "it." end = 323.60 in both fresh runs and CLK-2 — src: plans/jobs/CLK-R-B050/words.json ('it.' 323.38-323.60), words2.json ('it.' 323.38-323.60), plans/jobs/CLK-2/words.json ('it.' 323.38-323.60)
4. final_clock "50" start 317.633 = mean of fresh runs 317.63 — src: assets-intake/review/final_clock.json '50': {'start': 317.6333333333333, 'end': 324.9}
5. spec "50" start 314.267, −3.35 s vs measured — src: assets-intake/review/spec.json beats "50" start "5:14.267"; CLOCK.md B050 row spec column 314.267 (−3.35)
