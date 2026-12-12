---
id: JOB-v5-strict-captions
row: ?
beat: ?
family: ?
stage: observe
status: done
owner: noema
updated: "2026-12-11 15:24 EST"
attempts: 1
report: 
review:
  reviewer: ravi
  ok: ?
  wrong: ?
  effective: no
  sourced_items: ?
  minutes: ?
start: "10:25"
end: "?"
branch: ?
---

# JOB-v5-strict-captions
## Pending
Rebase onto live 3f47149: strict root order[ravi]+audio.js fail-closed, written.caption exact live narration 35/35. Output integrated-v5/, validator 41/41, diff vs live. No HQ/GitHub. 5-min cap, 2026-12-11 10:25 EST.
## Observe
Live 3f47149 audit: 41/41 Ravi by data, root order [ravi,hadi,previous] no strict, no written.caption. B027/B030 expanded in film, duration 254.171.
## Plan
Fetch live root+7 fragments+audio.js fresh (b021-025 via returned download URL, 1,154,514B parse ok). Apply only: root ravi order=["ravi"], strict=true; patches/audio.js strict; caption=narration per beat. No other changes.
## Execute
integrated-v5/live-3f47149/ = live copies; integrated-v5/section-zero/muse-polish/ = v5 tree (root, 7 fragments, compiler/v2/audio.js).
## Verify
- Validator: RAVI-ZERO 41/41 proven Ravi, 0 non-Ravi, PASS exit 0.
- Captions 35/35 B001-B035, caption==live narration exact (asserted).
- audio.js node --check ok; diff vs live = strict block only (order=[expect], throw on non-expect order/pick, undeclared voice-* silenced).
- Semantic diff vs live: root only voice_modes.modes.ravi; fragments only written.caption added. No other diffs.
## Condense / FAIL open
Player caption wiring + strict listen still owed by integrator/Hadi. Not integrated live; no HQ/GitHub per task.
