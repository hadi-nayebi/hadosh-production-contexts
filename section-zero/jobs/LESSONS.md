# Lesson ledger (sz_job.py job end --lesson; CONDENSE every 5 jobs per category, P090)

| when (EST) | job | category | lesson (playbook edit in place, or none: why) |
|---|---|---|---|
| 2026-12-11 03:52:19 | J0101 | AUD-V | AUD-V: use pipeline/wt copy, never a fresh worktree download |
| 2026-12-11 04:04:07 | J0083 | BL-S | none: queue — heavy lane held 5–8 min per hold by browser screenshot jobs (OVER-HOLD), render job got 1 hold per 6–10 min; adaptive chunking keeps own holds ≤~100 s |
| 2026-12-11 04:14:40 | J0111 | REVIEW | none: review |
| 2026-12-11 04:16:55 | J0110 | REVIEW | none: all checks passed first time, no instruction gap |
| 2026-12-11 04:17:23 | J0108 | LABEL-EDIT | LABEL-EDIT: absorb small line growth inside the beat's own pause instead of a global time insert when root/audio locks are held (edited in place: no) |
| 2026-12-11 04:23:16 | J0109 | OBSERVE | OBSERVE: full-range frames -> JSON-first + flagged spans only (edited in place) |
| 2026-12-11 04:28:22 | J0112 | REVIEW | REVIEW: prove local wt = pushed commit with git hash-object vs GitHub contents sha (no clone); gh.py truncates at 20k chars, so page commit files with per_page=1 |
| 2026-12-11 04:37:14 | J0069 | JSON-M | none: paused waiting for review; retime.py re-runs cleanly on a new live head (canonicalize non-canonical fragments first) |
| 2026-12-11 04:37:15 | J0107 | AUD-V | AUD-V: worktree = copy of pipeline/wt + state file, and drop pipeline/wt's untracked stale WAVs before commit (edited in EXE-J0107) |
| 2026-12-11 04:37:20 | J0114 | REVIEW | none: runtime restart drain killed reviewer |
| 2026-12-11 04:37:25 | J0069 | JSON-M | none: x |
| 2026-12-11 04:38:11 | J0098 | JSON-M | none: build steps fine; render wait handled by pause rule (P100) |
| 2026-12-11 04:40:50 | J0103 | TOOL | none: new failure class (audio start blocking Play); lesson goes to a live-player check step after review |
| 2026-12-11 04:43:42 | J0104 | JSON-M | none: paused on render queue; resume step in plans/jobs/pending/P091.md |
| 2026-12-11 04:46:03 | J0117 | REVIEW | none: review only |
| 2026-12-11 04:51:36 | J0120 | REVIEW | none: review |
| 2026-12-11 04:54:09 | J0122 | REVIEW | none: review |
| 2026-12-11 04:55:05 | J0115 | JSON-M | JSON-M: render-check only after a JSON audit (projection+overlap+key order) — added audit.py pattern; one 5-frame render sufficed |
| 2026-12-11 04:57:53 | J0087 | TOOL | none: tool job, no playbook (TOOL is legacy cat) |
| 2026-12-11 04:58:11 | J0123 | TOOL | none: tooling review |
| 2026-12-11 05:01:26 | J0118 | JSON-M | JSON-M: check what a 'partial' step of an apply script actually changes (read its docstring/compute keys) before scoping a job to it |
| 2026-12-11 05:02:02 | J0127 | TOOL | none: tooling review |
| 2026-12-11 05:05:31 | J0097 | JSON-M | none: player x/y tracks are ABSOLUTE box positions (not offsets) — worth adding to the JSON-M playbook |
| 2026-12-11 05:08:18 | J0129 | TOOL | TOOL: a partial pull must only mark the files it actually pulled as synced (else remote doc edits get reverted); test sync tools against an in-memory fake branch for the multi-writer cases |
| 2026-12-11 05:10:08 | J0130 | TOOL | none: tooling review |
| 2026-12-11 05:13:56 | J0116 | TOOL | Git Data API PATCH ref force:false = first-push-wins claims without git push; partial pulls must not mark unpulled files synced (J0129 caught it); integrate needs a branch cut from live head, sync doesn't move the merge base |
| 2026-12-11 05:14:07 | J0133 | REVIEW | none: REVIEW playbook should add 'moving prop bbox vs labels at loop extremes' (author checked ring clearance only) |
| 2026-12-11 05:14:33 | J0134 | REVIEW | none: reviewer finding for author — adding voices.ravi to a clip whose only take is 'previous' changes the mixed pick, so the clip asset must move with it (or the change is flagged) |
| 2026-12-11 05:16:14 | J0135 | REVIEW | none: tests matched claims; overlapping-start orphan risk in audio.js flagged as follow-up |
| 2026-12-11 05:18:00 | J0136 | REVIEW | none: fix matched J0134's recommendation; note gh.py get-file can't fetch >1 MB files (use git/blobs via gh.call) |
| 2026-12-11 05:18:42 | J0126 | TOOL | none: live.js tool fix; lesson for TOOL: when a clock runs off-rate, test with a mock clock on performance.now (VM headless audio runs slow, masks fast-clock bugs) |
| 2026-12-11 05:25:01 | J0137 | TOOL | COMMON: waits >2 min -> render_request.sh + job pause + end (edited in place) |
| 2026-12-11 05:25:55 | J0145 | REVIEW | none: brief's 1065 limit used hull rest 1062; sail tip at rest is 1067 but above label rows; future clearance checks should measure in label rows |
| 2026-12-11 05:27:15 | J0124 | REVIEW | REVIEW: add 'combined include load' check — load live root + every pending stretch fragment together before PASS (asset-id collision label-speed only showed when b036+b041 met) (edited in place) |
| 2026-12-11 05:27:23 | J0131 | REVIEW | REVIEW: sync onto live with a 2-parent merge commit + additive root includes when GitHub merge 409s on the root (syncmerge.py in J0131) (edited in place) |
| 2026-12-11 05:27:36 | J0119 | JSON-M | JSON-M: none → film/node clock conversion + moving-outline label check (edited in place) |
| 2026-12-11 05:27:43 | J0104 | JSON-M | none: resumed and fixed in J0119 |
| 2026-12-11 05:30:14 | J0168 | REVIEW | none: review followed VER-J0126 criteria; new concern filed in VER-J0138 as follow-up |
| 2026-12-11 05:31:36 | J0138 | TOOL | Async engine start must carry a generation and check it after every await; stopping before the awaits is not enough |
| 2026-12-11 05:31:52 | CND-3 | REVIEW | CONDENSED by CND-3 |
| 2026-12-11 05:31:59 | CND-4 | JSON-M | CONDENSED by CND-4 |
| 2026-12-11 05:32:13 | CND-5 | TOOL | CONDENSED by CND-5 |
| 2026-12-11 05:32:20 | J0167 | REVIEW | REVIEW: nodes under root film clock use film-local time (T-2.1333); check a frame at each first slate/edit boundary, not only mid-beat (edited in place) |
| 2026-12-11 05:33:47 | J0169 | CONDENSED | CONDENSED: count lessons from LESSONS.md by category and re-check effectiveness against what Hadi actually heard (J0087 was logged effective while Ravi-only played Hadi) (edited in place: no — CONDENSED.md step 2b already says so) |
| 2026-12-11 05:37:43 | J0125 | REVIEW | REVIEW: root-sync merge note → + re-read live inside the merge script and integrate at once; retime = remap all keys (word-onset anchors + absolute space keys), drop time_insert holds on opening-only clocks (edited in place) |
| 2026-12-11 05:49:22 | J0176 | REVIEW | REVIEW: none: diff is small and fully covered by scratch-branch tests; pure-function unit test of dedupe was the fast extra check |
| 2026-12-11 05:49:29 | J0175 | REVIEW | none: reusable checker saved at plans/jobs/J0132-p110/review_d/check.py (TREE [SHA]); slates under root clock must be film-local |
| 2026-12-11 05:50:54 | J0172 | TOOL | TOOL: test a ledger tool on a scratch branch with old vs new binary side by side — the old-tool run proves each test catches the bug (T3 exposed a 2nd bug: caller-side queued-row guess) |
| 2026-12-11 05:54:13 | J0173 | REVIEW | REVIEW: JSON still detector trusted alone → confirm flagged holds with frame diffs + check 1e9 layers for leaks; clock claims settled by a frame pair (edited in place) |
| 2026-12-11 05:56:31 | J0170 | JSON-M | none: label auto-layout (outward from ball centre, arrow-avoiding, checked over each label's visible window) lives in gen_b078.py; candidate for TOOL-3DLINE once verified |
| 2026-12-11 06:14:11 | J0182 | REVIEW | none: leak sweeps should include every slate/build boundary frame, not only mid-beat |
| 2026-12-11 06:20:33 | J0183 | REVIEW | none: fix matched J0182 diagnosis; FU = slate dissolve instead of card-fade+hard cut |
| 2026-12-11 06:21:52 | J0171 | JSON-M | JSON-M: audit step 5 → adds params.json grid-search against audit issue count + glass on its own canvas behind arrows (edited in place) |
| 2026-12-11 06:22:25 | J0132 | COMPOSITE | Nodes under root film clock are film-local (T-2.1333): generate slate times through the clock; a slate must outlast the next built stretch's bg fade-in; layers ending at 1e9 leak wherever a later stretch has a gap — end every stretch layer at its hand-over |
| 2026-12-11 06:23:08 | J0184 | REVIEW | REVIEW: measure label clearance as a pixel scan in the label's rows across all frames (hull+ring), and read the voice clip clock (film) before converting onsets |
| 2026-12-11 06:25:34 | J0191 | OBSERVE | none: check what the player actually resolves (applyVoiceMode simulation) before scoping a voice fix |
| 2026-12-11 06:27:25 | J0190 | JSON-M | JSON-M: moves must be >=30 phone px (~95 @720p) to read; highlight ring concentric with the path, drawn in step; build+review on branch while lock held, lock only for integrate |
| 2026-12-11 06:30:49 | CND-6 | REVIEW | CONDENSED by CND-6 |
| 2026-12-11 06:31:01 | J0193 | CONDENSED | CONDENSED: when a review FAIL leads to a fixed, merged change, count it effective (CND-3 counted J0133 no effect, J0134 effective — inconsistent); ledger titles need a job set --title (edited by hand) (edited in place: no — noted in CND-6) |
| 2026-12-11 06:32:22 | J0185 | COMPOSITE | Warm fast lane: frame number = scene time x30 (not film); match audit times to frames by one rendered pair first. Use sequential fades, not crossfades, when swapping two different-width text tags. |
| 2026-12-11 06:32:55 | J0186 | REVIEW | REVIEW: lessons += pipeline/wt may carry unpushed edits -> hash-object vs base+live, name overlaps so integrator 3-way merges; audio review method (own stems, joins vs p90, ebur128 on scaled 32-bit) (edited in place) |
| 2026-12-11 06:37:36 | J0195 | REVIEW | for a rebase rebuild compare github blob shas of both branches first; only differing files need structural review |
| 2026-12-11 06:39:42 | J0178 | AUD-M | music_fill DP can only see self-similarity; always measure the ending join (joins.py) — a clock shift of ~1 bar moved the ending entry to 62->69 (spectral 14.8 dB); fix by moving plan.ending start (63), never hand edits. Use cp -al copy of pipeline/wt + .sz_worktree.json instead of sz_job worktree (API blob download >6 min); strip local-only sfx/score-bed wavs before commit. /tmp tmpfs fills — render stems in the job folder. |
| 2026-12-11 06:40:24 | J0194 | REVIEW | REVIEW.md: onset by whisper/%-rise -> first frame >= gap floor+20 dB; signals on global film clock (edited in place) |
| 2026-12-11 06:52:27 | J0189 | COMPOSITE | JSON-M: step 5b 'warm' -> job wt always cold (~150 s/17 frames): batch frames once after audit is clean (edited in place) |
| 2026-12-11 06:58:41 | J0201 | REVIEW | none: delta review matched expected scope; structural JSON diff vs live suffices |
| 2026-12-11 07:00:35 | J0188 | JSON-P | JSON-M: signal 'at' assumed node clock → signals run on global film clock G (edited in place) |
| 2026-12-11 07:00:44 | J0179 | JSON-P | none: covered by J0188 lesson |
| 2026-12-11 07:08:57 | J0197 | REVIEW | REVIEW: check what a signal actually drives in the player (sphereDots scale = dot size, not radius) and measure the peak frame against its neighbour before PASS |
| 2026-12-11 07:09:11 | J0204 | REVIEW | REVIEW: job resume can't restart a REVIEW job (no --of) → start a new REVIEW --of <author job> to take the lock only for the merge (noted in place) |
| 2026-12-11 07:10:43 | J0174 | COMPOSITE | JSON-P: a pulse on a sphereDots ball needs amount ~0.5 (+glow on opacity) because scale drives dot size; check the peak frame against its neighbour |
| 2026-12-11 07:16:21 | J0207 | CONDENSED | CONDENSED: read the playbook passage before editing — authors already write lessons in place; merge, don't duplicate (edited in place) |
| 2026-12-11 07:19:11 | J0202 | OBSERVE | Build a per-leaf visibility timeline (time x opacity x clocks) from the resolved scene first: it lists never-ending layers and slate blinks in one pass; then render only boundary frames. When the fast lane is held >2 min, queue on the async runner (12 frames back in <2 min). |
| 2026-12-11 07:20:37 | J0205 | COMPOSITE | JSON-M: step 5b now says sync player files into job wt for warm frames (else cold capture killed at 120 s) and land chips after a turning move (edited in place) |
| 2026-12-11 07:25:10 | J0200 | REVIEW | REVIEW: job-branch that conflicts with live → rebuild the stretch with its generator on a fresh branch from live (sz_job branch …-r) instead of hand-merging; cold capture in job wt can hang — copy pipeline/wt so the warm server is used (heavy lane, ~30 s for 15 frames) |
| 2026-12-11 07:25:58 | J0187 | REVIEW | REVIEW: added shaft-vs-label pass + continued-label rule + mergestretch/wtpull (edited in place) |
| 2026-12-11 07:26:07 | J0198 | REVIEW | REVIEW: same edit as J0187 (mergestretch for 409 syncs) |
| 2026-12-11 07:26:37 | J0208 | REVIEW | REVIEW: author's lateload let the file arrive before Play, so the restart-while-playing path was untested; add a delayed-arrival-mid-play case for any background/late path (rev_J0208_lateplay.py) |
| 2026-12-11 07:29:31 | J0199 | TOOL | TOOL: reproduce a live-check report by the input the checker actually used (keyboard/arrows); a closed <select> fires change on every arrow key, so never reset it to a placeholder; loaders need per-file stall/decode timeouts |
| 2026-12-11 07:34:59 | CND-8 | REVIEW | CONDENSED by CND-8 |
| 2026-12-11 07:35:08 | CND-8 | COMPOSITE | CONDENSED by CND-8 |
| 2026-12-11 07:35:18 | J0214 | CONDENSED | CONDENSED: builds filed as JSON-M condense with COMPOSITE; check STANDARDS for a missing rule before writing a playbook-only number (safe area was in no doc) |
| 2026-12-11 07:43:33 | J0215 | REVIEW | REVIEW: named-camera fixes - check coverage by pixels (left col / edges) not just x>0 math (x up to +5 px is hidden by CX zoom origin + wider art); render one mid-shrink frame of any print/inset riding a second camera; live branch may have moved (b001761) so integration must re-check the root cameras section merges cleanly |
| 2026-12-11 07:56:04 | J0218 | REVIEW | none: delta review by parsed-JSON diff + GitHub compare (ahead/behind) worked as designed |
| 2026-12-11 07:57:56 | J0206 | COMPOSITE | In-slot fast renders from a job wt time out while validators crowd the CPU; queue via render_request at once with <=14 frames (warm load ~56 s + frames must fit 120 s), and swap audio.js/live.js to wt's for the warm path, restoring before commit. For a vanishing-point payoff, aim the camera ~24 deg off the shared direction so the point lands in clear space, not behind the hub. |
| 2026-12-11 07:59:33 | J0203 | JSON-M | JSON-M: a shared drift camera with per-channel Catmull-Rom (offset turns) designed numerically kills stills in one render batch; slow push alone (~4 px/s) still reads frozen; J0173 still detector ignores cameras (use stills_cam.py) |
| 2026-12-11 08:00:07 | J0216 | REVIEW | Frame 7215 differs 19px/max2 between two renders of the SAME scene: compare against two baselines before calling a frame changed |
| 2026-12-11 08:01:51 | J0219 | REVIEW | REVIEW: for tooling branches, fetch the touched files at the reviewed sha AND at current live head; if live moved those files the forward merge needs checking before integrate |
| 2026-12-11 08:02:55 | J0217 | JSON-M | JSON-M: polylineSet lines need their own opacity track (edited in place) |
| 2026-12-11 08:03:21 | J0212 | TOOL | TOOL: no exec bits in commits/wt → bash x.sh; alive = pid + cmdline; 204 merge no-op → pre-check compare; no user systemd/crontab on VM |
| 2026-12-11 08:11:24 | J0220 | REVIEW | REVIEW: Noema-built stretches - check node times vs replaced slate (film-2.1333) and render first 2 s with slates dropped before anything else |
| 2026-12-11 08:11:51 | J0222 | REVIEW | REVIEW: safe_audit.py + anchor→ink gap table is the fast JSON-first label review; also check moved labels vs arrow shafts (tag-c-make still crossed) — none edited in place |
| 2026-12-11 08:13:12 | J0213 | JSON-M | JSON-M: safe area = ink bbox, top≥58 / sides≥64 / ≤624 in caption column 300-980 via safe_audit.py; leaders ignore x/y tracks; same label offset across fragment hard switches (edited in place) |
| 2026-12-11 08:14:06 | J0225 | REVIEW | REVIEW: pulse on an arrow with pivot tip scales only the head and dots scale dot size; gain must reach >=+40% to read at phone size (edited in place) |
| 2026-12-11 08:20:07 | J0221 | REVIEW | none: REVIEW.md already covers combined-state + cut-boundary frames; noted fast lane kills 20-frame calls under load (split to 10) |
| 2026-12-11 08:21:44 | J0228 | REVIEW | none: sync merge clean, same verdict as J0225 |
| 2026-12-11 08:25:08 | J0211 | REVIEW | REVIEW: space3d pulse gains + placer for label vs arrow/safe (edited in place) |
| 2026-12-11 08:26:35 | J0229 | REVIEW | Slate tool reviews: prove idempotence + live->tool byte equality + time-shift equality; copy only scene JSON (not assets) to scratch, /tmp is 512 MB |
| 2026-12-11 08:34:06 | J0227 | JSON-M | none: lesson for JSON-M (reviewer-suggested offsets must be re-audited — both follow-up offsets failed the safe/arrow audit) goes to CND-9 |
| 2026-12-11 08:34:51 | CND-9 | REVIEW | CONDENSED by CND-9 |
| 2026-12-11 08:34:57 | CND-9 | JSON-M | CONDENSED by CND-9 |
| 2026-12-11 08:35:20 | J0231 | CONDENSED | CONDENSED: most lessons arrive pre-written; condense checks cross-cutting docs (STANDARDS/COMPOSITE/DISPATCH) for the same rule |
| 2026-12-11 08:47:18 | J0235 | REVIEW | Re-applied tool on new base: verify tool cmp + byte-reproduce output on JSON-only /tmp copy + coverage; ~4 min |
| 2026-12-11 08:48:01 | J0233 | REVIEW | REVIEW: label-offset fixes proven by live-vs-after sorted pair diff of the same audit (edited in place) |
| 2026-12-11 08:49:17 | J0224 | JSON-M | Group opacity in the DOM player is a true layer composite: fade the INCOMING slate group over the outgoing one (identical plate) for a clean dissolve; derive windows from the JSON itself (no extra fields) so time_insert shifts stay consistent |
| 2026-12-11 09:01:03 | J0230 | REVIEW | REVIEW: placer lesson extended in place (generic placer, no merge during a time insert, warm 5 frames/call) |
| 2026-12-11 09:12:25 | J0243 | REVIEW | none: J0241 wt dirs are plain file copies, not git worktrees — reviewer can't confirm commit hash locally |
| 2026-12-11 09:13:52 | J0241 | JSON-M | A film-wide deletion is a root-only edit: drop includes, move units/motifs of removed beats to *_planned, regenerate music with no anchors |
| 2026-12-12 01:22 | N-258-R..N-283-R | W | Kill absent-primary ASSET/language rows; refill W/CODE redo rows only where computer primary voice+word-timing present, key by event not beat number, landed != finished until Ravi review |
