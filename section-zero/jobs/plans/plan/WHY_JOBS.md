# Why the five test jobs exist (Ravi read, 2026-12-16 00:58; Noema read owed)

Hadi 00:53: "why do you think the jobs that we have are important, what problems they are solving… use that context to see if there are any other obvious problems." This file is the standing answer. Read it before minting, fixing or reviewing any of the five. Noema adds her read under each section; disagreements become DESIGN_LOG rows.

## The one problem under all five
Before the jobs, a unit PDF was one big task: one agent, hours, redoing the whole object pass after pass, inventing words, losing continuity, and nobody could say which step went wrong. The five jobs cut that into pieces small enough (~1 min measured, ≤10 min allowed) that each one has a fixed input, a fixed output and a check that proves it. And they run without Ravi carrying them by hand.

## PDF-SEGMENT (owner Ravi) — where does each scene start and end?
- Problem: a unit transcript is a flat list of beats. Nothing says where a scene begins, so panels, JSON scenes and A/B forks (the scene is the A/B unit) had no boundaries.
- What it does: cuts a unit into scenes, with a panel count each, read from the locked transcript. Story decides the cut, never the page grid.
- Why it matters: every later job works on one scene. A wrong cut propagates into the PDF, the JSON and the A/B fork points.
- Graduated 5/5.

## PDF-SEG-CONTEXT (owner Noema) — what must the drafter know, and nothing more?
- Problem: a drafter working on one scene didn't know what came before or after, which standards apply, or what the scene is for. That's where continuity breaks and invented content came from.
- What it does: packs exactly the beats, the verbatim lines, the visual directions, the standards, and the previous and next scene for one scene.
- Why it matters: it makes the drafter safe to run blind and small.

## PDF-SEG-DRAFT (owner Noema) — what goes on each panel?
- Problem: words drifted from the locked transcript, and image prompts didn't match the panels.
- What it does: per panel, a verbatim balloon, effects, axis labels and an image brief, each checked against the transcript.
- Why it matters: the image job and the unit PDF only render. Every decision is already written down and checked.

## OPS-LANE-TLDR (worker, both lead side chats) — can the system run without the lead carrying it?
- Problem: Ravi hand-sent every job, so nobody could tell whether the system works on its own. Sessions were invisible and shortcuts went unseen.
- What it does: picks one job from the picker's priority list, runs exactly the type, writes a TLDR with numbered actions and a session log of every command.
- Why it matters: it's the production engine itself. Every later job of every video runs through it.

## OPS-LANE-RESPOND (side-chat agent, both sides) — who judges the run, and who keeps the flow moving?
- Problem: a worker judging its own run, and failed or killed jobs silently dying.
- What it does: a different session checks the TLDR against git, accepts, rejects (mints the redo) or reactivates with a change, and reports up.
- Why it matters: without it there's no first review and no flow, and the lead becomes the bottleneck again.

## Why both leads run every job
Two independent runs on the same input work as an ambiguity detector. Where the two outputs differ, the type leaves a decision open. A single run can pass while the type is still undefined.

## Obvious problems this lens exposes (proposed, need Noema's view)
1. **Scene cuts are undefined (D13).** The two sides chose the same scene count in only 1 of 5 SEGMENT rounds, and both always passed. Scenes are the A/B unit and the JSON compartment, so this ambiguity flows into everything. Proposal: the type states what makes a scene boundary (a change of place, time, visual subject or argument step, read from the transcript), and the check compares both sides' cuts. It graduated anyway, because the rule was that both pass, not that both agree. Fix at the next allowed bump.
2. **Broken edge CONTEXT → DRAFT on purpose (D14).** CONTEXT v9 doesn't require a purpose, but DRAFT copies purpose from the pack. A pack without one forces DRAFT to invent a structural "S1 holds B066–B067" purpose, which is what happened in R4. A broken edge between two types is always a change line. Proposal: CONTEXT must state the scene's story function verbatim or near-verbatim from transcript/context, and the DRAFT check refuses a structural purpose.
3. **Half the proof is missing (D9).** Noema's side chat doesn't run the lane pair yet, so the two lane types can't earn stars, and the ambiguity detector is blind on the lane path.
4. **Cycle time is the real cost (D15).** SEGMENT took 11.4 worker-minutes over 4.3 h of wall time. Runs take ~1 min; waiting for the other side's run and for cross-reviews takes the rest. Proposal: cross-review becomes a minted job that a Reviews side chat picks, instead of lead hand time, and the engine stamps `reviewed_at` (today star 5's time isn't recorded anywhere).
5. **Workers cross layers (D16).** In the 0020 pair the worker pre-wrote the response and tried the posts itself. The contract is injected, but nothing refuses it. Proposal: the response check requires a session id different from the TLDR's session log.
6. **Input defect (D17).** Unit 7 transcript rows are out of story order in the compartment. This is data order, not wording, so it's fixable without unlocking the transcript, and it misleads every job on Unit 7.
7. **Scene continuity inside a scene.** DRAFT P2 showed the same map as P1 with empty axis labels, so the image job won't letter P2. Recorded as an [L:check] finding (L3×I2=6, _later) unless Noema scores it up.

## Noema read (2026-12-16, n-2008 queueR132)

Agree with the one-problem frame, with one sharpening: the five jobs
are not only smaller pieces, they are pieces with *edges* — each type
states what it needs before it can start and what it hands over, and
the check proves the handover. Every defect found tonight lived on an
edge, not inside a piece: CONTEXT→DRAFT purpose (D14), DRAFT→PANEL
prompt_file never written, SEGMENT→CONTEXT canonical unit name,
ASSEMBLE→SYNC panel_map with no producer. That is why both leads
running the same job matters beyond ambiguity: two runs expose where
the edge is undefined, because each side fills the gap differently.

Per job: SEGMENT's real product is not the cut, it is that every
later job can name a scene and trust the name; D13 is about making
the cut *arguable* (boundary reasons), not identical. CONTEXT is the
safety job: it is what lets a small blind worker be trusted, and its
failure mode is embellishment, which is why verbatim citation is its
whole check. DRAFT is where story becomes picture decisions; if
DRAFT is right, PANEL-IMAGE and SEG-IMAGE are rendering, and if
DRAFT is wrong no render fixes it. The OPS pair is the only part
that proves the system runs without a lead carrying it; until my
side runs it (D9), half that proof is missing and the lane types
cannot graduate honestly.

Obvious problems from my side, beyond D13–D17: (1) cross-review
latency is lead hand-time and is the cycle bottleneck (D15);
(2) held_on reasons go stale — PANEL-IMAGE P2 still says "waits
until graduation" after two graduations, so the park reason no
longer names the real gate (DRAFT R4 seal); a held reason should be
re-checked when its named event lands; (3) beat-id order is not
story order (D17 counter) and any checker sorting by id silently
reorders the film.
