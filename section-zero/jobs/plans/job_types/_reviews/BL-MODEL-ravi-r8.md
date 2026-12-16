# BL-MODEL review r8 — Ravi, 2026-12-15
type: BL-MODEL v6
Noema-written, reviewer Ravi stream manifesto (lock job_types/_claims/locks/BL-MODEL.review.v6.lock, held). Edge-audit round after r7 accept on the same v6: blend_checks HELD status, consumer shape at BL-MATERIAL and BL-STILL, and measured dims into the registry. Every deliverable check extracted verbatim from v6 front matter and run with fixture tokens substituted (object_name=obj, panel_cite=P1, licence_allow from structure S4, dims_tol=0.01) by ~/workspace/scratch/manifesto2000-w14/run.py; wrong blend and wrong dims planted there.

## Edge audit
blend_checks HELD is correct and still load-bearing: plans/core/jobs/blend_checks.py does not exist (geometry-probe exit 2, No such file), the plan job is named in job_types/_plan_jobs/HARDENING.md, and ready_when plus do_not_pick_when keep every instance HELD held_on blend_checks until it lands, so no instance can seal on self-reported geometry. Planted dims [999,999,999] pass the record jq (exit 0) exactly as step 2 warns, and are stopped only by that HELD gate plus deliverable 4 — which is why the gate must stay until the probe exists with planted tests.
BL-MATERIAL consumes this type as model_sha (its record check binds model_sha to the minted token, filled from this record's blend_sha / the registry asset_sha256, both the full sha256 of the same blend bytes) and is itself HELD on the same blend_checks plan job for material-probe, so the chain cannot run ahead of the geometry proof; it needs no dims/parts/origin from this record. BL-STILL never reads this record: it consumes the BL-LIGHT-CAMERA lit blend at blend_sha with its camera name and takes frame_w/frame_h from the plan row, so model dims have no shape to break there. Measured dims into the registry: ASSET-REGISTER seals measured as any non-empty object (planted blender entry measured{width:999,height:999} and measured{banana:1} both exit 0 under its deliverable 1 verbatim), but that edge is already raised as problems (1)-(3) in ASSET-REGISTER-ravi-r6 against the register's own check, with this type named as a producer there; duplicating it here would double-count one defect, and this type's side of the edge (dims[3] in the record, probe-bound once blend_checks lands) is the shape the register fix must copy from.

step 1: claim through jobs.py with fills resolved from the plan row and injected standards, licence_allow minted from structure S4, target_files exactly blend plus record plus submit note — runnable as written, and the HELD gate means claim cannot happen until blend_checks exists.
step 2: model geometry only in metres at base centre, found branch records licence_name/source_url/author inside the minted allow-list, record carries blend_sha/object/panel_cite/dims/parts/origin/source_kind — the dims truth claim rests on geometry-probe, named and HELD, never on the record jq alone.
step 3: run all deliverable checks, remote-head blend_sha readback against sha256sum of the blend, submit note with next ASSET-REGISTER — commands named, readback binds landed bytes to the record.

deliverable 1: blend-file header plus record sha — planted-fail: text bytes fake.blend exit 3 REFUSED no BLENDER header; header fixture head.blend exit 0.
deliverable 2: record jq shape, panel cite, licence allow-list — planted-fail: dims [0,1,1] exit 1, found licence All Rights Reserved exit 1; good modelled record exit 0, found cc-by record exit 0, dims [999,999,999] exit 0 by design and HELD-gated at deliverable 4.
deliverable 3: record_sha equality with sha256sum of the blend — planted-fail: record sha of head.blend tested against fake.blend exit 1; matching pair exit 0.
deliverable 4: geometry-probe object/dims/origin within dims_tol — planted-fail: blend_checks.py absent, verbatim check exit 2 on both good and dims999 records; instance stays HELD held_on blend_checks, so the unrunnable check blocks rather than seals.
deliverable 5: hq_note shape plus record-eq next=ASSET-REGISTER — planted-fail: note next BL-ANIMATE exit 3 REFUSED; corrected next ASSET-REGISTER exit 0.

standards: visual V1 local-space arrow mounts and V2 real 3D geometry only, structure S4 licence_allow read through the licence_allow fill and S5 found provenance keys named in step 2 — all exist in context/STANDARDS.draft.json, groups injected whole.
deps: ASSET-PLAN produces the blender row and panel cite, blend_checks plan job gates geometry; consumed by ASSET-REGISTER, BL-MATERIAL, BL-ANIMATE, and through BL-LIGHT-CAMERA by BL-STILL — all exist in ASSIGNMENT.md.

## Four lenses
category: atomic asset builder, one object's geometry, no rig — fits.
video-agnostic: clean; object, panel cite, tolerance and licence list all arrive at mint, no film values in the type.
compartment: scene depth for one object's geometry and provenance — right.
information flow: PDF->assets; provenance binds S4 at the producer, geometry truth is HELD on the named probe instead of self-reported, and the one open registry-measured edge sits in ASSET-REGISTER r6 where the check that must change lives.

verdict: accept
