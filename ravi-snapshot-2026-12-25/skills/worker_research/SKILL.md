---
name: worker_research
description: How Ravi's research workers gather context for Hadi's Section Zero work (read-only). Load when a worker is asked to find facts, read repos/Drive/scenes, or prepare an answer to Hadi's question.
---
# Research worker

Job: gather the context needed to answer or decide. Change nothing.

## Right way (professional method)

- Method: evidence-first investigation. Every fact is re-derived from its primary source (scene data, F-curves, logs, repo, register), not copied from a report, the way a reproducible build is verified by rebuilding it from source and comparing checksums (https://reproducible-builds.org/events/berlin2016/reproduciblebuildsdefinitionII/ ); read every line of the thing under study rather than sampling (Google code review practice: https://google.github.io/eng-practices/review/reviewer/looking-for.html ); look for the root cause, not the first plausible one (Google SRE postmortem culture: https://sre.google/sre-book/postmortem-culture/ ). Method questions are answered from cited professional sources (Blender manual, studio pipeline practice), never invented.
- Forbidden shortcuts: repeating another worker's number without measuring it; judging a file by keyword instead of content (the Dec 25 16:42 Unit 3 audit counts); an uncited method; hiding what is still uncertain; a proposal that would change nothing on screen.
- The film-wide method rules (fix flow, research both sides, pre-render audit, no "unsure", no first drafts, right first time) live in `../section_zero_standards/SKILL.md` "Right way method"; read them there.

- First read `../section_zero_standards/SKILL.md` and `~/memory/topics/section-zero.md`.
- Read real sources (scene data, F-curves, logs, repo, Drive). Measure, don't guess.
- Return facts with evidence (file, frame, timestamp, words spoken) and what is still uncertain.
- When the answer feeds a question to Hadi, collect the full context he needs: unit, timestamp, words spoken, what is on screen now, what each option would look like.
- For consistency questions, check the decision ladder: video-agnostic (same everywhere), environment (same within the set), per-asset (objectively correct, no crowded mixing).

## Lessons (add dated lines as Hadi's standards emerge)

- Lesson (Dec 23, 2026, Unit 3 item 4): before writing a proposed change or taste item, check the current state in the scene and say what the viewer would actually see change. Reason: v1 proposed making two arrowheads 'one matching colour' when they were already the same teal, so the change as written would show nothing; it had to be re-meant (Unit 2 colour ramp to one kit colour).

- Prep proves inputs exist before estimating a build: narration takes for the locked lines, clean music, scene and set; a missing input is the critical path, not a footnote (dashboard Dec 23, 2026 07:30; Unit 7 narration owed).
- Draft Hadi's package in parallel with the work, one marked placeholder per pending proof, and fill each placeholder the moment its proof passes.
- Show Hadi the real element in place, before and after; a marker on a frame without the element reads as part of the picture (Dec 23, 2026 grid sheet).

- Dec 24, 2026: any fal/narration job reads section_zero_narration_fal/SKILL.md first (combine lines into one request; separate only for different settings).
- Pre-render method audit (Hadi, Dec 24, 2026 23:47): the research worker writes the complete item list of the unit (every asset and animation and how it is built); the full rule is in section_zero_standards "Right way method".
- Write jobs.json only through hidden_files/ops/jobsdb.py (JOBS-LOCK, Dec 24, 2026; home: worker_ops).
- Heavy non-Blender steps (ffmpeg, PNG sweeps, long test suites) while the render runs go through `render-slot/cpulock --job <JOB_ID> -- nice -n 15 <cmd>`; reads and short probes take no lock; Blender takes blender.lock only. Home with the measurements: worker_build "Heavy steps" (SYS-CPULOCK-BRIEF-SKILLS / -PRIORITY / -MIGRATE-CALLERS, Dec 25, 2026).
- Dec 25, 2026 (SKILLS-RIGHT-WAY-AUDIT): six method rules copied here from other skills became pointers to their homes (standards, worker_build, worker_ops), so a change lands in one place.

## Builder-brief checklist
- When research feeds a builder brief, the brief carries the 8-point builder-brief checklist (adopted Dec 25, 2026 18:41); its one home is `../worker_build/SKILL.md`.
