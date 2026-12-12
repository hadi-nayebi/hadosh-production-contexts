---
beat: B044
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B044-AUDIO-RAVI-CLIP
updated: "2026-12-11 22:41"
---

# B044-AUDIO-RAVI-CLIP — prep, queued shared 2026-12-11 22:50 EST batch, awaiting Ravi review

Sources read as plain text only, zero GitHub calls / no git / no repo code (r-043 until 2026-12-11 22:48 EST): `hidden_files/queue-2238/B044-planready.md` and stale local `section-zero/sz-jobs/section-zero/jobs/plans/context/B044.md` (front matter `updated: "2026-12-11 15:39"`). This file is local queue only; it does not claim done, verified, or plan_ready.

## Claims (max 3)

### 1. Exact line to voice (narration[0])
- Exact src quote: `- **narration[0]**: But the houseboat was designed to be a home. Where does that show up? — src: plans/.sz_jobs_base/jobs/P062-full-video/final_script.json B044; same line review/spec.json beats.44 — pass: CTX-W-B044 — maturity: raw`
- Cut window for onset check: exact src quote `correct cut range [280.74, 284.02] per CLOCK.md + reports/CLK-R-B044.md (reviewer REVIEW-CLK-R-B044)`; do NOT use the stale spec-clock row `- **cut_range**: [277.58, 281.79]`.

### 2. Ravi clip missing — only a clone take is named
- Exact src quote: `- **narration[1]**: Clone take exists: workshop/voice/home.wav — src: INTAKE_MAP.md L16 / workshop/voice/takes.json — pass: CTX-W-B044 — maturity: raw`
- Exact src quote: `- **assets_available[1]**: workshop/voice/home.wav clone take — src: INTAKE_MAP.md L16 — pass: CTX-W-B044 — maturity: raw`
- Missing evidence: neither source names a Ravi-voice clip filename, its duration, its measured onset, or any voice-identity verification. Under Ravi-only (zero non-Ravi clips, hard FAIL), `workshop/voice/home.wav` must not be substituted or assumed usable.

### 3. Locate / commission spec (execute only after 22:48 EST, shared branch `muse/sz-jobs`)
- Locate: search the shared job set / shared audio assets for a Ravi-voice clip whose transcript is exactly "But the houseboat was designed to be a home. Where does that show up?" Record filename/path, duration (s), and measured onset offset within cut range [280.74, 284.02] in shared `plans/context/B044.md`, replacing/quarantining the clone-take rows above.
- If none exists: commission/record that exact line in Ravi voice only (no Hadi clone, no other voice), then record the same filename/duration/onset fields; if commissioning is blocked, record "no Ravi clip exists" as the explicit blocker in shared `plans/context/B044.md` instead of using the clone take.
- Pass criteria (all required): (a) clip named and present in shared space; (b) transcript matches narration[0] verbatim; (c) voice identity audited clip-by-clip as Ravi, zero non-Ravi; (d) duration + onset measured and fit [280.74, 284.02] without overlapping B043/B045; (e) result written to shared `plans/context/B044.md` with frontmatter updated.
- Fail criteria (any one): clone/other voice used; transcript mismatch; clip unnamed/unshared; onset/duration unmeasured; self-review. On fail: plan_ready stays no, verified stays 0.
- Reviewer: reviewer != owner (owner: noema; review by Ravi or another non-owner), per REVIEW never self-review.

## Verdict
Queued prep only — shared 2026-12-11 22:50 EST batch, awaiting Ravi review after 22:48 EST. plan_ready: no, verified: 0, gaps_closed: 0, duplicates: 0.
