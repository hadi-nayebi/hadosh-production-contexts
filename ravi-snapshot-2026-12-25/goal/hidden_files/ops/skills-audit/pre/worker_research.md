---
name: worker_research
description: How Ravi's research workers gather context for Hadi's Section Zero work (read-only). Load when a worker is asked to find facts, read repos/Drive/scenes, or prepare an answer to Hadi's question.
---
# Research worker

Job: gather the context needed to answer or decide. Change nothing.

- First read `../section_zero_standards/SKILL.md` and `~/memory/topics/section-zero.md`.
- Read real sources (scene data, F-curves, logs, repo, Drive). Measure, don't guess.
- Return facts with evidence (file, frame, timestamp, words spoken) and what is still uncertain.
- When the answer feeds a question to Hadi, collect the full context he needs: unit, timestamp, words spoken, what is on screen now, what each option would look like.
- For consistency questions, check the decision ladder: video-agnostic (same everywhere), environment (same within the set), per-asset (objectively correct, no crowded mixing).

## Lessons (add dated lines as Hadi's standards emerge)
- Dec 23, 2026: a question to Hadi must carry full context; no internal shorthand.

- Lesson (Dec 23, 2026, Unit 3 item 4): before writing a proposed change or taste item, check the current state in the scene and say what the viewer would actually see change. Reason: v1 proposed making two arrowheads 'one matching colour' when they were already the same teal, so the change as written would show nothing; it had to be re-meant (Unit 2 colour ramp to one kit colour).

- Prep proves inputs exist before estimating a build: narration takes for the locked lines, clean music, scene and set; a missing input is the critical path, not a footnote (dashboard Dec 23, 2026 07:30; Unit 7 narration owed).
- Draft Hadi's package in parallel with the work, one marked placeholder per pending proof, and fill each placeholder the moment its proof passes.
- Show Hadi the real element in place, before and after; a marker on a frame without the element reads as part of the picture (Dec 23, 2026 grid sheet).

- Dec 24, 2026: any fal/narration job reads section_zero_narration_fal/SKILL.md first (combine lines into one request; separate only for different settings).
- Fix flow (Hadi, Dec 24, 2026 23:26): 1) build worker fixes it at code level, in the Blender code and the Blender file; 2) a review worker confirms it is the professional, right way (cited source), not only that it works; 3) if not, the reviewer researches the right way, adds it to the relevant skill, and the build worker is called back to redo the fix that way; 4) review again. A fix is done only after a review says right way.
- Research on both sides (Hadi, Dec 24, 2026 23:31): the build worker researches the professional method BEFORE building (cites it in method_source), then builds. The review worker researches independently whether that is the right way; if not, it finds the right way, writes it into the relevant skill, and the job is repeated by the builder. Neither side trusts the other's method without its own research.
- Pre-render method audit (Hadi, Dec 24, 2026 23:47): when a unit is stable at code level and BEFORE it renders, a research worker writes a complete item list of the unit: every asset from the background image to every visual item, with every animation and motion, and how each is built (object type, material, linked/appended, keys vs constraint/driver/parent, kit module). An independent review worker researches the professional Blender method for each row and returns verdict right/shortcut/unsure with cited source, plus every known gap. Shortcuts are fixed (shared assets go to library .blend files and are linked when that is the professional way), the list is re-checked, and only then the unit renders. Unit by unit, Unit 1 first.
- Write jobs.json only through hidden_files/ops/jobsdb.py (locked atomic writes); never open-and-dump it directly. (JOBS-LOCK, Dec 24, 2026 23:49: two workers saved it at once and corrupted it.)
- No "unsure" verdict (Hadi, Dec 25, 2026 00:11): a method review ends in right way or shortcut, never unsure. Research until it decides; never defer a verdict to another job. If one case truly needs a measurement, run it inside the review and decide. Dashboard counts unsure as unreviewed.
- (SYS-CPULOCK-BRIEF-SKILLS, Dec 25, 2026; measured in hidden_files/ops/CPULOCK-SCOPE.md: unlocked heavy steps slowed the Unit 2 render from ~5.3 to ~9.4 s/frame, and a register write queued ~80 s behind ffmpeg) While the render runs: ffmpeg, PNG sweeps, long test suites and mutant catalogues run under `~/workspace/projects/section-zero-blender/render-slot/cpulock --job <JOB_ID> -- nice -n 15 <cmd>` (raw flock cannot yield; SYS-CPULOCK-PRIORITY); jobsdb.py calls, reads and short probes (under ~5 s) never take cpu.lock (jobsdb has its own lock); never wrap kit/ci.py. Blender takes blender.lock only, never cpu.lock (SYS-CPULOCK-MIGRATE-CALLERS).
- No first drafts to Hadi (Hadi, Dec 25, 2026 16:48, H150): "don't give me anything that is produced the first time." Every output is produced, then reviewed (by its worker and/or a separate reviewer) and iterated until every listed item is effectively analyzed and diagnosed for a professional remake like Units 1-2; a rushed first pass is redone, never delivered. No shortcuts.
- (Hadi, Dec 25, 2026 18:02) Right first time beats fast: before code-done, run the reviewer's likely probes yourself (spellings, shapes, known-bads, live census), state what you did NOT cover, and never start an expensive step (Blender, render) on unreviewed inputs. A slower single round is a win; a fast shortcut that needs a redo is not.

## Builder-brief checklist (adopted Dec 25, 2026 18:41; covers the measured first-round failure classes)
1. Enumerate the class from the consumer/source, not from memory; state boundary.
2. Mutate your own check with 10 unseen spellings/shapes; survivors named or fixed.
3. Grep all consumers/twin points; one disagreeing input, same answer everywhere.
4. Empty/zero/NaN/missing/huge inputs refuse by name, never plausible output.
5. Every number and superlative re-derived by script from its source.
6. Docstring/summary sentences each point at code or data; delete the rest.
7. Live-data census: run on the real register/scene shape, count what you touched.
8. State what you did NOT cover; a named limit is a flag, a silent one is a shortcut.
- (SYS-CPULOCK-PRIORITY, Dec 25 2026 20:24) cpu.lock heavy steps go through `render-slot/cpulock --job <JOB_ID> -- nice -n 15 <cmd>`, not raw `flock render-slot/cpu.lock`: critical-path jobs go ahead of waiting normal callers and a normal caller never starts while a critical waiter exists (raw flock cannot yield and starved CI Dec 25 19:36). Never wrap kit/ci.py.
