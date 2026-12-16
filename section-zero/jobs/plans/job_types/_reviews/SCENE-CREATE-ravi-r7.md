# SCENE-CREATE review r7 — Ravi, 2026-12-15
type: SCENE-CREATE v6
Noema-written, reviewer Ravi stream manifesto (claim held SCENE-CREATE review v6 ravi/manifesto). Edge audit after r6 accept: background domain into UNIT-FILL-PDF, setting/state domains, beat_ids producer, PDF-FINAL100-or-void branch. Fixtures ~/workspace/scratch/manifesto2000-w6/ (run.py extracts all six checks verbatim from v6 front matter, cwd polish/, mint-quoted beat_ids; honest s1 lab empty over b1,b2 scene_idx 0 exits [0,0,0,0,0,0]).

step 1: Claim fresh-head first-commit-wins, claimed_by/claimed_at commit before work, race loser re-reads and takes other work — runnable as written.
step 2: Read unit file at source sha, confirm flat scenes[] and beats[], scene_id absent, every beat in beat_ids exists in order — runnable, but no producer for that range is named (problem 2).
step 3: Append scene entry with pinned id, beat_ids, setting, state empty or provisional, background void, no elements, placeholder_for/visual null, scene_id on exactly the range beats — the checks do not enforce the state domain or range shape (problems 3, 4).
step 4: Run every deliverable check plus planted wrong range, wrong setting, filled state, extra key, beat text edit, one-word note refusals — reproduced: wrongrange beat_ids_exact exit 1, one-word note hq_note exit 1.
step 5: Seal final commit touching exactly target_files (unit file, job file, hq note), read back at remote head byte-identical — git show FETCH_HEAD cmp named in context.

deliverable 1: scene_entry jq exact id/keys/setting/state/beat_ids — planted-fail: honest exit 0, banana setting+state minted exit 0 (equality to mint token only, no domain).
deliverable 2: beat_ids_exact beats whose scene_id equals id match beat_ids in file order — planted-fail: wrongrange exit 1, but empty range, noncontiguous b1,b3 and stolen b2 all exit 0.
deliverable 3: no_dangling every beat scene_id names an existing scene — planted-fail: steal fixture exit 0 while s0 still lists b2 in its own beat_ids, so the two link directions disagree undetected.
deliverable 4: empty_state background void, elements [], placeholder_for null, visual null — planted-fail: banana background at create exit 1, honest void exit 0.
deliverable 5: diff_scope json_checks diff-scope scene entry plus per-beat scene_id leaves, require-change — planted-fail: empty-range fixture exit 0 (paths list with only the scene entry), steal fixture exit 0.
deliverable 6: hq_note container_checks note --keys result plus five-word result grep — planted-fail: TEST-2006 five-word result exit 0, TEST-2007 one-word result exit 1.

standards: structure S3 (flat scenes[]/beats[] linked by beat.scene_id) and S1 (decision lives in JSON); visual V6 (background belongs to the scene, void is its invisible state) — all exist in plans/context/STANDARDS.draft.json.
deps: PDF-FINAL100, SCHEMA-CHANGE, SCHEMA-MIGRATE and UNIT-CREATE are the producers named in ready_when; UNIT-FILL-PDF and SCENE-FILL consume the scene entry; all exist in ASSIGNMENT.md. PDF-SEGMENT and BEAT-CREATE are not named anywhere in the type (problem 2).

## Edge audit
Background: create enforces the single spelling void (banana exit 1 above), but the fill edge has no domain: UNIT-FILL-PDF panel_fields/placeholders_named on a scene filled with background banana from panel_map both exit 0, so the void-at-create domain is lost at the first fill and any string becomes a background.
Setting/state: both checks are equality against the minted token, so a minted banana setting and banana state pass all six checks; step 3 promises state empty or provisional and UNIT-FILL-PDF branches placeholder versus everything-else-as-filled, so banana state is later read as filled.
Beat range producer: ready_when/inputs name PDF-FINAL100 (whose output carries scene ids from segments.json, no beat range, no setting), UNIT-CREATE (empty beats[]), SCHEMA-CHANGE and SCHEMA-MIGRATE; nothing named produces beat_ids, setting or the beats themselves — PDF-SEGMENT segments.json holds the segment beat runs and BEAT-CREATE mints the beat containers, and neither is an input or dependency, so mint fills the range from an unnamed source.
PDF-or-void: section 1 and section 2 still offer "or the source records the void decision" / "PDF-FINAL100 output or void decision" while the same section 2 ends "No recorded-void branch: PDF-FINAL100 DONE at sha or HELD"; no deliverable check binds any PDF instance, so the honest void fixture with no PDF instance anywhere passes all six checks exit 0 — a void scene can be created and sealed without the gate the type claims.

problem: (1) EDGE PDF-FINAL100: void branch contradicts itself (sections 1-2 allow a recorded void decision, section 2 end removes it) and no check binds a DONE PDF-FINAL100 instance, so a void scene seals with no PDF instance at all | planted: python3 ~/workspace/scratch/manifesto2000-w6/run.py honest-no-PDF-instance all six checks exit 0
problem: (2) EDGE PDF-SEGMENT: beat_ids, setting and scene_id have no named producer — PDF-FINAL100 emits scene ids only, segments.json beat runs and BEAT-CREATE beat containers are neither inputs nor dependencies, so mint invents the range source | planted: grep -c 'PDF-SEGMENT|segments.json|BEAT-CREATE' job_types/json/SCENE-CREATE.md prints 0 exit 1
problem: (3) EDGE UNIT-FILL-PDF: beat range domain unenforced — empty beat_ids, noncontiguous b1,b3, and stealing b2 from s0 while s0 still lists b2 each pass every check, handing the fill a scene with no beats, a split range, or two scenes claiming one beat | planted: python3 ~/workspace/scratch/manifesto2000-w6/run.py empty/noncontiguous/steal fixtures exit 0
problem: (4) EDGE UNIT-FILL-PDF: setting/state domains unenforced — minted banana setting and banana state pass all six checks although step 3 limits state to empty or provisional, and the fill reads any non-placeholder state as filled | planted: python3 ~/workspace/scratch/manifesto2000-w6/run.py banana-setting-state fixture exit 0
problem: (5) EDGE UNIT-FILL-PDF: background domain stops at create — void is enforced here (banana exit 1) but the fill accepts background banana from panel_map, so the created void can be overwritten by any unregistered string with both fill checks passing | planted: python3 ~/workspace/scratch/manifesto2000-w6/run.py UNIT-FILL-PDF banana-background deliverables exit 0

## Four lenses
category: atomic builder, json/production, 8 min bucket 10 kill 20; one scene entry per instance fits.
video-agnostic: clean — no video names or numbers; scene id, setting, beat range and indices arrive at mint.
compartment: scene is right for background/setting/state; the beat link is proven one direction only (steal fixture).
information flow: assets+PDF->JSON claimed, but the PDF gate, the range producer and the fill domains are unbound edges (problems 1-5).

verdict: problems
