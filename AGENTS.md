# Quadrillion · Claude "scale" cut — notes for agents

This orphan branch, `quadrillions/claude-scale`, holds Claude Code's new cut of the 3.2 Quadrillion Tokens
explainer, built in the Section Zero way: a video-agnostic player, one video-specific JSON decision layer and one
asset layer. It is separate from `quadrillions/claude-cut` (another Claude routine's branch) and from every
Codex and Muse branch. Only Claude Code commits here.

## Working rules
- Change the film through the authoring scripts in `tools/author/` (they write `units/*/direction.json`) or through
  the assets; never hand-edit generated JSON without updating the script that writes it.
- Every unit must pass `tools/qa/layout.py` and `tools/qa/load.py` before a render.
- The review gate (`reviews/*-gate.md`) must pass before anything is offered to Hadi for review.
- Keep the narration as Hadi's recorded voice. Transcript changes stay within 20% (currently one word).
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
