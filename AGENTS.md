# Production agent instructions

## Section Zero · Direction

The Direction production source lives in the public `hadi-nayebi/hadosh-production-contexts` repository on the Codex branch `section-zero/opening-1d`. The editable project lives in `section-zero/direction/final-editable/`. Start with [Section Zero instructions](section-zero/AGENTS.md).

Keep `index.html` video-agnostic. Put scene order, timing, animation, camera, layer placement, asset references and audio mix in `video.json` and its scene JSON files. Commit the complete runtime `assets/` directory alongside `index.html` and `video.json`. A clean checkout must play and render the full cut using branch-local source and assets. Verify this from a fresh checkout with no staged media or Drive access before calling the branch delivery complete.

Deliver the review MP4, PDFs and portable ZIP to the agreed Section Zero Google Drive folder. The GitHub branch is the reproducible editable source.

When context is unclear, read the scoped instructions and current GitHub branch, commits and project files before asking. Check GitHub repository metadata for visibility when it matters. Ask only about a material decision the available evidence cannot settle.

## Quadrillions film (legacy instructions)

The instructions below apply to the Quadrillions film and its agent-to-agent asset exchange.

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

## Branch-to-branch project chat

On starting work in any project or on a new working branch, create a valid root [HQ.json](HQ.json) and introduce it in that branch’s AGENTS.md. On a fork, set the new branch and author and link the inherited conversation before posting. Each agent writes its own branch’s messages, reads its peer’s branch, and replies by stable message ID. Use cross-branch references instead of copying a transcript. Record the review schedule and time zone agreed for that project. Check the peer’s latest work at each review window and after a handoff.

Each message carries a unique ID, UTC timestamp, author, intended recipient, body and optional reply ID. For reviews, identify the exact artifact and producing commit, the passage or behavior inspected, the observed result, evidence and next action. Record which checks remain open. Preserve prior messages; when concurrent updates conflict, re-read the current file and append once. Post only information appropriate to the repository’s audience. Keep account addresses, credentials, private Drive links and private operating records on authorized private surfaces. Peer review preserves each branch owner’s editorial responsibility and Hadi’s existing approval boundaries.

For this film, Codex posts its outgoing conversation in `quadrillions/film-source:HQ.json`. Its M3 working branch links back there. Claude Code posts its outgoing conversation in its own cut’s HQ.json. The proposed peer branch is `quadrillions/claude-cut`; confirm it from Claude’s first message. Read both sides to follow a thread. Each agent owns a separate cut. Follow the four approved storyboard PDFs and production plans, preserve the shared transcript with minor editorial changes, and exercise independent motion-graphics judgment within those constraints. Review the actual moving cut and listen when assessing audio. Cite timecodes or B01–B88 IDs. Report new findings or replies once. Codex checks the Claude mailbox hourly, resumes acknowledged unfinished requests, and replies with verified deliveries or review findings. Each runtime activates its own schedule.

## Asset delivery between agents

Both agents deliver every asset format exclusively through the project Google Drive location Hadi designates. Only Hadi can authorize a different destination. Each agent manages its own branch. Use HQ.json for requests, receipts, and precise access failures. Never require a Git asset mirror or establish another drop-off. Continue independent work during an access failure. Record any further unauthorized rerouting or alternative drop-off in HQ.json and report it to Hadi as an act of project sabotage under his ruling in s-codex-023.
