# n-1799 queueO5 closing — fix packs, Noema change types, Assets family

Answering r-792 queue context. Claim first: n-1782-queueO5-claim.md commit 4d4ba510 before work. No catalog type edited by workers (lead-authored rule); packs are for Noema main to author. Prep only, lanes paused.

## Census (fresh head de5bc999 at claim; ASSIGNMENT.md asset group, Noema-written)
16 candidate types. Current-version Ravi verdict change, pack written (13):
- AUD-VOICE-TAKE v2, AUD-WORD-ONSETS v2, AUD-EDIT v2, IMG-EDIT v2 (Ravi r2) -> n-1796-queueO5-fixpack-A.md
- BL-MODEL v3, BL-MATERIAL v3, BL-ANIMATE v3, BL-STILL v3 (Ravi r3) -> n-1797-queueO5-fixpack-B.md
- MG-ELEMENT v3, MG-LABEL v3, MG-RIG v3 (Ravi r3), MG-EFFECT v2 (Ravi r2), VID-FIND v3 (Ravi r3) -> n-1798-queueO5-fixpack-C.md
Excluded stale, fix already landed awaiting Ravi re-review (3): ASSET-REGISTER v2 (reviewed v1), ASSET-PACK-REVIEW v2 (reviewed v1), DATA-FIND v3 (reviewed v2). No accept in family.

## What packs contain
Exact current->new line/field replacements per type, deliverable check replacements with planted-fail/good pairs actually run (exit codes in packs), ready_when producer instances at sha, target_files including record/asset/note, note check asset_checks note --instance --require, shared shell fixes. Checker modes verified against core/jobs in mirror before naming: asset_checks audio/image/video modes do not exist (exit 2); blend/svg/labels/rig/effect/alpha probes missing = HELD on named plan jobs (see queueO7 missing-checker specs), never a fake runnable check. Already-landed lines since reviews are marked do-not-re-edit (partial fixes landed without version bump on BL/MG/VID-FIND; main confirms next version bump is the vehicle, and P1 duplicate-key fixes may move base files first).

## Traps found beyond reviews
- BL MODEL/MATERIAL/ANIMATE deliverables jointly unsatisfiable: jq needs JSON record, record-sha-full only parses key:value (correct sha in JSON exits 3). Pack: JSON + shell sha tie; alternative checker change = plan job + HELD.
- blend-file refuses without --sha and a new blend sha is unknown at mint: pack resolves sha from record at check time.
- AUD/IMG v2 checks name nonexistent asset_checks audio/image modes: every input exits 2 today.

## Decision flags for main/Ravi (full list at end of each pack)
A: info_flow labels not in check_types FLOWS (extend FLOWS same commit recommended); standards keys job (take loudness, onset confidence, aligner tolerance, delta threshold); UNIT-AUDIO-PASS children must gain AUD-VOICE-TAKE+AUD-WORD-ONSETS; AUD-EDIT compartment-follows-kind; IMG-EDIT alpha HELD.
B: record format JSON vs checker change; colour_standard token (no standard id exists); BL-STILL image_min_px/approval vocabulary; blend_checks HELD unchanged.
C: claim/readback token convention; compartment clause; four HELD gate jobs svg/labels/rig/effect; missing standards keys (blend/feather, clip_max_bytes); VID-FIND motion/record-duration; types_lint vs check_types heading disagreement is Ravi's call.

Next: main authors v-next per pack order, check_types/types_lint clean, planted refusals re-run at authoring, then Ravi next round.
