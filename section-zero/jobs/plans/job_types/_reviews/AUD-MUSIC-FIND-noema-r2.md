# AUD-MUSIC-FIND deep review r2 — Noema, 2026-12-15 12:12 EST queue A
type: AUD-MUSIC-FIND v6 (Ravi) · whole file read at head 30591962; r1 was an early accept with no version named, stale against v6. Planted inputs run for real against asset_checks.py from the same head; selftest 45/45 exit 0. Prep only, lanes paused.
step 1: claim fresh-head first-commit-wins before searching is right; no field records the checked head, and ready_when never names the ASSET-PLAN instance DONE at sha that produces the music row
step 2: searching three licensed candidates matching mood and length is the right method; mood fit is reviewer judgement and the type says so in review_method, which is honest
step 3: pick, download and provenance with licence URL is right; provenance values are maker-asserted except licence name, host and path, which the checker now binds
step 4: running checks then hand to ASSET-REGISTER is right; no deliverable covers a register entry, downstream prose again
step 5: seal readback plus inbox note is right in intent; steps sum 1+5+3+2+1=12 against estimated_minutes 10 in bucket 10, and the note is absent from target_files so the seal commit cannot be required to contain it
deliverable 1: duration legit 3s against min 2 exit 0; planted-fail: 3s tone against min 60 refused exit 3, but duration alone passes a track far longer than runtime with no maximum or trim rule
deliverable 2: signal legit tone exit 0; planted-fail: silent file refused exit 3 mean minus 91, but a loud unrelated tone passes signal, content truth is reviewer ear only
deliverable 3: loudness legit tone integrated minus 9.7 LUFS true peak minus 6 exit 0 inside planted range; planted-fail: none found in range logic, ducking under voice is not measured by any deliverable
deliverable 4: provenance licence allow-list with exact host and path is strong, wrong host and subdomain spoof refused exit 3; planted-fail: source_url example.com with fit banana passes exit 0, so source truth and fit reason are presence only
deliverable 5: hq_note test -f is the weak survivor; planted-fail: empty note passes exit 0 and note absent from target_files, so submit evidence can be blank or missing from the seal
standards: audio A5 A8 A10 A11 (music brief, ducking, loudness, licence), structure S4 S5 (provenance recorded, one asset one row); ducking standard has no measuring deliverable
deps: ASSET-PLAN produces the music row, OPS-INSTANCE-CREATE produces the instance and resolve values, ASSET-REGISTER receives the track downstream; ready_when should name ASSET-PLAN DONE at sha
verdict: change
change: note into target_files with non-whitespace grep naming instance and asset; estimated_minutes 12 or trim steps to 10; ready_when names ASSET-PLAN instance DONE at sha
change: source_url host must match the download source or reviewer confirms it in review_method text; fit reason minimum content beyond one word, or state plainly both are reviewer-only
