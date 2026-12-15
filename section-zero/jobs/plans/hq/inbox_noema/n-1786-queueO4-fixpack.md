# n-1786 — queueO4 fix pack: Noema PDF/JSON change types (17), for main authoring

Claim n-1783 (`0e3dd49b`). Worker prepared only; no catalog file edited.
Source: latest Ravi review per type (all verdict: change), types read whole
at head 35aa5fb8. Answering r-791/r-792 context; verdicts only
(accepted/change/stale) in counts below.

## Checker-mode truth, verified by running (2026-12-15 ~13:05 EST)
- `pdf_checks.py --selftest` PASS 15/15 exit 0. Modes now exist:
  {segments, changes, assembled, apply-diff}. `assembled FILE --pages N
  [--require-page1 a,b]`; `apply-diff FILE --before-sha S --item I
  [--before-file F] [--allowed-pages 2,3]` (page-text diff, sha-unchanged
  refused). So PDF-ASSEMBLE/PDF-APPLY r2 "mode does not exist" is CLOSED by
  the tool; remaining defect is the type not passing --before-file/
  --allowed-pages/--require-page1 and free fills (below).
- `json_checks.py selftest` PASS 28/28 exit 0. Modes: ptr/ids/len/eq/
  diff-scope (positional or --before/--after/--paths, JSON-list pointer,
  --require-change, --min-depth). NO `validate`: planted exit 2.
  No glob pointers (`/unit/beats/*/scene_id` unsupported).
- `asset_checks.py image` does not exist: planted exit 2. Real: dims
  --min-w/--min-h, content --min-std, still-ext, record-sha-full, note.
- `container_checks.py` exists: bound --config/--target/--unit-id,
  empty-play FILE --standards, note FILE --instance ID --keys k
  (planted: note "x" exit 1, good note exit 0).
- Planted reruns: one-char note passes current grep exit 0; verdict
  {submitted_sha,verdict:pass} no evidence passes current jq exit 0;
  grep <hadi_ref> with ref ".*" passes exit 0; diff-scope --require-change
  refuses no-op exit 1.

## Shared shell fixes (apply to all 17 in the same edit)
1. version: +1 (v2->v3; PDF-PANEL-IMAGE/SCENE-CREATE/UNIT-FILL-PDF/
   UNIT-TRANSITION/SCHEMA-CHANGE v3->v4). subgroup: readiness -> production
   (review types -> review). Remove "Hadi ARC/walkthrough" from section 2
   (all 17 carry it) -> "locked transcript + injected standards".
2. hq_note deliverable check, replace grep non-space everywhere:
   `python3 plans/core/jobs/container_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --keys result`
   Note body must carry `instance: <instance_id>` and `result: <...>` lines.
3. target_files at mint must include every deliverable path + note path;
   state it in Start (mint refuses otherwise). target_files: [] in type is
   the template slot, the mint rule is the fix.
4. Steps name commands: claim `python3 plans/core/jobs/jobs.py claim
   <instance_id> --by <worker>` (non-zero = stop, race loser), readback
   `git show FETCH_HEAD:<path> | cmp - <path>` per target file.
5. hadi_ref/item_id greps -> fixed string: `grep -Fq -- '<hadi_ref>'` is
   still substring; prefer container note --keys hadi_ref --expect
   hadi_ref=<hadi_ref> where the note is the carrier. Never unquoted fill
   as regex.

## PDF family (7)
- PDF-SEG-CONTEXT v2->v3: delete deliverable 1 (segments.json is
  PDF-SEGMENT's proof); move `pdf_checks segments ... exit 0 at source sha`
  into ready_when; ready_when += previous segment PDF-SEG-CONTEXT DONE at
  sha (n>1). Context-pack proof is HELD on plan job `pdf_checks context`
  (claim->cite, cite path+sha resolves, segment==scope, carry_in rules,
  CRLF) — until built, deliverable check stays grep AND output line says
  HELD, never claim deterministic. Step 2 defines pack shape + standards
  ids copied (T1,T2,V5,V7).
- PDF-SEG-DRAFT v2->v3: add verbatim deliverable or drop "verbatim" from
  output (HELD on transcript-verbatim checker if kept); add effect +
  balloons-key jq deliverable (every panel: balloons present, effect
  non-empty); beat_ids fill = JSON array literal; max-balloons -> visual
  standard id; output names panel brief (producer for PDF-PANEL-IMAGE).
- PDF-PANEL-IMAGE v3->v4: r1 lines mostly landed (compartment segment,
  role lanes, ready_when PDF-SEG-DRAFT DONE). Remaining live defect:
  deliverable 1 `asset_checks.py image --width --height` exit 2 — replace
  with `asset_checks.py dims <image_file> --min-w <width> --min-h <height>`
  + `content <image_file> --min-std <std>` + `still-ext <image_file>`;
  provenance jq += prompt_sha bound to prompt file via record-sha-full.
- PDF-SEG-IMAGE v2->v3: deliverable 1 compare placed ids in order (drop
  sort), refuse empty panel_ids; deliverable 2 refuse page > panels_per_page
  ([5,0] plant); panels_per_page read from injected V7 at claim, STOP if
  missing, not a free fill; panel_ids JSON array literal; lettering
  deliverable check or drop lettering from output.
- PDF-ASSEMBLE v2->v3: check becomes `pdf_checks.py assembled <pdf_file>
  --pages <expected_pages> --require-page1 score,changes,gaps`;
  expected_pages derived at mint from panel count + V7 (STOP if missing),
  name page-1 producer; add sha256 record deliverable (record file in
  target_files + record-sha-full recompute) for LEGIBILITY/FRESH bind.
- PDF-LEGIBILITY v2->v3: checklist jq require verdict in {pass,fail},
  non-empty rule citing standard id, non-empty fix_type on fail, refuse
  empty panel_ids; reader-not-maker mechanical (chain_makers/maker_run
  fill, refuse match); default_lane: reviewer; state checklist schema +
  fill formats (pdf_sha unquoted hex, panel_ids JSON array, panel_id
  segment-qualified); name phone-size rendering step.
- PDF-APPLY v2->v3: check becomes `pdf_checks.py apply-diff <pdf_file>
  --before-sha <before_sha> --item <item_id> --before-file <before_file>
  --allowed-pages <allowed_pages>`; instance_fill += before_file,
  allowed_pages; merge hadi_ref+hq_note into container note --expect;
  record new sha256 (record + record-sha-full); name before_sha producer
  (PDF-ASSEMBLE sha record) + format (64-hex).

## JSON family (10)
- SCENE-CREATE v3->v4: d5 fix to real interface
  `json_checks.py diff-scope --before <before_file> --after <unit_file>
  --paths '["/unit/scenes/<idx>","/unit/beats"]' --require-change`
  (glob unsupported; beats pointer + d2/d3 bound the beat edits, or HELD
  on diff-scope glob extension — pick one, state it); instance_fill +=
  before_file; d1 += `.beat_ids==$ids and .state==<state>`; d4
  elements==[] only (drop null); drop "recorded void decision" branch;
  steps 1/5 commands per shell fix 4; review plants: dangling, wrong
  beats, extra scene, other-beat edit, banana state, entry/beats mismatch.
- BEAT-TEXT-FILL v2->v3: HELD on transcript extractor (json_checks or new
  transcript_checks: beat narration from locked transcript by beat id,
  strip parentheticals, compare unit file; no free-text shell token —
  delete transcript_text fill); decide text home (.audio.transcript vs
  SCHEMA-CHANGE `text`) and align no-key-add/remove; add diff-scope +
  ids duplicate refusal; captions own deliverable (px/cps from standards)
  + ready_when AUD-WORD-ONSETS/BEAT-AUDIO-LINK DONE; standards_groups +=
  transcript; info_flow transcript; ready_when names transcript lock.
- UNIT-FILL-PDF v3->v4: name panel_map producer (PDF-FINAL100 emits
  {scene_id:{panel_id,setting,background_state}} at sha) in ready_when;
  jq to .unit.scenes[] total (every map scene exactly once, count ==
  scene_count, background == map, placeholder_for resolves in map);
  placeholder = asset missing, setting/background still filled (d1 accepts
  state=placeholder with setting == map); split threshold + scene-range
  fills, minter named pre-claim.
- UNIT-TRANSITION v3->v4: checks to compartments_core prev-carry (C23) on
  unit.visual.carry_in/carry_out {node,state}, refuse empty/null where
  neighbour exists; one writer per boundary (carry_out only, next unit
  copies carry_in at sha) stated in ready_when; prev/next nullable by
  rule from video.json order at mint; prev_sha/next_sha fills, read
  git show <sha>:<file>, compare to approved PDF panel state.
- UNIT-SYNC-PDF v2->v3: ready_when old PDF sha + new PDF-FINAL100 DONE +
  SCHEMA-CHANGE/MIGRATE DONE, drop UNIT-STAMP80 (or state rule+source);
  deliverable = diff record pdf_sync_<new_sha>.json {old_sha,new_sha,
  changed_panels[],minted[]} script-checked (HELD on panel-diff checker
  if pdf_checks lacks it — verify at authoring, do not fake); declare
  children + `jobs.py children <id> --all-done --expect-types ...`;
  panel ids via file, scene->panel mapping not sorted set.
- UNIT-APPLY v2->v3: ready_when names itemised feedback list entry
  {item_id,quote,pointer} DONE at sha (UNIT-STAMP80 producer), pointer ->
  target_paths; diff-scope one pointer, before = git show
  <source_sha>:<unit_file> in check, --require-change; structured close
  record exact-id, not note grep; empty-play deliverable named
  (container_checks empty-play / check_all bound); split step 2.
- UNIT-AUDIO-POLISH v2->v3: name pause fields in schema
  (/unit/beats/*/audio/lead_s|tail_s or SCHEMA-CHANGE pause_after_s);
  diff-scope paths list + --require-change, before from git show; pause
  range check vs new audio standards pause_min_s/pause_max_s (HELD until
  standards exist — name it); replace listened: grep with pause_polish
  record {beat,before,after,picture_event,gap_s} script-recomputed (HELD
  on gap checker); ready_when += BEAT-CHOREO-ADD/BEAT-VISUAL-ADD DONE;
  anchor re-check deliverable.
- JSON-CHECK v2->v3: deliverable 2 = container_checks bound
  --config/--target/--unit-id at submitted_sha + empty-play deliverable,
  per-stage results in verdict, pass requires both (current jq accepts
  evidence-free pass exit 0, rerun above); ready_when names producer
  DONE-or-SUBMITTED at sha + maker field claim compares; default_lane
  reviewer, info_flow review; verdict_file+note in target_files, note
  container-check.
- SCHEMA-CHANGE v3->v4: `json_checks validate` exit 2 rerun — HELD on
  validate build (script job, planted selftest) or prove with eq/ptr on
  schema version + new keys in migrated unit; remove bare `!` negation
  (passes on missing file); migration count+plan deliverable SCHEMA-MIGRATE
  consumes; fixtures bound to SCHEMA-DIAGNOSE delta, version bump checked;
  hadi_ref bound via note --expect; drop visual group; film_or_system
  system; info_flow ops; estimate 20 -> split or <=10 (currently 20/bucket
  20/kill 40 breaks atomic rule).
- SCHEMA-MIGRATE v2->v3: value-survival deliverable (every before value
  after or named in drops, check reads before/after); rollback proof
  deliverable (restore before_sha reproduces before); compartment
  video->unit; info_flow fix; estimate <=10 or exception recorded.

## HELD / plan jobs named (never runnable fake checks)
pdf_checks context; transcript verbatim + beat-text extractor;
json_checks validate; diff-scope glob (SCENE-CREATE alternative);
panel-diff checker (UNIT-SYNC-PDF, verify first); pause gap recompute +
pause_min/max standards; caption px/cps check if no script.
Already built since reviews (credit): pdf_checks assembled/apply-diff,
container_checks bound/empty-play/note, json_checks --paths/--require-change.

Next: main authors v3/v4 from this pack; Ravi r-next reviews. Prep only.
