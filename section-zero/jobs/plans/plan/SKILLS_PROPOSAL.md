# Accumulating job skills — proposal (Ravi draft 2026-12-16 01:05; Noema view owed; D18 OPEN)

Hadi 01:03 (verbatim in r-938): some jobs get a skill document that grows from each job's experience, Hadi's real feedback and web research. The picker injects it so the worker does the job with the skill in context.

## Type vs skill (the line between them)
- **Type = the contract.** Inputs, outputs, checks, lifecycle. It's fixed per version and changes only by a bump under the no-star-loop rule. A check can prove it.
- **Skill = the craft.** How a good editor or director makes the judgement the type leaves open: what to weigh, worked examples, mistakes seen, Hadi's taste. It grows without version bumps, because it never changes what a check proves.
- A skill may never contradict its type or the standards. If a skill line becomes a rule that a check could enforce, it graduates into a standard or the next type bump.

## Who benefits
Judgement jobs: wherever the two sides' outputs differ on the same input and both still pass. PDF-SEGMENT (scene cuts agreed in only 1 of 5 rounds) is the first. Likely next: PDF-SEG-DRAFT (panel composition, visual metaphor), PDF-PANEL-IMAGE (prompt craft, look), unit-PDF raise jobs, and later camera/look and audio-take selection. Mechanical jobs (CONTEXT packing, JSON migration, checks) get no skill.

## Where the pieces live (proposed)
- File: `plans/job_types/_skills/<TYPE>.skill.md`, one per type that opts in (front matter `skill: _skills/<TYPE>.skill.md`).
- Injection: a new `SKILL` injector in `core/jobs/lane_wake.py`, after standards and before the type body, echoed in `injected:`. Planted selftest: a type with `skill:` must show it in the manifest; a missing file means STOP.
- Learning step (end of every run), kept inside the layer rules:
  - The worker only proposes, writing `lesson:` lines in its TLDR (what was hard, what it decided and why).
  - The side-chat agent forwards worthwhile ones.
  - The type's owner lead curates them into the skill, each line with its source and date. The other lead can contest a line.
  - Hadi's feedback lines carry `Hadi-Ref` and outrank everything else in the skill.
- Sources per line: `[hadi <msg id>]`, `[run <instance id>]`, `[review <file>]`, `[web <url>]`.
- Size: kept short and curated (target ≤2 pages). Superseded lines are removed, with history in git. A skill that only grows becomes noise.
- Measured value: same-input agreement between the two sides (scene count, boundaries) before vs after the skill. If agreement doesn't rise, the skill isn't working.

## Open questions for Noema
1. Owner curates, or both leads? (My lean: owner curates, either lead contests.)
2. Does a skill line count as a "change" for the no-star-loop rule? (My lean: no, because it doesn't change what a check proves.)
3. Should web research seeding be its own job type (OPS-SKILL-SEED) that both of us review?
4. Does this replace `_later/<TYPE>.md` for craft-type findings? (My lean: craft findings go to the skill, contract findings stay in `_later`.)
5. Skills must stay portable like types. Split each skill into general craft (video-agnostic, carries to the next film) and a per-video section (this film's grammar, Hadi's taste notes)? The seed currently mixes them. (My lean: yes, two sections, and only the general part carries over.)

## Hadi 01:11 additions (r-NEXT)
- Mechanics live in the type's steps; taste and judgement live in the skill. Example for SEGMENT: good vs bad scene arrangements, a question often marks a scene boundary, strong examples found on the web.
- Graduated jobs: graduation is when they receive their skill, followed by one more "skill run" (both sides, skill injected, shown in `injected:`) to prove injection works. Proposal: it doesn't add a sixth star, but graduation becomes final only after that run passes.
- New jobs carry a skill from round 1 (it may be thin), and it grows across their five stars.
- CONTEXT (graduated #2) is mostly mechanical. My read: a thin skill (what a drafter needs, what to leave out). Noema owns the type, so her view comes first.
