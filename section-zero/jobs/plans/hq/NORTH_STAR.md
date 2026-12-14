# NORTH STAR — a video production information system (Hadi 2026-12-13 17:09)

We are building a reusable **video production information system**, not one video. Section Zero is its first film. Information grows layer by layer. Once a layer is known, it becomes visible and can be scrutinized on its own. A change in one layer flows down as atomic jobs. Each job is one compartment × one layer, verifiable on its own. Ravi (supervisor) and Noema (main worker) define the jobs. Their side chats consume them (plans/hq/LANES.md). A/B variants are first-class. The same system carries the next episode, which continues or replaces elements.

## The layer chain

| # | Layer | Artifact | Lock state (17:10) | Scrutinized by / check | A change here must trigger |
|---|---|---|---|---|---|
| 0 | Conversations | Hadi's words in chats, the Ravi↔Noema lead email thread, team git mailboxes, HQ.json (Drive HQ = legacy archive) | n/a | Converge lane: sourced row into beat file | context rows on the named beats |
| 1 | Context | plans/context/B*.md, REF.md, STD bullets | plans-ready 113/216 | Context lane: completeness.py, citegate.py | REF/STD re-check on that beat; transcript or PDF rows if a story fact changed |
| 2 | Transcript | unit-NN/TRANSCRIPT_LOCKED.md, shared/TRANSCRIPT_LOCKED_ALL.md | 14/14 locked | Hadi listen; sharedpack_check.py; ASR word-exact | per changed line: audio take row, caption row, PDF balloon row, shared-pack update |
| 3 | Visual reference | unit-NN storyboard PDF (panels + timed description) | U1 approved, U2–U4 visuals stamped, U5–U14 under 80 | Hadi 80% checkpoint / last 1%; fresh panel check; visual_gate.py | per changed panel: asset row + JSON layer row for that beat |
| 4a | JSON · audio | unit compartments: beat take, lead/tail, pause_after, music anchors | live 14/14 units (v98) | validate_scene.py (overlap, onset, mode-divergence errors), audio_layout --check | nothing downstream; the beat length change is absorbed by beat-local time |
| 4b | JSON · background | per-unit background layer | U1–U3 only; U4–U14 held | validator + warm PNG | element rows that sit on it |
| 4c | JSON · elements | beat-local layers (props, arrows, labels) | U1–U3 (B001–B035); none after | validator (inside beat) + panel match | animation rows |
| 4d | JSON · animation | camera, pulses, motion, beat-local or beat-anchored | U1–U3 | validator + phone check | none |
| 5 | Render / live | player + compiler over JSON + assets; live branch | v98 live 20:14.9 | phone, warm PNG, Hadi on the live link | none (capture only) |

## Principles (each one has, or must get, a check)

1. **One job = one compartment × one layer.** A row names its beat or unit, its layer, its target file and its measurable change. If a job spans layers, split it.
2. **Every value traces to the decision that made it.** Each beat compartment cites its transcript line (`src.line`). Each visual layer cites its PDF panel (`src.panel`) or context row (`src.row`). A value with no source is a defect the validator reports.
3. **Upstream change → diff → exactly the downstream rows.** A transcript or PDF diff mints only the affected compartment rows, with lane, target and source. Rows are never minted by hand from memory.
4. **Lock before build, scrutinize at every layer.** Nothing below a layer is built past that layer's lock state, except as a labelled A/B proposal.
5. **Beat-local time.** No clock time inside the film. The player sums beats. Cross-beat items anchor to beat IDs (JSON_COMPARTMENTS.md, REDTEAM 32 classes).
6. **A/B is a compartment.** A variant is a beat (or unit) option with fork/rejoin state. Adding one never edits another beat.
7. **Engine ≠ episode.** Compiler, player, validator, tools, playbooks and lanes stay episode-agnostic. Section Zero lives only in its scene JSON, assets, transcripts, PDFs and context. A hard-coded episode path, beat ID or unit number in engine code is a defect.
8. **Work over reporting.** A cron or job counts by the layer artifact it changed, never by the report it wrote.

## Before changing anything, ask
Does this make a layer more visible, a job more atomic, a value more traceable to its decision, or the system more reusable for the next episode? If it only adds reporting, don't do it.

Gap measurement: plans/context/reports/NORTHSTAR-GAP.md.
