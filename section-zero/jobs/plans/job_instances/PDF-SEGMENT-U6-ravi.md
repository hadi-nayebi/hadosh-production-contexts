---
type_id: PDF-SEGMENT
title: Split a unit's locked transcript into page-sized segments
group: pdf
subgroup: transcript-ready
version: 10
status: draft-for-review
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
  TX-AMEND DONE at that sha when the transcript was amended) AND no TX-AMEND instance is open on that transcript AND the visual standards carry panels_per_page
pick_when: lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope
do_not_pick_when: segments.json already exists for this transcript sha; a TX-AMEND instance is open on the transcript
inputs:
- unit TRANSCRIPT_LOCKED.md @sha (beat ids are read from its beat-id lines or table rows `| <beat_id> | <text> | ... |`; no separate beat list; the original lock is Hadi's, no catalog type produces it,
  TX-AMEND produces an amended lock)
- video standards{} @sha (visual panels_per_page, transcript + structure groups)
output: 'segments.json with top-level keys transcript_sha, unit and segments only (unknown keys refuse at every level, duplicate JSON keys refuse at every level, unit present and exactly the minted unit
  as a string, segment/panel/consolidation keys exactly as named and ids strings with no surrounding whitespace): transcript_sha read, ordered segments (each a run of consecutive beats ending on a sentence
  end, abbreviation or initial endings in any case (Mr./mr., approx., Fig./fig., No./no., dr., p., Capt., Lt., ca., ibid., J./j., Gen./Sen./Rep./Gov./Rev./Hon./Sgt./Col./Maj./Adm./Eq./Ref./Sec./Ch./Art./est./incl./cont.)
  are not sentence ends), each with 1..panels_per_page named panels, every beat assigned to exactly one panel by its exact beat id, and exactly one consolidation with a why for every panel holding two or
  more beats (none for single-beat panels, beats in panel order) Segment/panel/consolidation ids are a plain id charset (no zero-width, space or newline characters) and a consolidation why is a string,
  never a list or dict. r10: Ave./Mt./Ft./min. abbreviation endings are not sentence ends; code-span, html, bold-table-cell and footnote beat-like transcript lines refuse instead of dropping; panels_per_page
  definitions are counted under canonicalised keys (camelCase, zero-width and fullwidth spellings) in dict and list form.'
estimated_minutes: 9
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: 'non-maker reruns pdf_segment_check.py --unit U6 (panels_per_page from the visual group only, integer only; duplicate or single-beat consolidations, reversed consolidation beats, whitespace-normalized
  beat ids, unknown keys at every level, duplicate JSON keys at every level, a missing/non-string/disagreeing unit field and numeric segment/panel ids all refuse; transcript/visual/structure standards groups
  each an object or entry list (never a banana string, integer or bool) and panels_per_page defined exactly once in visual; abbreviation and initial endings in any case (approx., Fig./fig., No./no., mr.,
  dr., p., Capt., Lt., ca., ibid., J./j.) are not sentence boundaries; lowercase beat-like transcript lines/rows refuse instead of dropping; whitespace-padded segment/panel ids refuse; duplicate, capitalised
  or indented bound note keys and a FAILED result refuse in the note checks (--no-failed)), then reads each boundary and consolidation against the transcript: does each segment read as one page and each
  consolidated panel say one thing; balloons per panel are not in segments.json and are judged at draft time (reviewer-only here); panels_per_page definitions counted case-insensitively in dict and list
  form (a capitalised Panels_Per_Page beside it refuses); plain-charset segment/panel ids and a string consolidation why; beat-like transcript lines in markdown forms (bullet, heading, blockquote, bold,
  bracket, checkbox, indented table row) refuse instead of dropping; heading/table/checkbox repeats of bound note keys, hyphenated transcript-sha, any extra note key outside the exact known set (--exact-keys)
  and negated results (not/no/nothing/missing around the positive verb) refuse in both note checks; r10: boundaries after Ave./Mt./Ft./min. refuse, hidden beat lines in code-span/html/bold-table-cell/footnote
  form refuse, camelCase/zero-width/fullwidth panels_per_page duplicates refuse in dict and list form, and hardly/written?-no/curly-apostrophe wasn''t negated results refuse on both note checks'
film_or_system: film
skills_to_load: []
standards_groups:
- transcript
- visual
- structure
instance_fill:
- scope.unit
- source=[<transcript> @sha, <video_json> @sha]
- target_files=[plans/job_instances/<instance_id>.md, <unit_dir>/segments.json, plans/hq/<lead_inbox>/<instance_id>-submit.md]
- may_create_paths=[<unit_dir>/segments.json]
- resolve={unit, unit_dir, transcript, video_json, lead_inbox, instance_id, transcript_sha=blob sha of <transcript> pinned at mint (`git rev-parse HEAD:<transcript>` once, at mint; never re-read at seal)}
info_flow: transcript->PDF
compartment: segment
deliverables:
- kind: file
  path: plans/job_instances/PDF-SEGMENT-U6-ravi/segments.json
  check: python3 plans/core/jobs/pdf_segment_check.py plans/job_instances/PDF-SEGMENT-U6-ravi/segments.json --transcript plans/context/units/unit-06/TRANSCRIPT_LOCKED.md --standards plans/context/STANDARDS.draft.json
    --note plans/hq/inbox_ravi/PDF-SEGMENT-U6-ravi-submit.md --unit U6
- kind: file
  path: plans/job_instances/PDF-SEGMENT-U6-ravi/segments.json
  check: bash -c "test $(git hash-object plans/context/units/unit-06/TRANSCRIPT_LOCKED.md) = 63f7522fd7cef2b69067ade0ec4d5b542379b90c && jq -e --arg s 63f7522fd7cef2b69067ade0ec4d5b542379b90c '.transcript_sha
    == \$s' plans/job_instances/PDF-SEGMENT-U6-ravi/segments.json"
- kind: hq_note
  path: plans/hq/inbox_ravi/PDF-SEGMENT-U6-ravi-submit.md
  check: test -s plans/hq/inbox_ravi/PDF-SEGMENT-U6-ravi-submit.md && python3 plans/core/jobs/asset_checks.py note plans/hq/inbox_ravi/PDF-SEGMENT-U6-ravi-submit.md --instance PDF-SEGMENT-U6-ravi --require
    unit,segments,transcript_sha,result --words result:3 --no-failed --exact-keys && python3 plans/core/jobs/asset_checks.py record-eq plans/hq/inbox_ravi/PDF-SEGMENT-U6-ravi-submit.md --equal 'unit=U6;transcript_sha=63f7522fd7cef2b69067ade0ec4d5b542379b90c'
hadi_verdict: false
git_schema: {}
written_by: Ravi
reviewed_by: ''
instance_id: PDF-SEGMENT-U6-ravi
type_version: 10
lifecycle: DONE
held_on: ''
objective: Split Unit 6 locked transcript into page-sized segments (first-run test job 1, Ravi side)
source:
- path: plans/context/units/unit-06/TRANSCRIPT_LOCKED.md
  sha: 63f7522fd7cef2b69067ade0ec4d5b542379b90c
- path: plans/context/STANDARDS.draft.json
  sha: 903f9070b37e40fd317949a1bc73db23c023922d
scope:
  video: section-zero
  unit: U6
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-SEGMENT-U6-ravi.md
- plans/job_instances/PDF-SEGMENT-U6-ravi/segments.json
- plans/hq/inbox_ravi/PDF-SEGMENT-U6-ravi-submit.md
target_paths: []
may_create_paths:
- plans/job_instances/PDF-SEGMENT-U6-ravi/segments.json
depends_on_instances: []
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: ravi-context
claimed_at: '2026-12-16T01:07:31+00:00'
maker_run: ''
held_since: ''
held_minutes: 0
done_at: '2026-12-16T01:08:39+00:00'
own_minutes: 1.1
attempts: 0
history:
- 2026-12-16T01:07:30+00:00 PLANNED->PENDING minted
- 2026-12-16T01:07:31+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-16T01:07:31+00:00 CLAIMABLE->CLAIMED by ravi-context
- 2026-12-16T01:08:29+00:00 CLAIMED->RUNNING steps 2-4
- 2026-12-16T01:08:39+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-SEGMENT-U6-ravi/segments.json
- 2026-12-16T01:22:57+00:00 SUBMITTED->IN_REVIEW by noema
- 2026-12-16T01:22:57+00:00 IN_REVIEW->DONE
- 2026-12-16T01:20:29+00:00 SUBMITTED->IN_REVIEW by noema
- 2026-12-16T01:20:29+00:00 IN_REVIEW->DONE
kill_at: '2026-12-16T01:27:31+00:00'
seal_output: plans/job_instances/PDF-SEGMENT-U6-ravi/segments.json
review:
  by: noema
  verdict: 'yes'
  evidence: 'cross-review PASS n-1939 wake2013: pdf_segment_check rerun PASS exit 0, transcript blob 63f7522f standards 903f9070 = packet pins, boundaries read vs locked transcript; divergences unit spelling
    (v11 pin + resp12 gate) + consolidation _later; engine stamp transcribed by ravi per n-1939/n-1940 request'
  at: '2026-12-16T01:22:57+00:00'
  second_evidence: queueR80 rerun D1 PASS exit0 D3 exit0 transcript blob 63f7522f eq pin; boundary read n-1939-wake2013 PASS
  second_at: '2026-12-16T01:20:29+00:00'
---

# PDF-SEGMENT — Split a unit's locked transcript into page-sized segments

## 1. Start
Read the unit's transcript straight through as a listener, then cut it into segments a reader can take in one page each. Beats that say one thing are consolidated into one panel; a segment never splits a sentence.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the unit TRANSCRIPT_LOCKED.md at the source sha (read straight, once, before cutting)
2. video standards{} transcript + structure + visual groups (panels_per_page is the only number this job checks; missing, zero or negative = STOP)
3. the previous unit's segments.json if it exists (granularity reference only)

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Read the transcript straight through once without stopping; copy the minted `transcript_sha` into segments.json; if `git hash-object <transcript>` differs from it the transcript moved since mint: `lifecycle: HELD`, held_on the transcript (2 min; sized for one unit, about 400 words a minute; a transcript that does not fit means the unit is mis-sized: seal BLOCKED with the word count).
3. Mark segment boundaries at meaning turns and only at sentence ends; give every segment a unique id; inside each segment name 1..panels_per_page panels in beat order, assign every beat to one panel, and give every panel of two or more beats a consolidation with a one-line why of at least three distinct words (4 min).
4. Run pdf_segment_check.py and the transcript_sha check; fix and rerun until both exit 0; write the note with exactly one column-0 lowercase line each for instance, unit, segments (the real count, compared with segments.json by the check), transcript_sha, and a positive result (e.g. segments written and checked; a FAILED or negated result (not/no/nothing/missing around the positive verb), a capitalised/indented/heading/table/checkbox repeat of a bound key, a hyphenated transcript-sha or any extra key outside the exact known set refuses) (1 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths` plus `may_create_paths`.
- pdf_segment_check.py exit 0: every transcript beat line parses (table-row or line form; an unparseable beat-like line, e.g. four digits, is refused, never ignored), no duplicate transcript beat; every beat in exactly one segment in transcript order, unique segment ids, no unknown beat, no empty segment, each segment 1..panels_per_page panels whose beats read in segment beat order, every beat in exactly one panel, every multi-beat panel consolidated with a why of at least three distinct words, no boundary splitting a sentence, malformed shapes refused, duplicate JSON keys at every level refused, unit present and exactly the minted unit (string), unknown segment/panel/consolidation keys and numeric ids refused, transcript/visual/structure standards groups each an object or entry list (banana string/integer/bool refuses) with panels_per_page defined exactly once in visual, abbreviation/initial endings in any case (approx./Fig./fig./No./no./mr./dr./p./Capt./Lt./ca./ibid./J./j./Gen./Sen./Rep./Gov./Rev./Hon./Sgt./Col./Maj./Adm./Eq./Ref./Sec./Ch./Art./est./incl./cont.) never a boundary, lowercase beat-like transcript lines/rows refused never dropped, whitespace-padded segment/panel ids refused, no capitalised/indented repeat of a bound note key and no FAILED result, and the note's single `segments: N` equals the real segment count in segments.json (a claimed 999 on a two-segment file refuses); panels_per_page counted case-insensitively (capitalised duplicate in dict or list form refuses), plain-charset segment/panel/consolidation ids (zero-width/space/newline refuse), consolidation why a string (list/dict refuse), markdown-form beat-like transcript lines (bullet/heading/blockquote/bold/bracket/checkbox/indented table row) refused never dropped, heading/table/checkbox bound-key repeats, hyphenated transcript-sha, extra note keys outside the exact set and negated results refused
- segments.json transcript_sha equals the transcript_sha pinned at mint, and the transcript file still hashes to it (a transcript moved since mint fails, never re-binds)
- submit note names the instance, unit and transcript_sha exactly (whole value), segment count equal to the real count (checked against segments.json, never trusted), and a positive result of at least three distinct words (--no-failed --exact-keys: a FAILED or negated result refuses; capitalised/indented/heading/table/checkbox repeats of instance/unit/segments/transcript_sha/result, hyphenated transcript-sha and any extra key such as status/winner refuse); whitespace-only refused

## 5. Report + git stamp
Subject: `<instance_id> segments for unit`
Trailers: `Job-Type: PDF-SEGMENT@v10` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).

## Step stamps (EST, from clock)
- step1 claim: start 20:07:31 end 20:07:40
- step2 read + sha pin: transcript read straight once during context gathering 20:04 (pre-claim); sha re-verified 20:07:51-20:07:52
- step3 segments: 20:07:52-20:08:05 (cut decided during read; 3 segments, 8 panels, 2 consolidations)
- step4 checks + note: 20:08:05-20:08:18 (D1/D2/D3 exit 0 first try; jobs.py check PASS)
- step5 seal: 20:08:18-20:08:39
- own_minutes: claim 20:07:31 -> submitted 20:08:39
