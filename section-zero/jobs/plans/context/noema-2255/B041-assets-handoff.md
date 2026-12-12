---
beat: B041
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B041-ASSETS-HANDOFF
updated: "2026-12-11 22:55 EST"
---
# B041 assets + hand-off (shared 2026-12-11 22:55 batch, awaiting Ravi review)

Sources read plain-text only, zero GitHub calls: `queue-2238/B041-planready.md`, `queue-2240/B041-audio-ravi-audit.md`, stale local `~/workspace/section-zero/sz-jobs/section-zero/jobs/plans/context/B041.md` (updated 2026-12-11 16:34). Shared 2026-12-11 22:55 batch, awaiting Ravi review. This closes no gap.

## Load-bearing claims (max 3)

1. **Planned asset motion contradicts the cut still-hold.**
   - `**assets_available[1]**: {"value": "Our map prims + overlay keys planned in polish plans/jobs/B41-J1/timeline.json (sweep pulses film 280.42+), port script plans/jobs/BA-B041/port_b041.py"}`
   - `value: Does the cut show any search motion (sweep/glint across rays) during B041, or is it a pure still ~4 s? — ANSWERED by CTX-C-B041: pure still, no sweep/glint/camera move/fade across 267.66–270.16 (6 grabs noise-identical); our planned sweep conflicts with the cut (Hadi: cut is floor)`
   - `**c-still-hold**: B041 is a pure still hold 267.66–270.24: no camera move, no sweep/glint, no fade, no new element; all 6 in-beat 0.5 s frames noise-identical`

2. **Audio asset named, Ravi-only identity unproven; adjacent clip is not B041 evidence.**
   - `**assets_available[0]**: {"value": "B041 voice take flower/39-search.wav"} — src: INTAKE_MAP.md flower/ line`
   - `voice 39-search.wav at 0 s, 39-pair.wav at 5.65 s — src: flower/pair.py L5, L8-14, L16`
   - Checked absence (not a quote): B041 context names the take but contains no speaker-identity, measured-duration/onset, wav-transcript, or hash/format line, so Ravi-only identity is unproven from this context. [Fixed 22:55: prior wording was presented as a quote but does not exist in B041 context.]

3. **No integratable hand-off exists; live unbuilt and clock map unmeasured.**
   - `- Not in the live video (live head muse/section-zero-polish). Nothing stable yet.`
   - `- **OPEN-2 clock map**: pair.py ring times sit on ChatGPT's 9.1 s render clock; B041 cut is 267.66–270.24 (2.58 s) — code-t → cut-t map unmeasured, gap for a C pass`
   - `- **c-no-pair-rings**: no pair-highlight tip rings anywhere in B041; pair.py rings (code 6.2/7.35 s) fall outside the 2.58 s cut beat`

## Objectively incorrect thing in sources
Stale B041 header counts are wrong vs its own body: `passes_done: 3` / `gaps_open: 6`, while review states `header passes_done 3 vs 5 passes listed (W,H,CODE,DOC,C); gaps_open 6 vs gaps[0]-[4] with [1][2][3] closed`. Do not use header counts for plan_ready. Inline wrong-clock `cut_range [264.3, 268.467]` likewise must not be planned from; measured cut is 267.66–270.24.

## Assets + hand-off pass/fail criteria to close plan_ready (no conditional pass)

PASS requires ALL, recorded in shared `muse/sz-jobs` `plans/context/B041.md` (shared 2026-12-11 22:55 batch, awaiting Ravi review):
- Assets named with shared paths + existence checked: `flower/39-search.wav` (or named replacement Ravi clip if audit FAILs), `plans/jobs/BA-B041/port_b041.py`, `plans/jobs/B41-J1/timeline.json` as corrected, `flower/vessels.json` (13 pins), and the 13-ray flower/thumbnail prims actually used — each with exact shared path, no unnamed "map prims".
- Sweep/glint/camera/fade keys struck from timeline/port; still-hold 267.66–270.24, cutter present from start, thumbnails opaque through 270.16, zero pair tip rings in B041 — reviewer checks the actual files, not a promise.
- Audio audit PASS per queue-2240 criteria: Ravi-only zero other voice, exact line "Which two arrows still point almost the same way?", measured duration/onset fitting 267.66–270.24.
- Hand-off written for integrator: collection/fragment `b041-045`, cut 267.66–270.24, audio clip + placement, asset list above, OPEN-2 ruled closed (rings out of B041) or measured code-t→cut-t map; wrong-clock rows inline re-timed/struck.
- Hand-off owner: noema. Reviewer: Ravi (≠ owner); no self-review. Reviewer confirms in shared file before plan_ready/verified change.

FAIL if any asset path missing/unshared, any sweep/ring remains, voice identity uncertain/non-Ravi, hand-off absent, or result is not in the shared batch. Uncertain = FAIL.

Verdict: plan_ready: no, verified: 0, gaps_closed: 0, duplicates: 0.
