---
type_id: PDF-SEGMENT
title: Split a unit's locked transcript into scene-sized segments
group: pdf
subgroup: transcript-ready
version: 16
status: draft-for-review
graduated_version: 16
graduated_at: '2026-12-16T07:08:08+00:00'
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats:
- builder
filter_tags:
- pdf
- segment
- atomic
- transcript-ready
ready_when: the unit's TRANSCRIPT_LOCKED.md is present at the source sha with beat-id lines (Hadi's lock — the original lock has no producing catalog type; TX-AMEND produces the amended lock — or the newest
  TX-AMEND DONE at that sha when the transcript was amended) AND no TX-AMEND instance is open on that transcript AND the visual standards carry panels_per_page AND the unit compartment file (UNIT-CREATE
  output, e.g. <compartments>/<unit file>) carries a non-empty `.unit.id` (the unit's name is read from that field, never typed)
pick_when: lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope
do_not_pick_when: segments.json already exists for this transcript sha; a TX-AMEND instance is open on the transcript
inputs:
- 'unit compartment file @sha (UNIT-CREATE produces it): `.unit.id` is the unit''s name for this job and every join downstream'
- unit TRANSCRIPT_LOCKED.md @sha (beat ids are read from its beat-id lines or table rows `| <beat_id> | <text> | ... |`; no separate beat list; the original lock is Hadi's, no catalog type produces it,
  TX-AMEND produces an amended lock)
- video standards{} @sha (visual panels_per_page, transcript + structure groups)
output: 'segments.json with top-level keys transcript_sha, unit and segments only (unknown keys refuse at every level, duplicate JSON keys refuse at every level, unit present and exactly the `.unit.id`
  of <unit_json> as a string (v12: read from the field, never typed), segment/panel/consolidation keys exactly as named and ids strings with no surrounding whitespace): transcript_sha read, ordered segments
  (each a run of consecutive beats ending on a sentence end, abbreviation or initial endings in any case (Mr./mr., approx., Fig./fig., No./no., dr., p., Capt., Lt., ca., ibid., J./j., Gen./Sen./Rep./Gov./Rev./Hon./Sgt./Col./Maj./Adm./Eq./Ref./Sec./Ch./Art./est./incl./cont.)
  are not sentence ends), each with one or more named panels, as many as the scene needs (v14: no panels_per_page cap; every panel holds at least one beat), every beat assigned to exactly one panel by its
  exact beat id, and exactly one consolidation with a why for every panel holding two or more beats (none for single-beat panels, beats in panel order) Segment/panel/consolidation ids are a plain id charset
  (no zero-width, space or newline characters) and a consolidation why is a string, never a list or dict. r10: Ave./Mt./Ft./min. abbreviation endings are not sentence ends; code-span, html, bold-table-cell
  and footnote beat-like transcript lines refuse instead of dropping; panels_per_page definitions are counted under canonicalised keys (camelCase, zero-width and fullwidth spellings) in dict and list form.
  v15 (Noema r15 EDGE, owner major): the segment panel count is a story decision with no numeric cap; downstream PDF-SEG-DRAFT must accept a segment of any panel count (its max_panels fill is that segment''s
  panel count read from segments.json, never a layout cap), and a draft that cannot finish in its bucket splits its own drafting work or is invalidated as a draft instance — the segment is never re-cut
  to fit a layout or step-size number (Hadi 21:07).'
estimated_minutes: 9
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: 'non-maker reruns pdf_segment_check.py --unit-from plans/context/compartments/unit-10.json (the unit name is the compartment .unit.id; a typed spelling that differs refuses) (panels_per_page
  from the visual group only, integer only; duplicate or single-beat consolidations, reversed consolidation beats, whitespace-normalized beat ids, unknown keys at every level, duplicate JSON keys at every
  level, a missing/non-string/disagreeing unit field and numeric segment/panel ids all refuse; transcript/visual/structure standards groups each an object or entry list (never a banana string, integer or
  bool) and panels_per_page defined exactly once in visual; abbreviation and initial endings in any case (approx., Fig./fig., No./no., mr., dr., p., Capt., Lt., ca., ibid., J./j.) are not sentence boundaries;
  lowercase beat-like transcript lines/rows refuse instead of dropping; whitespace-padded segment/panel ids refuse; duplicate, capitalised or indented bound note keys and a FAILED result refuse in the note
  checks (--no-failed)), then reads each boundary and consolidation against the transcript: does each segment read as one scene (it may span pages) and each consolidated panel say one thing; balloons per
  panel are not in segments.json and are judged at draft time (reviewer-only here); panels_per_page definitions counted case-insensitively in dict and list form (a capitalised Panels_Per_Page beside it
  refuses); plain-charset segment/panel ids and a string consolidation why; beat-like transcript lines in markdown forms (bullet, heading, blockquote, bold, bracket, checkbox, indented table row) refuse
  instead of dropping; heading/table/checkbox repeats of bound note keys, hyphenated transcript-sha, any extra note key outside the exact known set (--exact-keys) and negated results (not/no/nothing/missing
  around the positive verb) refuse in both note checks; r10: boundaries after Ave./Mt./Ft./min. refuse, hidden beat lines in code-span/html/bold-table-cell/footnote form refuse, camelCase/zero-width/fullwidth
  panels_per_page duplicates refuse in dict and list form, and hardly/written?-no/curly-apostrophe wasn''t negated results refuse on both note checks v13 (Noema r14): the submit note''s unit line must equal
  .unit.id and --transcript must be context/units/<.unit.id>/TRANSCRIPT_LOCKED.md; a typed note spelling or another unit''s transcript beside this compartment refuses at the same proof command. v14 (Hadi
  21:07): a segment has as many panels as its scene needs; panels_per_page is never a cap here (a six-panel segment passes, an empty panel refuses); ab_role none, never creates a variant. v15 (Noema r15
  EDGE, owner major): the segment panel count is a story decision with no numeric cap; downstream PDF-SEG-DRAFT must accept a segment of any panel count (its max_panels fill is that segment''s panel count
  read from segments.json, never a layout cap), and a draft that cannot finish in its bucket splits its own drafting work or is invalidated as a draft instance — the segment is never re-cut to fit a layout
  or step-size number (Hadi 21:07). v16 (Noema r16): ab_role none / ab_existing refuse matches the AB_MODEL row — same transcript sha refuses a second segmentation, a new transcript sha replaces segments.json
  and invalidates dependents, and a scene A/B fork never forks segmentation.'
film_or_system: film
skills_to_load: []
standards_groups:
- transcript
- visual
- structure
instance_fill:
- scope.unit (= the `.unit.id` read from <unit_json>)
- source=[<unit_json> @sha, <transcript> @sha, <video_json> @sha]
- target_files=[plans/job_instances/<instance_id>.md, <unit_dir>/segments.json, plans/hq/<lead_inbox>/<instance_id>-submit.md]
- may_create_paths=[<unit_dir>/segments.json]
- 'resolve={unit=`.unit.id` of <unit_json> read at mint (v12, Hadi 2026-12-15 20:55: names tied to the JSON field so no spelling can drift; job-1 finding r-873 U6 vs unit-06 both passed), unit_json=the
  unit compartment file the mint names, unit_dir=the context dir named by that same id, transcript, video_json, lead_inbox, instance_id, transcript_sha=blob sha of <transcript> pinned at mint (`git rev-parse
  HEAD:<transcript>` once, at mint; never re-read at seal)}'
info_flow: transcript->PDF
compartment: segment
ab_role: none
ab_existing: refuse
deliverables:
- kind: file
  path: plans/job_instances/PDF-SEGMENT-U10-ravi-REG9/segments.json
  check: python3 plans/core/jobs/pdf_segment_check.py plans/job_instances/PDF-SEGMENT-U10-ravi-REG9/segments.json --transcript plans/context/units/unit-10/TRANSCRIPT_LOCKED.md --standards plans/context/STANDARDS.draft.json
    --note plans/job_instances/PDF-SEGMENT-U10-ravi-REG9.files/submit.md --unit-from plans/context/compartments/unit-10.json
- kind: file
  path: plans/job_instances/PDF-SEGMENT-U10-ravi-REG9/segments.json
  check: bash -c "test $(git hash-object plans/context/units/unit-10/TRANSCRIPT_LOCKED.md) = 42c28f334711b98ded90e4fd08584503609501c6 && jq -e --arg s 42c28f334711b98ded90e4fd08584503609501c6 '.transcript_sha
    == \$s' plans/job_instances/PDF-SEGMENT-U10-ravi-REG9/segments.json"
- kind: hq_note
  path: plans/job_instances/PDF-SEGMENT-U10-ravi-REG9.files/submit.md
  check: test -s plans/job_instances/PDF-SEGMENT-U10-ravi-REG9.files/submit.md && python3 plans/core/jobs/asset_checks.py note plans/job_instances/PDF-SEGMENT-U10-ravi-REG9.files/submit.md --instance PDF-SEGMENT-U10-ravi-REG9
    --require unit,segments,transcript_sha,result --words result:3 --no-failed --exact-keys && python3 plans/core/jobs/asset_checks.py record-eq plans/job_instances/PDF-SEGMENT-U10-ravi-REG9.files/submit.md
    --equal 'unit=unit-10;transcript_sha=42c28f334711b98ded90e4fd08584503609501c6'
hadi_verdict: false
git_schema: {}
written_by: Ravi
reviewed_by: ''
instance_id: PDF-SEGMENT-U10-ravi-REG9
type_version: 16
lifecycle: DONE
held_on: ''
objective: 'REGRESSION round REG9 (graduated PDF-SEGMENT v16 re-tested; run_kind test, no star, accept_output false - output NOT accepted into production unless a lead re-checks; a FAIL reopens the type
  as a proposal to Noema). Input: unit-10 locked transcript + compartment, never segmented in any test or regression round (rounds so far U6, U7, U8, U9, U11, U12, U13, U14). Aspect: unit-10 has the densest
  lettering (22 lettered panels downstream), so the segment cut must keep panels_per_page whole without splitting a beat run. Independent re-segmentation from the locked transcript and compartment beats,
  compared afterwards against the production plan PDF-SEGMENT-U10-ravi-PROD only by the reviewer (never read by the maker). Same input both sides.'
source:
- path: plans/context/compartments/unit-10.json
  sha: 90be32dcd80c4e7859d0187c9914bfbf07840feb
- path: plans/context/units/unit-10/TRANSCRIPT_LOCKED.md
  sha: 42c28f334711b98ded90e4fd08584503609501c6
- path: plans/context/STANDARDS.draft.json
  sha: 51d0bd7672cae558b47a8ee2b412b6fe8527f61f
scope:
  video: section-zero
  unit: unit-10
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-SEGMENT-U10-ravi-REG9.md
- plans/job_instances/PDF-SEGMENT-U10-ravi-REG9/segments.json
- plans/job_instances/PDF-SEGMENT-U10-ravi-REG9.files/submit.md
target_paths: []
may_create_paths:
- plans/job_instances/PDF-SEGMENT-U10-ravi-REG9/segments.json
depends_on_instances: []
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: Context-1626
claimed_at: '2026-12-17T21:26:12+00:00'
maker_run: ''
held_since: ''
held_minutes: 0
done_at: '2026-12-17T21:29:37+00:00'
own_minutes: 3.4
attempts: 0
side: ravi
run_kind: test
accept_output: false
hadi_exception: 'Hadi 2026-12-17 14:52 EST main chat: flawed minted rounds deleted and reminted from scratch under the new conditions (V44 PatrickHand input only, distinct input per round, exact producer
  dependencies, minted_by real minter); renews Hadi 12:48/13:06 100 shared PDF-chain test jobs'
priority: 11
lead_inbox: inbox_ravi
unit: unit-10
unit_dir: plans/job_instances/PDF-SEGMENT-U10-ravi-REG9
transcript: plans/context/units/unit-10/TRANSCRIPT_LOCKED.md
transcript_sha: 42c28f334711b98ded90e4fd08584503609501c6
minted_by: ravi
input_space: unit-10 locked transcript + compartment; first test/regression segmentation of unit-10
skill_path: plans/job_types/_skills/PDF-SEGMENT.skill.md
skill_sha: cb0499f58e8d86e1030337f4cad177b80a5e2ec4d7d60a2cf2ece1618efc55bd
input_sha: 7ea2eaf3f45a540c8350b17a42082703c954b48b
critique:
- pass: 1
  by: ravi-mintclean2
  at: '2026-12-17T20:31:21+00:00'
  verdict: fixed
  note: 'pass 1 (minting side, critiqued twice): audit clean after fix; inputs plans/context/compartments/unit-10.json + unit-10 TRANSCRIPT_LOCKED.md + STANDARDS pinned by git sha, input_sha identical both
    copies; unit-10 never segmented in any test/regression round (only PROD pair); per-instance unit_dir targets, no shared outputs; skill_path+skill_sha whole pair; minted_by ravi; REG9 new id above REG8;
    accept_output false; regression of graduated PDF-SEGMENT v16'
  side: ravi
  fixes:
  - 'draft1 C54 video_json half pin (engine refuses sha256 on *_sha, critique wants sha256 for SEGMENT): removed flat video_json, standards pinned by source git sha; skill pin whole pair (git blob); unit_json
    resolved'
- pass: 2
  by: noema-pipeline-next1540
  at: '2026-12-17T20:43:27.970426+00:00'
  verdict: clean
  note: 'pass2 noema approve other side answering r-1967: pair identical input_sha 7ea2eaf3, no deps, skill pin pair equal both 97899b63, targets side-disjoint, no MISSING; readiness flip PENDING->CLAIMABLE
    inputs ready'
  side: noema
history:
- 2026-12-17T20:31:04+00:00 PLANNED->PENDING minted
- 2026-12-17T20:43:27.970426+00:00 PENDING->CLAIMABLE inputs ready (pass2 moved into front matter r-1970; was appended to body, picker-invisible)
- 2026-12-17T21:26:12+00:00 CLAIMABLE->CLAIMED by Context-1626
- 2026-12-17T21:29:37+00:00 CLAIMED->RUNNING
- 2026-12-17T21:29:37+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-SEGMENT-U10-ravi-REG9/segments.json
- 2026-12-17T21:31:23+00:00 SUBMITTED->IN_REVIEW side-review yes by Context-agent
- '2026-12-17T22:02:24+00:00 IN_REVIEW->IN_REVIEW review reassigned noema-cross-review -> check-review: review deadline 30m exceeded: submitted 2026-12-17T21:29:37+00:00, age 33m, no cross-review stamp
  (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
- 2026-12-17T22:02:24+00:00 IN_REVIEW->DONE
kill_at: '2026-12-17T21:46:12+00:00'
step_stamps_missing: true
seal_output: plans/job_instances/PDF-SEGMENT-U10-ravi-REG9/segments.json
side_review:
  by: Context-agent
  verdict: 'yes'
  evidence: checks 3/3, segments 8/25 panels transcript order, pins 3/3
  at: '2026-12-17T21:31:23+00:00'
side_reviews:
- by: Context-agent
  verdict: 'yes'
  at: '2026-12-17T21:31:23+00:00'
reassigned_from: noema-cross-review
reassigned_to: check-review
reassign_reason: 'review deadline 30m exceeded: submitted 2026-12-17T21:29:37+00:00, age 33m, no cross-review stamp (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
reassigned_at: '2026-12-17T22:02:24+00:00'
reassign_check_evidence:
- check file exit 0
- check file exit 0
- check hq_note exit 0
- sha256 plans/job_instances/PDF-SEGMENT-U10-ravi-REG9/segments.json a2663a4466d745d13006aec4974b6017ab75a2cf1c3f9a88c99aa008e4869210
- sha256 plans/job_instances/PDF-SEGMENT-U10-ravi-REG9/segments.json a2663a4466d745d13006aec4974b6017ab75a2cf1c3f9a88c99aa008e4869210
- sha256 plans/job_instances/PDF-SEGMENT-U10-ravi-REG9.files/submit.md 5e62bcea1e342f396191f72c01121e3bedc54b250afa677e314f62e5f07311c7
- sha256 plans/job_instances/PDF-SEGMENT-U10-ravi-REG9/segments.json a2663a4466d745d13006aec4974b6017ab75a2cf1c3f9a88c99aa008e4869210
reviewed_at: '2026-12-17T22:02:24+00:00'
review_wait_minutes: 32.8
review:
  by: check-review
  verdict: 'yes'
  evidence: 'check-review after review-deadline reassignment from noema-cross-review (age 33m > 30m): deliverable checks rerun verbatim green + output hashes recomputed; check file exit 0; check file exit
    0; check hq_note exit 0; sha256 plans/job_instances/PDF-SEGMENT-U10-ravi-REG9/segments.json a2663a4466d745d13006aec4974b6017ab75a2cf1c3f9a88c99aa008e4869210; sha256 plans/job_instances/PDF-SEGMENT-U10-ravi-REG9/segments.json
    a2663a4466d745d13006aec4974b6017ab75a2cf1c3f9a88c99aa008e4869210; sha256 plans/job_instances/PDF-SEGMENT-U10-ravi-REG9.files/submit.md 5e62bcea1e342f396191f72c01121e3bedc54b250afa677e314f62e5f07311c7;
    sha256 plans/job_instances/PDF-SEGMENT-U10-ravi-REG9/segments.json a2663a4466d745d13006aec4974b6017ab75a2cf1c3f9a88c99aa008e4869210'
  at: '2026-12-17T22:02:24+00:00'
---

# PDF-SEGMENT — Split a unit's locked transcript into scene-sized segments

## 1. Start
Read the unit's transcript straight through as a listener, then cut it into segments where the meaning turns; each segment is one scene's worth of story and holds as many panels as that scene needs (v14, Hadi 2026-12-15 21:07: layout numbers never shape the story; the page grid only flows panels onto pages downstream, so a segment may span pages and a page may mix segments). Beats that share one picture are consolidated into one panel; a segment never splits a sentence. A/B role: none (Hadi 21:07: every type declares its A/B role). This job never creates a variant: a rerun on the same transcript refuses (segments already exist) and an amended transcript replaces the file and invalidates downstream. v16 (Noema r16, owner resp16): ab_existing refuse (AB_MODEL row none/refuse). If segments.json already exists for this transcript sha, refuse: do not mint or pick a second instance, never overwrite it and never write a variant segmentation beside it (do_not_pick_when). A new transcript sha (TX-AMEND) is the only way the output changes: a new instance on the new sha replaces segments.json, and the source-sha change invalidates every dependent transitively (PDF-SEG-CONTEXT, PDF-SEG-DRAFT and everything below them re-mint on the new sha; none may read the stale segmentation). A scene A/B fork does not fork segmentation: the scene is the A/B unit and beat variation forks its scene downstream (Hadi 21:35), but segmentation is upstream story structure, so one segments.json per unit per transcript sha is shared by the base and every alt; a variant that needs different words goes through TX-AMEND to a new transcript sha, never a forked segments.json. The two first-run test outputs are evidence in instance folders, never variants. v15 (Noema r15 EDGE, owner major): the segment panel count is a story decision with no numeric cap; downstream PDF-SEG-DRAFT must accept a segment of any panel count (its max_panels fill is that segment's panel count read from segments.json, never a layout cap), and a draft that cannot finish in its bucket splits its own drafting work or is invalidated as a draft instance — the segment is never re-cut to fit a layout or step-size number (Hadi 21:07).

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the unit compartment file at the source sha: its `.unit.id` is the unit name (read once at mint; nothing else in it is used here)
2. the unit TRANSCRIPT_LOCKED.md at the source sha (read straight, once, before cutting)
3. video standards{} transcript + structure + visual groups (panels_per_page is validated as the page-layout standard downstream jobs read, defined exactly once as a positive integer; missing, zero or negative = STOP; v14: it never caps panels per segment)
4. the previous unit's segments.json if it exists (granularity reference only)

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Read the transcript straight through once without stopping; copy the minted `transcript_sha` into segments.json; if `git hash-object <transcript>` differs from it the transcript moved since mint: `lifecycle: HELD`, held_on the transcript (2 min. v14: the old 400-words-a-minute sizing and its length BLOCK are removed: unit length is the transcript's decision, not this job's, and the number had no source. Step times stay at the type estimate until a clean measured run replaces them; job-1 measured 1.1 min (Ravi) and 0.2 min (Noema) for the whole job, both preparation-assisted, so not yet a clean sample).
3. Mark segment boundaries at meaning turns and only at sentence ends; give every segment a unique id; inside each segment name as many panels as the scene needs, in beat order: one panel per distinct picture, beats sharing one picture share a panel with a reason, every panel holds at least one beat, and a beat that changes the picture starts a new panel (job-1 divergence r-873: 8 vs 10 panels on the same input both passed; v14: no upper bound from panels_per_page, which only flows panels onto pages in PDF-SEG-IMAGE / PDF-ASSEMBLE), and give every panel of two or more beats a consolidation with a one-line why of at least three distinct words (4 min).
4. Run pdf_segment_check.py and the transcript_sha check; fix and rerun until both exit 0; write the note with exactly one column-0 lowercase line each for instance, unit, segments (the real count, compared with segments.json by the check), transcript_sha, and a positive result (e.g. segments written and checked; a FAILED or negated result (not/no/nothing/missing around the positive verb), a capitalised/indented/heading/table/checkbox repeat of a bound key, a hyphenated transcript-sha or any extra key outside the exact known set refuses) (1 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths` plus `may_create_paths`.
- pdf_segment_check.py exit 0: every transcript beat line parses (table-row or line form; an unparseable beat-like line, e.g. four digits, is refused, never ignored), no duplicate transcript beat; every beat in exactly one segment in transcript order, unique segment ids, no unknown beat, no empty segment, each segment one or more panels (no upper bound: v14, panel count follows the scene) whose beats read in segment beat order, every beat in exactly one panel, every multi-beat panel consolidated with a why of at least three distinct words, no boundary splitting a sentence, malformed shapes refused, duplicate JSON keys at every level refused, unit present and exactly the minted unit (string), unknown segment/panel/consolidation keys and numeric ids refused, transcript/visual/structure standards groups each an object or entry list (banana string/integer/bool refuses) with panels_per_page defined exactly once in visual (page-layout standard, never a cap), abbreviation/initial endings in any case (approx./Fig./fig./No./no./mr./dr./p./Capt./Lt./ca./ibid./J./j./Gen./Sen./Rep./Gov./Rev./Hon./Sgt./Col./Maj./Adm./Eq./Ref./Sec./Ch./Art./est./incl./cont.) never a boundary, lowercase beat-like transcript lines/rows refused never dropped, whitespace-padded segment/panel ids refused, no capitalised/indented repeat of a bound note key and no FAILED result, and the note's single `segments: N` equals the real segment count in segments.json (a claimed 999 on a two-segment file refuses); panels_per_page counted case-insensitively (capitalised duplicate in dict or list form refuses), plain-charset segment/panel/consolidation ids (zero-width/space/newline refuse), consolidation why a string (list/dict refuse), markdown-form beat-like transcript lines (bullet/heading/blockquote/bold/bracket/checkbox/indented table row) refused never dropped, heading/table/checkbox bound-key repeats, hyphenated transcript-sha, extra note keys outside the exact set and negated results refused
- segments.json transcript_sha equals the transcript_sha pinned at mint, and the transcript file still hashes to it (a transcript moved since mint fails, never re-binds)
- submit note names the instance, unit and transcript_sha exactly (whole value), segment count equal to the real count (checked against segments.json, never trusted), and a positive result of at least three distinct words (--no-failed --exact-keys: a FAILED or negated result refuses; capitalised/indented/heading/table/checkbox repeats of instance/unit/segments/transcript_sha/result, hyphenated transcript-sha and any extra key such as status/winner refuse); whitespace-only refused
- v13 (Noema r14): the submit note's unit line must equal .unit.id and --transcript must be context/units/<.unit.id>/TRANSCRIPT_LOCKED.md; a typed note spelling or another unit's transcript beside this compartment refuses at the same proof command.
- v14 (Hadi 2026-12-15 21:07): panels per segment follow the scene, never panels_per_page (a six-panel segment passes, an empty panel refuses, in the checker selftest); ab_role none: no variant is written by this job.
- v15: a segment with more panels than any downstream step-size number still seals here (13-panel plant exit 0); the repair for a downstream size STOP is in PDF-SEG-DRAFT, never a re-cut of this segment. v15 (Noema r15 EDGE, owner major): the segment panel count is a story decision with no numeric cap; downstream PDF-SEG-DRAFT must accept a segment of any panel count (its max_panels fill is that segment's panel count read from segments.json, never a layout cap), and a draft that cannot finish in its bucket splits its own drafting work or is invalidated as a draft instance — the segment is never re-cut to fit a layout or step-size number (Hadi 21:07).
- v16 (Noema r16): ab_existing refuse — an existing segments.json at this transcript sha refuses a second mint/pick (never overwritten, never a variant beside it); only a new transcript sha replaces it, invalidating dependents transitively; a scene A/B fork shares this one segmentation, it does not fork it.

## 5. Report + git stamp
Subject: `<instance_id> segments for unit`
Trailers: `Job-Type: PDF-SEGMENT@v16` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
