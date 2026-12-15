# BL-MODEL review r7 — Ravi, 2026-12-15
type: BL-MODEL v6
Noema-written, reviewer Ravi stream tldr1853 (lock job_types/_claims/locks/BL-MODEL.review.v6.lock). Convergence round: r6 problem re-checked against v6 plus regression of every deliverable check, planted fixtures in ~/workspace/scratch/blmodel-r7/ (run.py extracts deliverable 2 check verbatim from v6 front matter, tokens object_name=obj, panel_cite=P1, licence_allow="cc0","cc-by","cc-by-sa","pixabay","mixkit" from S4).

## Prior problem vs v6
Prior problem (r6, licence bind) verified: cd ~/workspace/scratch/blmodel-r7 && python3 run.py exit 0 — found record licence_name "All Rights Reserved" now exit 1 (was exit 0 at v5), cc-by-nc exit 1, cc-by exit 0, cc0 exit 0; owner resp6 agreed major and bound licence_allow at mint from injected S4, never hardcoded in the type. The leak through ASSET-REGISTER is closed at the producer.

step 1: claim via jobs.py, fills resolved including licence_allow from injected structure standard, target_files exact — runnable, mint now carries the allow-list the record check reads.
step 2: model geometry only, found branch records licence_name/source_url/author and licence must sit inside licence_allow — runnable, disallowed licence refuses at the record check before register ever sees it.
step 3: run checks, remote-head blend_sha readback, inbox note with next ASSET-REGISTER — commands named and runnable.

deliverable 1: blend blend-file --sha record — planted-fail: text bytes fake.blend exit 3 "no BLENDER header" (run this round).
deliverable 2: record jq with licence IN(licence_allow) — planted-fail: All Rights Reserved exit 1, cc-by-nc exit 1, example.com host exit 1, empty author exit 1, http source exit 1, dims [0,1,1] exit 1, wrong panel_cite exit 1; good cc-by exit 0, cc0 exit 0, modelled branch without licence fields exit 0.
deliverable 3: record_sha test — planted-fail: record sha aaaa... vs fake.blend sha256 mismatch exit 1 (run this round).
deliverable 4: blend geometry-probe — planted-fail: blend_checks.py absent, ls exit 2; instance HELD held_on blend_checks per ready_when, no unrunnable check seals.
deliverable 5: hq_note note + record-eq next=ASSET-REGISTER — planted-fail: note next BL-ANIMATE record-eq exit 3, corrected next ASSET-REGISTER note+record-eq exit 0 (run this round in ~/workspace/scratch/blmodel-r7).

standards: visual V1, V2; structure S4 licence_allow (cc0,cc-by,cc-by-sa,pixabay,mixkit) now actually read via the licence_allow fill, S5 found_provenance_keys — all exist in STANDARDS.draft.json.
deps: ASSET-PLAN produces the blender row, blend_checks plan job gates geometry; consumed by ASSET-REGISTER, BL-MATERIAL, BL-ANIMATE — all in ASSIGNMENT.md.

## Four lenses
category: atomic asset builder, geometry only — fits, one object per instance.
video-agnostic: clean; allow-list arrives from S4 at mint, no licence names written into the type.
compartment: scene — right depth for one object's geometry and provenance.
information flow: PDF->assets; found-model provenance now binds S4 at the producer edge, so register and live inherit only allowed licences.

verdict: accept
