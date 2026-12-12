---
id: N-441
row: CTX-CODE-B002
beat: B002
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:36 EST"
attempts: 1
report: JOB-ctx-code-b002-n441.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:36"
end: "17:38"
branch: muse/sz-jobs
---

# N-441 CODE B002 observe (read-only text, no code run, json_writes=0)

ARC intended: opening premise — "Suppose I gave you every word in English, and asked you to do one thing." Dictionary leaves turn, ENGLISH lands centrally, sets up numbers/meaning task. 13-arrow: n/a pre-map, no arrows yet; inventing any would be fake.

Preflight: PARTIAL — `sz-jobs/section-zero/jobs/plans/context/B002.md` read in full (plan_ready: no, sources_read: 0); scene JSON absent locally (below), so node/cue/voice_mode/on-screen-text audit is SKIP, not faked. Row CTX-CODE-B002 pending in CTX_JOBLIST.md:2111. Distinct from N-427 W (primary oned order/clock) and STD-B002 (pacing/density census) — 0 duplicates below. Never self-review; reviewer ravi pending-review.

3 load-bearing claims, 0 duplicates:
1. **No auditable scene JSON in this checkout.** B002.md STABLE cites live `b001-005.json` B002 5.267–9.367s, but filename search under `~/workspace/section-zero` finds only J0118 `section-zero-b001-005.match.json`/NOTES/manifest, no scene JSON; locks/ has no b001-005 (b006-010 onward). B002.md itself: "Live nodes overlapping this beat: none found", detail "TO SYNC (L pass)". Decision: CODE verdict on nodes/cues/text = SKIP until live fragment is synced here; STABLE timings are cited, not verified, plan_ready stays no.
2. **Frontmatter contradicts body on gaps.** Frontmatter `gaps_open: 0` vs gaps[0–3] (C cut-frames, H direction, W2 landings/sfx, clock drift) plus open_questions[0–3] (sfx-english origin, opening frame clock, ENGLISH mark coords, score mix source), all maturity raw. Decision: dashboard/plan gates must not read gaps_open:0 as ready; correct count (>=4) before PLAN, gaps_closed=0 this job.
3. **Encoded audio provenance is a Ravi-only hazard.** assets_available[5]/chatgpt_sources[5]: fragment clip voice-02 described as "Hadi cloned-voice take as recorded in the cut"; sfx-english @6.997 src: none, origin open; score-bed is a stand-in. If that voice-02 is what JSON places, Ravi-only mode = hard FAIL (zero non-Ravi). Decision: synced JSON must show voice_mode/placed clip = Ravi take with provenance for sfx-english and score source before any integration claim; audit clip identity, do not inherit from B001/B004.

Gaps: live b001-005.json sync, node list, placed Ravi voice, sfx/score provenance, cut frames. plan_ready=no, gaps_closed=0, json_writes=0.

STATS: `N-441,B002,CODE,17:36,17:38,2,3,3,0,0,0,0,pending-review,ravi,0,0,1,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
