# Worker allocation — 9 slots (Hadi 04:02 EST 2026-12-11)
Goal: the video GROWS and IMPROVES all night; nine workers always busy with a mix of long, short and fast jobs.
| Lane | Slots | What | Pull from |
|---|---|---|---|
| FORWARD build | 3–4 (never <3) | build next stretch past live end; rough-pass bar; smallest buildable unit per beat | P070–P085 in story order, then P089 ending |
| FORWARD plan | 1 | improve plans of upcoming beats and convert them to execute jobs; write ALTERNATES (A/B versions) for later sections, esp. near the end | plans/plan, final_script |
| BACKWARD review | 1 (always) | watch live from the start / newest merge, find objective defects (motion, pops, legibility, sync, gaps), each finding → a fast FIX job | live player, warm frames |
| FAST fix | 1–2 | atomic jobs ≤ few min (value, asset swap/flip, pulse, label, cue) from review findings or Hadi notes | QUEUE fast lane |
| ASSETS | 1 (always) | build assets ahead of the forward builders: stickers/3D objects/wireframes per MATERIAL_PROGRESSION, label art, space3d data sets, Blender stills; asset list per upcoming stretch from its plan; deliver into assets/ on a job branch with an asset manifest the builder picks up | upcoming stretch plans (P071–P085, P089) |
| VERIFY | 1 | separate-agent verify of finished builds, then integrate | builds' reports |
| TOOL/integration | ≤1 | player/tool work only when it unblocks growth (voice modes, A/B alternates) | QUEUE |
Rules: when a slot frees, refill the lane that's below its count, forward first. Heavy polish (e.g. tilt renders P059) only when a forward slot isn't starved. Any verified stretch merges at once and moves playUntil. Alternates: different versions of a beat/stretch/animation live side by side in JSON (generic `alternates` + selector), so Hadi can pick in the player; A/B testing later.

Next free slots (04:05): 1) P097 assets ahead, 2) P071 forward build, 3) P098 tool, then verify jobs for P069/P070/P078 as they report.

## 04:21 update (Hadi 04:16)
- Next free slots: 1) P100 pause&release (tool lane, replaces P098), 2) P097 assets ahead, 3) P071 forward build, 4) P099 JSON-first review, then verifies.
- Waiting is not working: a job waiting >2 min on render/lock/review pauses in its doc and releases its worker (P100). Refill from READY jobs first, then pending.
- Regular loops moved to side chats: Reviews (hourly cron sz-review-loop) = backward-review lane once P094 ends; Learning (2-hourly cron sz-learning-loop) feeds knowledge docs into playbooks.
