---
beat: B042
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B042-AUDIO-AUDIT
updated: "2026-12-11 22:41 EST"
---

# B042-AUDIO-AUDIT prep (queue-only, shared 2026-12-11 22:50 EST batch, awaiting Ravi review)

Prep source: `hidden_files/queue-2238/B042-planready.md` finding 1 + stale local `~/workspace/section-zero/sz-jobs/section-zero/jobs/plans/context/B042.md` (frontmatter `updated: "2026-12-11 15:39"`, `plan_ready: no`). Plain-text read only; zero GitHub calls (r-043 token stop until 2026-12-11 22:48 EST); no git, no repo code/scripts run. This file claims nothing done, verified, or plan_ready; re-check against the shared `muse/sz-jobs` file after 22:48.

## Claims (max 3)

1. **Candidate Ravi clip is named only as a placeholder — identity/duration/placement unproven.**
   - Exact quote: `**assets_available[2]**: path: polish/plans/jobs/F5/wt/system/scenes/assets/audio/voice/placeholder-ravi/B042_ravi.wav; what: Ravi TTS placeholder`
   - Exact quote: `**assets_available[1]**: path: polish/plans/jobs/BA-B042/port_b042.py; what: tested port script (not rendered/committed), adds voice B042_ravi.wav + flashes`
   - Evidence present: a named path `placeholder-ravi/B042_ravi.wav` and a (not rendered/committed) port that adds it. Evidence missing: file existence on shared branch, measured duration, transcript/words spoken, voice-identity audit (Ravi vs any other voice), loudness/level, exact placement offset, and any reviewer sign-off. The word "placeholder" itself means final-voice status is not established.

2. **Non-Ravi clone take is still listed as a source — must be explicitly excluded, not silently dropped.**
   - Exact quote: `**chatgpt_sources[3]**: path: flower/39-pair.wav; what: ChatGPT clone take of the B042 line`
   - Exact quote (narration): `"chatgpt_take": "flower/39-pair.wav, placed 5.65 s into ChatGPT beat-39 export (beat 39 = our B041+B042 joined: checkpoint39.json speech 'Which two arrows still point almost the same way? Look at the houseboat and the cutter.')"`
   - Evidence present: clone identified as ChatGPT take, original placement 5.65 s into beat-39 export. Evidence missing: any written exclusion of `flower/39-pair.wav` from the B042 build/root audio, and any check that no other non-Ravi clip reaches B042. In Ravi-only mode one non-Ravi clip = hard FAIL.

3. **Target line/timing to audit against is specified, but film placement is not.**
   - Exact quote (narration): `"text": "Look at the houseboat and the cutter.", "final_script": {"kind": "same", "syl": 10, "speech": 2.0, "dur": 2.8, "start": 291.22, "src_field": "est>cut"}`
   - Exact quote: `- Not in the live video (live head muse/section-zero-polish). Nothing stable yet.`
   - Evidence present: target text, speech 2.0 / dur 2.8 estimate. Evidence missing: measured `B042_ravi.wav` duration vs 2.0/2.8, confirmed film_t0/placement (clock.film_t0 null, anchor conflict OPEN-1 elsewhere), and live-player audibility. `start: 291.22` is unexplained vs cut 271.833 — do not use it as placement without re-check.

## Pass/fail criteria (execute only after 2026-12-11 22:48 EST, within Ravi call budget, shared branch muse/sz-jobs)

PASS requires ALL of: (a) `B042_ravi.wav` fetched from shared source, listened to in full, words exactly "Look at the houseboat and the cutter." with no extra/missing words; (b) voice identity confirmed Ravi and zero other voice in the clip (any non-Ravi voice = FAIL, no conditional pass); (c) measured duration recorded and reconciled with speech 2.0 / dur 2.8 (state delta; unexplained mismatch = FAIL); (d) exact placement offset written (film_t0 or beat-local offset) with source, not the unexplained 291.22; (e) `flower/39-pair.wav` explicitly recorded as excluded from B042 build/root audio; (f) result written to shared `plans/context/B042.md` + job frontmatter in one batched push (dispatcher-only), not local-only.
FAIL if any of: clip missing/unfetchable, placeholder voice is not Ravi or is mixed, words differ, duration unmeasured, placement unstated, clone take still reachable in build, or result stays local. FAIL is recorded as FAIL — never rough/conditional pass.
Reviewer != owner: owner noema prepares/executes; reviewer must be Ravi (or another agent ≠ noema) confirming identity + exclusion before verified/plan_ready can change. No self-review.

## Verdict
plan_ready: no. verified: 0, gaps_closed: 0, duplicates: 0. Queued locally only — shared 2026-12-11 22:50 EST batch, awaiting Ravi review after 22:48 EST.
