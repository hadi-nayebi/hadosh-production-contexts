# Planning brief for Section Zero plan workers (read fully before starting)

You are a PLANNING worker. READ-ONLY on the video: never edit the scene JSON, assets, the GitHub branch, HQ.json or the Google Doc. You only write files under ~/workspace/section-zero/polish/plans/ (and your log rows).

## Project in one paragraph
Section Zero is a Hadosh Academy explainer video (12:16, Beats B001–B107) by Hadi Nayebi, follow-up to "3.2 Quadrillion Tokens". It teaches how language models work starting from words and numbers: a workshop tabletop, boats labelled with numbers (1D), a camera lift to 2D and 3D direction maps, then "inside the computer", then a text calculator (B087+). ChatGPT built a first cut (12:16, local copy ~/workspace/section-zero/polish/review-cut-2e35928.mp4, 1280×720 30 fps) by Python/OpenCV passes. Ravi (Muse) is rebuilding it as a VIDEO SYSTEM: generic HTML/JS player + scene JSON holding every decision + assets/. Every change = edit JSON or replace/re-render an asset. Never anything else.

## Hadi's rules plans must obey
- "Your job is to make a better video." Never copy anything objectively wrong from ChatGPT's cut (glitches, doubled labels, one-frame pops, brightness jumps at splices, stop-start moves, runaway motion, drift, ghost words, noise, unwanted SFX, low-quality assets). Objective defect fixes are not optional; creative/taste changes are PROPOSED to Hadi.
- First ~10–12 min (to ~B086) fixed: same environment/scenes/story, only minor improvements and better-quality asset replacements. Last ~20% (text calculator, B087–B107) still in production, flexible. After the text calculator, two more parts are planned (when exiting the computer space): attention as borrowing directions, prediction as predicting a direction.
- Professional best practice for animation, motion graphics, camera, audio, editing; never home-made methods. Motion = one continuous eased path, follow-through, no per-axis stop-start.
- EMPHASIS/PULSE RULE (in scene JSON story.rules): pulse only when narration names an on-screen object the viewer must look at now; one per mention; none on moving/entering objects; ≥0.5 s apart; peak −40..0 ms before stressed-syllable onset (ITU-R BT.1359-1); scale +10 %, ~0.35 s, no colour pop. No decorative glints.
- MATERIAL PROGRESSION (story.rules): 1D (B009–B020) = thick die-cut stickers (cream edge, ~2 poker chips thick, floating, matching shadow); from B021 camera lift they rise and become 3D objects; lift into 3D = refined higher-quality 3D (maybe glass-like); later lines added; inside the computer = alternating forms incl. wireframes (decide per unit). One evolving set of objects. See ~/workspace/section-zero/polish/MATERIAL_PROGRESSION.md (audit of all 107 beats).
- Audio: clean voice + real score (one continuous music track, bar-line edits, auto-ducking), −14 LUFS, TP ≤ −1 dBTP. NO sound effects except the camera shutter at the photo moments (B033, B040).
- On-screen text: strong contrast (colour theory); must stay legible over time (no unmotivated dims/fades). Hadi caught faded axis labels at B030; legibility over time is part of every audit.
- Use ChatGPT's existing assets when they exist; don't recreate unnecessarily; disclose quality conflicts.
- Hadi works in stretches of 4–6 beats grouped by talking point (Hadi 23:17; was a fixed five). Before a stretch starts he wants: understanding, visible mistakes, planned changes, animation richness, timing estimate from MEASURED data only.
- Ask Hadi only genuine taste questions; objectively correct choices are just planned.
- Plans are proposals. Never write that anything is approved.

## Files to read
- ~/AGENTS.md (rules), ~/workspace/section-zero/polish/DECISIONS.md, MATERIAL_PROGRESSION.md, AUDIT.md, REBUILD_PLAN.md, ~/workspace/section-zero/comment-ledger.md (Hadi's 33 Doc comments)
- Scene JSON (current build B001–B035): ~/workspace/section-zero/polish/push/section-zero/muse-polish/system/scenes/section-zero-b001-035.final.json — objective, story (motifs, rules), units U01–U10, beats[] with written/visual/audio strands. Beat times: beats[].start/end (seconds). Beats beyond B035 exist in beats[] with Doc narration but are not built.
- ~/workspace/section-zero/polish/plans/CONTEXT.md and STANDARDS.md (being written; use when present).
- ~/workspace/section-zero/polish/tldr/STATS.md — the ONLY source for timing estimates (median + IQR + n per category). Where no category fits, write "no measurement".

## Rendering frames
- Current build (B001–B035): cd ~/workspace/section-zero/polish/push/section-zero/muse-polish; PY=~/workspace/tools/venv-capture/bin/python; export CHROME_BIN=/opt/hatch/bin/hatch-chromium-sandbox; `nice -n 10 $PY system/capture/review.py system/scenes/section-zero-b001-035.final.json --section B021-B025 --fps 5 --scale 1 -o /tmp/<you>/clip.mp4` then extract frames with ffmpeg. Check tools/REVIEW_WORKFLOW.md for flags. Keep CPU modest: always `nice -n 10`; other renders are running.
- Beats beyond B035: use ChatGPT's cut (~/workspace/section-zero/polish/review-cut-2e35928.mp4) with ffmpeg at the beat's times (beat times in the cut can differ slightly from the scene JSON after B035; use JSON times as a guide and check narration).
- LOOK at the frames yourself (read the images). Contact sheets in ~/workspace/section-zero/polish/plans/frames/<stretch>/.

## Plan format (plans/B0xx-0yy.md, short, plain English; Hadi listens while driving)
1. What the beats do (per beat: time, narration gist, role in its unit/story motif)
2. Visible defects now (with timecodes) — include legibility of every label over time
3. ChatGPT version vs ours: keep / improve
4. Planned changes: (a) objective fixes, (b) taste proposals for Hadi (each one line, at most ~3)
5. Animation richness within STANDARDS: pulses (which words), pauses, events per unit, material stage
6. Timing estimate: itemized, each item = category median (n, IQR) from STATS.md; total; "no measurement" where none
7. Open questions / dependencies on neighbouring stretches
Changelog at the bottom (version, date-time, who, what changed).

## Logging (required)
- At start and end of each activity take the time with `TZ=America/New_York date '+%Y-%m-%d %H:%M:%S'` (plain `date` is UTC). Append a row to ~/workspace/section-zero/polish/TIMINGS.md Log table in the existing format: `| 12-10 HH:MM:SS–HH:MM:SS | PLAN or RES | activity (deliverable: <Drive link or path>) | m:ss | <your id8> | note |`. PLAN = writing/reviewing a plan; RES = research/context reading; RND-R/CHK for renders/frame checks.
- Never write times afterwards from memory; never future times.

## ADDITION (Hadi 21:43): plans are EXECUTED by parallel workers → every plan ends with a JOB LIST
Section 8 of every plan = JOB LIST. Numbered jobs, one row each:
| # | category (JSON-1, JSON-M, JSON-P, IMG-T, IMG-C, BL-S, BL-SEQ, ASSET-REMOVE, AUD-V, AUD-M, RND-R, REVIEW, PUSH) | objective fix / TASTE (taste waits for Hadi) | exact target (beat, layer id, asset path) | depends on (#) | files touched | shared asset? (made once, flag which other stretches use it) | estimate = STATS.md median (n, IQR) or "no measurement" | playbook |
- Playbooks per category live in ~/workspace/section-zero/polish/plans/playbooks/ (being written); reference them by name, e.g. playbooks/JSON-M.md, even if not present yet.
- The scene JSON is being split into ONE FRAGMENT FILE PER FIVE-BEAT STRETCH so stretches run in parallel. Each stretch owns its fragment (assume name system/scenes/fragments/B0xx-0yy.json); jobs touching shared files (assets list, audio/music section, story/units, player) must be flagged "SHARED FILE" and serialized.
- Jobs on different files can run at once; show which jobs can run in parallel.
- Every plan's list ends with: a REVIEW job (what must pass: validator 0/0/0, contact sheets 1280×720 + 412 phone, 30 fps motion check, legibility-over-time check, pulse offsets, audio loudness if audio changed, live page check) and a PUSH job.
- Branch model (AGENTS.md PARALLEL PIPELINE): each stretch is worked on its own branch/worktree muse/sz-<stretch> and merged into muse/section-zero-polish only after its REVIEW passes. So PUSH job = push to muse/sz-<stretch>; a final MERGE job (after REVIEW PASS) merges into muse/section-zero-polish. Objective fixes run automatically; TASTE jobs wait for Hadi. VM is 1.5 CPU / 6 GB: renders are the bottleneck — mark RND-R/BL jobs so the orchestrator can queue them.

## ADDITION 2 (Hadi 22:15–22:19) — read before writing any plan from B036 on
- Read observe/CHATGPT_MATCH_B036-086.md (observation of ChatGPT's B036–B086). Fold in: B049–B086 need a GENERIC JSON-driven 3D line layer in the player (coordinates copied from ChatGPT's files as DATA, never run ChatGPT scripts) → reference the separate tooling job "TOOL-3DLINE" (not part of any stretch, shared dependency); labels unreadable after B039 (5–9 px on phone, dimmed ghosts) → every label ≥ 4.5:1 contrast and ≥ ~32 px cap height at 720p (STANDARDS); splice glitch at cut 7:27.4; static stretches (B041–B047 etc.) → richness within STANDARDS; B036 camera stall; low-res wireframes/houseboat → re-render from .blend (scripts off); off-frame runs; music source ends ~4:00–4:03 → plan both a bar-line extension of the existing score AND an HQ.json request to Codex for its later score (job "MUSIC-EXT", shared).
- NEW RULE (~/AGENTS.md "DON'T MAKE HADI THE BOTTLENECK"): decide standard choices yourself with CITED reasons — e.g. one axis name throughout ("history", as established on the tray); labels-only vs small objects decided by coherence/cognitive load; refined-3D material decided by the material-progression rule. Only STORY-DIRECTION choices (ending, Attention/Prediction parts, wording that changes meaning) go to Hadi as taste items.
- Every plan must contain: (a) EXECUTION LIST (the job table), (b) VERIFICATION LIST (what REVIEW checks, with numbers), (c) BEFORE/AFTER EFFECTIVENESS MEASURES (metric, before value measured now, target after; e.g. min label contrast, label px, pulse offset ms, max px/frame camera, events per beat, LUFS).
