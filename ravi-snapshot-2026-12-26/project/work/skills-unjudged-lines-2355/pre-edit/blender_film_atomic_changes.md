# Blender Film Atomic Changes

For Section Zero, the full per-unit process is in [Section Zero Unit Upgrade](../section_zero_unit_upgrade/SKILL.md) and the standing film-wide standards for labels, arrows, grids, missing animation and narration are in [Section Zero Standards](../section_zero_standards/SKILL.md). Read both first. This skill carries only the atomic-change layer. Every worker brief also names the worker-type skill for that job. If no skill covers the task, write one before launching the worker, and add each new lesson to it the same day.

## Right way (professional method)

- Method: a VFX shot-change workflow. A note is anchored to a frame and a version, the change is the smallest one that answers it, the new version is reviewed against the previous one before anyone else sees it, and published versions are never overwritten (sources: VFX review process, https://skilldb.dev/skills/vfx-production-skills/vfx-review-process ; VFX pipeline overview, https://skilldb.dev/skills/vfx-production-skills/vfx-pipeline-overview ; notes anchored to frame and version, https://frooty.ai/blog/vfx-pipeline-workflow-guide ). Shared assets are linked library data, not per-shot copies (Blender manual, Library Overrides: https://docs.blender.org/manual/en/3.2/files/linked_libraries/library_overrides.html ).

- Forbidden shortcuts: placing anything to look right from one camera; editing a whole unit for a one-frame note; rendering more than the proof needs or skipping a render the proof needs; trusting an edit without looking at the changed frames; a check that has never failed on a known-bad copy; showing Hadi a first pass that was not reviewed.

- The film-wide method rules (research both sides, one production method, pre-render audit, no "unsure", scene from code, fix flow) have one home: [Section Zero Standards](../section_zero_standards/SKILL.md), "Right way method". This skill points there instead of copying them.

## Ground yourself in the current cut

- Read the project topic file in memory and the repository rules and production manifest before touching a scene. Current cut numbers, locks, and branch names live there and go stale in a skill.

- Treat another builder's report, including a pasted summary from another AI tool, as a claim to check rather than a fact. Verify the frame count, frame rate, resolution, file hash, and scene frame ranges yourself before repeating any of them.

- State exactly which baseline you compared against when you report that earlier units or audio are unchanged. Name any step in the chain you inferred instead of measured.

- A request to fix a unit already covers unlocking and updating it, locked or not. Never ask permission the request already gives, and never mention a blocking question without asking it in full. Change locked narration wording only where the user allows it, and show exact new wording before generating voice for it. Present style observations as the user's call, never as settled changes.

- Work on a fresh working copy of the extracted project. Leave the only copy, the Drive originals, and another builder's branch alone until the user approves publishing.

- Put new work on a new branch stacked on the current cut branch and open it as a pull request into that branch, so each unit stays reviewable on its own. Confirm the base branch from the open pull requests first.

- Route around a timed out approval instead of re-requesting the same broad listing. Pull requests and project docs usually name the branches you need.

- Keep the critical path first. Finish and get one unit watched and locked before widening scope. A new standard goes to the next unbuilt unit unless the user calls it a defect in a finished one; retrofitting across finished units multiplies redraws and re-reviews, and a worker count or a clean dashboard is not output. Keep the in-focus unit's earliest reviewed chunk building and drafting at every moment (render policy and chunks, Hadi Dec 25, 2026 15:29 and 21:03). Video (3 jobs) and system (2 jobs) lanes run in parallel and never trade (Hadi, Dec 25, 2026 14:51); a system job must trace to a problem the film or a review revealed, and one that shows no gain is replaced by a better-aimed system job, not removed. Never invent busywork to hit a worker count.

- Treat a question or a complaint as discussion, not as an instruction to change the agreed method. Diagnose inside the method and change the method only with the user's explicit yes. Optimize for watchable, correct film reaching the user sooner and for a system that measurably makes the next unit faster, never for silencing the latest signal, complaint, red check or dashboard order (Hadi, Dec 25, 2026 14:51 and 14:59).

- Decide at the right level, never by blanket rule and never arbitrarily. Video-agnostic choices stay identical film-wide. An environment look stays identical wherever that environment appears. Asset choices such as exits, origins, grids and their timing are decided per asset in that unit, with the same kind of thing never behaving differently in nearby scenes. When the user corrects one case, record the principle and its reason, not a universal rule.

- Turn every request, the user's or one you detect, into atomic jobs in the project register before work starts. Each job has one type, one output, its own estimate, its own worker and the skills it must read, and is running, scheduled with named dependencies, or done. Zero work debt means every request has a live job, not a line saying debt is none. Write the register only through its locked helper, never by opening and dumping the file, and record queue minutes apart from work minutes. Write each entry fresh with its own reviews, dependencies and claim proof, never by deep-copying an older entry, because copied fields point at the wrong job. Write a requirement any job discovers into the consuming job's task the same minute, not only into a review note (Dec 25, 2026). A build job enters code-done only with its structured code-done evidence record filled in the same register update, because the register refuses the transition without one and refuses weakening one already recorded. The record's shape lives in [Build worker](../worker_build/SKILL.md), "Code-done evidence gate".

- At the start of a unit, run the real end-to-end path early and crude, meaning a real build of the first chunk, its dump, the compare and a draft, so every fault shows at once instead of one at a time late, then plan from that full list. Chunks apply to building, not only rendering, so the earliest chunk builds and drafts as soon as its own inputs are reviewed and later-chunk gaps never hold it (Hadi, Dec 25, 2026 21:03 and 22:54).

## Make one atomic change

- Start a timer when the user's change note arrives and estimate each stage before starting. Time each approved fix on its own, with its own worker when workers are used, even when several fixes share one chunk redraw. Report spec edit, regenerate, compare, chunk draft and check times separately; the under-five-minute target applies to the spec edit, with draft (or, for a locked unit, final-queue) render time reported separately (speed test, Hadi Dec 22, 2026; render policy Dec 25, 2026 15:29).

- Change only what the note asks for, and search for the same defect in nearby frames and units the note did not name. Map the note to the tightest local frame range it can affect, using the cue sheet to convert film time to unit-local frames.

- For a unit rebuilt from a declarative spec, the atomic change is a spec edit under five minutes, then automatic full regeneration with no render, then an every-frame compare against the footage actually reused, then rendering only the changed frames. Patching an inherited scene file with a small script is legacy work for units not yet rebuilt. Restore any temporary state on both sides of the changed range when the change is meant to be local.

- Fixes never wait on Blender or on a render slot. Write and verify each fix at code level first, in parallel where fixes are independent, then apply verified fixes in one Blender session per unit (or per chunk, since chunks apply to building too, Hadi Dec 25, 2026 21:03), then draft. Blender never waits on code tests (Hadi's yes, Dec 25, 2026 21:19): film checks judge the built picture and travel with the draft, and a failed film check refuses delivery, not the build. One named owner admits Blender sessions in the written order. A written order with no owner does not enforce itself.

- Read the project's own scripts before running them and confirm they work offline with no pushes and no credentials. Run them only on the working copy.

- Check that the installed Blender version matches the version the project was built with before opening scenes. A version mismatch can change the render even when the edit is right.

- Diagnose motion from the real F-curves and the per-frame screen path before changing it. A path that looks straight or slow on screen can have a different cause in the curves, and the camera angle can flatten a true arc, so measure in camera space before and after.

- Check the physical details the eye catches first. Elements launch from a sensible origin, fly a true ballistic arc, grow from a dot to full size at the apex, and keep their bounces.

- Import the shared production kit for arc, grow, bounce, exit, pause, audio and encode logic when the project has one. Writing a second copy of the same motion code is how two units end up with visibly different arcs.

- Place every object at its real location in world space, sized and oriented from scene geometry and meaning. Only the camera moves. Never place, size or rotate anything to look right from one camera position or pin it in front of the lens. Text cards may face the camera in rotation only, with position and size world-fixed. Every origin shares one up direction and one ground plane, parallel everywhere and unchanged by camera moves. A grid sits exactly on its arrow hub, and grids on screen together align exactly, proven with numbers per frame from the same data the arrows use.

- Check story order for every visible element before building or proposing it. Nothing appears on screen before the narration introduces it, and a kit default never overrides the story, so an axis, grid part, label or leader the story has not reached stays out even when the shared asset draws it by default. Use a leader line only when many word labels would otherwise be ambiguous, never between a word and its shape when only a few shapes are on screen, and count shapes and word labels over the leader's whole life before keeping it. Detail lives in [Section Zero Standards](../section_zero_standards/SKILL.md), "Story order" (Hadi, Dec 26, 2026 01:02).

- Build a repeated asset once as a master object or linked library asset and instance it at each place it appears, changing only what must change such as location, size and alpha timing. Never rebuild grids, arrows or labels from scratch per occasion, and never create one object per dash or line segment. Dashed lines keep constant dash and gap length on screen, with more dashes as the camera nears and no long breaks. Solid lines stay readable at their settled minimum screen width.

- Show absence with render visibility, never by holding an object at near-zero scale. Keep scale keys only for a visible grow or shrink motion, and check visibility on each renderable object or collection instance, since it is not inherited through parents.

- When you replace a motion, audit what the old motion left behind. Delete every later key on that channel and check its location keys, then evaluate the curve frame by frame past the new end. Stale keys are how an element blinks back for a frame or overshoots its resting place after the new motion ends.

- Make every per-frame decision time-stable. Which overlapping arrowhead shrinks or which label wins is decided once for the whole overlap with a tie rule and eased in and out, never re-decided frame by frame on near-equal sizes. Rounding noise flipping the winner each frame is visible flicker.

- Treat a pause or timing change as an audio change, not a picture splice. Move whole voice takes and put only silence between them. Keep the background music as one continuous unedited run inside the unit and change only its volume. Never repeat music beats to fill a longer pause. Pause lengths come from researched values for that pause type and never exceed the researched upper bound. Never pick an arbitrary number. When a visual needs more time than an in-range pause gives, let it run under the narration or add a short line that explains meaning, never one that narrates the picture. Show wording choices as video versions of just that passage for the user to choose after watching.

- Fix the structure, not the symptom. A sound effect baked into the music is fixed with a clean music source and the effect as its own separate sound, never by dipping the music over it. When the proper fix needs something not yet in hand, deliver the finished part openly marked as partial and say what it waits on, rather than a complete version built on a rejected patch.

- Name the cause and the consequence before any fix. A fix that only quiets a signal is a cover, not a solution, so remove the cause or a step before adding a detector, and kill flaws where they are created. Blender, or a Blender-evaluated dump, is the only model of Blender, so retire a hand-written imitation that duplicates a Blender-evaluated comparison instead of patching it, and never build a forgery-proof gate when the build can produce its own checked output in one run. Freeze the pipeline inside a unit: no new check, gate or register rule goes in front of the film mid-unit, on-screen fixes and skill updates are never frozen, new gates land between units, and every check or review finding goes into the builder-facing task skill the same hour so the builder knows the checks before review, not at it (Hadi, Dec 25, 2026 18:21, 21:13 and 21:19, and 22:54).

## Render only what the proof needs

- Choose the proof case by case. There is no universal render rule. Some changes are proven in code alone from curves, keys and scans. Some need one frame. Some need a few frames or a short stretch. A handful of related updates can share one batch render, after which every update is checked again and only what is missing or wrong is redone. Never render more than the proof needs and never skip a render the proof needs. Write the choice and its reason per update in the changes log.

- For a choice the user must judge, such as a label size, show the options in one frame, half the elements in one option and half in the other, each built the way it would really ship at its fair best. An option shown at a disadvantage the real version would not have is a false comparison.

- When frames do change, touch only what changed, at the render stage the unit is in (RENDER POLICY, `../section_zero_standards/SKILL.md`): before lock, re-draw only the changed draft chunk (every 3rd frame, 512x288, samples 1) and deliver it through `draft/film_gate.py deliver`; after lock, the fix goes into the final queue, which renders the affected frames at full quality and splices them into the unit video and the joined film. Reuse the tested fast-change tool and its readme in the project workspace when they exist, and read its help output before the first run in a session. Label a new kind of intermediate step untested until it has run once.

- When assembling drafts or a locked unit's final, join at chunk boundaries (or keyframe boundaries inside the final) so untouched segments are stream-copied; stream-copy only BT.709-tagged segments and normalize untagged (BT.601) ones once through kit/encode.py.

- Estimate render time from measured per-frame cost, reported separately from the five-minute edit target: drafts use the DRAFT-BENCH-RES benchmark (about 0.74 s/frame at 40%, samples 1, every 3rd frame, roughly 2.5 minutes per 20 s chunk; Dec 25, 2026 17:09); locked-unit finals measure the full-quality cost per shot type, since camera moves and full Cycles frames cost seconds each.

- Keep the same renderer the project uses. Switching renderers to gain speed changes the look and can be unreliable headless without a graphics card.

- Run one render at a time on a small machine. While a render runs, heavy non-Blender steps such as encoding, frame sweeps and long test suites queue under the project priority lock wrapper, and Blender sessions take the Blender lock only, never that queue lock, because unqueued heavy steps measurably slow the render and a Blender holder blocks the checks. Short reads and register calls take no queue lock. Detail lives in [Build worker](../worker_build/SKILL.md) (measured Dec 25, 2026).

- Expect a background render to die when the machine is replaced. After any restart, check the render process is actually alive before reporting progress, and before resuming delete zero-byte or undecodable placeholder frames, because a no-overwrite resume would skip them and leave holes in the film (Dec 25, 2026).

- Judge memory by your own processes and memory pressure, not by total minus available. Most of a shared machine can be held outside your processes, and a gate built on that reading may never open. Check that every wait gate can actually be reached and give it a maximum wait.

- Never let a job wait past twice its estimate. At that point stop it, keep what it made, and measure the exact cause first, such as queue time against work time, items done against total and their rate, a loop, a gate or a bug. Fix that cause, then re-estimate from the measured rate and restart. A bigger estimate or a retry alone is never the fix. A dashboard flag or a message to a worker is not action on its own. An order is done only when its result can be seen.

- Before a unit renders its final, the pre-render method audit (home: section_zero_standards "Right way method") must be right way. It belongs to a unit becoming stable, not to every atomic fix.

## Verify everything else stayed put

- Check that the frame count, frame rate and dimensions still match, and that every chunk outside the re-drawn one is unchanged in the assembled draft (for a locked unit's final, that frames outside the changed range decode identical to the original). For a picture-only change the audio stays identical. For a timing change, prove the music is still one continuous run with a sample-exact comparison against its source, and report the downstream frame shift for later chunks and units.

- Confirm the edited frames actually show the requested change, with stills or a short clip around the change rather than trust in the edit.

- Check motion over time, not only in stills. Run the blink and overshoot scans before objective QA and plot size and visibility per frame through every range the element is on screen. A one-frame blink, a size jump between frames or a slide past the resting place passes a still and fails on screen.

- Prove every check before it can stop work. A check is code. In plain Python, with no Blender session, it must pass on the approved reference and fail on a known bad version; until proven it may run and report but may not refuse delivery, and it never holds the Blender build. Read evaluated scene state for proof, never stored keys alone, because keys miss constraints, drivers and modifiers. When a fix changes the expected side of an assert, check the new expected against the raw reference, and require an intended difference to actually be present in the right direction, or a file that still has the old bug passes with zero rows. Only checks of what the viewer would see may stop film work, and they stop delivery, never the Blender build (Hadi, Dec 25, 2026 18:32 and 21:19).

- Triage every review finding as must-fix or archive. Must-fix means the viewer would see it wrong, it breaks a standing rule, or it feeds wrong data into a later step. Archive means tidiness, rare unreal cases or style. A review passes when its fixed critical list is fully covered with nothing must-fix, so stop on coverage, not on a falling trend, because serious problems can surface last. Each archived item becomes a builder-skill lesson, a between-units job, or a dropped item with a reason. The same minor problem three times is a skill gap fixed at the source, and a fault found after a pass is a review escape added to the critical list. Detail lives in [Review worker](../worker_review/SKILL.md) (Hadi's yes, Dec 26, 2026 00:09).

- Pace every visual event to the narration it serves. A grid keeps constant contrast while it is on, appears only when the view is in that origin space, and stays while the narration is about that space. An event that opens and fades inside one word reads as a flash even when its frames are correct. Measure the event against the spoken phrase it belongs to, and check that fades dissolve to nothing with no sharp line end or boundary.

- Show proof as the real element in place, before and after, at the size the user judges it. A marker or dashed circle drawn on a frame without the element reads as part of the picture and cannot be judged. Check what is on screen now before proposing a change, and say what the viewer would actually see change.

- Expect a re-render to look identical without being byte identical when encoder versions differ. Report that as normal instead of chasing byte equality.

- Expect a private production copy of a scene file to hash differently from a public viewer copy. Check which copy you hold before treating a hash mismatch as damage.

## Present and publish the result

- Lead with whether the change is done, the total time with its stage breakdown, and what you verified stayed unchanged. Put the full evidence in a linked report instead of a dense wall of text in chat.

- Attach a phone-sized clip of the changed stretch and labelled stills when the user needs to judge motion or readability. Every time a unit is sent, also send the joined film from Unit 1 up to that unit, so the user can watch it all at once in context.

- Follow the standing reply format in the soul and identity files for every message about the work, including short progress notes and handoffs.

- Make every scheduled job and watcher check report every run, including a routine check that found nothing, with its role prefix, the time and what it found. Silence is blindness, because what never enters context cannot be judged, and a job that always finds nothing or reports stale data is itself a finding to investigate. Reply under each report with what was verified from your own evidence, the cause, the action and its visible result, the monitor's health, and the trend, plus the voice note the standing reply format requires, attached with the exact label that format names. Detail lives in [Ops worker](../worker_ops/SKILL.md) (Hadi, Dec 25, 2026 19:27 to 19:31).

- Give the user a finding's numbers only after its right-way review, or label them not yet checked in the same message. An unreviewed figure that later proves wrong costs more trust than the wait (Dec 25, 2026).

- Ask only for the decision that is the user's, such as a verdict on a cut or whether a style note is worth changing. Never ask the user to freeze, lock or approve a unit before they have watched it. The verdict follows watching, so deliver first and ask after. Do not judge per-grid choices until the user has watched the whole joined film.

- Give every question its full context in the question itself. Name the unit, the exact moment with its timestamp and the words being spoken, what happens on screen now, what each option would look like, and which option you recommend and why. Never ask in shorthand the user would have to decode.

- Create Drive files in the right folder under the one project root from the start. Never plan a batch of Drive moves or sharing changes to tidy up afterwards, because each one can raise its own approval card and that setting may offer no allow option. Stop a batch at the first unexpected approval instead of letting cards accumulate.

- Push only text through the GitHub connector. Put blends, audio and video in the Drive cut folder and list their hashes in the repo handoff, then read both sides back to confirm they arrived.

## Available connectors

- [GitHub](/opt/hatch/connectors/github/CONNECTOR.md) for the project repository, branches, and pull requests that hold each cut.

- [Google Drive](/opt/hatch/connectors/google_drive/CONNECTOR.md) for the production folders, unit videos, and review copies.

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Before the first real fix in a unit, run an identity pass: regenerate from the unchanged spec and confirm the every-frame compare against the reused footage reports zero changed frames, then draft one unchanged chunk to prove the draft and assembly pipeline.

- Build a contact sheet of stills every half second with film time labels to judge camera choreography without scrubbing the whole film.

- Compare the new cut against the previous cut frame by frame to find exactly where the picture starts differing, instead of trusting a summary of what changed.

- Send dailies, the changed chunk's draft, as soon as it is drafted, self/peer reviewed and its film checks pass, delivered only through draft/film_gate.py deliver, instead of holding work until a final render (no first drafts, Hadi Dec 25, 2026 16:48; partial drafts 21:46).


## Reference

- [Section Zero Standards](../section_zero_standards/SKILL.md) holds the film-wide standards and method rules. Open it with `muse.read` before deciding labels, arrows, grids, story order, pauses, narration or render policy.

- [Section Zero Unit Upgrade](../section_zero_unit_upgrade/SKILL.md) holds the full per-unit process. Open it with `muse.read` before starting or upgrading a unit.

- [Build worker](../worker_build/SKILL.md) holds builder rules, self-checks, the code-done evidence record and the render queue lock. Open it with `muse.read` before writing build code or marking a build code-done.

- [Review worker](../worker_review/SKILL.md) holds review triage, coverage and escapes. Open it with `muse.read` before reviewing work or judging a review.

- [Ops worker](../worker_ops/SKILL.md) holds dashboard, role-report and watcher standards. Open it with `muse.read` before changing scheduled jobs, watchers or reports.
