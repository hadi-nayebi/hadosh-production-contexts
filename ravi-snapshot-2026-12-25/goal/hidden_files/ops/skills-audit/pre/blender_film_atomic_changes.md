# Blender Film Atomic Changes

For Section Zero, the full per-unit process is in [Section Zero Unit Upgrade](../section_zero_unit_upgrade/SKILL.md) and the standing film-wide standards for labels, arrows, grids, missing animation and narration are in [Section Zero Standards](../section_zero_standards/SKILL.md). Read both first. This skill carries only the atomic-change layer. Every worker brief also names the worker-type skill for that job. If no skill covers the task, write one before launching the worker, and add each new lesson to it the same day.

## Ground yourself in the current cut

- Read the project topic file in memory and the repository rules and production manifest before touching a scene. Current cut numbers, locks, and branch names live there and go stale in a skill.

- Treat another builder's report, including a pasted summary from another AI tool, as a claim to check rather than a fact. Verify the frame count, frame rate, resolution, file hash, and scene frame ranges yourself before repeating any of them.

- State exactly which baseline you compared against when you report that earlier units or audio are unchanged. Name any step in the chain you inferred instead of measured.

- A request to fix a unit already covers unlocking and updating it, locked or not. Never ask permission the request already gives, and never mention a blocking question without asking it in full. Change locked narration wording only where the user allows it, and show exact new wording before generating voice for it. Present style observations as the user's call, never as settled changes.

- Work on a fresh working copy of the extracted project. Leave the only copy, the Drive originals, and another builder's branch alone until the user approves publishing.

- Put new work on a new branch stacked on the current cut branch and open it as a pull request into that branch, so each unit stays reviewable on its own. Confirm the base branch from the open pull requests first.

- Route around a timed out approval instead of re-requesting the same broad listing. Pull requests and project docs usually name the branches you need.

- Keep the critical path first. Finish and get one unit watched and locked before widening scope to more units. A new standard goes to the next unbuilt unit unless the user calls it a defect in a finished one. Retrofitting each new standard across several finished units multiplies re-renders and re-reviews, and a worker count or a clean dashboard is not output. Keep the render that produces the next watchable unit running ahead of process work. While that unit renders, code work on the next unit may proceed. Process work counts only when it traces to a problem the film or a review actually revealed and measured video throughput improves. Never invent busywork to hit a worker count.

- Decide at the right level, never by blanket rule and never arbitrarily. Video-agnostic choices stay identical film-wide. An environment look stays identical wherever that environment appears. Asset choices such as exits, origins, grids and their timing are decided per asset in that unit, with the same kind of thing never behaving differently in nearby scenes. When the user corrects one case, record the principle and its reason, not a universal rule.

- Turn every request, the user's or one you detect, into atomic jobs in the project register before work starts. Each job has one type, one output, its own estimate, its own worker and the skills it must read, and is running, scheduled with named dependencies, or done. Zero work debt means every request has a live job, not a line saying debt is none. Write the register only through its locked helper, never by opening and dumping the file, and record queue minutes apart from work minutes.

## Make one atomic change

- Start a timer when the user's change note arrives and estimate each stage before starting. Time each approved fix on its own, with its own worker when workers are used, even when several fixes share one render. Report edit, render, splice and check times separately against the standing target of under five minutes for one atomic change.

- Change only what the note asks for, and search for the same defect in nearby frames and units the note did not name. Map the note to the tightest local frame range it can affect, using the cue sheet to convert film time to unit-local frames.

- For a unit rebuilt from a declarative spec, the atomic change is a spec edit under five minutes, then automatic full regeneration with no render, then an every-frame compare against the footage actually reused, then rendering only the changed frames. Patching an inherited scene file with a small script is legacy work for units not yet rebuilt. Restore any temporary state on both sides of the changed range when the change is meant to be local.

- Fixes never wait on Blender or on a render slot. Write and verify each fix at code level first, in parallel where fixes are independent, then apply verified fixes in one Blender session per unit, then gate, then render. One named owner admits Blender sessions in the written order. A written order with no owner does not enforce itself.

- Research the professional method before building, and have the reviewer research it independently. Cite the method in the job note. A review verdict is right way or shortcut, never unsure. Research until it decides, redo a shortcut, update the skill with the right way, and recall the builder. The same production method covers every video-agnostic part in every unit. A unit built a different way is a defect, not a style.

- Read the project's own scripts before running them and confirm they work offline with no pushes and no credentials. Run them only on the working copy.

- Check that the installed Blender version matches the version the project was built with before opening scenes. A version mismatch can change the render even when the edit is right.

- Diagnose motion from the real F-curves and the per-frame screen path before changing it. A path that looks straight or slow on screen can have a different cause in the curves, and the camera angle can flatten a true arc, so measure in camera space before and after.

- Check the physical details the eye catches first. Elements launch from a sensible origin, fly a true ballistic arc, grow from a dot to full size at the apex, and keep their bounces.

- Import the shared production kit for arc, grow, bounce, exit, pause, audio and encode logic when the project has one. Writing a second copy of the same motion code is how two units end up with visibly different arcs.

- Place every object at its real location in world space, sized and oriented from scene geometry and meaning. Only the camera moves. Never place, size or rotate anything to look right from one camera position or pin it in front of the lens. Text cards may face the camera in rotation only, with position and size world-fixed. Every origin shares one up direction and one ground plane, parallel everywhere and unchanged by camera moves. A grid sits exactly on its arrow hub, and grids on screen together align exactly, proven with numbers per frame from the same data the arrows use.

- Build a repeated asset once as a master object or linked library asset and instance it at each place it appears, changing only what must change such as location, size and alpha timing. Never rebuild grids, arrows or labels from scratch per occasion, and never create one object per dash or line segment. Dashed lines keep constant dash and gap length on screen, with more dashes as the camera nears and no long breaks. Solid lines stay readable at their settled minimum screen width.

- Show absence with render visibility, never by holding an object at near-zero scale. Keep scale keys only for a visible grow or shrink motion, and check visibility on each renderable object or collection instance, since it is not inherited through parents.

- When you replace a motion, audit what the old motion left behind. Delete every later key on that channel and check its location keys, then evaluate the curve frame by frame past the new end. Stale keys are how an element blinks back for a frame or overshoots its resting place after the new motion ends.

- Make every per-frame decision time-stable. Which overlapping arrowhead shrinks or which label wins is decided once for the whole overlap with a tie rule and eased in and out, never re-decided frame by frame on near-equal sizes. Rounding noise flipping the winner each frame is visible flicker.

- Treat a pause or timing change as an audio change, not a picture splice. Move whole voice takes and put only silence between them. Keep the background music as one continuous unedited run inside the unit and change only its volume. Never repeat music beats to fill a longer pause. Pause lengths come from researched values for that pause type and never exceed the researched upper bound. Never pick an arbitrary number. When a visual needs more time than an in-range pause gives, let it run under the narration or add a short line that explains meaning, never one that narrates the picture. Show wording choices as video versions of just that passage for the user to choose after watching.

- Fix the structure, not the symptom. A sound effect baked into the music is fixed with a clean music source and the effect as its own separate sound, never by dipping the music over it. When the proper fix needs something not yet in hand, deliver the finished part openly marked as partial and say what it waits on, rather than a complete version built on a rejected patch.

## Render only what the proof needs

- Choose the proof case by case. There is no universal render rule. Some changes are proven in code alone from curves, keys and scans. Some need one frame. Some need a few frames or a short stretch. A handful of related updates can share one batch render, after which every update is checked again and only what is missing or wrong is redone. Never render more than the proof needs and never skip a render the proof needs. Write the choice and its reason per update in the changes log.

- For a choice the user must judge, such as a label size, show the options in one frame, half the elements in one option and half in the other, each built the way it would really ship at its fair best. An option shown at a disadvantage the real version would not have is a false comparison.

- When frames do change, re-render only the affected frames and splice them into both the unit video and the full film. Reuse the tested fast-change tool and its readme in the project workspace when they exist, and read its help output before the first run in a session.

- Replace frames only inside the keyframe window around the change, so packets outside the window are stream copied untouched.

- Measure the per-frame render cost for the unit and shot type before promising the five-minute target. Camera moves and full Cycles frames can cost seconds each while static or CPU-drawn frames cost a fraction of a second, so estimate how many changed frames fit.

- A lower resolution preview before the full quality render is one option when the changed range is too long to fit the target at final quality, not a standing step. Label the preview step as untested until you have run it once.

- Keep the same renderer the project uses. Switching renderers to gain speed changes the look and can be unreliable headless without a graphics card.

- Run one render at a time on a small machine.

- Judge memory by your own processes and memory pressure, not by total minus available. Most of a shared machine can be held outside your processes, and a gate built on that reading may never open. Check that every wait gate can actually be reached and give it a maximum wait.

- Never let a job wait past twice its estimate. At that point stop it, keep what it made, and measure the exact cause first, such as queue time against work time, items done against total and their rate, a loop, a gate or a bug. Fix that cause, then re-estimate from the measured rate and restart. A bigger estimate or a retry alone is never the fix. A dashboard flag or a message to a worker is not action on its own. An order is done only when its result can be seen.

- Before a full unit renders, run the pre-render method audit from the unit upgrade skill. List every item and animation and how it is built, verify each against professional practice, fix shortcuts, re-check, and only then render. This audit belongs to a unit becoming stable, not to every atomic fix.

## Verify everything else stayed put

- Check that the frame count, frame rate, and dimensions still match, that packets outside the replaced window are identical, and that decoded frames outside the window match the original. For a picture-only change the audio packets stay identical. For a timing change, prove the music is still one continuous run with a sample-exact comparison against its source, and report the downstream frame shift for later units.

- Confirm the edited frames actually show the requested change, with stills or a short clip around the change rather than trust in the edit.

- Check motion over time, not only in stills. Run the blink and overshoot scans before objective QA and plot size and visibility per frame through every range the element is on screen. A one-frame blink, a size jump between frames or a slide past the resting place passes a still and fails on screen.

- Prove every check before it can stop work. A check is code. In plain Python, with no Blender session, it must pass on the approved reference and fail on a known bad version, and the builder refuses to start without that proof. Read evaluated scene state for proof, never stored keys alone, because keys miss constraints, drivers and modifiers. When a fix changes the expected side of an assert, check the new expected against the raw reference, and require an intended difference to actually be present in the right direction, or a file that still has the old bug passes with zero rows.

- Pace every visual event to the narration it serves. A grid keeps constant contrast while it is on, appears only when the view is in that origin space, and stays while the narration is about that space. An event that opens and fades inside one word reads as a flash even when its frames are correct. Measure the event against the spoken phrase it belongs to, and check that fades dissolve to nothing with no sharp line end or boundary.

- Show proof as the real element in place, before and after, at the size the user judges it. A marker or dashed circle drawn on a frame without the element reads as part of the picture and cannot be judged. Check what is on screen now before proposing a change, and say what the viewer would actually see change.

- Expect a re-render to look identical without being byte identical when encoder versions differ. Report that as normal instead of chasing byte equality.

- Expect a private production copy of a scene file to hash differently from a public viewer copy. Check which copy you hold before treating a hash mismatch as damage.

## Present and publish the result

- Lead with whether the change is done, the total time with its stage breakdown, and what you verified stayed unchanged. Put the full evidence in a linked report instead of a dense wall of text in chat.

- Attach a phone-sized clip of the changed stretch and labelled stills when the user needs to judge motion or readability. Every time a unit is sent, also send the joined film from Unit 1 up to that unit, so the user can watch it all at once in context.

- Follow the standing reply format in the soul and identity files for every message about the work, including short progress notes and handoffs.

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

- Run an identity test first, re-rendering a short range unchanged, to prove the edit, splice, and verify pipeline before the first real feedback change.

- Build a contact sheet of stills every half second with film time labels to judge camera choreography without scrubbing the whole film.

- Compare the new cut against the previous cut frame by frame to find exactly where the picture starts differing, instead of trusting a summary of what changed.

- Send dailies, a quick preview of a changed stretch, as soon as the stretch changes, instead of hiding work until a final render.
