---
beat: B042
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B042-ASSETS-HANDOFF
updated: "2026-12-11 22:55 EST"
---
# B042 assets + hand-off (shared 2026-12-11 22:55 batch, awaiting Ravi review)

Sources read plain-text only, zero GitHub calls: `queue-2238/B042-planready.md`, `queue-2240/B042-audio-audit.md` (task named `B042-audio-ravi-audit.md`; that file does not exist — actual file read instead), stale local `~/workspace/section-zero/sz-jobs/section-zero/jobs/plans/context/B042.md` (updated 2026-12-11 15:39). Shared 2026-12-11 22:55 batch, awaiting Ravi review. This closes no gap.

## Load-bearing claims (max 3)

1. **Port asset is below the cut: no dim, no tip rings.**
   - `**assets_available[1]**: path: polish/plans/jobs/BA-B042/port_b042.py; what: tested port script (not rendered/committed), adds voice B042_ravi.wav + flashes`
   - `"ours_port": "colour flash teal->green on rays + green cutter chip cross-fade; no dim of other rays, no tip rings"`, `"resolution_needed": "port must add the dim of non-pair rays (cut 272.5) and tag green change; rings are the cut's emphasis"`
   - `**picture tip rings**: `for n,start in [('houseboat',6.2),('cutter',7.35)]` (pair.py:8)` … `In B042-local time: houseboat ring 0.55–1.61 s, cutter ring 1.70–2.76 s after the voice starts`

2. **Named visual/audio assets are placeholder/unresolved; clone take still listed.**
   - `**assets_available[0]**: path: polish/plans/jobs/F3-A2/chip_cutter_green.png; what: green cutter chip`
   - `**assets_available[2]**: path: polish/plans/jobs/F5/wt/system/scenes/assets/audio/voice/placeholder-ravi/B042_ravi.wav; what: Ravi TTS placeholder`
   - `**chatgpt_sources[3]**: path: flower/39-pair.wav; what: ChatGPT clone take of the B042 line`

3. **No hand-off timing: live unbuilt, film_t0 null, 0.29 s anchor conflict.**
   - `plan_ready: no — missing: C pass 0.5 s cut-frame confirmation (dim/green timing to 0.1 s, tip rings); live unbuilt`
   - `- Not in the live video (live head muse/section-zero-polish). Nothing stable yet.`
   - `CLOCK.md anchors B042 cut t0 at 271.54 → green ≈272.2–272.25; final_clock.json key 42 anchors 271.833 → green ≈272.48–272.54. The two anchors differ by 0.29 s`

## Objectively incorrect thing in sources
13-vs-14 count contradiction, unresolved in-file: PICTURE says `names` lists 13 vessels, while visual/EVENTS say `all 14 cream tags at full strength` / `full 13+cutter ray flower, all 14 cream tags`. One count is wrong; asset/tag list cannot be handed off until settled. (Also stale: `passes_done: 3` vs 4 passes listed; narration `start: 291.22` unexplained vs cut 271.833.)

## Assets + hand-off pass/fail criteria to close plan_ready (no conditional pass)

PASS requires ALL, recorded in shared `muse/sz-jobs` `plans/context/B042.md` (shared 2026-12-11 22:55 batch, awaiting Ravi review):
- Assets named with shared paths + existence checked: `polish/plans/jobs/BA-B042/port_b042.py` (corrected, rendered/committed state stated), `polish/plans/jobs/F3-A2/chip_cutter_green.png`, houseboat chip/tag asset or written no-chip decision (conflicts[0] settled, no-dup-names applied), `flower/vessels.json`, `flower/pair.py` + `flower/flower.py` recipe sources, and final Ravi clip replacing/auditing `polish/plans/jobs/F5/wt/system/scenes/assets/audio/voice/placeholder-ravi/B042_ravi.wav`; `flower/39-pair.wav` explicitly excluded from build/root audio.
- Port implements cut, not flash-only: non-pair rays dim to 26% / tags to 30%, houseboat+cutter green, yellow tip rings houseboat 0.55–1.61 s and cutter 1.70–2.76 s beat-local (re-anchored to chosen cut t0), fixed camera, settled 13-or-14 tag count.
- C pass 0.1 s grabs settle single anchor (271.54 vs 271.833), dim/green onset, ring visibility, B040 thumbnail exit; `clock.film_t0`/`film_range` filled or explicitly ruled not needed with reason.
- Audio audit PASS: Ravi-only zero other voice, exact line "Look at the houseboat and the cutter.", measured duration vs speech 2.0/dur 2.8, exact placement (not 291.22).
- Hand-off written for integrator: collection/fragment `b041-045`, chosen cut range, asset list above, timings, audio placement. Hand-off owner: noema. Reviewer: Ravi (≠ owner); no self-review. Reviewer confirms in shared file before plan_ready/verified change.

FAIL if any asset missing/unshared/placeholder-unproven, dim/rings absent, anchor unresolved, clone reachable, count unresolved, or result is not in the shared batch. Uncertain = FAIL.

Verdict: plan_ready: no, verified: 0, gaps_closed: 0, duplicates: 0.
