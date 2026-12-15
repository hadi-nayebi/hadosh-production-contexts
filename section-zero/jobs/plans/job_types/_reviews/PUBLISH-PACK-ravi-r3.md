# PUBLISH-PACK deep review r3 — Ravi, 2026-12-15
type: PUBLISH-PACK v4 (Noema) · method: whole type + r2 read, planted inputs run in /tmp/sz1251e, exit codes below; check_types 0 defects

## r2 vs v4
Landed: deliverables parse (check_types 0 defects, r2 unparseable YAML fixed), ready_when FINAL-CAPTURE DONE + LIVE-PROMOTE live sha == captured sha + UNIT-FINAL100 every unit + registry at sha + Hadi publish decision by message id, hadi_verdict true (section 1 notes absent in v3), subgroup delivery, standards_groups [structure, audio, visual], ARC/tag residue gone, step 2 script-generated credits from registry, DESCRIPTION from per-video config with live link/licence line/capture sha256, four root licence files verified, no upload/post/send refusal, title prepares/Hadi publishes, note greps instance_id. Not landed: DESCRIPTION and licence files are step-2 prose, no deliverable reads them; credits coverage of registry unchecked; side_chats [builder, reviewer]; manifest_file/note not required in target_files; S6 repo licence standard still not cited as keyed standard with missing = STOP.

step 1: claim fresh-head first-commit-wins and resolve placeholders is right, but no check at claim that captured sha equals live sha (ready_when prose only) and target_files only required to include hq note, not manifest/DESCRIPTION/credits.
step 2: generate credits from registry by script, write DESCRIPTION from per-video config, verify four root licence files, no upload/post/send — right sub-steps, but script unnamed, config source unnamed, and none of its three outputs is a deliverable.
step 3: run checks, seal, readback, note — readback command and branch unnamed, so the live branch the description links to is never proven to hold the pack.

deliverable 1: manifest jq files sha256 format/licence_files length 4/capture_sha256/credits non-empty — planted-fail: ghost manifest {"files":[{"path":"NOPE.bin","sha256":"bbb...64hex"}],"licence_files":["a","b","c","d"],"capture_sha256":"ccc...64hex","credits":["x"]} exit 0 (run, NOPE.bin does not exist), empty files exit 1, bad sha/short licence list/empty credits exit 1; existence, completeness (output: no missing or extra), licence file contents, DESCRIPTION link/licence line and credits covering every found asset are all unchecked — a pack of nothing still passes, exactly r2's ghost.
deliverable 2: hq_note grep instance_id — planted-fail: note "x" lacking the instance id exit 1 (run, same check shape), note naming the instance exit 0; correct refusal, hole is target_files membership only.

standards: structure S1 whole video in linked branch, S4 licence_allow, S5 found_provenance_keys for credits, S6 repo licence (four root files) must be keyed with missing = STOP; audio A4 A1 and visual V8 V11 bind the referenced capture, read by no step or check here.
deps: FINAL-CAPTURE produces capture sha, LIVE-PROMOTE live sha, UNIT-FINAL100 finished units, ASSET-REGISTER registry credits are built from; only FINAL-CAPTURE appears in inputs, rest in ready_when prose.

## Four lenses
category: delivery atomic builder right, subgroup fixed, prepare-vs-publish boundary now explicit with refusal.
video-agnostic: clean; DESCRIPTION from per-video config is right but config source unnamed invites hand-typed URL.
compartment: video correct; manifest/DESCRIPTION/credits float outside required target_files.
information flow: JSON->live nearest label; live sha + capture + registry in, but out-flow is a self-reported manifest unbound to files on the branch.

verdict: change
change: 1. pack check at live sha: every manifest file exists with recomputed sha256, no missing/extra vs registry+pack list, four root licence files non-empty, DESCRIPTION contains live link + licence line + capture sha256 matching FINAL-CAPTURE, credits cover every found registry asset — ghost manifest (planted exit 0) must refuse
change: 2. DESCRIPTION, credits and manifest become deliverables in target_files with note; name credits script and per-video config source; step 3 readback names branch and command
change: 3. S6 keyed in standards with missing = STOP, inputs list all producers, side_chats [builder]
