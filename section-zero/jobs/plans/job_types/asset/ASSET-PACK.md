---
type_id: ASSET-PACK
title: "Composite: produce and register every planned asset for one unit"
group: asset
subgroup: pack
version: 11
status: draft-for-review
kind: composite
children: ["ASSET-REGISTER", "ASSET-PACK-REVIEW", "AUD-MUSIC-FIND", "AUD-SFX-FIND", "AUD-EDIT", "IMG-GENERATE", "IMG-EDIT", "IMG-FIND", "VID-BLENDER-RENDER", "VID-FIND", "VID-EDIT", "BL-MODEL", "BL-MATERIAL", "BL-LIGHT-CAMERA", "BL-ANIMATE", "BL-STILL", "MG-ELEMENT", "MG-LABEL", "MG-RIG", "MG-EFFECT", "DATA-FIND"]
owner: lane
default_lane: lead
side_chats: ["lead"]
filter_tags: ["asset", "pack", "composite"]
ready_when: "depends_on PDF-FINAL100 instance DONE at sha for this unit AND ASSET-PLAN instance DONE at sha whose plan pdf_sha equals that final PDF sha (production never starts from a stamp-80 plan); plan rows at most 12, larger plans split into two packs; plan carries no AUD-VOICE-TAKE/AUD-WORD-ONSETS row (voice/onsets belong to UNIT-AUDIO-PASS, refused at pack ready/close in both composite checks)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "no asset plan on the final PDF sha (a stamp-80 plan must be re-sourced first); an ASSET-PACK for this unit already open (composite_check.py one-open at claim); plan over 12 rows (split first); a plan row produced by AUD-VOICE-TAKE or AUD-WORD-ONSETS (UNIT-AUDIO-PASS children, never pack children)"
inputs: ["asset plan @sha (plan_sha)", "asset registry @sha", "final PDF sha (final_pdf_sha)", "video + unit standards{}"]
output: "one producing child per non-reuse plan row (objective names plan_row: <id>) plus one ASSET-REGISTER per produced asset and one ASSET-PACK-REVIEW last; closes when every plan row is registry-approved bound to this unit and the final PDF sha"
estimated_minutes: 9
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "non-maker re-runs composite_check.py asset-children/coverage: the child set is derived from the plan rows (producer + register per produced row, register DONE after its producer, a modifier producer DONE after the producer of the plan row named in depends, Blender chain in order (every earlier-stage child against every later-stage child, duplicate stages included), review DONE last by done_at with maker_run/claimed_by non-empty on every child and the review's different from every producer AND register child AND from the parent pack itself, claimed_at a timezone-aware instant not after done_at, no done_at in the future, no CANCELLED producer), the plan itself re-proved at close (producer on the per-medium pack whitelist (AUD-VOICE-TAKE/AUD-WORD-ONSETS refused, UNIT-AUDIO-PASS owns them) and cite canonical p<page>.<panel> or cue:<beat> audio-only, as plan_check.py), and every row is approved in the canonical entries registry (the shape ASSET-REGISTER writes and ASSET-PACK-REVIEW flips) bound to this unit, the final PDF sha, the row medium and role, and a non-zero asset file inside the repo tree whose extension matches the row medium, no file or sha covering two rows, reuse rows included; one-open canonicalises type_id spelling as it canonicalises scope.unit; coverage proves extension, non-zero bytes, in-tree path and hash only — image size (V8), music length (A5) and licences (S4) rest on the producer and register children, never on coverage; plan, registry and instance front matter parse with duplicate-key refusal (strict JSON in load_plan/coverage, duplicate YAML keys in instance reads), asset-note canonicalises note key spelling (case, indent, space before colon), and coverage refuses an asset_path resolving to the plan or registry file itself; r10: instance discovery is recursive over every .md/.markdown spelling and place (P2.MD, inst/sub/P2.md, extra BANANA child K9.MD/sub refused), one-open canonicalises every type_id separator (ASSET.PACK/ASSET--PACK/ASSETPACK) and refuses a second pack reusing the closing instance_id, provenance compares with zero-width/format characters stripped, the parent lifecycle must be a known non-terminal value, child/parent records refuse case-variant or extra contradictory keys (Lifecycle/status FAILED beside DONE, CANCELLED with Lifecycle RUNNING), coverage binds the registry exactly (top-level entries only, known entry key set, case-insensitive duplicate id, asset_path under that exact key with no path fallback, reuse_approved_for naming another plan refuses even when unit/pdf match, asset_path hardlinked to the plan/registry inode refuses), row_of requires a positive plan_row claim (not plan_row: a1 binds nothing), and asset-note is a strict known-key format (every line exactly instance/unit/coverage/plan_sha256/result, heading/table/checkbox/bold/blockquote/equals/quoted/hyphenated duplicates, status FAILED, extra keys and FAILED prose refuse, result a single positive token)"
film_or_system: film
skills_to_load: []
standards_groups: ["visual", "audio", "structure"]
instance_fill: ["scope.unit", "source=[asset plan @sha, asset registry @sha, final PDF @sha]", "target_files=[plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={unit, asset_plan, asset_registry, lead_inbox, plan_sha, final_pdf_sha}"]
info_flow: "PDF->assets"
compartment: unit
deliverables: [{"kind": "file", "path": "plans/job_instances/<instance_id>.md", "check": "python3 plans/core/jobs/composite_check.py asset-children --instance <instance_id> --unit <unit> --plan <asset_plan> --plan-sha <plan_sha> --type-file plans/job_types/asset/ASSET-PACK.md"}, {"kind": "file", "path": "<asset_registry>", "check": "python3 plans/core/jobs/composite_check.py coverage --plan <asset_plan> --registry <asset_registry> --unit <unit> --pdf-sha <final_pdf_sha> --plan-sha <plan_sha>", "input": true}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/composite_check.py asset-note --note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --unit <unit> --plan <asset_plan> --plan-sha <plan_sha>"}, {"kind": "file", "path": "plans/job_instances/<instance_id>.md", "check": "python3 plans/core/jobs/composite_check.py one-open --type ASSET-PACK --unit <unit> --instance <instance_id>"}]
hadi_verdict: false
git_schema: {}  # overrides only; TEMPLATE + groups/<group>.md default
written_by: Ravi
reviewed_by: ""
# ----- instance fields (empty in the type) -----
instance_id: ""
type_version: ""
lifecycle: ""
held_on: ""
objective: ""
source: []
scope: {video: "", unit: "", segment: "", scene: "", beat: ""}
target_files: []
target_paths: []
may_create_paths: []
depends_on_instances: []
parent_instance: ""
redo_of: ""
deadline: ""
claimed_by: ""
claimed_at: ""
maker_run: ""
held_since: ""
held_minutes: 0
done_at: ""
own_minutes: ""
attempts: 0
---

# ASSET-PACK — Composite: produce and register every planned asset for one unit

## 1. Start
Own minutes cover minting and closing only; production is in the children. Close order is explicit and checked: ASSET-PACK-REVIEW is the terminal child, DONE last by done_at; this parent writes nothing to the registry and closes by reading it. target_files is exactly this instance file plus the submit note; child instance files belong to the children. Row cap 12 per pack keeps own minutes inside the estimate: claim 1 + mint 2 + at most 3 batched register visits + review/close 2 + seal 1 = 9.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the asset plan rows and their producers (plan_check.py shape: id, medium, role, cite, producer XOR reuse, depends naming another row for a modifier producer; composite_check.py load_plan re-proves the per-medium producer whitelist and canonical cite shape at close, so an audio row produced by IMG-FIND or a banana cite refuses in both asset-children and coverage); plan and instance front matter with duplicate keys refuse (no last-wins parsing)
2. the asset registry shape: entries {id, status, unit, pdf_sha, asset_path, asset_sha256}; reuse entries carry reuse_approved_for as a list containing plan_sha exactly when approved for this plan (a string is refused); coverage opens asset_path inside the repo tree, refuses zero-byte files and medium/extension mismatch, and hashes the real file; no asset_path or asset_sha256 covers two produced rows; a registry with duplicate JSON keys refuses, and an asset_path resolving to the plan or registry file itself refuses
3. standards groups visual/audio/structure (V8 image size, A5 music length, S4 licences) as injected; approved means status approved in the registry, never a boolean
4. open instances for this unit; claim-time composite_check.py one-open --type ASSET-PACK --unit <unit> --instance <instance_id> must exit 0 (only CANCELLED/INVALIDATED/REJECTED predecessors count as closed; ESCALATED, KILLED, FAILED, empty or unknown/lowercase lifecycle all refuse; unit spellings are canonicalised, so a second pack with scope.unit empty, 07, '7 ' or unit-07 beside unit 7 refuses — an empty-unit pack is half-minted and unbound)

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Mint one producing child per non-reuse row (at most 12 rows, unique ids, producer XOR reuse per row; a producer outside the children list or off the per-medium whitelist stops the pack: HELD on ASSET-PLAN), objective naming plan_row: <id>, source pinning the plan as <asset_plan> @<plan_sha>; a modifier row's depends names its base row and its producer must finish after that row's producer; Blender chains model -> material -> light-camera -> animate/still in that order (2 min).
3. Wait HELD between batched visits (at most 3, excluded from the kill clock): mint ASSET-REGISTER (objective plan_row: <id>, source pinning <asset_plan> @<plan_sha>) for every asset landed since the last visit, never one visit per asset (3 min).
4. When every register is DONE, mint ASSET-PACK-REVIEW; after it is DONE run both composite checks and close (2 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- child set equals the plan-derived set exactly: every plan producer is a type in this type's children list (a composite or PDF type as producer is refused) and on the per-medium pack whitelist (AUD-VOICE-TAKE/AUD-WORD-ONSETS refused, UNIT-AUDIO-PASS owns them) with a canonical cite (load_plan), producer XOR reuse per row, one producer + one ASSET-REGISTER per non-reuse row, every child source names the asset plan path pinned at the plan sha (a bare word at that sha refused), each register DONE strictly after its producer, a modifier producer DONE strictly after the producer of the plan row named in depends, Blender chain model -> material -> light-camera -> animate/still DONE in that order (every earlier-stage child before every later-stage child, a late duplicate BL-MODEL after BL-MATERIAL refused), each child objective carrying exactly one plan_row token, duplicate YAML keys in any instance front matter refused, the parent instance bound (canonical type_id ASSET-PACK, scope.unit this unit, lifecycle not FAILED/KILLED/terminal), one ASSET-PACK-REVIEW DONE strictly after every other child by done_at as instants with timezone offsets (a tie, or 10:30+02:00 against 09:30Z children, fails), maker_run and claimed_by non-empty on every child (empty provenance refused), claimed_at a timezone-aware instant not after done_at, review maker_run and claimed_by different casefolded from every producer, every ASSET-REGISTER child and the parent pack itself, no done_at after now; CANCELLED/INVALIDATED refused unless a named redo is DONE; extras refused (composite_check.py asset-children --plan-sha); instance discovery recursive any-case .md, negated plan_row objective binds no row, child/parent contradictory variant keys refused, review provenance zero-width-normalised, parent lifecycle known non-terminal
- plan non-empty, at most 12 rows, unique row ids, every row carries medium (known media set), role and a canonical cite (p<page>.<panel> or cue:<beat> audio-only), producer on the per-medium pack whitelist (an audio row by IMG-FIND refused; AUD-VOICE-TAKE/AUD-WORD-ONSETS rows refused in coverage and asset-children alike), depends naming another row and never on a reuse row, duplicate JSON keys in plan or registry refused, plan file sha256 equals plan_sha, plan pdf_sha equals final_pdf_sha; every row approved in the canonical entries registry (assets-shaped registry refused) bound to this unit + final PDF sha + row medium and role, and coverage opens the registered asset_path inside the repo tree (zero-byte refused, extension must match the row medium, no asset_path or asset_sha256 covering two rows, reuse rows included, asset_path resolving to the plan or registry file itself refused) and its sha256 equals asset_sha256 (a sha-shaped string alone is refused); reuse approved for this unit/plan via reuse_approved_for list containing plan_sha exactly, not merely somewhere (composite_check.py coverage); registry exact key sets (entries only top-level, known entry keys), case-insensitive duplicate registry id refused, asset_path exact key only, reuse_approved_for naming another plan refused, hardlink to plan/registry inode refused
- submit note carries exactly one each of the whole lines instance: <instance_id>, unit: <unit>, coverage: N/N and plan_sha256: <plan_sha>, and asset-note hashes the plan file against plan_sha (a note naming another pack, a bogus plan_sha256, result: FAILED in any key spelling (Result:, result :, indented), unit: 70 / Unit: 70 / UNIT: 70 / unit : 70, Coverage: 0/N, 2/20, or a contradictory duplicate line refused; note keys canonicalised for case, indent and space before colon); whitespace-only refused; strict known-key note format only, any markdown-variant/extra/FAILED line or multi-token/negated result refused
- one-open re-proved at close: no other ASSET-PACK for this unit outside the terminal set CANCELLED/INVALIDATED/REJECTED, including a half-minted one with an empty lifecycle or an ESCALATED/KILLED/FAILED/unknown lifecycle, and including one whose scope.unit is empty or a non-canonical spelling of this unit (07, '7 ', unit-07); discovery covers P2.MD and subdirectories, type_id separators canonicalised, reused instance_id refused
- superseded assets left registered; retirement only via AB-RETIRE

## 5. Report + git stamp
Subject: `<instance_id> unit asset pack complete`
Trailers: `Job-Type: ASSET-PACK@v11` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- A child ESCALATED: the composite holds naming that child; it never closes around a hole.
- Plan changed (PDF sha moved): INVALIDATED, a new ASSET-PLAN first.
