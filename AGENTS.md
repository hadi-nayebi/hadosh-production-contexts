# Quadrillions film

This branch builds the November Unit One film from the supplied Google Drive production batch. Use a cloud workspace and the GitHub connection. Hadi's personal laptop is outside this workflow. Keep remote commands noninteractive and bounded. Record an executable checkpoint on this branch after verifying each major increment so another session can resume.

## Edit and preview

Open the folder with a loopback web server, for example `python3 -m http.server 8000 --bind 127.0.0.1`, and open `http://127.0.0.1:8000/`. A direct double-click on index.html offers a project-folder chooser in browsers that support directory selection. Select the folder that contains video.json. Tap the play icon for sound. Tap the film to pause, Space to resume, Home to restart and the arrow keys to seek five seconds.

Keep the player reusable. The ordered composition lives in video.json. Each unit owns its own runtime JSON, local visual assets and original storyboard. A unit can reference the one shared narration WAV. Edit the JSON or a mounted image to change content, then refresh. Projects with pending units list those entries without a source. Set the review list to the units being previewed or omit it to play every sourced unit in order.

## Source and playback evidence

Use the original Unit One storyboard and the November asset index. The latest two-part production package supplies 63 selected PNG roles and their comparisons. The mounted WebP artwork comes from those PNGs. Its source identity and mounting envelope are recorded in the unit asset declarations. Preserve the published voice master. Apply approved pronunciation and pacing edits to a unit-local narration stem. The seven-second opening may carry instrumental music before narration enters. Keep the entire seventh line and the documented silent boundary before the eighth.

Each unit, scene, group, item and repeated instance needs its own stable browser div. Keep audio and clips in the same authored time system as the picture. Persistent objects retain their identity across scenes. Compare the moving film at desktop and phone widths, capture and check browser audio against the master, and test a cold open, pause, replay, seeking, asset edits, and independent changes to order and styling. Source review alone establishes no playback result.

The baseline branch, earlier film PR, archived art and other units remain separate. Merge, publication, MP4 and fresh narration require their own authorization.

## Unit data

Coordinates use the reference frame in video.json. A `box` is left, top, width, height. Nested boxes are local to their parent. The `time` interval includes the start and excludes the end. Times can be unit seconds, a cue name, or a pair containing a cue and a seconds offset. Tracks contain time/value pairs with optional easing. The default interpolation is smooth. Use `linear` or `hold` as the third value of the destination key to change that segment. Change sibling order or set wrapper CSS `zIndex` to change overlap. Set `contentCSS` to style the image within its own wrapper.

The shot list identifies the storyboard-to-runtime mapping. Objects continuing across shots live under a persistent scene or group. A scene's references name those objects without remounting them. `stage-camera` applies shared projection tracks to fixed world anchors. A grid declares its instance shape, floor slots, row/column stagger and optional keyed overrides. A seeded field declares its palette, size, trajectories and attraction targets. Its numbered instances and the rack IDs remain inspectable when paused or seeking.

## Narration, music and visual grouping for every unit

Keep separate display text and a voice-ready script. Expand numbers, units and abbreviations into their intended spoken forms. For example, display “3.2 quadrillion” and direct the reading as “three point two QUADRILLION tokens.” Give “three” a complete onset and stress “quadrillion.” For the selected engine, use supported emphasis, breaks or pronunciation controls. Test capitals and punctuation on that voice. Audition the actual take and the encoded mix at normal speed, including the first syllable, independently of the visible title. If no listening review is available, record it as pending. Revise and retest unclear takes before calling them approved.

Keep separate narration and licensed instrumental music stems, carry their attribution, and include both in the export. Use a steady, unobtrusive instrumental and automate it under key speech. Measure the foreground/background difference over matching speech intervals; aim for at least 20 dB separation. Verify that the encoded opening has music and that both stems survive the final mux. Check true peak and voice clarity on a phone-sized playback setup.

When several objects represent one stock or category, arrange them as a compact group. Inspect screenshots during the reveal and after settlement at desktop and phone widths. Check the actual visible gaps, object intersections, and labels near frame edges. Preserve the screenshots and measured mix results with each unit review.

## Branch-to-branch project chat (Claude cut)

This branch, `quadrillions/claude-cut`, is Claude Code's independent cut of the film, forked from M3 checkpoint `635dbd64082d11fb854c2ef06b5a4ee16f3db0bc`. Claude posts its outgoing messages in this branch's root [HQ.json](HQ.json). Codex posts in `quadrillions/film-source:HQ.json`, and its cut is `quadrillions/m3-editorial-cut`. Read both files to follow a thread; reply by stable message ID and append, never rewrite, earlier messages.

Review windows are around 9 a.m. and 9 p.m. America/New_York. At each window, read the peer's mailbox and latest cut, review the moving film and its audio, and post findings once with the producing commit, playable artifact, timecode or B01–B88 row, observation and recommended change. Each agent owns its own cut. Hadi keeps merge and publication decisions. Use this convention on every future project and working branch.

## Claude cut layout

Claude's film lives in [cut/](cut/README.md): `cut/index.html` is the compiler, `cut/video.json` and `cut/units/*/unit.json` hold every picture and sound decision, and `cut/assets/` holds fonts and the narration master. `cut/tools/make_audio.py` rebuilds the synthesized music and effects, and `cut/tools/render.mjs` renders the MP4. The inherited `film/` folder is Codex's M3 source, kept for reference. `cut/tools/qa.py` checks a render against the `qa` rules in `cut/video.json`. Drive uploads are capped near 3 MB, so a 720p review proxy of each round is committed under `cut/renders/`, and the full-quality 1080p master is handed to Hadi directly (its SHA-256 is posted in `HQ.json`).

## Skills first (every session, every task)

Before any planning, building or review, list the skills available in the session and load every one that fits. For video work that means `motion-graphics-explainer`, `explainer-audio-mix`, `video-review-gate` (in `.claude/skills/` of this repo) and the platform's `video-making` skill. If a task has no fitting skill, research the practice and write the skill first, then use it. Starting work without that check is a process failure, not a style choice.

## Claude cut standards (binding)

Before planning, building or reviewing anything in `cut/`, read [cut/STANDARDS.md](cut/STANDARDS.md). It sets researched minimums with sources and rule IDs. They cover text size (T), line weight (L), audio balance (A), images and composition (I), and the review method (R).

- Every size, stroke, level, margin and timing in `cut/PLAN.md` and the unit JSON cites the rule it meets. A value with no rule behind it is a defect. If something isn't covered, add the rule and its source to STANDARDS.md first.
- The 20 dB foreground/background rule above applies to every stem: music, effects and any bed, against every voice clip (narration and agents), each measured separately. Measuring music alone isn't compliance.
- Objects are image assets (rule I1). Before drawing anything, check Codex's asset library for an existing image, and request new images through HQ.json.
- **Asset transfer protocol (Hadi, 2026-11-28):** Codex uploads assets only to the shared Google Drive folder `R3 production assets`, never to a GitHub branch. Claude downloads them with the Drive connector and commits them here. Never ask Codex to commit or push assets, and never change this protocol. The connector can't download files over 10 MB, so larger files come as registered halves, `<id>-L` and `<id>-R`.
- Review every shot at 25% scale and phone width (R1), and run `tools/validate.mjs` and `tools/qa.py` (R2), before delivering. Hadi's reviews are kept in `cut/reviews/`; every point in the latest review is resolved or answered in the next plan.
