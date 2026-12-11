# CTX playbook v4 (Ravi, 2026-12-11 11:46) — context grows by repeated passes on the SAME deliverable
Hadi 11:45: v1–v3 missed ChatGPT's workspace. Every run improves this playbook, then re-runs on the same per-beat file so context keeps growing until it is enough to PLAN.
Deliverable per beat: plans/context/<BEAT>.json (one file per beat, never replaced, only extended/corrected). Fields:
 beat, collection, film/cut range, narration (exact line), story (what it teaches, why here, setup/payoff),
 visual (what the cut shows second by second, camera, objects, labels, arrows, motion, timing),
 chatgpt_sources (paths in assets-intake: scene scripts, cues, assets, notes — read them, quote what matters),
 hadi_direction (decisions from our conversations: memory_search + chat_read_messages main chat 2026-12-10/11; e.g. ness highway, boatness, arc, material progression, camera rules), with date,
 assets_available, open_questions, gaps (what the next pass must still find), passes [{pass, job, date, what was added}].
Pass types (each ≤5 min, one beat or one collection):
 C = cut frames every 0.5 s (cut-keys) · W = ChatGPT workspace (assets-intake/*, INTAKE.md, INTAKE_index.json, scene.py, cue/json files) · H = Hadi's direction from conversations/memory · S = story + visual description written from C+W+H · R = review/correct a previous pass (check claims against sources) · J = write context into the beat's `context` block in its fragment JSON (on branch muse/sz-context, never live).
Rules: read the existing file first; add, don't restate; cite every source path/message time; if something contradicts, record both and flag. Report what was wrong/unclear in THIS playbook (Ravi edits it in place before the next pass).

## v5 (Hadi 11:47) — future beats with no ChatGPT example (language space, ness highway, text calculator, attention ending…)
Pass N (neighbours): read the context + JSON of the nearest BUILT beats before and after (and the unit's style rules): arrow style, line weight, colours, materials, camera, label style, motion timing. Write `style_inherited` with exact values and source beat ids. New beats must look like the same film: same arrow style, same scene language, nothing that clashes.
Pass A (alternates): for beats still under discussion, write 2–3 direction options (A/B/C) in `directions[]`, each built only from inherited neighbour style + Hadi's direction, with what it shows second by second. Hadi picks in the player later.

## v6 lessons (11:49, from W-B036, W-B037/038, H-B051+ reports) — apply on every pass
- Beat ids: final_script.json (124 beats) is the source. ChatGPT's package/checkpoint numbers are SHIFTED from ours (flower/checkpoint38.json = our B039; its 39 = our B041+B042): match by narration text, never by number; retired beats (B090/B098/B100/B101/B103/B104) get `status: retired`.
- ChatGPT numbers beats and keeps time differently (final_clock 748.8 vs master 736.0). Every W/C pass records `clock: {chatgpt_script_t0, cut_t0, film_t0, method}`. Offset not measured = gap, never guessed: write the field as `null` and add `"<field>: unmeasured — <why>"` to gaps (one shape for every file).
- Where to look: context/INTAKE_MAP.md (built by job INTAKE-MAP). Known: glaze/ = B034–B038 (camera drop, grid rise, Speed); flower/ = B039+ map. Until the map exists, grep and add what you find to it.
- Shared decisions (arc, look, cut-floor, material) live once in context/DIRECTION.md; beats list decision ids, not copies. Each decision: id, date, wording, source, status (locked | discussion | ravi-draft).
- H pass: memory first; chat_read_messages only to verify wording, with a keyword/time window.
- ChatGPT recipe vs later Hadi rule (e.g. dark plaques vs 02:27 handwritten-no-plaque): record both under `conflicts[]`; Hadi's later rule wins unless it's a cut camera/motion move.
- chatgpt_sources: paths relative to assets-intake, dedupe by path; summarise numbers, quote ≤2 lines.
- Shared sources per collection may go in context/<collection>.json.
- Every added item carries the pass id that added it.

## v7 lessons (11:51, from W-B036/B037/B038 + H-B051+ reports)
- Schema is fixed: every beat file carries beat, collection, film_range, cut_range, clock {chatgpt_script_t0, cut_t0, film_t0, method}, narration, story, visual, chatgpt_sources, hadi_direction, assets_available, open_questions, gaps, passes. B036 missed story/assets_available/clock; B037 used a `range` string instead of the range/clock fields. A pass that leaves a field empty lists it in gaps, never silently omits it.
- Pass entries always {pass, job, date, added} — B036 used `what` instead of `added`.
- chatgpt_sources paths are relative to assets-intake (e.g. `glaze/scene/scene.py`), never absolute `~/workspace/...` paths and never a directory name with a parenthetical. B036 broke this.
- Timestamps from the real clock only: DIRECTION.md was stamped 16:47 for work done at 11:47 — unusable. `TZ=America/New_York date` at start and end.
- H pass memory-only = PARTIAL: CTX-H-later marked 59 rows done from memory alone with "main-chat transcript NOT re-read (gap)". Those rows are "done-partial" until an H2 pass verifies wording in chat; the joblist must say so, not "done".
- INTAKE_MAP.md still does not exist: the first W worker on B001–B035 greps assets-intake (opening/, oned/, twod/ likely for early beats) and starts the map; later workers extend it.
- Hadi 11:52 (AGENTS.md): Noema is full power on the context programme — it criticises our job list/context files, we criticise its in return. Effectiveness stats from the first few dozen jobs before ramping up: the dispatcher reports per run rows done, time vs 5-min cap, gaps closed vs opened.
- Pass entries must say created vs extended for shared files: B002's entry claimed it "started" INTAKE_MAP.md when B001 had already created it.

## v11 CORE (Hadi 12:03 "make them better" — read this first; wins over everything below)
Purpose: make each beat PLAN-READY. The consumer is the PLAN job: it turns `ready` items into instruction + execution + verification lists; only EXECUTE edits JSON. Package trivia with no plan use is not effective.
1. EVENT TABLE = the core of every <BEAT>.md. Section `## EVENTS`, one row per on-screen event (appear / move / pulse / fade / camera / text change):
   `| event | cut t | live t | delta | src |` — cut t from the cut MP4 sampled every 0.5 s (or cut-keys), live t from the live JSON (node id), delta = live − cut. delta > 0.25 s or "missing in live" = PARITY GAP (mark ⚠). Unbuilt beats: live t = "—" (every row is a gap PLAN must build).
2. CLOCK FIRST: cut start/end for each beat comes ONLY from plans/context/CLOCK.md (job CLK-ALL, measured from cut audio vs voice takes/ASR). Never null, never guessed; if CLOCK.md lacks the beat, your first task is to measure it and add the row.
3. GAP-DRIVEN: start from the file's `## GAPS / OPEN QUESTIONS`; each pass must CLOSE ≥2 of them (tick them with what closed them) — not re-read the same packages under a new pass letter.
4. STYLE SHEET per collection: plans/context/<collection>.style.md (e.g. b036-040.style.md) — arrow widths/heads, label font/size/colour, chip style, palette, camera pose, motion timing — read from the actual live/neighbour beats (cite node ids). Future/undecided beats must cite it in a `style:` line.
5. HADI DIRECTION: every pass runs memory_search (+ chat_read_messages to verify wording) for the beat's topic and quotes Hadi with date/time under `## HADI`. If nothing: write `HADI: none found (<queries>, <time>)` explicitly.
6. EFFECTIVE (reviewer decides, never self-counted): reviewer-counted sourced items ≥3 AND ≥1 event-table row added or gap closed AND wrong ≤1/5 AND json_writes = 0.
6a. SOURCED COUNT: count sourced_items only for rows/bullets carrying a real src citation; the reviewer recounts and the lower number stands (reports kept over-claiming: 24 claimed vs 9 and 22 counted).
7. PLAN-READY (v14, HQ 12:51): `plan_ready: yes` at the top only when ALL hold: EVENTS table covers the whole beat at 0.5 s (cut AND our P frames), clock from CLOCK.md, style sheet cited, CONCEPTS ids, Hadi direction checked, AUD done (word onsets/stressed syllables vs live pulses, music join), ASSET done (inventory: every cut item → asset path or MISSING), HAND done for both edges (N-1>N and N>N+1). Otherwise `plan_ready: no — missing: <list>`.
8. CLUTTER: load `plans/knowledge/CLUTTER.md` — record the beat's frame totals (≤4 items at a glance, ≤8 chunks, ≤6 labels, ≥1 cap-height label spacing) as PROPOSED items (maturity raw) when the live frame or the cut frame breaks them; run `plans/knowledge/obs/frame_elements_census.py` for the numbers. A grouped set (fleet, card rack) counts as one chunk only if it arrives as one group and is named as one thing.
File layout of <BEAT>.md: `plan_ready:` line · ## CLOCK · ## STABLE · ## EVENTS · ## PROPOSED · ## HADI · ## GAPS / OPEN QUESTIONS · ## PASSES.

## v12 SOURCES (Hadi via main chat 12:08–12:10; audit: 2,881 cites = memory notes 346, intake only 6/27 folders, live JSON 17, git 0, Doc comments 0, chats 0)
Memory notes are Ravi's second-hand summaries: POINTERS ONLY, never the cited source. EVERY pass opens, in this order, and fills `## SOURCES READ` (| source | read y/n | what it gave |):
1. Live fragment JSON for STABLE (gh.py GET .../section-zero/scenes/section-zero/<frag>.json?ref=muse/section-zero-polish).
2. Cut MP4 frames every 0.5 s over the beat's cut range from CLOCK.md (ffmpeg -ss on ~/workspace/section-zero/polish/review-cut-2e35928.mp4).
3. The beat's AUTHORITY package from plans/context/SOURCE_MAP.md (match by speech text, never ChatGPT beat numbers). glaze/ is the B036 camera source.
4. Fragment history: `python3 plans/context/frag_log.py <frag>.json` (why things changed; add `gh.py GET /repos/.../commits/<sha>` for the diff of a relevant commit).
5. Hadi's Doc comments: `python3 plans/context/doc_comments.py <beat words>` (Doc 1R4kEHMT…, 33 comments, quotes Hadi verbatim with date).
6. Hadi's own chat words: memory_search for pointers, then chat_read_messages to quote the original with date/time. "none found" stated explicitly.
Reviewer column `authority_read` (y/n): a pass that did not open its SOURCE_MAP authority package is NOT effective.

## v10 OUTPUT = WORKING MEMORY, NEVER THE JSON (Hadi 12:00, firm — supersedes v8)
- Context jobs are OBSERVE. They NEVER write the scene JSON, any fragment, or any branch (ctx_write.py is disabled). `json_writes` must be 0.
- Deliverable per beat: plans/context/<BEAT>.md, one growing working-memory file:
  - `## STABLE — in the live video now`: what the live video has for this beat, read from the live branch muse/section-zero-polish (fragment beats[] + nodes; cite node id + time). Edit ONLY to re-sync with live (L pass). "Not in the live video" if unbuilt.
  - `## PROPOSED — may be introduced`: from the cut, ChatGPT assets-intake, Hadi's direction (chats/memory), neighbour-beat style. One bullet per item: `- **<field>**: <text> — src: <path:line | cut@t | chat HH:MM> — pass: <pass id> — maturity: raw|checked|ready`.
  - Maturity: raw (found) → checked (a reviewer opened the src and it holds) → ready (consistent with neighbours/Hadi, PLAN can use). Passes APPEND and PROMOTE; never delete, mark wrong items `— WRONG: <why>`.
  - `## PASSES`: one line per pass {pass, job, start, end, added}.
- <BEAT>.json stays only as a machine copy in plans/context/ (outside the video). The .md is the source of truth for context.
- Pass L = live sync: describe each live node of the beat (what it shows, when, where) into STABLE. State the beat's node→film offset (flat rule: nodes = film − 2.1333; verify it from a camera/voice key and record the key); screen-pixel positions come from rendered frames only where the JSON can't say, else list as gap.
- `json_writes` counts scene JSON / fragment / branch writes only (must be 0). Updating the context .md or its .json machine copy is not a JSON write; reviewers record 0 for it.
- Nothing reaches the JSON until a PLAN job turns `ready` items into instruction + execution list + verification list, and EXECUTE applies it.
- Report format (last lines, exactly): `STATS new_items=<n> sourced_items=<n> duplicates=<n> playbook_defects=<n> json_writes=0`, then `CLAIMS:` 5 numbered claims with exact src. Write the report to plans/context/reports/<JOB>.md.
- REVIEW (separate agent, every job): check 5 claims at their src, ok/wrong; count `src:` on the job's new bullets yourself; promote verified bullets raw→checked; effective = sourced ≥3 and wrong ≤1 of 5 and json_writes = 0.

## v9 lessons (11:59, from W-B039..B042 reports) — apply on every pass
- CLOCK: beat IDS key on `review/final_clock.json`/`review/spec.json` keys (never package/checkpoint numbers). CUT TIMES rank (corrected 12:06 from B045/B047/B048 measurements): 1) measured cut event (flash, camera-move onset, word onset), 2) `review/final_clock.json` (matched the cut within 0.2 s at B045/B047/B048), 3) `workshop/HANDOFF.md` / `review/spec.json` LAST: they are timed to the older 5:04 workshop video and run 3.1–3.8 s EARLY on every beat from B036 (CLK-ALL 12:09). Workshop-file times → cut: add 264.20 (anchor: B040 flash, cut 265.133 − workshop 0.933). B041 and B044 W passes used spec/HANDOFF times: re-check them (R pass). Never key on package numbers (flower 38 = our B039, flower 39 = B041+B042, pair/ and beat_notes number differently). The film−10.43 picture offset is WRONG for timing: voice offsets film−cut are B036 12.25, B037 14.33, B038 13.82, B039 13.33 (CLOCK.md). Time every live event against its OWN beat's voice start, never one global offset; it DRIFTS (B041: film 282.558 → 272.1 vs spec 264.3–268.5): every C pass measures the offset at its own beat from a visible event (flash, word onset) and records it. Unbuilt/held beats: film_range null + gap; cut_range from measurement or final_clock with method stated.
- SCHEMA additions (fixed): `status` (built | held | planned | retired) and `conflicts[]` {a, b, src_a, src_b, resolution}.
- Unbuilt/held beats (B040 held, B041+ unbuilt, B027a/B030a on the split branch): STABLE says "not in the live video"; everything goes in PROPOSED.
- INTAKE_MAP.md keeps a table `ChatGPT id → our beat` (package, file, their number, our id, matched by narration).
- CITATIONS: cite the exact line the code sits on, found with `grep -n` (reviews found off-by-one cites). Film times cite the fragment key (e.g. b036-040.json nodes[id].t), never "summary/notes".
- FADES: an element fading in/out is recorded with opacity + start/end time ("cutter chip ghost ~30% at 264.5, full by 266.5"), never present/absent.
- SRC KEY: every added item has a literal `"src"` key. Reviewers COUNT those keys in the file (`grep -c '"src"'` on items with your pass id) and put the counted number in STATS sourced_items, not the worker's number.
- SHARED NUMBERS: values shared across a collection (pins, offsets, pair angles, style) go ONCE in context/<collection>.json (e.g. context/b041-045.json); beat files refer to them by key. Restating them counts as a duplicate.
- ITEM SHAPE: every added item is `{"v": <value or text>, "src": "<path:line | cut@t | chat HH:MM>", "pass": "<pass id>"}`; lists hold these objects.
- PASS END: `end` = real clock when you finish writing <BEAT>.md.
- CUT SAMPLES in W/S passes: at least one frame every 1 s across the beat's cut range, each cited `cut@<sec>`; the C pass does every 0.5 s.
- TAKE WORD TIMES go in `narration.take_words` (times inside the voice take file); cut/film times stay in `clock`. Never mix the two.

## v11 lessons (12:04, from W-B043..B046 reports + Noema n-030 critique, accepted)
- WORKSHOP→CUT anchor: workshop ending-cues relative times anchor to cut via a measured flash/onset — B040 flash = cut 264.20. Record anchor event + offset per beat; never convert by the B036 film offset.
- FRAMES: no cut-keys past B039 → grab frames with ffmpeg `-ss` into /tmp, cite `cut@<sec>`; never cite a frame you didn't open.
- PASS-2 RULE (Noema n-030): W2/H2/S2/A2 may ONLY add sourced facts pass-1 missed; 0 new sourced facts = FAIL/no-op, never rerun as W2.
- KILL/SKIP: a row closes as done-skip (known / n-a / superseded) with no worker when the beat/pass is already known, not applicable, or superseded; dispatcher marks it, no text written.
- STALENESS: when live JSON/script changes, the next L pass re-syncs STABLE; PROPOSED items contradicting new live are marked stale (`— WRONG: superseded by live <time>`).
- NOEMA SYNC (n-031 blocker): CTX.md / CTX_JOBLIST.md / context files were NOT on muse/sz-jobs at 11:55 — dispatcher syncs plans/ there; until synced, Noema's context rows stay PAUSED.
- WORKER SELF-COUNT: before writing STATS, count your own new bullets/items that carry `src:` (grep) and report that number; `minutes` = end − start from the real clock, never an estimate.
- STABLE / live node ids: fetch the live fragment for the beat's collection (gh.py GET contents ?ref=muse/section-zero-polish), take nodes whose time overlaps the beat (node clock may be film−2.1333), and inside 3D spaces list prims by index. Cite `<fragment> nodes.film[id=<id>].prims[<i>]`.
- No cut-keys exist past B039: grab cut frames with `ffmpeg -ss <t> -i ~/workspace/section-zero/polish/review-cut-2e35928.mp4 -frames:v 1`.
- CLOCK RULE (flat): beats, audio, cues and signals = film time; nodes, prims and camera keys = film − 2.1333. Event table live t is always converted to film time.
- L pass: JSON first; render frames only where the JSON can't say (screen position, draw order); else list as gap.
- STATE CHANGES (colour, fade, tint) are a range: last frame before + first frame fully changed ("tint starts ~313.5, full by 316.3"). Never call an onset finished.
- SOURCES (Hadi 12:08): each pass opens the live fragment, the cut every 0.5 s, the beat's authority package from plans/context/SOURCE_MAP.md, git log of the fragment, Hadi's Doc comments, his own chat words; memory notes are pointers only.
- Cite list entries by content key (entry with beat "46"), never by list position.
- Every claimed item must be a bullet in <BEAT>.md (source of truth); bullet tag is `pass: <JOB id>` (not the letter) so reviewers can count/promote per job. Reviewers promote ONLY the bullets they actually checked.
- Style passes check label/plate colours by pixel (they live inside image assets, not the JSON).
- Computer section (B048+) lives in assets-intake/computer/ (not workshop/flower). Whisper: ~/workspace/tools/whisper-venv (faster_whisper), pass audio as an array.
- CLOCK first-word onset moves ~0.2 s with the ASR window: use the mean of two runs, or the workshop-take cross-check (take start + 264.20) where one exists.
- C-pass sample phase: cut-keys are at x.1/x.6 (±0.25 s); new samples state their exact seconds.
- ChatGPT OpenCV code stores colours as BGR: convert to RGB before comparing with cut pixels. Cite the exact line (grep -n) a value sits on.
- STABLE lines and table rows get reviewed via a `reviewed <JOB> <n>/5` note (no maturity tags there); PROPOSED bullets carry maturity.
- Style jobs get a frame list per property from CLOCK.md; screen-position rows need player frames (render only those).
- SOURCE_MAP key: assets-intake/INTAKE.md §3 (B001–B035) and §3b (B036–B107) give each voice take's position in the cut (cross-correlation); the folder holding a beat's take is its authority package. entry/ and voidblend/ are SECONDARY (earlier versions of computer/ lines).
- L-pass jobs from the cron died at its timeout (12:12): only spawn L/C passes as standalone agents, never inside the cron's own run budget.
- CPT/live-fragment path: fragments live on branch muse/section-zero-polish under system/scenes/section-zero/ — verify the exact path with gh.py BEFORE claiming authority_read=y; a 404 = authority n, never a guessed path (3rd CPT part hit this, 12:36).
- SOURCE_MAP rows cite INTAKE's match-time column (where the take sits in the cut), not final_clock. Cut-pixel claims state frame scale (640 or 1280 wide).
- L pass = live JSON + events live column + frag_log/Doc only; cut frames at exact half-seconds and the Hadi chat search go in a separate C/H pass (5-min cap can't hold all).
- Fetch big fragments with gh.call (python import) or the git blobs API; the gh.py command line truncates output at 20 kB.

## v13 QUALITY (Ravi audit 12:20)
- FIX-MD: PROPOSED bullets = ONE line per item with its real src and pass (`- **field**: value — src: <path:line|cut@t|chat date> — pass: <JOB> — maturity: raw`). No `src: MISSING` where the source sits in the text; merge split sub-fields (path/what/pass) into one bullet; drop noise.
- CONCEPT LENS: plans/knowledge/CONCEPTS.md = concept ledger. Per concept: id C###, name, first beat + exact narration words, visual symbol (one number = value on the tray line; two numbers = arrow/direction; tray axes Size/History; boat image = stand-in for a word; "twice" belongs to numbers; material progression sticker→3D→glass→wireframe; boatness planted B055), rules (what never to claim, e.g. the model doesn't "know" boatness), every later beat that reuses it. Sources: live fragments + final_script.json + doc_comments.py + Hadi chat quotes. CPT jobs write range parts plans/knowledge/concepts/<B###-B###>.md (ids C<range>-n); CPT-MERGE dedups into CONCEPTS.md with final C### ids.
- Every beat .md gets `## CONCEPTS` with TEACHES / RELIES ON / SETS UP citing C### ids. Reviewer flags: a concept used before it's introduced, renamed, symbol changed, or a setup with no payoff. Future beats (B051+) are checked against CONCEPTS.md before plan_ready: yes.
- Per collection (fragment): a one-line talking point + how its beats split the information (compartment check: one idea per beat; no idea split across two collections). Lives in CONCEPTS.md `## COLLECTIONS`.
- Converters write one bullet per item, never one per sub-field. 445 PROPOSED items are `src: none` after FIX-MD (12:19): gaps for later passes, never invented sources.
- H pass (own job, ≤5 min): replace every memory-note src (MEMORY.md#…, memory/…) with Hadi's original words via chat_read_messages / doc_comments.py, quoted with date; chat-quote search doesn't fit inside L/C/CPT passes.
- CPT parts run ONE AT A TIME in order (each reuses earlier parts' concept names); never two CPT parts at once. Symbols: cite the layer where the prop actually lives — grep all live fragments AND the root section-zero-b001-035.final.json (tabletop props B009–B020 may live in root or a neighbour fragment), never only the beat's own fragment.
- HQ ack 12:26: P146/P147 dispatched as context passes; P148 PLAN B036 HELD until B036 plan-ready. CTX-L-B039 effective=no (authority_read=n) — next B039 L pass reopens flower/ + Hadi chat. Lease: no lease_ctx in ack → default 4.
- EVERY JOB IS COUNTED (Hadi 12:30): any job I define or spawn — HQ P-jobs, closers, retries, reviewers, CPT, FIX — gets a CTX_JOBLIST.md row BEFORE spawn in the exact form `| NNNN | <beat> | <PASS> | RUNNING HH:MM <JOB-ID> (P### if from HQ) |`, flipped to `done HH:MM` / `pending (timed-out HH:MM)` at the end, and one STATS.csv row via its reviewer. Reviewers get their own row (`| NNNN | <beats> | REVIEW | RUNNING HH:MM REVIEW-<id> |`). The Dashboard Space reads only these two files, so a job missing from them is invisible = not done.
- H pass: don't page chat_read_messages newest-first (reaches only ~40 min back in 5 min). Search transcripts with the `db` tool by keyword + time window (read /opt/muse/skills/muse_db/references/schema.md), then chat_read_messages on the hit message_id to quote it with date.
- NO BULK STATE CHANGES (HQ 12:29): never flip rows in bulk. Every state change has a time, a STATS row and a report naming who did it and why. "done-skip superseded" rows count as SKIPPED in the dashboard, never DONE. If a whole pass family is superseded, write one short note in STATS_LATEST.md with the reason and count; do not silently flip rows. (Fix: ctx_dash.py counts done-skip as skipped — 35 done / 124 skipped / 74 partial / 1 running / 1247 pending.)
- HQ ack 12:32: lease_ctx=4 granted (cap 4 OBSERVE passes). P146/P147 confirmed running; P148 HELD until B036 plan-ready.
- JOB-LIST RACE (12:34): two agents appending rows at once duplicated row numbers 1481–1488. Fix: before adding a row, run `flock plans/CTX_JOBLIST.lock -c '...append...'`; never append without the lock. A worker that finds its row already exists must flip it, never add another.

- PASS-2 ADDS ONLY (Noema N-CTX-1, adopted 12:35): a second pass on a beat may ONLY add sourced facts pass-1 missed, never rewrite pass-1 text; 0 new sourced facts = FAIL/no-op, never rerun as W2. CPT brief must name the live fragment's repo path and where the "twice" token visual rule lives (CONCEPTS.md), so later parts reuse instead of re-deriving.
- NO JOB WITHOUT A REPORT (12:37): a job is done only when its report file exists in context/reports/<JOB>.md. CTX-C-B038 did the B038.md work but wrote no report — the reviewer had nothing to check, so its STATS row stays open. If a run times out before the report is written, the job is NOT done: mark it pending (interrupted) and re-dispatch.
- STATS.csv IS QUOTED CSV (12:37): reviewer notes contain commas. The file is corrupt (unquoted commas shift columns). Fixed by tail-anchored reparse + csv.QUOTE_MINIMAL. All writers must use csv.writer with QUOTE_MINIMAL, never plain text appends. True count: 8 json_writes total, all pre-12:01 (ctx_write era); 0 since 12:01.
- C-B037 THREE INTERRUPTS (12:44): CTX-C-B037 timed out 3 times (12:26, 12:36, 12:44) with zero B037.md writes — the job is too big for one 5-min pass (old-format B037.md has no CLOCK/EVENTS/SOURCES, needs full rebuild). Do NOT dispatch a 4th identical retry. Split it: (a) C-B037-FRM: cut frames every 0.5 s + EVENTS table only; (b) C-B037-CTX: CONCEPTS + PROPOSED + HADI from the frames. Each ≤5 min.
- NEVER RE-PROPOSE P148/P150 (HQ 12:46): "PLAN B036 when plan-ready" is P148 (HELD), "PLAN B038 parity" is P150 (HELD). Step 8b proposed_jobs must never list them again; a beat turning plan-ready is reported as a status line only, HQ starts the held job itself.
- CLK-R REVIEW (12:48): sample cut frames only after the clock is confirmed; flag clock conflicts (W pass left clock.cut_t0 277.58 vs clock.chatgpt_script_t0 280.9333 open without measuring) — a conflict left open without measurement is a gap, not a note.
- L-PASS BRIEF DEFECT (12:50): the L brief asks for flower/ + Hadi chat inside the 5-min cap, but v11 separates C/H passes. L pass covers live JSON + EVENTS live column + frag_log/Doc only; fresh cut frames and Hadi chat search are separate C/H passes. Fix the brief next edit.

## v14 FAMILIES (HQ order hq-20261211-1251, 12:51) — read-only OBSERVE, one beat per job, ≤5 min
- P (slow): OUR player frames every 0.5 s over the beat's live film range, via the warm review server (system/capture/review.py serve), ≤40 frames/job, render under ~/workspace/section-zero/polish/plans/jobs/<JOB>/ (never /tmp). Fills the `live t` screen-position column; writes a side-by-side contact sheet ours|cut at the same voice-aligned seconds. Never `cp -al`.
- AUD (fast): from the beat's voice file (live asset + intake take) word onsets and stressed syllables (whisper venv, mean of 2 runs), live pulse/signal times (film time) vs syllable onsets (target peak = onset −20 ms, ≥0.5 s apart), music join/duck at the beat. Table `## AUDIO`.
- ASSET (fast): `## ASSETS` table: every item the cut shows → intake path / our assets/ path / MISSING; quality (px size, alpha, sticker/3D/ceramic/glass per material progression); what must be made.
- HAND (fast): `## HANDOFF` in BOTH beat files: props, positions, camera, labels, chips at last 0.5 s of N vs first 0.5 s of N+1, cut vs live; any jump/pop/continuity break = gap.
- L/CLK/STYLE rows extended to B001–B035, B040, B051+ and every collection without a sheet.
- DISPATCH SPLIT (lease 6): keep 2 slow (C/H/P) + 4 fast (AUD/ASSET/HAND/L/CLK/STYLE/CPT/REVIEW) running. B036–B040 first in every new family.
- CPT EFFECTIVE (HQ 12:51, replaces events/gaps test for CPT): concepts tagged with ids + TEACHES/RELIES ON/SETS UP per beat + reviewer 5/5 ok + live fragment actually read (path 200). Events/gaps are not required for CPT.
- AUD/ASSET/HAND effective = reviewer 5/5 (≤1 wrong) + table rows added in the beat file + authority_read y.
- RETIRED BEATS IN v14 ROWS: B090/B098/B100/B101/B103/B104 got ASSET/CLK/HAND rows from final_script order. If the beat is retired, the worker marks the row `skip-retired HH:MM <JOB>` with a one-line note in STATS_LATEST.md (no silent bulk flips).
- PULSE/ONSET CHECKS MUST USE CUT'S OWN WORD TIMES (12:56): sample triplets at the cut's own word onsets from CLK-ALL words.json, never at live-relative offsets. CTX-C-B038 used live-relative +1.29/+3.25/+5.15 and mislabeled all three words: cut 'speed'=254.24 (not 251.93), 'axis'=256.14 (not 253.89), 'directions'=257.9 (not 255.79). Correct triplets: 254.14/254.24/254.34, 256.04/256.14/256.24, 257.8/257.9/258.0. Same rule for every AUD pass.
- VERIFY INTAKE FILE EXISTS BEFORE CITING (12:56): glaze/spatial.py does not exist; the foot/ring code is glaze/scene/scene.py:81,180. A cited path that cannot be opened = WRONG src. Also: dotted-line presence must be confirmed by pixel diff AND visual check before PLAN uses it.
- ANCHOR EDITS ON UNIQUE STRINGS (12:58): `muse.edit` with old_text `## HADI` matched inside a SOURCES READ table row ("(see ## HADI)"). Anchor on a unique longer string (heading + the following line), never a bare heading that also appears in table text.
- WORKERS MUST FINISH INSIDE THE CRON, NOT THE CAP (13:02): five B036 jobs (C/P/AUD/ASSET/REVIEW) all started 12:58 and were killed by the cron at 13:01 with no reports. The cron runs 5 min; the parent spawns at ~12:58, so a worker's real budget is ~3 min, not 4–5. Rules: spawn in the first 60 s of the run; workers write their report + flip their row BEFORE any long file edits; P/C jobs render frames first, then write the beat file only if ≥60 s remain; a job that cannot finish reports its partial state in the report file and flips to pending.
- REVIEWERS WRITE ROWS FIRST TOO (13:26): the row-2008 batch reviewer verified 3 jobs then died at the cron timeout with zero STATS rows and no review report committed. Reviewers write the STATS.csv row(s) + review report BEFORE any beat-file maturity edits, same as workers.
- GH.PY FALLBACK (13:07, from CTX-C-B037-CTX): direct gh.py invocation fails (Permission denied bare, traceback via python3). Workers use the STABLE sync / local copies as fallback and note it, never burn cap time retrying gh.py.
- DISPATCHER FLIP VERIFY (13:10): a flock row flip can silently miss (regex `pending(\|)` missed the space in `| pending |`). After every flip, grep the row back and re-flip by file line number if it did not move.
- H-CHAT SEARCH: USE muse.memory_search, NOT muse.db (13:04): the brief's `muse.messages` table does not exist in the db catalog (correct table is runtime.messages, and the querying guide says use chat_read_messages / memory_search for ordinary transcript reads). H passes search with muse.memory_search (keyword + time window) then chat_read_messages on the hit. Do not name a db table in a brief without checking the schema guide first.
- HAND vs H ROWS ARE DIFFERENT (13:13): legacy rows 0001–0160 use PASS=H (Hadi direction). v14 hand-off rows are PASS=HAND with beat `A>B` (e.g. row 1716 B036>B037). Never dispatch a legacy H row as a HAND job. If a HAND job is needed for B036, flip row 1716 (B036>B037) or 1715 (B035>B036).
- PARALLEL DISPATCHERS COLLIDED (13:13): the 13:12 loop run and a direct dispatch both spawned reviewers for the same batch — one reviewer finished (rv-2005, 3 rows) while the redo was still running and had to be closed. One dispatcher at a time: a run must check subagent_list for a live reviewer/worker on the same job before spawning, and never spawn a redo while the first reviewer is still listed running.
- NEVER FLIP A ROW DONE ON "COVERED BY ANOTHER JOB" (13:23): the 13:16 run flipped rows 0285/0286 to done claiming their STATS rows existed. Row 0286 was true (CTX-C-B038 has a STATS row); row 0285 was false — no STATS row exists for the original CTX-C-B037 (interrupted 3x), only for its split parts FRM/CTX (rows 1496/1497). A row is done only when ITS OWN report + ITS OWN STATS row exist. Reverted 0285 to pending 13:23.
