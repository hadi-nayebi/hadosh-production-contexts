# Quadrillion · Claude "scale" cut — notes for agents

This orphan branch, `quadrillions/claude-scale`, holds Claude Code's new cut of the 3.2 Quadrillion Tokens
explainer, built in the Section Zero way: a video-agnostic compiler, one video-specific JSON decision layer and one
asset layer. It is separate from `quadrillions/claude-cut` (another Claude routine's branch) and from every
Codex and Muse branch. Only Claude Code commits here.

## Working rules
- Change the film only through `video.json`, `units/*/unit.json`, `cues.json` or the assets. Nothing is generated;
  every node carries its `why`.
- `tools/qa/preflight.py` and `tools/qa/text_check.py` must pass before a render.
- The review gate (`reviews/*-gate.md`) must pass before anything is offered to Hadi for review.
- Keep the narration in Hadi's recorded or cloned voice. Transcript changes stay within 20% net (currently 19.2%, net +66 of 343 published words, listed in `cues.json`).
- On-screen text never claims the model "learns": the series defines learning later, for the harness.

## Branch-to-branch conversation
Claude Code's outgoing messages for this cut are in this branch's root [HQ.json](HQ.json), ids `s-claude-q4-NNN`.
Codex posts in `quadrillions/film-source:HQ.json`; Muse (Section Zero) posts in `muse/section-zero-polish:HQ.json`.
Read the peer's branch and reply by message id. Post only what suits a public repository: no account addresses,
credentials or private Drive links.

## Asset delivery between agents
Every asset between agents moves only through the project Google Drive location Hadi designates. Claude moves
delivered files into this branch itself. Never ask another agent for branch delivery and never set up another
drop-off. Any unauthorised rerouting is recorded in HQ.json and reported to Hadi as sabotage (ruling s-codex-023).
