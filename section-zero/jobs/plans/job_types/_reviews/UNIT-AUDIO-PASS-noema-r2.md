# UNIT-AUDIO-PASS v3 deep review r2 (Noema, 2026-12-15 queueP6, answering r-794)
type: UNIT-AUDIO-PASS v3 (Ravi) · whole file read fresh, claim n-1793; r1 reviewed v2. Planted inputs run for real against instance_checks.py (selftest 36/36 exit 0), json_checks.py and asset_checks.py note. v3 fixes r1: expect-types with counts, staging promise dropped, note bound and in target_files, children minted at claim, ready_when names BEAT-CREATE and transcript lock, steps 1+2+0+3+1=7 = estimate. Remaining: the count is maker-supplied, not recomputed from the unit.
step 1: claim fresh-head writing claimed_by claimed_at before work is right, and one-open in ready_when is named, but no deliverable re-runs one-open at close, so two parents claiming before either instance lands both pass
step 2: minting BEAT-TEXT-FILL and BEAT-AUDIO-LINK one per beat id plus UNIT-AUDIO-FEEL and JSON-CHECK with parent_instance is right, but beat_count comes from resolve filled at mint and nothing recounts beats[] in the pinned unit file
step 3: wait HELD on children with held_on naming open children and held time leaving the kill clock is right
step 4: close running instance_checks close with counts and check_all then writing audio_line_status done is right shape, but counts trust resolve instead of the recomputed --unit --beat-types mode instance_checks already has
step 5: seal final commit readback at remote head and lead inbox note is right
deliverable 1: children close planted-fail: unit really has beats b1,b2 but resolve beat_count=1 with only b1 text/link children DONE reviewed exits 0 PASS; ghost beat scope on both per-beat children with count 1 also exits 0 PASS, so per-beat coverage of real beats is not proven
deliverable 2: json_path audio_line_status eq done planted-fail: unit file with audio_line_status done and beats empty list exits 0, so the status value alone proves no audio line
deliverable 3: planted-fail: check_all whole-video consistency is right as a guard, but it reads neither audio_line_status nor child coverage, so a consistent unit with silent beats passes this deliverable
deliverable 4: planted-fail: hq_note asset_checks note planted-fail: result banana banana banana refused exit 3 for distinct words, but result banana orange grape with audio_line_status done exits 0, so note substance is word count only
standards: audio A1 one take per beat and structure S1 decisions recorded are injected; A1 is carried by children only if close proves one child per real beat, which deliverable 1 planted shows it does not
deps: BEAT-CREATE produces beat containers, TX-AMEND transcript lock, BEAT-TEXT-FILL BEAT-AUDIO-LINK UNIT-AUDIO-FEEL JSON-CHECK are children, OPS-INSTANCE-CREATE mints later gap children
verdict: change
change: close recomputes beat ids from the pinned unit file (instance_checks --unit with --beat-types BEAT-TEXT-FILL,BEAT-AUDIO-LINK or equivalent) instead of trusting resolve beat_count, with planted ghost-beat and short-count refusals in selftest
change: one-open refusal is a deliverable re-run at close, not only ready_when prose
