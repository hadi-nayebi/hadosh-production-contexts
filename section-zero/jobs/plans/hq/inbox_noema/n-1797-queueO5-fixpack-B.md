# Queue O5 fragment B — BL-MODEL / BL-MATERIAL / BL-ANIMATE / BL-STILL fix pack (prep only)

For main to author. No catalog edits, no git commits made by this fragment.
Sources read whole: `src/.../job_types/asset/BL-{MODEL,MATERIAL,ANIMATE,STILL}.md` (all `version: 3`, L6)
and `_reviews/BL-*-ravi-r3.md` (all verdict: change). Checker modes verified in the mirror
`mirror/.../plans/core/jobs/` before naming any command; planted inputs actually run (exits quoted).

## 0. Checker verification (mirror, 2026-12-15)

Exists: `asset_checks.py` modes `blend-file <file> --sha SHA`, `record-sha-full <rec> <key> <file>`,
`record-eq`, `record-values`, `provenance --require`, `note --instance --require [--words]`,
`still-format`, `still-ext`, `dims --min-w --min-h [--exact]`, `content --min-std`, `ssim --at --min`.
`jobs.py` modes incl. `claim <instance> --by`, `check`, `seal`. `commit_check.py`, `types_lint.py` exist.
Does NOT exist: `asset_checks.py image` (run: exit 2 usage), and no `blend_checks.py` / blend probe mode
anywhere in `core/jobs/` — geometry/material/states probes stay HELD on the named plan job
`blend_checks` (n-1751); never name a probe command until it lands.

Two traps the r3 reviews did not catch, both verified by running:
1. **`blend-file` refuses without `--sha`** (headered file, no `--sha` → exit 3 "minted source sha is
   not a full sha256"). For a *newly produced* blend the sha is unknown at mint, so `--sha <blend_sha>`
   as a mint token is impossible for BL-MODEL/MATERIAL/ANIMATE. Working form (run: headered exit 0,
   text-bytes exit 3 even at its own correct sha):
   `blend-file <blend_file> --sha "$(jq -r .blend_sha <record_file>)"` — header + record tie in one check.
2. **Record-format seam makes current MODEL/MATERIAL/ANIMATE deliverables unsatisfiable together.**
   The `jq` record check needs a JSON record; `record-sha-full` (via `_vals`, `^key:\s*value` lines)
   cannot read JSON `"blend_sha": "…"` (run: full correct sha in JSON record → exit 3 "not a full
   64-hex sha256"; same sha as `blend_sha: <sha>` line → exit 0). Fix: JSON record + shell sha tie
   (below), delete the `record-sha-full` deliverable for the three JSON-record types. BL-STILL's record
   is already key:value (`provenance`/`record-eq`), so `record-sha-full` is correct there.

Stale-review warning: current files already carry partial post-r3 fixes with no version bump
(`record_sha` + `note --require result` deliverables on all four; BL-ANIMATE `compartment: unit` and
`blend_sha` in jq; BL-STILL real `still-format/dims --exact/content/ssim` + camera/engine/samples/
approval keys). The reviews describe older deliverables (grep note, `image` mode, scene compartment).
Do not re-apply those lines; the remaining gaps below are against current text. Still bump v3 → v4
(all four: `version: 3` → `version: 4`, trailer `@v3` → `@v4`) because checks/inputs change.

## 1. Shared shell fixes (all four types)

- **Claim decider** (r3 MODEL/ANIMATE): step 1 current `Claim fresh-head first-commit-wins,
  claimed_by/at commit before work; …` → `Pull fresh head, then python3 plans/core/jobs/jobs.py claim
  <instance_id> --by <lane> and commit claimed_by/claimed_at before work; a second claim exits
  non-zero (jobs.py claim refuses non-CLAIMABLE), so the loser takes other work; …`
- **target_files exact** (step 1 `target_files includes hq note` is too vague): instance_fill
  `target_files` entry → `"target_files=[<blend_file>, <record_file>, plans/hq/<lead_inbox>/<instance_id>-submit.md]"`
  (BL-STILL: `<still_file>` first). JSON-record types add
  `"target_paths=[] may_create_paths=[/] (record JSON newly created; no existing JSON edited)"`
  (mint refuses a JSON target with neither). BL-STILL: `"target_paths=[] may_create_paths=[] (no JSON target)"`
  and record_file must not end `.json` (it is key:value).
- **hq_note stronger** (current check `… note … --instance <instance_id> --require result` passes
  `result: ok`): →
  `python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result,next --words result:3 && python3 plans/core/jobs/asset_checks.py record-eq plans/hq/<lead_inbox>/<instance_id>-submit.md --equal 'next=ASSET-REGISTER'`
  Planted: `instance: X / result: ok` → exit 3 (run). Good: 3+-word result + `next: ASSET-REGISTER` → exit 0 (run).
  Step 3 must state the note format: `instance:` / `result:` / `next:` lines.
- **Readback sha-compare** (r3 all): step 3 `seal, readback, note` →
  `seal; read back at remote head and compare: test "$(git show <remote_head>:<record_file> | jq -r .blend_sha)" = "$(sha256sum <blend_file> | cut -d' ' -f1)" (BL-STILL: record-eq blend_sha against sha256sum of <blend_file>); mismatch = not landed, fix before note.`
- **Record sha tie (JSON types)**: replace deliverable
  `{"kind": "record_sha", …, "check": "python3 plans/core/jobs/asset_checks.py record-sha-full <record_file> blend_sha <blend_file>"}`
  with `{"kind": "record_sha", "path": "<record_file>", "check": "test \"$(jq -r .blend_sha <record_file>)\" = \"$(sha256sum <blend_file> | cut -d' ' -f1)\""}`
  Planted: record sha of a different file → exit 1 (run). Good: matching → exit 0 (run).
- **Blend deliverable (MODEL/MATERIAL/ANIMATE)**: current `"check": "test -s <blend_file>"` (18 bytes
  of text passes, r3) →
  `"check": "python3 plans/core/jobs/asset_checks.py blend-file <blend_file> --sha \"$(jq -r .blend_sha <record_file>)\""`
  Planted: text bytes named .blend → exit 3 (run). Good: `BLENDER`-headered file at record sha → exit 0 (run).
  Note this makes record_sha partly redundant; keep both (header vs tie read separately in review).

## 2. BL-MODEL v3 → v4

Already landed, keep: geometry-only, producer-row ready_when, HELD blend_checks, hero clay score.
Remaining r3: typed record fields, blend header, sha tie, claim/readback (shared §1).

- L18 `inputs: ["ASSET-PLAN DONE at sha"]` →
  `inputs: ["ASSET-PLAN DONE at sha (blender row producer BL-MODEL, panel cite)", "standards visual+structure injected whole"]`
- L31 record check current:
  `jq -e '(.blend_sha|test("^[0-9a-f]{7,64}$")) and (.object=="<object_name>") and (.dims|length==3 and all(.[];.>0)) and (.parts|length>0) and (.origin!=null)' <record_file>`
  → `jq -e '(.blend_sha|type=="string" and test("^[0-9a-f]{64}$")) and (.object=="<object_name>") and (.dims|type=="array" and length==3 and all(.[];type=="number" and .>0)) and (.parts|type=="array" and length>0 and all(.[];type=="string" and length>0)) and (.origin|type=="array" and length==3 and all(.[];type=="number"))' <record_file>`
  Planted-fail (r3's, currently exit 0, re-run): `{"blend_sha":"deadbee","object":"slot","dims":["a","b","c"],"parts":"x","origin":false}` → exit 1 (run).
  Good: full sha, dims `[1,2,0.5]`, parts `["body"]`, origin `[0,0,0]` → exit 0 (run). Flat `[1,2,0]` → exit 1 (run).
- Step 2 append: `Record is JSON; blend_sha is the full sha256 of the finished blend file (never a prefix).`
  Also cite the scale/origin standard id once main confirms it (r3: "metres, base centre, +Z up per
  visual standard" names no id — DECISION FLAG D2).
- Done-check L71 keep HELD wording; add: `Blend header + record sha tie pass (blend-file + record_sha deliverables); geometry probe still HELD on blend_checks.`
- Sizing honest already: est 10 = 1+8+1, bucket 10, kill 20. No change.

## 3. BL-MATERIAL v3 → v4

- L13 ready_when keep; L18 `inputs: ["ASSET-PLAN DONE at sha"]` →
  `inputs: ["BL-MODEL DONE and registered at sha (model_sha)", "texture inputs at sha named in source (IMG producer rows)", "ASSET-PLAN row + panel cite at sha"]`
- L28 instance_fill add `texture_files, colour_standard`:
  `[objective, source, scope, target_files, target_paths, may_create_paths, blend_file, record_file, model_sha, texture_files, colour_standard, lead_inbox]`
  (`colour_standard` minted from the visual standard; absent standard key = mint stops / HELD, never
  worker-chosen. No colour-standard id exists in the mirror standards draft — DECISION FLAG D2.)
- L20 `estimated_minutes: 6` → `estimated_minutes: 10` (steps 1+8+1; bucket 10/kill 20 already right).
- L31 record check current:
  `jq -e '(.blend_sha|test("^[0-9a-f]{7,64}$")) and (.model_sha=="<model_sha>") and (.materials|length>0 and all(.[];test("default";"i")|not)) and (.colour_standard!=null)' <record_file>`
  → `jq -e '(.blend_sha|type=="string" and test("^[0-9a-f]{64}$")) and (.model_sha=="<model_sha>") and (.materials|type=="array" and length>0 and all(.[];type=="string" and length>0 and (test("default";"i")|not))) and (.colour_standard=="<colour_standard>")' <record_file>`
  Planted-fail (currently exit 0, re-run): `{"materials":["x"],"colour_standard":false}` + matching shas → exit 1 (run, with minted colour_standard substituted).
  Good: `materials:["brushed_steel"]`, colour_standard = minted value → exit 0 (run). `["Default"]` → exit 1 (run).
- Step 2: `textures are inputs named in source at sha` → `textures are <texture_files> inputs named in
  source at sha with S4/S5 provenance; a texture with no provenance = HELD held_on texture provenance`;
  append `Record is JSON with full blend_sha; colour_standard copied from the minted token, not chosen.`
- Done-check: add header/sha-tie line as MODEL; keep `instance HELD on blend_checks material probe`.

## 4. BL-ANIMATE v3 → v4

Already landed, keep: `compartment: unit` (L29), blend_sha in record, rig/states shape, HELD probe.
- L18 inputs → `inputs: ["BL-MODEL DONE and registered at sha (model_sha)", "ASSET-PLAN row states[] with panel cites at sha"]`
- **Delete duplicated step 2** (L67 and L68 are two `2.` lines, 8 min each — step sum reads 18 against
  est 9): keep L68 form (names record keys), delete L67. Then steps 1+8+1=10 vs L20
  `estimated_minutes: 9` → `estimated_minutes: 10` (bucket 10/kill 20 unchanged).
- Split ownership (r3): step 1 append `A row with >3 states is split by the minter into one instance
  per state before mint; an instance whose <states> has >3 names is HELD held_on split, never claimed.`
  instance_fill `states` defined at mint as a JSON array of state names (jobs.py mint supports
  `--argjson` list tokens; selftest Q1 shape).
- L31 record check current:
  `jq -e '(.blend_sha|test("^[0-9a-f]{64}$")) and (.model_sha=="<model_sha>") and (.states|length>0 and all(.[];(.name!=null) and (.frames>0) and (.max_delta>0) and (.fake_user==true)))' <record_file>`
  → `jq -e --argjson states <states> '(.blend_sha|type=="string" and test("^[0-9a-f]{64}$")) and (.model_sha=="<model_sha>") and (.states|type=="array" and length>0 and length<=3 and all(.[];(.name|type=="string" and length>0) and (.frames|type=="number" and .==floor and .>0) and (.max_delta|type=="number" and .>0) and (.fake_user==true))) and ([.states[].name]|sort)==($states|sort)' <record_file>`
  Planted-fail (currently exit 0, re-run): `{"states":[{"name":"invented_not_in_plan","frames":0.5,"max_delta":99,"fake_user":true}]}` vs `<states>=["open"]` → exit 1 (run).
  Good: `open/24/0.3/true` → exit 0 (run). Static `max_delta:0` → exit 1 (run).
- Done-check: add header/sha-tie line; keep `HELD on blend_checks states probe` (max_delta/fake_user
  remain maker-reported until the probe lands — say so in the type, do not fake a probe check).

## 5. BL-STILL v3 → v4

Already landed, keep: L31 image check (still-format + dims --exact + content + ssim, all real modes),
record provenance keys + record-eq frame/frame_w/frame_h.
- **Delete L62** (first Start paragraph, false claim): `… No held checker: asset_checks image exists
  and is planted in n-1751.` Keep L63 form (`image mode does not (exit 2, Queue M rerun)`), ideally
  shortened to `No held checker: still-format/dims --exact/content/ssim/blend-file/record-sha-full exist.`
- L18 inputs → `inputs: ["BL-LIGHT-CAMERA DONE, lit blend registered at sha (blend_sha)", "BL-ANIMATE DONE when frame inside motion", "ASSET-PLAN row panel/frame_w/frame_h/frame + lc_still reference at sha", "visual standards image_min_std/render_ref_min_ssim"]`
  (ready_when L13 also gains `lc_still reference still at sha` — ssim needs it; currently unnamed there.
  `image_min_px` in ready_when is consumed by no check since dims is exact frame_w/frame_h: drop it
  from ready_when or state frame_w/frame_h ≥ image_min_px at mint — DECISION FLAG D3.)
- L28 instance_fill add `blend_sha` (minted from the registered lit blend — known at mint here, unlike
  the three producer types): `[…, still_file, record_file, blend_file, blend_sha, lc_still, …]`
- Add two deliverables after `record`:
  `{"kind": "blend", "path": "<blend_file>", "check": "python3 plans/core/jobs/asset_checks.py blend-file <blend_file> --sha <blend_sha>"}`
  `{"kind": "record_sha", "path": "<record_file>", "check": "python3 plans/core/jobs/asset_checks.py record-sha-full <record_file> blend_sha <blend_file>"}`
  Planted: text-bytes blend at its own sha → exit 3 (run); record blend_sha ≠ lit blend → exit 3
  (record-sha-full mismatch, mode verified). Good: headered blend at minted sha + matching record → exit 0 (run).
- Record typing: provenance passes `approval: false` (run: exit 0). Append to record check:
  ` && python3 plans/core/jobs/asset_checks.py record-values <record_file> --numeric samples:1:4096 --pattern 'engine=^(CYCLES|BLENDER_EEVEE_NEXT)$;approval=^(approved|pending)$'`
  Planted `approval: false` → exit 3 (run). Approval vocabulary is invented here — DECISION FLAG D4;
  if main rejects it, at minimum keep samples/engine typing and name who sets approval.
  Also record gains scene/asset identity (r3 S1): add `asset_id` to provenance `--require` +
  instance_fill, or state why scope already carries it — DECISION FLAG D4.
- Sizing: L20 `estimated_minutes: 4`, L21 `size_bucket: 5`, kill 10 vs steps 1+8+1=10 →
  `estimated_minutes: 10`, `size_bucket: 10`, `kill_at_minutes: 20` (or re-time step 2 with measured
  render time; do not keep bucket 5).
- Step 3 `Run asset_checks dims/content` → `Run all deliverable checks (still-format, dims --exact,
  content, ssim, provenance, record-eq, blend-file, record-sha-full), hand to ASSET-REGISTER, seal,
  readback sha-compare, note (instance:/result:/next: lines).`
- Step 2 append: `Record is key:value lines (blend_sha/frame/camera/engine/samples/frame_w/frame_h/approval), never JSON.`

## 6. Decision flags for main

- D1 Record format: JSON + shell sha tie (this pack) vs key:value + losing typed jq. Pack assumes JSON
  for MODEL/MATERIAL/ANIMATE, key:value for STILL. If main prefers a checker change instead
  (`record-sha-full` reading JSON), that is a named plan job and the three types stay HELD on it —
  do not ship the current unsatisfiable pair either way.
- D2 No colour-management / scale-origin standard id found in mirror standards; pack mints
  `<colour_standard>` token instead of inventing an id. Main/Ravi to name the real standard key.
- D3 BL-STILL `image_min_px` unconsumed (exact dims supersede it): drop from ready_when or enforce at mint.
- D4 BL-STILL approval vocabulary + asset_id in record: confirm values/owner before authoring.
- D5 Reviews are stale vs current files (partial fixes, no version bump). Main to confirm v4 bump is
  the right vehicle and that no other queue already owns these edits.
- D6 `blend_checks` probe plan job (n-1751) still the HELD gate for geometry/material/states probes;
  nothing in this pack un-HELDs those instances.
