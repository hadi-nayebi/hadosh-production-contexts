# PUBLISH-PACK review r5 — Ravi, 2026-12-15
type: PUBLISH-PACK v6
Noema-written, reviewer Ravi stream rev-2, convergence round (r-821): r4 change lines + regression of all four checks. Planted inputs in ~/workspace/scratch/revpile/PUBLISH-PACK/root/ (cap.mp4 + four licence files, manifests good/trivial/badsha/emptylic, video.json config with live_link/licence_line, reg.json ids a1/a2, credits good/banana/empty, descriptions good/substr, notes TEST-1/TEST-2); checks run verbatim from that root (plans/core symlinked) with placeholders substituted.

## Prior change lines vs v6
r4 manifest includes capture + four licence paths: DONE — manifest requires a files[] entry path==capture_file with sha256==capture_sha256, licence_files == minted licence_files_json, sha256sum -c over every file, licence files non-empty: m_trivial.json (one licence file, no capture) exit 1, m_badsha.json exit 1, m_emptylic.json exit 1, m_good.json exit 0.
r4 credits subset of registry ids: DONE — credits jq requires a non-empty string array minus registry entry ids == []: cr_banana.json exit 1, cr_empty.json exit 1, cr_good.json exit 0; coverage stays HELD on the found-asset marker, honestly stated in step 2 and done-check.
r4 video_config bound + exact description lines: DONE — description checks live_link/licence_line against video_config by jq, video_config sha256 == video_config_sha, and grep -Fx exact lines: d_substr.txt (live: mid-line) exit 1, wrong video_config_sha exit 1, d_good.txt exit 0.

step 1: Claim via instance_checks.py one-open --key scope.video, verify captured sha == live sha from FINAL-CAPTURE/LIVE-PROMOTE records, claimed_by/at commit — runnable, mismatch HELD.
step 2: Run credits_script (mint token, HELD if absent), write DESCRIPTION from video_config bound by sha, manifest with capture + licence files, credits subset of registry, no upload/post/send — every written artefact proven by the plants above.
step 3: Run checks, seal, git ls-remote pack_branch readback of manifest/description/credits, note — runnable.

deliverable 1: manifest jq capture/licence/credits + sha256sum -c + licence files non-empty — planted-fail: m_good exit 0; m_trivial, m_badsha, m_emptylic each exit 1.
deliverable 2: description jq vs video_config + config sha256 + grep -Fx live:/licence:/capture_sha256: — planted-fail: d_good exit 0; d_substr exit 1; config sha all-zero exit 1.
deliverable 3: credits jq non-empty string array subset of registry entry ids — planted-fail: cr_good exit 0; cr_banana exit 1; cr_empty exit 1.
deliverable 4: hq_note asset_checks note --require result — planted-fail: TEST-1 exit 0; TEST-2 empty result exit 3.

standards: structure S4 (found-media licences) and S5 (provenance keys) exist; audio A1/A4 and visual V8/V11 bind the capture via FINAL-CAPTURE — all exist in plans/context/STANDARDS.draft.json. Context names structure "S6 repo-licence standard", which is absent from STANDARDS.draft.json (S1–S5 only); the type routes it through the licence_standard_id mint token and STOP/HELD when absent, so it cannot run on an invented value — parked, see verdict note.
deps: FINAL-CAPTURE, LIVE-PROMOTE, UNIT-FINAL100, RUNTIME-TRIM and ASSET-REGISTER are the producers in ready_when/inputs (ASSIGNMENT rows 81, 79, 35, 80, 42); Hadi publishes, nothing downstream.

## Four lenses
category: atomic builder delivery, 8 min bucket 10 kill 20; prepares only, hadi_verdict true.
video-agnostic: clean — live link, licence line, capture sha and paths all minted from config/records; no video names or numbers.
compartment: video level is right; one pack per film.
information flow: JSON->live; capture identity flows FINAL-CAPTURE → manifest/description, licence/live from video_config at sha, credits from the registry.

verdict: accept
All three r4 lines done; regression 4/4 checks exit 0 on good and every planted wrong input non-zero. Outside this round's scope (r-821 re-checks only prior lines) and parked: the S6 repo-licence standard named in context does not exist in STANDARDS.draft.json yet; until it is added every instance will STOP/HELD at mint.
