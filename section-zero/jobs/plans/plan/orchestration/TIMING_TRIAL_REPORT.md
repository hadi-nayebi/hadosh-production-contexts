# Timing trial: swap one boat image (Hadi 2026-12-20 14:34)

Scratch only. Nothing was landed to staging or published live. Units 1–5 have active fixers, and Hadi approves every live publish.

**The change:** In Unit 5 beat B055 (film 403.5–408.4 s), the wire-boat yacht `u05-wire-yacht` was swapped for a new sloop wireframe `u05-wire-yacht-sloop.png`:
- Same 210x105 box.
- Same generator (fleet_v7.py plus a "sloop" kind).
- New file sha `3f022aed…`.
- One asset entry repointed (src + sha256). The node is unchanged.
- Approved PDF panel: U5 v7 P132, on page 24.

Stopwatch log: `hidden_files/orchestration/timing/trial-boat-swap-1437.jsonl`

## Measured steps (minutes)
| step | wall | active | waiting | note |
|---|---|---|---|---|
| 1 find node + PDF panel | 3.9 | 3.9 | 0 | first candidate (word chip) rejected |
| 2 create asset | 0.6 | 0.6 | 0 | a generator already existed; a new hand-drawn/generated image would take longer |
| 3 register (sha, registry entry) | 0.7 | 0.7 | 0 | not pinned in OBJECTS.json |
| 4 edit JSON | 0.02 | 0.02 | 0 | src + sha |
| 5a vb_gate, WRONG copy | 15.7 | — | — | lost: ran the stale `plans/` mirror, see M1 |
| 5b vb_gate (canonical) | 8.1 | 2.8 | 5.3 | capture-lock queue |
| 6 entry frames BEFORE | 6.2 | 1.6 | 4.7 | capture-lock queue |
| 6 entry frames AFTER, try 1 | 16.1 | 0 | 16.1 | lost: queued behind motion_check + other gates, then a runtime restart killed the waiter |
| 6b entry frames AFTER | 5.8 | 0.6 | 5.2 | capture-lock queue |
| 7 contact sheet | 0.1 | 0.1 | 0 | |
| 8 landing dry-run | 0 | — | — | cost model only: 2 files ≈ 5 GitHub calls ≈ 5 s, plus a 0–5 min writer cycle |
| 9 publish-prep check | 0.9 | 0.9 | 0 | live_promote REFUSED (M3 + B055 verdict UNCITED); player load test OK in 3.4 s |
| 10 non-maker review | 1.3 | 1.3 | 0 | FAIL 58 (see below) |

**Totals:**
- **Actual span: 60.6 min.** 31.8 min of that was lost: 15.7 to the wrong gate copy and 16.1 to the killed wait.
- **Clean path, if done right first time and including live:**
  - Active work about 16 min: find 3.9, create 0.6, register 0.7, gate 2.8, frames 2.2, review 1.3, publish-prep 0.9, live publish about 4 (the measured 04:07 one-file publisher took 4.1).
  - Waiting about 15–20 min: capture lock about 15, landing cycle 0–5.
  - **About 31–36 min end to end, plus Hadi's approval.**
- **Asset vs everything else:** the asset itself took under 2 min. Verification and waiting took the rest.

## Review result
**FAIL 58/100** (independent non-maker, `REVIEW-nonmaker.md`).
- **Swap-caused:** nothing major. The new sloop reads as a yacht and matches the wire-boat look, about 85 on its own.
- **Pre-existing in staging B055, and the reason the swap is invisible:** the wire boats are piled on the arrow tips at about 60–70 px each, not in a row above the bundle as in P132. The yacht's mast and sail can't be seen at phone size, and the "boatness" tag doesn't appear in the yacht's window. → This goes to the Unit 5 owner.

## Machinery faults found (with evidence)
- **M1:** `plans/context/video_build/tools/vb_gate.py` is a stale mirror. It has no `vb_slice` module and no `validate_baseline_a4cdc6b.txt` beside it, and it takes its own `capture.lock`. Run from there, it captures the full film (OOM, 2 kills) and bypasses the machine-wide capture lock. The canonical gate is `~/workspace/section-zero/video_build/vb_gate.py`. Fix: make the mirror delegate to the canonical file, or delete it.
- **M2:** G7 fails every beat staging-wide: 782 errors now vs a baseline of 576, while the beat itself has 0 new errors. B079.5 had the same total-only fail. Either rebase the baseline or count only beat-new errors.
- **M3:** `live_promote.py` treats any edit to a fragment file as a "structure change" needing `structure_decision`. So every one-asset swap is refused even though the include list is untouched. Fix: the regex should flag only root include-list changes or added/removed fragments.
- **M4:** the stage writer is not running. `writer.pid` 43682 is dead, the last log line was 14:08, and the queue is empty. The next landing will sit until it is restarted.
- **M5:** the stage writer's hard cap is 150 calls/hour, so an entry that needs more calls can never land. B079.5 needs 271. Such entries must be split into ≤140-call chunks.
