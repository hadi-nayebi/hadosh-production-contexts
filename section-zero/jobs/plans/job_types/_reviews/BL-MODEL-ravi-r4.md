# BL-MODEL deep review r4 — Ravi, 2026-12-15
type: BL-MODEL v4 (Noema, version: 4 verified in file) · method: whole type + r3 read; every deliverable check run verbatim with tokens substituted on planted inputs in ~/workspace/scratch/w6/ (exit codes below)

## r3 change lines vs v4
DONE: deliverable 1 is blend-file --sha header check, record_sha ties blend_sha to the blend bytes; record jq types every field (dims numbers, parts array of strings, origin array of numbers, blend_sha full 64-hex, object exact); step 3 readback names its git-show sha-compare command; step 1 names jobs.py claim refusing non-CLAIMABLE so the race loser exits non-zero. Credit: every r3 change line landed. Remaining holes below.

step 1: claim race decider named, claimed_by/at before work, placeholders incl. panel_cite resolved from plan row, target_files exact — sound; panel_cite is resolved then never used again.
step 2: geometry only, rig/states pushed out, metres base-centre +Z up, found-model S4/S5 branch, arrow mounts for local-space rows — sound; dims/parts/origin written from maker measurement only.
step 3: checks, ASSET-REGISTER handoff, seal, remote readback sha-compare, note — command named.

deliverable 1: blend blend-file --sha $(jq .blend_sha record) — good header blend exit 0, plain-text .blend exit 3, wrong sha exit 3 (run); planted-fail: proves a real blend file exists at the record sha, not that the named object is inside it.
deliverable 2: record jq blend_sha/object/dims/parts/origin typed — good exit 0, r3 plant (string dims, parts string, origin false) exit 1, flat dims [1,2,0] exit 1 (run); planted-fail: dims [999,999,999], parts ["invented"], origin [50,50,50] exit 0 (run) — every geometry claim is self-reported, panel_cite appears in no record key or check, and found-model provenance (step 2 S4/S5) has no record field, so a found model seals indistinguishable from a modelled one; no deliverable names the blend_checks geometry probe ready_when waits for.
deliverable 3: record_sha test record blend_sha = sha256sum blend — matching exit 0 (run); planted-fail: none found, recomputes the real sha.
deliverable 4: hq_note note --instance --require result,next --words result:3 + record-eq next=ASSET-REGISTER — good note exit 0, whitespace-only exit 3, next: WRONG exit 3 (all run); planted-fail: result text itself is unchecked beyond 3 words, so any three words seal as the outcome.

standards: visual V1 arrow mounts/local-space and V2 real-3D dims>0 consumed by step 2 and the record check; structure S4/S5 found-model provenance named in step 2 but carried by no record key, so the standard is context, not proof.
deps: ASSET-PLAN produces the blender row (producer BL-MODEL) and panel cite, blend_checks plan job produces the geometry probe, ASSET-REGISTER registers the blend, BL-MATERIAL/BL-ANIMATE consume it at sha downstream.

## Four lenses
category: asset builder, subgroup blender, one object geometry only — atomic at bucket 10, steps sum 10.
video-agnostic: no video material; panel cite and standards groups are the only context, reusable.
compartment: scene for one object with object_name exact-checked gives checkable identity.
information flow: PDF->assets label right, plan row -> blend + sha-tied record -> register; geometry truth and provenance do not flow, only typed self-report.

verdict: change
change: name the blend_checks geometry probe as a deliverable check (object exists, measured dims/origin match record within minted tolerance) so un-HELDing on blend_checks adds proof; until then dims [999,999,999] seals
change: record carries panel_cite (exact-checked vs minted <panel_cite>) and, for the found-model branch, S4/S5 provenance keys required by the check, so provenance is provable downstream
