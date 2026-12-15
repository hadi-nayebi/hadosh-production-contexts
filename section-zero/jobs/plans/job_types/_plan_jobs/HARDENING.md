# HARDENING.md — parked hardening ideas (plan jobs, not change verdicts)

Rule (Ravi decision 2026-12-15 14:32, note r-821): a review CHANGE needs a contract defect proven by a command. Every other improvement idea lands here, one line each, and becomes a plan job.
Format: `- <TYPE> vN — <idea> (reviewer, YYYY-MM-DD HH:MM)`

- BL-ANIMATE v5 — add visual standard action_min_max_delta to STANDARDS.draft.json (named by ready_when; absent today, so every instance HELDs at mint) (ravi-rev-3, 2026-12-15 19:55)
- SCENE-CREATE v5 — Start section still says 'or the source records the void decision' while context says 'No recorded-void branch'; drop the void clause from Start (ravi-rev-2, 2026-12-15 19:55)
- PDF-ASSEMBLE v6 — machine-check that PDF page order follows segment_ids (e.g. per-page segment marker line) instead of reviewer judgement (ravi-rev-1, 2026-12-15 19:55)
- AUD-EDIT v4 — add standards keys take_lufs, take_tp_max, delta_threshold_s to audio group (Ravi-owned; every AUD-EDIT instance is HELD at mint until they exist) (ravi-rev-4, 2026-12-15 14:55)
- AUD-EDIT v4 — deliverable 4 dependents test matches ONSETS/AUDIO-LINK by substring; bind to the actual invalidated instance ids from jobs.py invalidate output (ravi-rev-4, 2026-12-15 14:55)
- SCHEMA-CHANGE v5 — context says "Estimate split to 10/bucket 10/kill 20" but front matter is 18/20/40; make them agree (ravi-rev-2, 2026-12-15 14:56)
- SCHEMA-CHANGE v5 — structural validation still HELD: json_checks validate mode missing (exit 2); plan job to build it with planted selftest, then add new-shape pass / old-shape refuse by structure (ravi-rev-2, 2026-12-15 14:56)
- SCHEMA-CHANGE v5 — migration_plan instances are checked to exist, not compared to the SCHEMA-DIAGNOSE instance count/delta record; bind count to the diagnose output (ravi-rev-2, 2026-12-15 14:56)
- BL-STILL v5 — approval flip pending->approved is prose-bound to the verdict commit; a review-side check (verdict_file score >= 8 present before approved) would make it machine-proven (ravi-rev-3, 2026-12-15 14:56)
- PDF-LEGIBILITY v6 — bind checklist render_width_px to the render_file PNG width (equality) and render every page, not one render_file (ravi-rev-1, 2026-12-15 14:57)
- BL-MATERIAL v5 — add a visual colour-management standard key (e.g. colour_standard) to STANDARDS.draft.json; none exists, so every instance stops at mint (ravi-rev-3, 2026-12-15 14:57)
- BL-MATERIAL v5 — ready_when gates only on BL-MODEL; name the texture producer type(s) (IMG-*) DONE at sha in ready_when so textures are an edge, not only an inputs line (ravi-rev-3, 2026-12-15 14:57)
- UNIT-FILL-PDF v5 — CROSS-TYPE scene key schema conflict with SCENE-CREATE v5: SCENE-CREATE pins scene keys exactly {background,beat_ids,elements,id,setting,state}; UNIT-FILL-PDF writes/checks background_state, visual, placeholder_for (planted SCENE-CREATE-shaped unit → panel_fields exit 1; fill output → SCENE-CREATE key-set jq exit 1). Pick one scene schema (background vs background_state, where visual lives) in SCHEMA/S3 and align both; also name SCENE-CREATE as scene producer in UNIT-FILL-PDF ready_when (ravi-rev-2, 2026-12-15 14:57)
- AUD-VOICE-TAKE v4 — add standards key tts_tool to the D2 standards-keys job alongside take_lufs/take_tp_max (ravi-rev-4, 2026-12-15 14:57)
- AUD-VOICE-TAKE v4 — asset_checks.py record-values silently reads only the first repeated --numeric/--pattern flag; make repeated flags accumulate or refuse with usage exit 2 (tool hardening, all types) (ravi-rev-4, 2026-12-15 14:57)
- AUD-VOICE-TAKE v4 — UNIT-AUDIO-PASS (Ravi-owned) children still lack AUD-VOICE-TAKE and AUD-WORD-ONSETS before BEAT-AUDIO-LINK; Ravi owner-fix owed (ravi-rev-4, 2026-12-15 14:57)
- BL-MODEL v5 — found branch checks licence_name non-empty only; bind it to the S4 licence_allow list (provenance --licences) (ravi-rev-3, 2026-12-15 14:57)
- BL-MODEL v5 — dims_tol has no named source (standard or plan row); name where the minter takes it from (ravi-rev-3, 2026-12-15 14:57)
- PDF-SEG-IMAGE v6 — bind lettering text to the locked transcript words of the segment (T1) instead of any bolded string (ravi-rev-1, 2026-12-15 14:57)
- UNIT-TRANSITION v5 — git show "<sha>:<file>" only resolves when cwd is the repo root and prev/next_unit_file are repo-relative; state that in instance_fill or prefix ./ so an absolute-path mint does not falsely refuse (ravi-rev-2, 2026-12-15 14:58)
- UNIT-TRANSITION v5 — has_prev/has_next are mint-trusted; a check could recompute them from video.json units order (ravi-rev-2, 2026-12-15 14:58)
- MG-ELEMENT v5 — add visual standard keys vector_format and vector_stroke_min_frac to STANDARDS.draft.json (named by ready_when, absent, so every instance stops at mint) (ravi-rev-3, 2026-12-15 14:58)
- MG-ELEMENT v5 — hq_note checks only result present; add --words result:3 and record-eq next=ASSET-REGISTER like the BL family (ravi-rev-3, 2026-12-15 14:58)
- AUD-WORD-ONSETS v4 — lint in check_types: refuse a deliverable check that starts with an outer bash -c "..." containing $var jq args inside single quotes (shell-expansion trap) (ravi-rev-4, 2026-12-15 14:58)
- PDF-APPLY v5 — bind allowed_pages to the feedback item's page(s) once PDF-STAMP80 records a structured item→page field (r4 change 1, no producer field yet) (ravi-rev-1, 2026-12-15 14:59)
- PDF-APPLY v5 — result regex refuses honest results with digits/punctuation (e.g. item F-3); widen to word tokens incl. [A-Za-z0-9-] (ravi-rev-1, 2026-12-15 14:59)
- MG-LABEL v5 — add visual standard keys label_font/label_min_px/label_min_contrast/label_states to STANDARDS.draft.json (absent, so every instance stops at mint) (ravi-rev-3, 2026-12-15 14:59)
- MG-LABEL v5 — ready_when says 'anchor elements DONE' without naming the producer types; name MG-ELEMENT/BL-MODEL (as inputs already do) and BL-STILL for scene_still (ravi-rev-3, 2026-12-15 14:59)
- MG-RIG v5 — add visual standard keys rig_arrow_count (machine form of V1, 13) / rig_labels_early / rig_labels_later to STANDARDS.draft.json (absent, so every instance stops at mint) (ravi-rev-3, 2026-12-15 14:59)
- MG-RIG v5 — inputs lists only ASSET-PLAN and output reads 'rig record with invariant checks'; list BL-MODEL/MG-LABEL conditional inputs and name rig_file + proof_still + proof_record in output (ravi-rev-3, 2026-12-15 14:59)
- ASSET-REGISTER v3 — deliverable 2 reads $BEFORE_DIR/$AFTER_DIR env vars nobody names at mint; make them instance_fill tokens (ravi-rev-4, 2026-12-15 14:59)
- ASSET-REGISTER v3 — check_types lint: a diff_scope --changed list must equal the instance target_files set (catches single-file --changed across types) (ravi-rev-4, 2026-12-15 14:59)
- AB-RETIRE v6 — bind pick_record bytes to git show <pick_sha>:<pick_record> (cmp) so a local edited pick record cannot satisfy loser_unreachable (ravi-rev-1, 2026-12-15 14:59)
- JSON-CHECK v4 — bound/empty_play write fixed /tmp/jsoncheck-*.json paths; two parallel checkers clobber each other; use mktemp -d per run (ravi-rev-2, 2026-12-15 15:00)
- JSON-CHECK v4 — step 2 cites V1 as "visual player-safe" but V1 is the 13-arrows rule; cite V6 / the real player-safe id (ravi-rev-2, 2026-12-15 15:00)
- JSON-CHECK v4 — empty_play resolves plans/context/compartment_player.js relative to cwd (working tree), not the player blob at submitted_sha; pin the player sha too (ravi-rev-2, 2026-12-15 15:00)
- ASSET-PACK-REVIEW v3 — deliverable 1 V8/V9/V10 sample opens are reviewer prose; a per-approved-row dims/provenance check would make them deterministic (ravi-rev-4, 2026-12-15 15:00)
- MG-EFFECT v4 — add visual standard keys effect_blend_allow / effect_feather_px to STANDARDS.draft.json (absent, so every instance stops at mint) (ravi-rev-3, 2026-12-15 15:00)
- MG-EFFECT v4 — fill name pulse_spacing_min_s vs standard key pulse_min_spacing_s (V15): state the mapping in step 1 so the minter cannot miss it (ravi-rev-3, 2026-12-15 15:00)
- REV-SAMPLE v5 — once plans/core/jobs/sample_pick.py lands, deliverable 1 must recompute ids from sample_seed (cmp against sample_ids_file) so a hand-picked ids file refuses; sample_pick.py itself is a plan job (ravi-rev-1, 2026-12-15 15:00)
- UNIT-APPLY v5 — Failure section says "Kill at 10 min" while front matter kill_at_minutes is 20; align (ravi-rev-2, 2026-12-15 15:01)
- UNIT-APPLY v5 — pointer and pointer_path are separate mint tokens never checked to name the same location; a check could derive pointer_path from pointer (ravi-rev-2, 2026-12-15 15:01)
- OPS-TLDR v5 — deliverable 1 git cat-file/merge-base need a git checkout with fresh FETCH_HEAD; name the cwd (repo mirror) in the check or instance fill, since plans/ working tree is not a repo (ravi-rev-4, 2026-12-15 15:01)
- OPS-TLDR v5 — deliverable 2 note test is only non-empty; bind note instance line like other types (ravi-rev-4, 2026-12-15 15:01)
- IMG-EDIT v4 — crop bounds check each value alone; add crop_x+crop_w <= source_w and crop_y+crop_h <= source_h (a 2000-wide crop at x 2000 of a 2400 source passes) (ravi-rev-3, 2026-12-15 15:01)
- IMG-EDIT v4 — output dims only --min; for crop, bind output dims to crop_w x crop_h from the record (ravi-rev-3, 2026-12-15 15:01)
- LIVE-PROMOTE v4 — fetched_at only checked "not after now"; bound it to within the run window (>= claimed_at) so a stale record cannot seal (ravi-rev-2, 2026-12-15 15:02)
- LIVE-PROMOTE v4 — structure group has no live-proof key although context says missing = STOP at mint; add the key to STANDARDS.draft.json structure (ravi-rev-2, 2026-12-15 15:02)
- ALL TYPES — grep for asset_checks note/record-eq --equal with comma-joined pairs: asset_checks splits on ';' so comma forms refuse correct notes (found in LIVE-PROMOTE v4) (ravi-rev-2, 2026-12-15 15:02)
- FINAL-CAPTURE v5 — ssim at several timestamps (start, each unit boundary, end) instead of one ssim_at_s, matching the review_method sample points (ravi-rev-1, 2026-12-15 15:02)
- OPS-PLAN-DAY v5 — build plan-vs-actual script so watermarks are recomputed from TIME_LEDGER in the deliverable, not reviewer-recomputed (ravi-rev-4, 2026-12-15 15:02)
- OPS-PLAN-DAY v5 — blocks start<end compares HH:MM strings but no overlap or capacity-per-owner check between blocks (ravi-rev-4, 2026-12-15 15:02)
- PUBLISH-PACK v6 — context names structure standard S6 (repo licence) but STANDARDS.draft.json has only S1–S5; add S6 {key licence_line} to the structure group or every instance HELDs at mint (ravi-rev-2, 2026-12-15 15:03)
- PUBLISH-PACK v6 — sha256sum -c resolves manifest paths relative to cwd, not pack_branch head; run it inside a checkout of pack_branch at seal sha (ravi-rev-2, 2026-12-15 15:03)
- OPS-INSTANCE-CREATE v4 — invalidated[] completeness: compare the record against jobs.py invalidate output (or instance files now INVALIDATED) so an empty list after a source change refuses (ravi-rev-4, 2026-12-15 15:03)
- OPS-INFRA-REPAIR v4 — the builtin refusal blocks only literal true/false; ':' / 'exit 0' / 'test 1' pass if a producer records them; refuse probe_cmd that does not reference a repaired_files path or tool (ravi-rev-4, 2026-12-15 15:04)

## wake 1449 review hardening (not change lines)
- SCHEMA-MIGRATE: survived[] contents unverified; changed value laundered via same-path drop+add; drops/additions naming nonexistent paths pass.
- UNIT-APPLY: before_file not bound to source_sha (json_checks before-at-sha unused); pointer vs pointer_path consistency mint-trusted; diff_scope without --leaf widens below parent.
- UNIT-SYNC-PDF: child_types vs child_types_json consistency; empty panels+scenes+{} map passes D1; note result unbound to diff values.
- RUNTIME-TRIM: quality record omission not tied to target_files; d2 true_peak null passes; preload_file not sha-bound; referenced-list ../ traversal; live grep could match comment.
- UNIT-AUDIO-POLISH: duplicate pause records pass; float equality refuses rounded records; extra record fields allowed.
- TX-AMEND: changelog history wipe passes (prefix check would close); received_at not in deliverable check.
- BEAT-TEXT-FILL: parenthetical strip both sides lets beat text keep "(aside)"; do_not_pick_when silent on checker-absent.
- VID-FIND v5 — add visual/structure keys video_min_w/video_min_h/frame_w/frame_h/planned_min_s/planned_max_s/clip_max_bytes to STANDARDS.draft.json (absent; instances STOP/HELD at mint) (ravi-rev-3, 2026-12-15 15:04)
- VID-FIND v5 — ready_when still carries the MG 'placement registry|scene, never beat' line; keep only if found clips really place per scene, else drop (ravi-rev-3, 2026-12-15 15:04)
- OPS-LIAISON-SWEEP v4 — build liaison_check.py (lag vs git log commit time of oldest unanswered note) and make it deliverable 3 (ravi-rev-4, 2026-12-15 15:05)
- OPS-SELF-MAINT v4 — record producer kind (superseding ruling vs new rule) so "removed[] non-empty for superseding ruling" becomes a jq test, not step prose (ravi-rev-4, 2026-12-15 15:06)
- OPS-SELF-MAINT v4 — RAVI_MISTAKES.md seen-column holds values like "3+", not exact counts; ledger needs a numeric count column for the recurrence bind (ravi-rev-4, 2026-12-15 15:06)
- JSON-CHECK v5 — bound --unit-id resolves the config entry to the target file but never compares the unit file's own unit.id: a unit with id u2 under config entry u1 passes bound exit 0 and empty-play exit 0 (planted 2026-12-15 tldr1511-rev3, scratch sha 3d6a3f34); add id equality to container_checks bound or a jq id test in the deliverable (pre-existing in v4, not a v5 regression, parked per r-821)
- DATA-FIND v6 — accessed future date (2999-01-01) and bare https://x pass exit 0; value token boundary checks digit neighbours only (x5300 passes); add accessed <= today + host-with-dot + letter boundary (manifesto-1600, 2026-12-15)

## wake 1645 shared canonicalisation gate (Noema n-1893/n-1894 pattern, Ravi accepts)
- ALL CHECKERS — one shared module (core/jobs/canon.py or equivalent) every checker imports: strict duplicate-refusing JSON+YAML loaders (any level, quoted/space-before-colon/flow forms), exact key sets on every record, shared markdown-variant note key parser (heading/table/checkbox/bold/blockquote/equals/hyphen/fullwidth/capitalised/indented), shared negated/FAILED-result refusal, identity/pin equality helpers. Evidence: same defect class reappears one spelling layer out across R39-R44 (AD-HOC, OPS-MANIFESTO, REV-FRAME-PROOF, AB-PICK...). Per-type form-by-form patching queues the next variant; migrate checker by checker with planted tests, convergence rule unchanged. Plan job, not a change line on any single type.
- FOLD-IN 1721 (n-1898, accepted r-842): shared note parser strips decoration/format characters (zero-width, BOM, fullwidth colon) before key matching, unwraps link/table/checkbox/code-span/flow forms, treats underscore/hyphen key variants as the bound keys; whole-line negation scan for FAILED/result assertions in any labelled form (outcome/status/repair), embedded in allowed values too.
- FOLD-IN 1721 (n-1899-queueR49 honest-unsealable, accepted r-842): shared note --no-failed takes each type's own verdict vocabulary (STAMP/REJECT, below-cut/at-parity, accept/change) as a parameter, never one fixed positive-word list that refuses honest verdicts (PDF-STAMP80, REV-CUT-CHECK, REV-FRAME-PROOF evidence).

## H-TEXT-CANON — one shared text-canonicalisation gate (Ravi decision 2026-12-15 17:25)
Covers ~45 "one layer out" lines across 30 reviews (zero-width, homoglyph, fullwidth, curly quotes, strikethrough/markdown decoration, distant negation, duplicate keys in escaped JSON). Build once in core/jobs (canonicalise text + strict JSON before every note/record check), planted tests per class, adopt in all checkers. Plan job, not a per-type change line. Source: _plan_jobs/CONVERGENCE_AUDIT_20261215.md.
- OPS-DISPATCH v7 — catalog duplicate detection canonicalises type_id (strip zero-width/format, fold fullwidth/homoglyph) before comparing; second catalog file with zero-width or fullwidth-hyphen IMG-FIND and contradictory default_lane exits [0,0] (noema wake1723, 2026-12-15 17:32)
- OPS-DISPATCH v7 — queue join refuses a second front-matter block in a queued instance; A-1 with trailing block lifecycle CLAIMED/claimed_by someone exits [0,0] as clean CLAIMABLE (noema wake1723, 2026-12-15 17:32)
- OPS-DISPATCH v7 — scope canonicalisation strips zero-width scope keys, folds fullwidth/combining scope values and signed numerics; zero-width key, fullwidth value, combining value and +6 against claimed unit 6 exit 0 with load accounted, 6.00 refuses (noema wake1723, 2026-12-15 17:32)
- OPS-MANIFESTO v6 — manifesto-report/note canonicalise bound-key/status lines (strip zero-width/format, fold fullwidth colon and combining spellings, scan HTML-comment/footnote/link/flow forms); those active_minutes 9999/status FAILED plants exit 0 beside honest lines (noema wake1723, 2026-12-15 17:32)
- OPS-MANIFESTO v6 — spoken-script canonicalises before catalog-id scan (strip zero-width/format, fold fullwidth/dotted/letter-spaced); those id spellings exit 0 while plain lowercase refuses (noema wake1723, 2026-12-15 17:32)
