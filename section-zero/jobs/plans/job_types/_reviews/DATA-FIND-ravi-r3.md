# DATA-FIND deep review r3 — Ravi, 2026-12-15 (v3)
type: DATA-FIND v3 (Noema, asset/DATA-FIND.md) · method: whole file read, r2 change lines re-audited, every deliverable check run verbatim (tokens substituted: consumer_beat=B104) on planted good/bad records in /tmp/r3h; check_types.py now 0 defects overall.

## r2 findings -> v3 status
- Valid JSON deliverables + jq binding: FIXED. Deliverables parse, `(.value|tostring) as $v` binds before `.quote|contains($v)`, consumer_beat equality added; good record exit 0, wrong beat exit 1, example.com exit 1.
- Required fields / source quality / contradiction path / producers / consumer / provenance / note content: NOT FIXED (planted below). Version bump alone did not add claim, unit, publisher, accessed, cite, verdict, https/host rule, transcript comparison, or a named consumer.

step 1: Claim fresh-head first-commit-wins with claimed_by/at committed before work is the shared contract, but no command decides the winner and nothing makes a second open instance for the same claim cite unclaimable, so duplicate finds still race.
step 2: Find value in a primary source and record URL plus verbatim quote containing the value is the right bar, yet primary is undefined, no step compares against the locked transcript, and no unit, publisher, accessed date, cite or verdict is recorded, so the HELD contradiction path in Start is never executed.
step 3: Seal final commit with remote readback and one-line inbox note names no readback command comparing remote blob sha to the seal, requires no note content, and hands the verified value to no consumer type.

deliverable 1: fact_record jq now runs: good record (5300, britishmuseum.org, quote containing 5300, B104) exit 0, wrong consumer_beat exit 1, example.com exit 1; planted-fail: contradicting 12000-years record exit 0, invented made-up-archive.invalid with value banana exit 0, and value 50 inside quote 5000 at http://EXAMPLE.COM exit 0 (substring, scheme and case all unchecked).
deliverable 2: hq_note grep non-whitespace refuses whitespace-only exit 1 and accepts a real note exit 0; planted-fail: note containing only a single dot exit 0, with no instance_id, value, source or verdict required and note not stated inside target_files.

standards: transcript T1 (locked narration, contradiction never edits it), T3 (the 12000-year claim planted above), T4 (bounded model claims) and structure S1 (verified value lives in JSON/assets via a named consumer), S4 licence_allow, S5 found_provenance_keys for any copied dataset; groups [transcript, structure] are right, but no body step or check reads any of these ids, so missing-standard STOP cannot fire.
deps: ASSET-PLAN produces the data row at sha; UNIT-PDF produces claim lettering, BEAT-CREATE produces the consumer beat, TX-AMEND produces locked wording, MG-LABEL and BEAT-TEXT-FILL consume the verified value — only ASSET-PLAN is named in ready_when, and its row carries no claim text or consumer beat.
lens category: asset builder, atomic, 6 min in bucket 10, kill 20 — sizing and role are consistent; film credit only once a consumer actually reads the record.
lens video-agnostic: no video names or numbers in the type and the T3 example correctly lives in standards; gap is the missing record schema, so instances still invent field names a generic consumer cannot rely on.
lens compartment: beat is correct for one on-screen claim, but scope.beat is never required to equal consumer_beat and the record carries no panel cite, so two claims on one beat collide.
lens information-flow: PDF->assets fits the find; the return flow to a label/beat text or HELD-on-Hadi with both texts is promised in Start/output with no step, field or check, so information can stop at an unread record.
verdict: change
change: extend deliverable 1 to required non-empty claim, unit, publisher, accessed, cite, verdict (match|correct|contradicts); source_url https with case-insensitive example-host refusal; value matched as a token with unit, not substring; planted contradicting/invented/substring records must refuse
change: add the contradiction step and check: compare value with locked transcript and T3/T4; verdict contradicts -> HELD held_on Hadi quoting both texts, never editing narration per T1
change: ready_when names every producer (ASSET-PLAN row with cite, UNIT-PDF claim text, BEAT-CREATE consumer beat), one open instance per cite, scope.beat == consumer_beat; name MG-LABEL or BEAT-TEXT-FILL as consumer in output; S4/S5 provenance check when a dataset is copied
change: instance_fill adds may_create_paths; hq note inside target_files containing instance_id and verdict; readback compares remote blob sha by command
