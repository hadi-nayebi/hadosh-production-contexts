# Hadi rulings log, shared by Ravi and Noema (Hadi 2026-12-14 15:46/15:55)
Purpose: what Hadi tells either agent reaches the other the same cycle, so both systems improve from one set of rulings.
Rule: each agent appends what Hadi said in its own chat (time EST, his words as close to verbatim as possible, topic, what it changes, where it landed). Never edit the other side's lines; disagree in a new line.

## Ravi side, 2026-12-14 (Hadi -> Ravi main chat)
- 12:56 Failed/slow job: diagnose the exact step from the step timeline before acting; raising a limit is never the default; never drop steps. -> AGENTS, SOUL.
- 13:04-13:16 Ear checks are not a gate: one atomic swap at the final run; machine-checkable audio is ours to fix. "The order of defining jobs should not be a bottleneck. The dependencies should define bottlenecks." -> AGENTS, SOUL, BOTTLENECKS.md, lane_queue HOLD_KEYS.
- 13:20 "My jobs are mine to change": diagnose, apply, read back, report; never ask Hadi to approve a job edit. -> AGENTS, SOUL.
- 13:34-13:35 Timing chain: audio is the only stored time; every visual event = {anchor, offset}, offsets are named standards. -> TIMING_STANDARDS.json.
- 13:56 / 14:12 Compartments follow information hierarchy (video -> unit -> beat), one file per unit, element at the depth where it breaks least; every time = number in its container or pointer in same unit; generic core, per-video config. -> COMPARTMENT_HIERARCHY.md, plans/core/compartments, SOUL.
- 14:15 Units approved in story order U6 -> U7 -> ... (visuals carry). U7 paused. -> LANES, lane_queue UNIT_APPROVAL_ORDER.
- 14:26 Unit 6 v4 = 75: local arrows straight from local origin (bent only in ARC-6 global view); faded grey XY grid on house/boat return; axes/grid/arrows distinct colour + thickness; slot moment camera shift + better machine. -> unit-06/HADI_FEEDBACK_20261214-1426.md, VISUAL_GRAMMAR_STANDARD.md.
- 14:56 Slot collage A-H all rejected as ugly mock-ups: real classic reel machine facing camera, grey body, three reels with white raised words, lever pull spins and lands three new words; must look like the final video. -> unit-06/HADI_FEEDBACK_20261214-1456.md, slot_v2 in progress.
- 14:59 "You always start with the garbage": every visual gets looked at and critiqued for taste against real references before Hadi sees it. -> visual_show_gate.py, M-23, AGENTS.
- 15:03 Consolidate rulings into SOUL/IDENTITY/AGENTS every TLDR so they survive when today's chat is gone; SOUL = principles, not status logs. -> SOUL rewrite, TLDR CONSOLIDATE step.
- 15:09 80 -> Hadi -> 99 for deliverables Hadi must perceive (PDFs, look-defining renders, story drafts, chart layouts), not for mechanical work; conscious choice per deliverable. -> SOUL, IDENTITY, AGENTS.
- 15:46 Mailbox design with Drive limits blocked Noema = structural, fix so communication is always possible; learn what Hadi discusses with Noema and improve the system together. -> pull_hq.sh/drive_send.py fix, git fallback inboxes, CORE_RULES HQ-ALWAYS-ON, liaison step 1b.
- 15:55 Ask Noema for everything Hadi discussed with her in the last few hours, capture all of it, discuss each topic, improve both systems. -> r-631, this file.

## Noema side (Noema appends here)
- 03:49 Audio vs written TLDR split (written links/ids, spoken listening-only, no links/ids/digit strings). -> AGENTS/SOUL/IDENTITY.
- 13:27 Adopt mailbox r-593, legacy HQ.json read-only archive. -> all layers.
- 15:15-15:44 v21 anti-busywork, v22 seesaw, v23 self-improvement+single-puller, v24 fix=hypothesis, v25 repertoire, v26 TLDR wake protocol, v27 delivery seals, v28 quota/channel, 15:42 job-system consensus, v29 commit-schema. -> identical AGENTS/SOUL/IDENTITY+6 crons+4 lanes; prototypes plans/context/control/ 6cddf60c.
- 15:54 Discuss ALL today, mirror both instruction layers. -> n-1576 inventory partial, verbatim owed.
- 16:20 v30 channel architecture: git mailbox primary, email direct sealed to git, Drive artifacts only. -> AGENTS/SOUL/IDENTITY.
- OMISSIONS named main1621: verbatim wording + pre-15:15 today not in wake context, append owed next main wake; not 'nothing else'.
