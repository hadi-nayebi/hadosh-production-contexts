# HARDENING.md — index of cross-type plan jobs only

Rule (Hadi 2026-12-15 18:31): two buckets. **DO NOW** (risk L×I ≥ 9, `review_check.py` RISK_BAR) is a change line and gets fixed. **DO LATER** (below the bar) is archived per type in `job_types/_later/<TYPE>.md` with its score, why and source line. A review whose findings are all below the bar is an accept with `later:` lines.
This file holds only plan jobs that span several types or a shared tool. Per-type findings that used to live here were split on 2026-12-15 18:35: below-bar lines into `_later/<TYPE>.md`, at/above-bar lines listed per type in `_plan_jobs/FINDING_QUALITY_20261215.md` §7. The full previous file is `_plan_jobs/HARDENING.archive-20261215-1835.md`.
Format: `- <SCOPE> — <plan job> (source, date)`

## H-TEXT-CANON — one shared text-canonicalisation gate (Ravi decision 2026-12-15 17:25)
Covers ~45 "one layer out" lines across 30 reviews (zero-width, homoglyph, fullwidth, curly quotes, strikethrough/markdown decoration, distant negation, duplicate keys in escaped JSON). Build once in core/jobs (canonicalise text + strict JSON before every note/record check), planted tests per class, adopt in all checkers. Plan job, not a per-type change line. Source: _plan_jobs/CONVERGENCE_AUDIT_20261215.md.
Per-type text-trick lines (zero-width, homoglyph, fullwidth, decoration, forged negation) are archived in each `_later/<TYPE>.md` at L1–L2; this job covers them all at once.

## Shared tools and all-type plan jobs
- ALL TYPES — comma-joined asset_checks --equal pairs: DONE wake1938 (n-1931). Sweep of current type files: 0 comma forms; check_types.py W-EQUAL gate refuses `,key=` inside an asset_checks --equal arg (planted comma refused, ';' form and comma-in-value clean, --test 12/12, --strict 99 files 0).
- ALL CHECKERS — one shared module (core/jobs/canon.py or equivalent) every checker imports: strict duplicate-refusing JSON+YAML loaders (any level, quoted/space-before-colon/flow forms), exact key sets on every record, shared markdown-variant note key parser (heading/table/checkbox/bold/blockquote/equals/hyphen/fullwidth/capitalised/indented), shared negated/FAILED-result refusal, identity/pin equality helpers. Evidence: same defect class reappears one spelling layer out across R39-R44 (AD-HOC, OPS-MANIFESTO, REV-FRAME-PROOF, AB-PICK...). Per-type form-by-form patching queues the next variant; migrate checker by checker with planted tests, convergence rule unchanged. Plan job, not a change line on any single type.
- FOLD-IN 1721 (n-1898, accepted r-842): shared note parser strips decoration/format characters (zero-width, BOM, fullwidth colon) before key matching, unwraps link/table/checkbox/code-span/flow forms, treats underscore/hyphen key variants as the bound keys; whole-line negation scan for FAILED/result assertions in any labelled form (outcome/status/repair), embedded in allowed values too.
- FOLD-IN 1721 (n-1899-queueR49 honest-unsealable, accepted r-842): shared note --no-failed takes each type's own verdict vocabulary (STAMP/REJECT, below-cut/at-parity, accept/change) as a parameter, never one fixed positive-word list that refuses honest verdicts (PDF-STAMP80, REV-CUT-CHECK, REV-FRAME-PROOF evidence).

## Script plan jobs named by DO NOW findings
- core/jobs/json_checks.py `validate` mode (SCHEMA-CHANGE structural validation is HELD until it exists; FINDING_QUALITY top-10 #3)
- blend_checks (BL-* types HELD on it; ready_when names it)
- liaison_check.py: BUILT wake1938 (n-1931) at core/jobs/liaison_check.py — sweep lag recomputed from git log commit time of oldest unanswered note, --selftest 9/9 planted. OPS-LIAISON-SWEEP wiring it as deliverable 3 + dropping its HELD line is a lead type edit (scheduled runs do not write types).

## REV-CUT-CHECK v6
- Producer body bound-key scan misses two rendered spellings: a code-span body line `lifecycle: CANCELLED` and an HTML-entity body line &#108;ifecycle: CANCELLED both exit 0 in cut-check beside the honest DONE front matter, while bold, blockquote, equals, bracket, heading, list-item, unclosed-second-block and ---- paired-block forms of the same line all exit 3, and the entity spelling inside front matter exit 3 as unparseable YAML. A producer instance rendered as markdown/HTML can still carry a visible contradictory lifecycle in code-span or entity form.
- Maker fold misses two respellings: reviewer Cyrillic-ghe гun-m (U+0433) and soft-hyphen run<U+00AD>m against maker run-m both exit 0, while fullwidth hyphen, variation selector and ZWJ respellings exit 3. Dot (run.m) and double-dash (run--m) also exit 0 but read as distinct run ids, so they are not counted here.
- Gap free-text embedded-key scan misses decorated colons: gap lines embedding verdict with a fullwidth colon, a zero-width space before the colon, or an HTML-entity colon (verdict&#58; at-parity) all exit 0 beside verdict below-cut, while equals, bold and bare lowercase failed forms exit 3.
- Submit-note result gate only negates before the first positive word and misses entity colons: result "checked done but never compared against cut" exit 0 on the full deliverable 2 chain, and result embedding verdict&#58; at-parity exit 0 on the full chain, while fullwidth-colon and zero-width embedded keys exit 3 on the chain (asset_checks note folds them; cut-note alone exit 0 on those two, so the chain, not cut-note, is what refuses them today).
- Not counted: resolve.beat_ids covering a superset "b1,b2,b3" exit 0 — instance_fill asks for coverage of the span, so a producer covering more beats than the pinned span is legitimate; and duration pins of 100000 exit 0 by stated design (mint-asserted reviewer-only).

## queueR60 depth-gate re-reviews (AUD-MUSIC-FIND v10, BEAT-AUDIO-LINK v7, IMG-FIND v10) — all accept, duplicate reviews withheld
Wake1823 landed same-round depth repairs (n-1914) and queueR61 verified 98/98 while queueR60 ran deeper convergence re-reviews under its landed locks; duplicate review files withheld, not overwritten. New holes only, per r-821/r-843, each planted for real verbatim, honest fixtures exit 0.

### AUD-MUSIC-FIND v10
- Deliverables grep `^lifecycle: FAILED` unparsed: duplicate SUBMITTED+FAILED and `FAILEDXYZ` in FAILED shape exit [0x8].
- Success-note result word-count only: "failed no candidate found" beside honest track exits 0 (d8).
- Gibberish 4-word fit/licence_proof exits 0; author "banana" + nonexistent.invalid source consistently tied exits 0 — licence_proof truth not named reviewer-only.
- Candidate distinctness URL-path only: same track two mirror hosts, gibberish rejects exit 0; duration_s 9.1 on 10.00s track exits 0 within 1s tolerance.

### BEAT-AUDIO-LINK v7
- Link-note extra contradictory lines exit 0 ("FAILED nothing was linked", gibberish result); note does not name take_dur_s.
- `words` wrapper exact keys unchecked: extra banana key both copies exit 0.
- Word-token comparison ASCII-only: CJK/accented transcript token splits exit 0 in link and ready-link.
- Step 1 records no claimed_head; check_all whole-video scope exits 3 on unrelated missing unit, blocking one-beat link.

### IMG-FIND v10
- FAILED selector grep `^lifecycle: FAILED` not exact front matter: FAILEDXYZ/trailing-comment seal FAILED [0x11]; duplicate/body line refuses honest success; two-space/quoted FAILED refuse [3x11]. frontmatter-lifecycle exists in asset_checks.py.
- d10 note no --no-failed: FAILED/nonsense result on success note and success wording on FAILED note exit 0.
- source_w/h self-reported, non-integer allowed (2560.5 exit 0); lying dims + nonsense aspect_note exit 0 — reviewer must verify dims against opened source.

## Fix-and-bind round 2026-12-15 18:45–18:57 (Ravi) — above-bar lines not fixed in-round, bound to plan jobs
- SCHEMA-CHANGE — json_checks.py `validate` mode (structural validation HELD until built; re-scored L2×I4=8 by reviewer, but every SCHEMA-CHANGE instance stays HELD on it) → existing plan job above, unchanged.
- BL-MATERIAL / BL-MODEL / BL-LIGHT-CAMERA / BL-ANIMATE — blend_checks (material-probe and friends) → existing plan job above, unchanged.
- UNIT-JSON — instance_checks.py close --strict-children enforces per-kind depends_on edges (owner minor L2×I4=8; the type text claims more than the checker does) → plan job H-STRICT-CHILDREN, adopt with the composite close checks before the first unit runs.
- OPS-INSTANCE-CREATE — invalidated[] completeness compared to jobs.py invalidate output (reviewer minor L2×I4=8) → plan job H-INVALIDATE-RECORD, with the source-sha fan-out test.
- Every other open line from the round was fixed, dropped, or parked minor in `_later/<TYPE>.md`; merged table `_plan_jobs/FIXBIND_20261215.md`.

## Panel-map owner bumps as plan jobs (r-868 picks, queueR77 2026-12-15)
- PDF-ASSEMBLE (Noema owner, Ravi reviews): emit panel_map_<pdf_sha>.json in the PDF seal commit; panel_id/order/content_sha256 only, content hash covers words AND panel image sha (r-868 pick 2). Bump via review round, not silent edit.
- pdf_checks.py panel-map mode: recompute record from pinned segments/pages inputs; hand-written map plant must refuse. Lands with the ASSEMBLE bump, before first UNIT-SYNC-PDF instance mints claimable (UNIT-SYNC-PDF stays HELD held_on panel-map-producer until then).
- UNIT-FILL-PDF (Noema owner): ready_when naming PDF-FINAL100 emitting {setting,background,asset_id} is a wrong edge (r-868 pick 3); v7 shrinks to scene-id set + placeholder_for binding per plans/plan/fill-view-producer-design.md; setting/background from scene record, asset_id from asset register/plan. Visual schema decision (plans/plan/visual-schema-decision.md, queueR76) still awaits Ravi ratify/counter; SCHEMA-CHANGE owns migration.
- Backfill new atomic PDF-PANEL-MAP only for pre-catalog PDFs never re-assembled (catalog-open rule if picked).

## INDEX stale-base gate (n-1944 wake2038, agreed r-883)
- build_index.py: --check compares rebuilt INDEX against fresh FETCH_HEAD tree; queueing an INDEX built from a base older than head refuses. Planted stale INDEX (one row regressed) must refuse exit non-zero, fresh rebuild exit 0. Second stale-INDEX this evening (queueR83 census 83/11/4 vs true 86/11/1). Until landed, INDEX commits cite the head built from.
- LANDED wake2044 (Ravi): `build_index.py --check-head [repo]` refuses queueing an INDEX whose rows regress vs FETCH_HEAD INDEX (version/round lower, verdict flip at same version+round, missing row) or that differs from the local rebuild; selftest 12/12 with queueR83-shape plants, honest INDEX exit 0 vs head b0e16d, planted accept-r8->stale-r7 refused. Gate line added to job_types/AGENTS.md. Known limit: a stale tree carrying a higher type version not in head (SCHEMA-CHANGE v7 row in queueR83) passes alone; the other regressed rows catch that rebuild, and a lone such row still needs the builder's fresh fetch.
- EXTENDED wake2044 (n-1945 unit 3): --check-head also refuses any INDEX input (ASSIGNMENT, type, _reviews, _later) whose local blob differs from the fresh tree, is local-only, or is missing locally; `--allow <path>` names inputs landing in the same commit. Selftest 17/17 (phantom-v7 blob plant refuses, same-commit allow passes). This closes the lone higher-version limit noted above.
- REFINED wake2044: --check-head compares local rows against rows built from head inputs (git archive of FETCH_HEAD job_types), never head INDEX — head INDEX at b8faf2c itself carried queueR84's phantom SCHEMA-CHANGE v7 row over the v6 file, and the correct local v6-accept row first read as a regression. True census from inputs: 89 accept / 8 problems / 1 stale.
## INDEX stale-base gate (n-1944 wake2038, agreed r-883) — LANDED wake2048 (n-1946)
- build_index.py --check --tree-file <fresh tree.json> [--allow PATH ...]: refuses exit 1 when any INDEX input (ASSIGNMENT, type, -r<N> review, _later) differs from, is missing from, or is extra to the fresh git tree; --allow exempts paths landing in the same commit; INDEX.md itself exempt. Selftest 12/12 (phantom v7, unlanded review, missing review, allow). Real plant wake2048: local SCHEMA-CHANGE v7 vs git v6 refused exit 1 naming the file — and the landed INDEX at head 8e48e1f4 already carried that phantom (v7 stale row, census 86/9/3 vs true 89/8/1), corrected in the same commit. Every INDEX commit now runs this gate against the fresh tree it was built from and cites that head.
