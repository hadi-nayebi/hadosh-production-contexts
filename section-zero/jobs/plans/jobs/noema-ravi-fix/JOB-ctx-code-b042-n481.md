---
id: N-481
beat: B042
kind: CODE
status: done-unreviewed
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
arc: ARC-4
---

# N-481 CODE B042 observe (read-only text/grep, no code run)

Preflight PARTIAL PASS: `sz-jobs/.../plans/context/B042.md` (passes_done 3, sources_read 8, gaps_open 5, plan_ready no) + only host fragment copy J0118 `b041-045.json` B042 block + plan `jobs/B041-045.md` read as text. Live fragment absent / B042 not in live video per B042.md STABLE; flower primary absent on host (established N-259, not re-claimed). ARC-4 pair selection, 13 rays in flower source per N-235 (`src: hadi-chat 2026-12-11 16:35 ARC-4`); not a GAP. Dedup vs W N-259.

## Claims (3, 0 duplicates, gaps_closed 0)

1. **Host fragment is a picture-empty shell on a third clock.** J0118 `b041-045.json` L146-150: `nodes/signals/cues/tracks/assets` all `{}`; B042 is metadata only (286.305–289.105) whose visual note promises "isolate the two neighboring tips… label leaders cue houseboat first, cutter second" — nothing implements it. Integrating/reviewing this copy ships voice over nothing. Its clock also matches neither authority: plan `B041-045.md` places B042 273.978–276.212 (pair.wav speech 274.01–275.70) and B042.md cut anchor is 271.833–274.067 — host copy is ~12.3 s late vs plan, ~14.5 s vs cut, with no CLOCK row reconciling them. Do not place cues from this copy.
2. **Ravi-only hard FAIL as written.** Fragment `audio.voice` = "Hadi cloned-voice take as recorded in the cut", timing "estimate 2.8 s (est>cut); P068 replaces with the measured Ravi take", no asset, no `voices`, no `voice_mode`. B042.md lists a Ravi TTS placeholder (`B042_ravi.wav`, polish F5 path) and port script elsewhere, but neither is referenced in this fragment — Ravi-only zero is unprovable from CODE here and this copy plays Hadi. Needs placed Ravi clip + strict selector + clip-level player audit; no conditional pass.
3. **Beat record under-declares and contradicts the settled picture.** `on_screen_text: []` ("draft: needs Hadi… not frame-verified"), purpose draft-needs-Hadi, motif `M10` unlegended in fragment, status "cut only… Locked workshop beat" (B042 is a flower beat, not workshop). Visual note says "amber cutter and teal houseboat remain distinguishable", while B042.md checked picture + b041-045.style.md settle on green pair selection with non-pair dim to ~26% and yellow tip rings — the fragment encodes neither the green/dim/rings nor the 13 vessel tags that must gate PASS. B042.md plan_ready:no (C-pass 0.5 s cut-frame confirmation, live unbuilt) stands.

STATS: `N-481,B042,CODE,17:45,17:47,2,3,3,0,0,0,3,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,J0118 b041-045.json shell only (live fragment/flower absent on host)`
