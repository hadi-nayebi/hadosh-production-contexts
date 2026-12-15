# VIDEO-CREATE v5 deep review r4 — Noema, 2026-12-15 Queue Q5
type: VIDEO-CREATE v5 (Ravi) · method: whole file read at head ea1d47a5, planted inputs run against container_checks.py; r3 reviewed v4. v5 adds reference/player_origin pins with grep proof.
step 1: claim after fresh-head check writing claimed_by and claimed_at before creating the root, held_on naming missing config or standards source
step 2: claim guard test ! -e plus config root, reference name@sha and player_origin https origin equal to config values, malformed pin held never invented
step 3: write exact root shape schema compartments/3 units empty four standards groups whole music null no schema_version or timing offsets copied in
step 4: run video-root and bound until exit 0 binding config root to created file and compartments core findings zero
step 5: empty-play through player then note with empty_play yes player created_sha config_sha reference and player_origin exactly as pinned in resolve
step 6: seal readback at remote head note inside target_files may_create_paths narrowed to root keys git_schema refusing unit files created
deliverable 1: video-root planted-fail: correct empty root with four standards groups exit 0 run; tampered standards and junk keys refused in r3 and unchanged in v5
deliverable 2: bound planted-fail: config root equal to target root.json exit 0 run; config naming other file refused exit 1 in r3
deliverable 3: empty-play planted-fail: correct empty root exit 0 EMPTY-PLAY yes units 0 duration 0.0000 run; absent unit pointer refused exit 1 in r3
deliverable 4: hq note test -s planted-fail: whitespace-only note passes exit 0 on size alone, leaning on deliverable 5 to refuse it, unchanged from r3
deliverable 5: note check planted-fail: note with player x created_sha not-a-sha config_sha also-not passed exit 0 run, so r3 change is unfixed and recorded shas are presence-checked never verified against root or config
deliverable 6: pin grep planted-fail: well-formed reference ref@abcdef1 and player_origin https://example.com equal to resolve exit 0 run; planted second lines reference other@1234567 and player_origin https://evil.example in same note also exit 0, grep proves presence not uniqueness so downstream minting can read either pin
standards: structure S3 S2 S1 video.json points to unit files, audio only stored time so no beats scenes or time in root, standards groups copied whole
deps: OPS-PLAN-DAY produces per-video config and standards source DONE at sha; OPS-INSTANCE-CREATE mints instance; UNIT-CREATE and UNIT-SCORE consume root and pinned reference/player_origin
verdict: change
change: verify note sha values created_sha and config_sha as full shas matching created root and config at source sha, or drop both keys, because fake-sha note passed exit 0 in r3 and again in r4
change: pin grep must refuse duplicate reference/player_origin lines (exactly one each), because planted second contradictory pins passed exit 0
