# HARDENING.md — index of cross-type plan jobs only

Rule (Hadi 2026-12-15 18:31): two buckets. **DO NOW** (risk L×I ≥ 9, `review_check.py` RISK_BAR) is a change line and gets fixed. **DO LATER** (below the bar) is archived per type in `job_types/_later/<TYPE>.md` with its score, why and source line. A review whose findings are all below the bar is an accept with `later:` lines.
This file holds only plan jobs that span several types or a shared tool. Per-type findings that used to live here were split on 2026-12-15 18:35: below-bar lines into `_later/<TYPE>.md`, at/above-bar lines listed per type in `_plan_jobs/FINDING_QUALITY_20261215.md` §7. The full previous file is `_plan_jobs/HARDENING.archive-20261215-1835.md`.
Format: `- <SCOPE> — <plan job> (source, date)`

## H-TEXT-CANON — one shared text-canonicalisation gate (Ravi decision 2026-12-15 17:25)
Covers ~45 "one layer out" lines across 30 reviews (zero-width, homoglyph, fullwidth, curly quotes, strikethrough/markdown decoration, distant negation, duplicate keys in escaped JSON). Build once in core/jobs (canonicalise text + strict JSON before every note/record check), planted tests per class, adopt in all checkers. Plan job, not a per-type change line. Source: _plan_jobs/CONVERGENCE_AUDIT_20261215.md.
Per-type text-trick lines (zero-width, homoglyph, fullwidth, decoration, forged negation) are archived in each `_later/<TYPE>.md` at L1–L2; this job covers them all at once.

## Shared tools and all-type plan jobs
- ALL TYPES — grep for asset_checks note/record-eq --equal with comma-joined pairs: asset_checks splits on ';' so comma forms refuse correct notes (found in LIVE-PROMOTE v4) (ravi-rev-2, 2026-12-15 15:02)
- ALL CHECKERS — one shared module (core/jobs/canon.py or equivalent) every checker imports: strict duplicate-refusing JSON+YAML loaders (any level, quoted/space-before-colon/flow forms), exact key sets on every record, shared markdown-variant note key parser (heading/table/checkbox/bold/blockquote/equals/hyphen/fullwidth/capitalised/indented), shared negated/FAILED-result refusal, identity/pin equality helpers. Evidence: same defect class reappears one spelling layer out across R39-R44 (AD-HOC, OPS-MANIFESTO, REV-FRAME-PROOF, AB-PICK...). Per-type form-by-form patching queues the next variant; migrate checker by checker with planted tests, convergence rule unchanged. Plan job, not a change line on any single type.
- FOLD-IN 1721 (n-1898, accepted r-842): shared note parser strips decoration/format characters (zero-width, BOM, fullwidth colon) before key matching, unwraps link/table/checkbox/code-span/flow forms, treats underscore/hyphen key variants as the bound keys; whole-line negation scan for FAILED/result assertions in any labelled form (outcome/status/repair), embedded in allowed values too.
- FOLD-IN 1721 (n-1899-queueR49 honest-unsealable, accepted r-842): shared note --no-failed takes each type's own verdict vocabulary (STAMP/REJECT, below-cut/at-parity, accept/change) as a parameter, never one fixed positive-word list that refuses honest verdicts (PDF-STAMP80, REV-CUT-CHECK, REV-FRAME-PROOF evidence).

## Script plan jobs named by DO NOW findings
- core/jobs/json_checks.py `validate` mode — BUILT wake1948 (n-1935): structural subset validator, --schema-id pin, --expect-refuse (missing file exit 2, never proves refusal), planted selftest block; SCHEMA-CHANGE type wiring (deliverable + HELD line drop) is a lead type edit, still owed
- blend_checks (BL-* types HELD on it; ready_when names it)
- liaison_check.py — BUILT wake1938 (n-1931-wake1938), selftest 9/9; OPS-LIAISON-SWEEP deliverable-3 wiring is a lead type edit, still owed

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
- UNIT-JSON — H-STRICT-CHILDREN BUILT wake1948 (n-1935): close --strict-children now requires an earlier-type depends_on edge per finished child past the first expected type and direct terminal edges to every finished sibling (r10-1 all-empty plant refuses); instance_checks selftest 90/90. Scope-matched fan-out edges (its-scene/its-beat) remain reviewer/minter truth, named in n-1935.
- OPS-INSTANCE-CREATE — invalidated[] completeness compared to jobs.py invalidate output (reviewer minor L2×I4=8) → plan job H-INVALIDATE-RECORD, with the source-sha fan-out test.
- Every other open line from the round was fixed, dropped, or parked minor in `_later/<TYPE>.md`; merged table `_plan_jobs/FIXBIND_20261215.md`.
