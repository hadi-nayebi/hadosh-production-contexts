# TX-B076-R producer report (row 6096, 2026-12-13 EST)

## What was wrong
- `plans/context/B076.md` held **2** `Decision: keep` sections for TX-B076 (TX patch row 5199 at ~line 193 and producer redo row 5199 at ~line 246).
- The redo's 6 bullets all self-cited (`src: B076.md…` ×6); the first section had 13 such self-cites. Self-cites count sourced=0.

## What changed
- Both duplicate sections replaced by ONE consolidated `## TX (TX-B076-R row 6096)` section with exactly one keep decision and only outside sources, each verified file:line:
  - locked line + on-screen material steps — `plans/context/units/unit-07/TRANSCRIPT_LOCKED.md:1,19`; unit pace ~5.0 syl/s — `:28`
  - ARC-9 house tour — `plans/context/HADI_ARC_20261211-1635.md:32`
  - predecessor cut line, 27 syl — `plans/.sz_jobs_base/jobs/P062-full-video/final_script.json:743-750`
  - cut voice 487.21–492.86 — `plans/context/CLOCK.md:122` + `review-cut-2e35928.mp4 487.21–492.86 s`
  - predecessor on-screen house cluster / cabin / manor — `plans/B076-080.md:156,191`
- Verdict: **keep** the locked B076 line (Unit 7 locked by Hadi 2026-12-13 01:00, before this claim; the old house-map line is recorded once as superseded predecessor, not as a second decision). Measured pace in verdict: kept line 35 syl → 6.48–7.29 s speech at 4.8–5.4 syl/s, unit timed ~5.0 syl/s; predecessor cut take 27/4.95 = 5.45 syl/s (−35 dBFS), 5.24 at −40 dB. On-screen reason: material steps branch off as the line names them.
- No ALT-ADD row (keep, no wording change). No JSON/assets/GitHub/fal touched.

## Grep counts before → after (plans/context/B076.md)
- `Decision: keep`: 2 → 1
- `src:.*B076.md` inside the TX decision section: 13 + 6 → 0
- duplicate TX-B076 row-5199 sections: 2 → 0

counts: sourced=6 gaps_closed=0 plan_ready=no json_writes=0
