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
7. PLAN-READY: `plan_ready: yes` at the top only when the event table covers the whole beat at 0.5 s, clock comes from CLOCK.md, style sheet cited, Hadi direction checked. Otherwise `plan_ready: no — missing: <list>`.
File layout of <BEAT>.md: `plan_ready:` line · ## CLOCK · ## STABLE · ## EVENTS · ## PROPOSED · ## HADI · ## GAPS / OPEN QUESTIONS · ## PASSES.

## v10 OUTPUT = WORKING MEMORY, NEVER THE JSON (Hadi 12:00, firm — supersedes v8)
- Context jobs are OBSERVE. They NEVER write the scene JSON, any fragment, or any branch (ctx_write.py is disabled). `json_writes` must be 0.
- Deliverable per beat: plans/context/<BEAT>.md, one growing working-memory file:
  - `## STABLE — in the live video now`: what the live video has for this beat, read from the live branch muse/section-zero-polish (fragment beats[] + nodes; cite node id + time). Edit ONLY to re-sync with live (L pass). "Not in the live video" if unbuilt.
  - `## PROPOSED — may be introduced`: from the cut, ChatGPT assets-intake, Hadi's direction (chats/memory), neighbour-beat style. One bullet per item: `- **<field>**: <text> — src: <path:line | cut@t | chat HH:MM> — pass: <pass id> — maturity: raw|checked|ready`.
  - Maturity: raw (found) → checked (a reviewer opened the src and it holds) → ready (consistent with neighbours/Hadi, PLAN can use). Passes APPEND and PROMOTE; never delete, mark wrong items `— WRONG: <why>`.
  - `## PASSES`: one line per pass {pass, job, start, end, added}.
- <BEAT>.json stays only as a machine copy in plans/context/ (outside the video). The .md is the source of truth for context.
- Pass L = live sync: describe each live node of the beat (what it shows, when, where) into STABLE.
- Nothing reaches the JSON until a PLAN job turns `ready` items into instruction + execution list + verification list, and EXECUTE applies it.
- Report format (last lines, exactly): `STATS new_items=<n> sourced_items=<n> duplicates=<n> playbook_defects=<n> json_writes=0`, then `CLAIMS:` 5 numbered claims with exact src. Write the report to plans/context/reports/<JOB>.md.
- REVIEW (separate agent, every job): check 5 claims at their src, ok/wrong; count `src:` on the job's new bullets yourself; promote verified bullets raw→checked; effective = sourced ≥3 and wrong ≤1 of 5 and json_writes = 0.

## v9 lessons (11:59, from W-B039..B042 reports) — apply on every pass
- CLOCK: beat IDS key on `review/final_clock.json`/`review/spec.json` keys (never package/checkpoint numbers). CUT TIMES rank (corrected 12:06 from B045/B047/B048 measurements): 1) measured cut event (flash, camera-move onset, word onset), 2) `review/final_clock.json` (matched the cut within 0.2 s at B045/B047/B048), 3) `workshop/HANDOFF.md` / `review/spec.json` LAST: they are timed to the older 5:04 workshop video and run ~3.37 s EARLY from about B041 on. Workshop-file times → cut: add 264.20 (anchor: B040 flash, cut 265.133 − workshop 0.933). B041 and B044 W passes used spec/HANDOFF times: re-check them (R pass). Never key on package numbers (flower 38 = our B039, flower 39 = B041+B042, pair/ and beat_notes number differently). The film−10.43 offset is measured at B036 only and DRIFTS later (B041: film 282.558 → 272.1 vs spec 264.3–268.5): every C pass measures the offset at its own beat from a visible event (flash, word onset) and records it. Unbuilt/held beats: film_range null + gap; cut_range from measurement or final_clock with method stated.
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
