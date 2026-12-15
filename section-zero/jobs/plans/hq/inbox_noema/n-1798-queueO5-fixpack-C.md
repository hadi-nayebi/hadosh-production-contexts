# Queue O5 fragment C — exact fix pack: MG-ELEMENT, MG-LABEL, MG-RIG, MG-EFFECT, VID-FIND

Prep only for main (Noema) to author. No catalog file edited by this worker, no git commit.
Sources read whole: `src/section-zero/jobs/plans/job_types/asset/{MG-ELEMENT,MG-LABEL,MG-RIG,MG-EFFECT,VID-FIND}.md`
and `_reviews/{MG-ELEMENT-ravi-r3,MG-LABEL-ravi-r3,MG-RIG-ravi-r3,MG-EFFECT-ravi-r2,VID-FIND-ravi-r3}.md`
(reviews live in `job_types/_reviews/`, sibling of `asset/`, not inside it).
All five: latest Ravi review is at the current type version, verdict `change`.
Line numbers below are the current `src/` files. Quoted current text is verbatim.

## 0. Checker inventory — verified in the mirror before naming any check

Mirror: `mirror/hadi-nayebi-hadosh-production-contexts-de5bc99/section-zero/jobs/plans/core/jobs/`
(21 scripts: ab_checks, asset_checks, audio_checks, commit_check, composite_check, container_checks,
instance_checks, jobs, json_checks, lane_wake, ops_checks, orch_wake, pdf_checks, pdf_fresh_check,
pdf_raise10_check, pdf_segment_check, plan_check, review_checks, score_check, stamp_check, types_lint).

`asset_checks.py` modes that EXIST (dispatch in `main()`, exit 0 proven / 3 refused / 2 usage):
`duration dims edit-record still-format provenance signal loudness content record-sha ssim motion
aspect record-values record-sha-full record-eq min-words candidates still-ext provenance-strict
edit-record-strict segment-match streams render-record range-disjoint blend-file note --selftest`.
`jobs.py` modes that exist include `claim check seal review` (`claim <instance> --by <lane>` refuses
non-CLAIMABLE; it is the claim-deciding command Ravi found unnamed in every r3).

Modes that DO NOT EXIST anywhere in `core/jobs/` (grep `svg|label|rig|effect|preset|fan|coplanar|stroke|contrast`
finds no mode; run proof: `asset_checks.py svg|labels|rig|effect|video …` each exit 2 usage):
**svg, labels, rig, effect/preset, video.** Therefore every check below naming one of those is a
**HELD spec**, never a runnable seal check: the type's `ready_when` must gate minting on a named
REV-GATE-BUILD plan job (ASSIGNMENT row 78, Ravi-written type) building that mode in `asset_checks.py`
with the planted cases in this pack in its `--selftest`, and until that job is DONE the instance is
HELD on the named `held_on` token. Do not author the future command into `deliverables` without the
HELD gate in the same edit — that is the fake-runnable-check defect.

Format facts the current types do not state (verified by running the mirror script):
- `asset_checks.py note` parses `key: value` lines, requires `instance: <instance_id>` exactly and
  each `--require` key non-trivial. Planted: note `.` exit 3, note `x` exit 3, note
  `instance: inst-1` + `result: done svg ok` exit 0.
- `provenance-strict`, `record-sha-full`, `record-eq` parse the same `key: value` record format,
  **not JSON**. Planted: JSON provenance record exit 3 (`empty or missing key: author`);
  the same fields as `key: value` lines exit 0.
- `candidates` line shape: `candidate: <id> | source: <url> | reject: <≥3-word reason>` and exactly one
  `chosen: <id> | source: <url> | fit: <reason>`; ids, sources, reject reasons all distinct.

## 1. Already landed since the reviews — do not re-edit, do not re-claim

The `src/` types are ahead of the review text in places. Ravi's r3s say `side_chats` still
`[builder, reviewer]` and the hq note still greps `instance_id`; in current `src/` **all five types
already have `side_chats: [builder]`**, and MG-ELEMENT/MG-LABEL/MG-RIG/VID-FIND already carry
`asset_checks.py note … --instance <instance_id> --require result` with `<lead_inbox>`. Those review
lines are stale — main should tell Ravi so in the reply note instead of re-landing them.
VID-FIND likewise already landed most of r3 change 1/2 in its deliverables (dims/aspect/duration/
content/streams, provenance-strict with `<licence_allow>`, candidates deliverable) but left the old
contradictory body text in place — see §6. MG-EFFECT is the opposite: it is a full shell generation
behind its four siblings (see §5).

## 2. Shared shell fixes (apply to all five, exact wording)

S1. **Version + trailer bump together.** `version: 3` → `version: 4` (MG-EFFECT `2` → `3`) and in
§5 `Job-Type:<TYPE>@v3` → `@v4` (MG-EFFECT `@v2` → `@v3`). No other version string exists in the files.

S2. **Step 1 target_files enumeration.** Current step 1 in MG-ELEMENT/MG-LABEL/MG-RIG/VID-FIND ends
`target_files includes hq note` — replace that clause per type (§3–§6) so every deliverable path is
named; §4 "Commit touches exactly target_files" can otherwise seal without the asset (Ravi r3, all).
Also name the claim command: replace `Claim fresh-head first-commit-wins, claimed_by/at commit before work`
with `Claim: python3 plans/core/jobs/jobs.py claim <instance_id> --by <lane> at fresh head (refuses non-CLAIMABLE; loser takes other work), claimed_by/at commit before work`.
DECISION FLAG: `<lane>` token vs role name — `jobs.py claim --by` writes `claimed_by` verbatim;
main/Ravi to settle the token convention catalog-wide, not per type.

S3. **Readback command + note format in step 3.** Current step 3s end `seal, readback, note.`
Replace with: `seal; readback: fetch remote head and confirm the seal commit sha is the remote head
of <branch> (prepared ≠ landed); write hq note with exactly the lines "instance: <instance_id>" and
"result: <one-line result with evidence>" (asset_checks note parses key: value lines).`
DECISION FLAG: no type carries a `<branch>` fill and no catalog convention names one; either add
`branch` to `instance_fill` in all five (and siblings) or name the queue pusher's readback as the
proof. Do not author a branch literal (video/team-specific) into the type.

S4. **HELD wording.** Where a checker mode is missing, `ready_when` and §1 must say the same thing:
`…; <mode> checker plan job (REV-GATE-BUILD) DONE (else HELD held_on <token>)` and §4 must not claim
the interim jq/grep seals anything. Delete unverifiable claims of the form
`decision logic planted 7/7 in n-1752` / `logic planted 7/7 in n-1753` / `logic planted 7/7 in n-1754`
(MG-ELEMENT L71, MG-LABEL L71, MG-RIG L71) — the planted cases move into this pack / the gate job's
selftest, where Ravi can run them.

S5. **Sizing one story.** Buckets {5,10,20,30,60}, kill = 2×bucket (check_types rule). Fix per type
in §3–§6; step minutes must sum to `estimated_minutes` ≤ bucket.

S6. **Compartment is a single enum** {video,unit,segment,scene,beat,none} (check_types
COMPARTMENTS) — `none-or-scene` cannot be authored literally. Per Ravi r3 (MG-ELEMENT, VID-FIND):
`compartment: scene` → `compartment: none`, plus in `ready_when`/step 1: `plan row names placement:
registry (scope scene empty) or one scene (scope.scene set); never beat`. DECISION FLAG: if Ravi
wants the instance to carry the resolved compartment, that is a TEMPLATE/instance-field change,
not a type-local invention.

S7. Keep `## 2. Context` heading as-is: mirror `job_types/check_types.py` SECTIONS expects
`## 2. Context` (the `core/jobs/types_lint.py` "Context gathering" expectation is a different,
older linter — flag for Ravi, do not churn five types for it).

---

## 3. MG-ELEMENT v3 → v4 (Ravi r3 verdict change)

Current defects: svg check is `grep -q viewBox` (planted text file `not svg viewBox garbage` exit 0);
record is self-reported and unbound to the svg (planted `{"asset_id":"el1","ids":["anything"],
"stroke_frac":99,"raster":false}` exit 0 beside a fake svg); `vector_format` named in ready_when
reaches no fill/check; sizing 5/5/10 vs steps 1+8+1=10; compartment scene for every element.

Exact replacements:
- L6 `version: 3` → `version: 4`; L73 `Job-Type:MG-ELEMENT@v3` → `@v4`.
- L13 ready_when: append `; row names placement registry|scene` and change
  `svg checker plan job DONE (else HELD held_on svg-check)` →
  `svg checker plan job (REV-GATE-BUILD, asset_checks svg mode) DONE (else HELD held_on svg-check)`.
- L20–22 `estimated_minutes: 5 / size_bucket: 5 / kill_at_minutes: 10` → `10 / 10 / 20`.
- L28 instance_fill: add `sub_element_ids, vector_format` →
  `[objective, source, scope, target_files, target_paths, may_create_paths, svg_file, record_file, asset_id, sub_element_ids, vector_format, stroke_min_frac, lead_inbox]`.
- L29 `compartment: scene` → `compartment: none` (+ S6 placement clause in ready_when/step 1).
- L31 deliverables: replace whole line with HELD spec (mode does not exist, exit 2 today):
  `[{"kind": "svg", "path": "<svg_file>", "check": "python3 plans/core/jobs/asset_checks.py svg <svg_file> --ids <sub_element_ids> --stroke-min-frac <stroke_min_frac> --format <vector_format>"}, {"kind": "record", "path": "<record_file>", "check": "python3 plans/core/jobs/asset_checks.py svg <svg_file> --record <record_file> --asset-id <asset_id> --ids <sub_element_ids>"}, {"kind": "hq_note", …unchanged…}]`
  Gate-job spec for `svg` mode: XML parses; root element is `svg`; `viewBox` present and numeric;
  every id in `--ids` present as an element id in the file and no unlisted drawable id;
  ≥1 drawable element (path/circle/rect/line/polyline/polygon/text); no `<image>`/raster reference;
  measured minimum stroke-width ÷ viewBox width ≥ `--stroke-min-frac` (measured from file, not
  record); `--record` cross-check: record `asset_id` equals `--asset-id`, record `ids` set equals
  ids actually in the svg, record `stroke_frac` equals measured value within tolerance,
  `raster` false only if no raster node found. Exit 0/3/2 as other modes.
  Planted-fail (must refuse, exit 3): text file `not svg viewBox garbage`; svg wrapping a raster
  `<image>`; svg missing one plan id; svg with stroke below floor but record claiming
  `stroke_frac: 99`; record ids `["anything"]` beside a real svg. Good (must pass, exit 0): real
  flat svg, viewBox, all plan ids present, stroke at/above floor, record matching file.
- L62 §1: delete trailing `HELD on svg checker plan job (n-1752).` (ready_when clause now carries it;
  keep one statement). L66 step 1 clause → `target_files includes svg_file, record_file and hq note`.
  L68 step 3 → S3 wording. L71 §4 bullet → `- svg/record bound by asset_checks svg mode (parse, root,
  viewBox, plan ids in file, drawable, no raster, measured stroke floor); HELD held_on svg-check
  until REV-GATE-BUILD builds it — grep viewBox must not seal.`

## 4. MG-LABEL v3 → v4 (Ravi r3 verdict change)

Current defects: jq proves count/unique/size/states-present/transcript_sha only; planted label with
invented text, no anchor id, one arbitrary state `on` exits 0; `label_font/label_min_contrast/
label_states` named in ready_when reach no fill/check; proof still + legibility verdict have no
deliverable home; sizing 5/5/10 vs steps 10.

Exact replacements:
- L6 `version: 3` → `4`; L74 `@v3` → `@v4`. L20–22 → `10 / 10 / 20`.
- L13 ready_when: `labels checker plan job DONE (else HELD held_on labels-check)` →
  `labels checker plan job (REV-GATE-BUILD, asset_checks labels mode) DONE (else HELD held_on labels-check)`;
  add `locked transcript file at sha` (checker needs the text, not only the sha).
- L28 instance_fill → add `label_font, label_min_contrast, label_states, anchor_ids, transcript_file,
  proof_still, frame_w, frame_h, image_min_std` (keep existing tokens).
- L31 deliverables: labels check → HELD spec (mode missing, exit 2 today):
  `python3 plans/core/jobs/asset_checks.py labels <label_file> --transcript <transcript_file> --transcript-sha <transcript_sha> --anchors <anchor_ids> --font <label_font> --min-px <label_min_px> --min-contrast <label_min_contrast> --states <label_states> --max <max_labels>`
  Gate-job spec: every label's text words occur in the locked narration at transcript_sha (exact
  wording, T1/T2); every `anchor_id` in the plan row's anchor set and every plan anchor labelled;
  ids unique; count ≤ max; each label's state set equals required `label_states` (not merely
  non-empty); font equals `label_font`; size_px ≥ min and contrast ≥ min as recorded against the
  proof still (checker reads both files — spec the record fields in the gate job).
  Planted-fail: invented text `invented words`; label with no anchor_id; states `["on"]` when
  required set is larger; duplicate ids; size 9 under floor 14; transcript_sha mismatch.
  Good: labels verbatim from narration, anchors exact, full state set, size/contrast at floor.
  Add proof-still deliverable with EXISTING modes (BL-STILL pattern):
  `{"kind": "proof_still", "path": "<proof_still>", "check": "python3 plans/core/jobs/asset_checks.py still-ext <proof_still> && python3 plans/core/jobs/asset_checks.py dims <proof_still> --min-w <frame_w> --min-h <frame_h> && python3 plans/core/jobs/asset_checks.py content <proof_still> --min-std <image_min_std>"}`
  Planted-fail: flat/blank still (content refuses), renamed video (still-ext refuses), undersized
  still (dims refuses). Good: phone-width render over scene still at frame size, non-flat.
  DECISION FLAG: dims `--exact` (BL-STILL) vs min — phone-width proof may be scaled; main picks,
  then step 2 states the render width so the check and instruction agree.
- L62 delete trailing `HELD on labels checker plan job (n-1753).`
- L66 step 1 clause → `target_files includes label_file, proof_still and hq note`.
- L67 step 2: `render phone-width proof over scene still` → `render phone-width proof to <proof_still>
  over the scene still at <frame_w>x<frame_h>`.
- L71 §4 → `- Text exact vs locked narration, anchor ids exact vs plan row, full required state set,
  font/contrast/size from standards — all by asset_checks labels mode; HELD held_on labels-check
  until REV-GATE-BUILD builds it — jq alone must not seal invented text.`
- L72 `- Non-maker phone-legibility verdict >=8 for a new look.` is a review act, not a maker
  done-check: move into L24 review_method, e.g. append `; for a new look, non-maker phone-legibility
  verdict >=8 on proof_still`. DECISION FLAG: where the ≥8 score is recorded (review file) — Ravi.

## 5. MG-RIG v3 → v4 (Ravi r3 verdict change)

Current defects: jq passes coplanar fan `{"kind":"fan","arrow_count":13,"labels":[],
"tips":[[1,0,0],[0,1,0],[1,1,0]]}` exit 0 and nested `{"params":{"times":[1,2]}}` exit 0;
fan/sphere forced to carry `arrow_count == rig_arrow_count`; early/later caps collapsed to one
`rig_labels_max` with no stage; proof still mentioned, no deliverable; step 3 has no ASSET-REGISTER
hand-off (siblings have it). Sizing 9/10/20, steps 1+7+1=9 — coherent, keep.

Exact replacements:
- L6 `version: 3` → `4`; L73 `@v3` → `@v4`.
- L13 ready_when: add `; row names stage early|later; rig checker plan job (REV-GATE-BUILD,
  asset_checks rig mode) DONE (else HELD held_on rig-check)`.
- L28 instance_fill → add `stage, proof_still, frame_w, frame_h, image_min_std`; step 1 resolves
  `rig_labels_max` from `rig_labels_early` or `rig_labels_later` by `<stage>` (missing key STOP).
- L31 deliverables: rig check → HELD spec (mode missing, exit 2 today):
  `python3 plans/core/jobs/asset_checks.py rig <rig_file> --arrow-count <rig_arrow_count> --labels-max <rig_labels_max> --stage <stage>`
  Gate-job spec: kind ∈ {arrows,fan,sphere}; per-kind params present and typed (arrows:
  arrow_count == standard; fan: tips span 3 axes — volume/determinant of tip vectors ≠ 0,
  coplanar refused; sphere: its own params, no arrow_count required); labels ≤ cap for stage;
  no `times` key at any depth. Planted-fail: coplanar fan above; nested times above; arrows with
  count 12 vs standard 13; kind `banana`; labels over cap. Good: arrows rig at standard count;
  fan with non-coplanar tips; sphere without arrow_count.
  Interim jq (runnable today, verified; may be authored ONLY as an additional check, never as the
  seal proof while coplanarity/per-kind params are unchecked — it passes the coplanar plant, exit 0):
  `jq -e '(.kind|IN("arrows","fan","sphere")) and (if .kind=="arrows" then .arrow_count==<rig_arrow_count> else true end) and (.labels|length<=<rig_labels_max>) and ([..|objects|has("times")]|any|not)' <rig_file>`
  Verified: nested-times plant exit 1, sphere without arrow_count exit 0, arrows-12 exit 1,
  coplanar fan exit 0 (the hole the HELD mode closes).
  DECISION FLAG: HELD on rig-check vs fixing a tips schema in the type and authoring determinant
  logic in jq — Ravi r3 asks for a rig checker; recommend HELD, Ravi confirms.
  Add proof_still deliverable exactly as MG-LABEL §4 (still-ext + dims + content, existing modes).
- L62: replace `No held checker named; rig record check runs today.` →
  `HELD held_on rig-check until REV-GATE-BUILD builds asset_checks rig mode.`
- L66 step 1 clause → `target_files includes rig_file, proof_still and hq note; resolve rig_labels_max
  from stage`. L67 step 2: `proof still dims/content` → `render proof still to <proof_still> at
  <frame_w>x<frame_h>`. L68 step 3 `Run checks, seal, readback, note.` →
  `Run checks, hand to ASSET-REGISTER, seal, readback, note.` (+ S3 readback/note wording).
- L71 §4 → `- Per-kind params, fan tips span 3 axes, no times at any depth, arrow_count only where
  the kind has arrows — by asset_checks rig mode; HELD held_on rig-check until built.`

## 6. MG-EFFECT v2 → v3 (Ravi r2 verdict change; shell a generation behind siblings)

Current defects: blend check `[.blend] | inside($allow)` passes planted `blend:"scr"` vs
`["screen"]` exit 0 (substring), missing blend passes if allowlist contains null; effect enum, mask
shape, colour/opacity, target element, pulse anchor+offset, V3 spacing all undefined/unchecked
(plants p3/p4/p7/p8 exit 0); no proof still; standards [visual] only; ready_when names no row
id/cite, no element, no onsets; blend/feather brief produced by no type (ASSET-PLAN rows carry
neither); note hard-coded `inbox_noema`, grep non-whitespace (planted `.` exit 0);
`filter_tags: [asset, main]`, phase-rule do_not_pick_when, missing may_create_paths/lead_inbox fills
and missing shell fields hadi_verdict/maker_run/held_since/held_minutes.

Exact replacements:
- L6 `version: 2` → `3`; L68 `@v2` → `@v3`.
- L13 ready_when → `"ASSET-PLAN row DONE at sha (medium motion, producer MG-EFFECT) names row id,
  panel cite, effect kind and target element; MG-ELEMENT or MG-RIG DONE for the target element;
  AUD-WORD-ONSETS DONE when kind is pulse; visual standards effect_blend_allow/effect_feather_px
  present (missing key STOP); effect checker plan job (REV-GATE-BUILD, asset_checks effect mode)
  DONE (else HELD held_on effect-check); one instance per plan row"`
  DECISION FLAGS: (a) `effect_blend_allow/effect_feather_px` standard ids do not exist yet — adding
  them to the standards draft is a separate named job; until then mint tokens have no source and
  the type is HELD on that too (`held_on effect-standards`). (b) Feather unit: propose px, stated
  in the preset schema; Ravi/main confirm vs fraction.
- L14 pick_when → sibling form `"lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other
  claim on same scope"`. L15 do_not_pick_when → `"held_on input missing, frozen span, maker would
  review own work, checker plan job not DONE where ready_when names it"`.
- L16 `filter_tags: [asset, main]` → `[asset, builder]`.
- L18 inputs → `["ASSET-PLAN row DONE at sha", "target element DONE (MG-ELEMENT/MG-RIG)",
  "AUD-WORD-ONSETS DONE for pulse"]` (delete the unproduced "effect brief" input).
- L19 output → `"effect preset record (schema in step 2) registered via ASSET-REGISTER for
  BEAT-VISUAL-ADD/BEAT-CHOREO-ADD; proof still on the target element"` (delete "variant pack
  registered" — variants are ASSET-PACK's job; if main wants variants here, that is a split/merge
  decision, flag it).
- L20 estimated 6 → 8 (bucket 10, kill 20 unchanged; steps become 1+6+1 with proof still).
- L27 `standards_groups: [visual]` → `[visual, structure, audio]` (structure S1/S2 anchor+offset;
  audio for pulse onsets. Ravi r2 change line says visual+structure; audio is this pack's addition —
  DECISION FLAG, drop audio if pulse timing moves to BEAT-CHOREO-ADD, see compartment flag).
- L28 instance_fill → `[objective, source, scope, target_files, target_paths, may_create_paths,
  preset_file, proof_still, effect_kind, target_element, blend_allowlist, feather_min, feather_max,
  anchor_word, named_offset, pulse_spacing_min_s, frame_w, frame_h, image_min_std, lead_inbox]`
  with mint guard stated in step 1: `feather_min < feather_max, both from effect_feather_px standard,
  else STOP` (planted reversed range lo40/hi0 refuses every good preset with no mint guard today).
- L29 compartment scene: keep, add ready_when/step-1 clause `pulse instance carries scope.beat and
  anchor_word`. DECISION FLAG (Ravi lens): split pulse timing into BEAT-CHOREO-ADD and keep
  MG-EFFECT the untimed look preset — if split, drop anchor/onset/audio items above.
- After L54 `reviewer_writer: Ravi` add shell fields siblings carry:
  `hadi_verdict: false / maker_run: "" / held_since: "" / held_minutes: 0`.
- L31 deliverables: replace whole line. Preset schema check is runnable jq today (verified below);
  spacing/feather-measured proof is the HELD effect mode; proof still + note use existing modes:
  `[{"kind": "preset", "path": "<preset_file>", "check": "jq -e --argjson allow <blend_allowlist> --argjson lo <feather_min> --argjson hi <feather_max> '(.effect|IN(\"pulse\",\"halo\",\"glow\",\"mask\")) and (.effect==\"<effect_kind>\") and (.blend|type==\"string\") and (.blend as $b|($allow|index($b))!=null) and (.mask_shape|IN(\"circle\",\"rect\",\"path\")) and (.mask_feather|type==\"number\") and .mask_feather>=$lo and .mask_feather<=$hi and (.mask_feather_unit==\"px\") and (.colour|type==\"string\" and length>0) and (.opacity|type==\"number\" and .>=0 and .<=1) and (.target_element==\"<target_element>\") and (if .effect==\"pulse\" then (.anchor_word==\"<anchor_word>\") and (.named_offset==\"<named_offset>\") else true end)' <preset_file>"}, {"kind": "effect_proof", "path": "<preset_file>", "check": "python3 plans/core/jobs/asset_checks.py effect <preset_file> --still <proof_still> --spacing-min-s <pulse_spacing_min_s>"}, {"kind": "proof_still", …still-ext+dims+content as §4…}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]`
  Verified jq plants (allowlist normal/screen/add/multiply, feather 0–40): `effect:"banana",
  blend:"scr"` exit 1; pulse without anchor/offset exit 1; bare `{blend,mask_feather}` exit 1;
  good pulse preset exit 0; missing blend with null in allowlist exit 1 (type guard).
  Gate-job spec for `effect` mode (missing today, exit 2): pulse anchors resolve to stressed onsets
  in the AUD-WORD-ONSETS record, once per mention, spacing ≥ `--spacing-min-s` (V3; value from
  standard token, Ravi's ≥0.5 s — do not hard-code 0.5 in the type); mask feather measured on the
  proof-still render within [feather_min, feather_max] px, not merely typed in JSON.
  Planted-fail: two pulses 0.2 s apart; pulse anchor word not a stressed onset; feather typed 12
  but rendered mask hard-edged. Good: pulse on stressed onset, spacing at/above floor, measured
  feather in range.
- Steps: L62 step 1 → S2 claim wording + `read plan row at sha by id, target element record and
  (pulse) onsets record; verify feather_min<feather_max; target_files includes preset_file,
  proof_still and hq note`. L63 step 2 → `Build preset to the schema in the preset check (effect,
  blend, mask_shape, mask_feather+unit, colour, opacity, target_element; pulse adds anchor_word +
  named_offset from the stressed onset, S2); render proof still on the target element to
  <proof_still>. (~6 min)` (delete `measure mask feather, pack variants`).
  L64 step 3 → `Run deliverable checks plus planted blend "scr", effect "banana" and out-of-range
  feather refusals; hand to ASSET-REGISTER; seal, readback, note. (~1 min)` (+ S3 wording).
- L66 §4 → `- Commit touches exactly target_files; preset schema exact (blend exact-match, never
  substring); proof still passes still-ext/dims/content; pulse spacing + measured feather by
  asset_checks effect mode, HELD held_on effect-check until built.`
- L70 §6 → sibling failure wording (checker refusal fix once/second FAILED; kill never merge
  partial, change something, reactivate; twice ESCALATED; review reject -R different worker).

## 7. VID-FIND v3 → v4 (Ravi r3 verdict change; deliverables mostly landed, body contradicts them)

Already landed in L31 (existing modes, keep): clip dims/aspect/duration/content/streams
(`--audio 0` proves strip), provenance-strict with `<licence_allow>`, candidates deliverable,
note mode. Remaining exact fixes:
- L6 `version: 3` → `4`; L75 `@v3` → `@v4`.
- **Delete L62 whole** (duplicate Start paragraph claiming `HELD held_on video-check`) and **delete
  L72 whole** (§4 bullet claiming `HELD on asset_checks video subcommand… test -s`). L63/L73 are the
  true text; authoring both is the current defect. In L63 replace
  `No held checker: asset_checks dims/aspect/duration/content/streams/provenance-strict/candidates exist (video mode exit 2, never named).`
  → `No held checker: clip/provenance/candidates checks are existing asset_checks modes.`
- L20 estimated 6 → 10 (bucket 10/kill 20 keep; steps 1+8+1=10).
- L29 `compartment: scene` → `none` + S6 placement clause.
- L13 ready_when: reconcile standard names — it names `visual image_min_px/image_min_std/
  video_check_samples` while fills carry `video_min_w/video_min_h` and content samples are the
  literal `8`. Replace with `visual video_min_w/video_min_h/image_min_std/video_check_samples and
  structure licence_allow/found_provenance_keys/clip_max_bytes; standards frame_w/frame_h/
  planned_min_s/planned_max_s present (missing STOP); source pool named in row`.
  DECISION FLAG: if the standards draft really keys `image_min_px`, fills must derive
  video_min_w/h from it at mint and ready_when keeps that name — main checks the draft, one name wins.
- L28 instance_fill: add `video_check_samples, clip_max_bytes, storage_dir, source_pool`.
  Mint rules in step 1: `licence_allow is a comma list of licence names (e.g. pixabay,cc-by), no
  spaces, resolved from licence_allow standard — never hosts, never literals in the type;
  clip_file/provenance_file/candidates_file live under <storage_dir>; source_pool names the only
  pools step 2 may search`.
- L31 deliverables edits:
  1. clip check: `--samples 8` → `--samples <video_check_samples>`; append existing motion mode and
     size cap: `… && python3 plans/core/jobs/asset_checks.py motion <clip_file> --samples <video_check_samples> && test $(stat -c%s <clip_file>) -le <clip_max_bytes>`
     (motion exists; frozen/looped clip otherwise passes content. DECISION FLAG: motion addition is
     this pack's, Ravi did not ask — drop if he prefers content-only. Size cap: `clip_max_bytes`
     standard does not exist yet — same standards-job flag as MG-EFFECT; until keyed, HELD
     `held_on clip-size-standard`, never a minter-invented cap. Verified: stat test exit 0 under
     cap, exit 1 over.)
  2. provenance: keep, but step 2 must state the record format (see below). Add two binding
     deliverables (existing modes, verified):
     `{"kind": "provenance_sha", "path": "<provenance_file>", "check": "python3 plans/core/jobs/asset_checks.py record-sha-full <provenance_file> clip_sha <clip_file>"}`
     `{"kind": "provenance_source", "path": "<provenance_file>", "check": "python3 plans/core/jobs/asset_checks.py record-eq <provenance_file> --equal 'source_url=<source_url>'"}`
     Planted-fail: `clip_sha: deadbeef` exit 3; full sha of other bytes exit 3; provenance
     source_url ≠ candidates chosen source exit 3. Good: full 64-hex sha of the clip bytes exit 0,
     source_url equal exit 0. This closes Ravi's "clip_sha format-only, unbound to clip bytes".
  3. candidates: `--min 2` → `--min 3` (step 2 already says ≥3 rejected; verified: 2-reject file
     exit 0 at --min 2, exit 3 at --min 3). Candidates file format per §0 line shape — state it in
     step 2.
- L68 step 2 → `Search <source_pool> only; log >=3 rejected candidates in <candidates_file>
  (candidate:/chosen: line shape, distinct ids/sources/reasons); strip audio; write provenance as
  key: value lines (author, licence_name, licence_url, source_url, licence_proof, clip_sha full
  sha256 of clip bytes) — not JSON, provenance-strict parses key: value; no reuse, no real-3D
  substitute. (~8 min)` (drop self-reported `duration` from the record claim: duration is proven
  on the clip by the duration mode; a record duration nothing ties to the clip is decoration.
  DECISION FLAG if ASSET-REGISTER consumes record duration — then it needs a tying mode, HELD.)
- L67 step 1 clause → `target_files includes clip_file, provenance_file, candidates_file and hq note`.
- L73 §4 bullet: append `; provenance bound to clip bytes (record-sha-full) and to chosen source
  (record-eq); clip under <clip_max_bytes> in <storage_dir>`.

## 8. Decision flags for main/Ravi (consolidated)

1. Claim/readback tokens: `<lane>` for `jobs.py claim --by`, `<branch>` for readback — catalog
   convention or per-type fills (S2/S3).
2. Compartment none+placement clause vs instance-carried compartment (S6); MG-EFFECT pulse
   beat-scope vs split to BEAT-CHOREO-ADD (§6).
3. Four HELD gate jobs (svg, labels, rig, effect modes in asset_checks.py via REV-GATE-BUILD):
   one instance per mode or one combined; each selftest must carry this pack's planted cases.
   MG-RIG alternative: tips schema + jq determinant instead of HELD (§5).
4. Missing standards keys to add by a named standards job before minting: effect blend/feather
   (§6), clip_max_bytes (§7); VID-FIND image_min_px vs video_min_w/h naming (§7).
5. MG-LABEL proof-still dims exact vs min; legibility ≥8 recording home (§4).
6. MG-EFFECT: audio in standards_groups; feather unit px; variants stay ASSET-PACK's (§6).
7. VID-FIND: motion mode addition; record duration drop vs tying mode (§7).
8. types_lint (core/jobs) vs check_types (job_types) section-heading disagreement (S7) — Ravi's
   call, not fixed in these five types.
