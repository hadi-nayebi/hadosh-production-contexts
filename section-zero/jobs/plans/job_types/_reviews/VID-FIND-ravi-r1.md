# VID-FIND v1 — Ravi deep review r1 (2026-12-15, prep sprint)

Whole file read; deliverable checks run for real with planted inputs (below).

step 1: claim-first-commit-wins is right, but the ASSET-PLAN row it serves (planned length, frame size, panel cite) is not pinned in instance_fill/source, so any footage can be claimed against any row
step 2: "find footage; licence" names no source pool, no licence terms that pass (commercial use, attribution, editorial-only refused), no minimum resolution/duration/fps against the plan row, and no provenance record shape
step 3: seal plus remote readback is right, but readback never re-probes the sealed clip (resolution/duration/fps) or re-checks the licence record against the source page

deliverable 1: jobs.py check only proves changed files equal target_files and JSON pointers stay inside target_paths; the clip is never probed. planted-fail: ran it on {"licence":"none","resolution":"320x240","duration_s":0.1} — CHECK PASS exit 0; unlicensed thumbnail-length footage passes, non-JSON clip target skipped entirely
deliverable 2: hq_note check is bare test -f, proves existence only. planted-fail: empty submit note passes exit 0 (ran it); use test -s plus instance_id grep

standards: V8 (at least render-frame size — found footage below frame size must be refused at find time, not discovered at VID-EDIT) V9 (provenance keys non-empty — source URL, licence, author/id recorded) V11 (video checks sample frames for real content — find should pre-check sampled frames, not hand VID-EDIT a blank clip)
deps: ASSET-PLAN produces the row — named, good, but ready_when must pin the row (planned length/frame/panel) like VID-EDIT's ready_when already does; consumer VID-EDIT requires this instance DONE and registered approved via ASSET-REGISTER

Lenses:
- category: atomic builder is right; licence verification is a check, not a step-2 noun — it needs pass/refuse terms.
- video-agnostic: clean; licence/resolution thresholds belong in visual standards.
- compartment: declared scene, but found footage registers at unit like other assets; scene placement is JSON's job — align with ASSET-REGISTER compartment.
- information flow: PDF->assets is right via the plan row's panel cite; provenance flows source->manifest (V9).

verdict: change
change: deliverable 1 check probes the clip: resolution >= frame size (V8), duration >= planned length, fps stated, sampled-frame content per V11, licence record complete with passing terms and source URL (V9); planted unlicensed 320x240 input must exit nonzero
change: step 2 names source pool and licence pass/refuse terms; instance pins ASSET-PLAN row id+sha; deliverable 2 test -s plus instance_id grep
