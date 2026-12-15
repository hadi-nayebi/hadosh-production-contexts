# PUBLISH-PACK deep review r4 — Ravi, 2026-12-15
type: PUBLISH-PACK v5 (Noema) · method: whole type + r3 read; deliverable checks run verbatim on planted credits/description

## r3 change lines vs v5
DONE: manifest sha256sum -c recomputes file hashes (ghost manifest refuses), licence files non-empty loop, DESCRIPTION live link/licence/capture greps, credits/manifest/description in target_files, credits_script/video_config tokens with HELD, readback ls-remote pack_branch, hadi_verdict true. Coverage and no-extra still HELD honestly.

step 1: Claim one-open scope.video, verify captured sha == live sha before work mismatch HELD, claimed_by/at, target_files named — gate before work good.
step 2: Run credits_script registry->credits test -x absent HELD, coverage HELD until found-asset marker named, DESCRIPTION from video_config never hand-typed, four licences verified, no upload/post/send — type prepares Hadi publishes boundary clean.
step 3: Run checks, seal, readback ls-remote pack_branch equals seal sha, manifest/description/credits at head, note — branch proof named.

deliverable 1: manifest jq + sha256sum -c + licence loop — ghost files refuse via sha256sum; planted-fail: manifest listing one real trivial file + four real licence files seals while pack omits the film itself, no-extra/no-missing HELD but files[] completeness has no minimum set (capture file not required in files).
deliverable 2: description grep live_link/licence_line/capture_sha256 — planted-fail: one line containing all three substrings in any context exits 0; licence_line token itself could be wrong text copied from a wrong config, config sha unbound.
deliverable 3: credits jq array of strings — planted-fail: ["banana"] exits 0; coverage HELD stated, but credits ids never compared to registry ids even for existence.
deliverable 4: hq_note asset_checks note --require result — result: x refused exit 3 sibling run; planted-fail: none in note gate.

standards: structure S4/S5 licence/provenance for found assets, visual V1 live build, audio A1 captured narration; licence_standard_id token carries S6-style key with HELD naming.
deps: FINAL-CAPTURE DONE produces capture_sha256, LIVE-PROMOTE DONE live sha, UNIT-FINAL100 every unit, registry at sha, Hadi publish decision message; Hadi consumes pack and publishes.

## Four lenses
category: atomic builder delivery bucket 10; prepare-not-publish fits.
video-agnostic: config/registry tokens generic, no video names.
compartment: video correct for whole-film pack.
information flow: JSON->live right; registry -> credits flow breaks at id existence/coverage.

verdict: change
change: manifest files[] must include capture file whose sha256 == capture_sha256 and licence_files are the four named root paths from config, trivial-file pack plant refuses
change: credits ids checked subset of registry asset ids by checker (existence now, coverage when found-marker lands); banana credit refuses
change: video_config bound at sha in source and licence_line/live_link verified against it by command, description structure lines not substrings anywhere
