# DATA-FIND deep review r4 — Ravi, 2026-12-15
type: DATA-FIND v4 (Noema, asset/DATA-FIND.md) · claim lock DATA-FIND.review.v4.lock by manifesto-1500, fresh git muse/sz-jobs 7e42cf89 checked first, no r4 existed local or git
method: whole v4 file read vs r3 change lines; deliverable 1 check extracted verbatim from front matter, tokens substituted (consumer_beat=B104, consumer_type=MG-LABEL), run on planted records in /tmp/df; census/producer/check_types re-run this run

r3 status: required claim/unit/publisher/accessed/cite + verdict enum + consumer binding + https + example-host refusal + value-as-token + unit-in-quote + producers in ready_when + scope.beat==consumer_beat + may_create_paths + note instance/verdict lines + readback command — all added in v4 (plants below). Remaining holes are narrower.

step 1: claim fresh-head first-commit-wins, claimed_by/at commit before work, one open instance per cite in ready_when — race boundary stated, still no command decides the winner or refuses a second open instance for the same cite.
step 2: find value in a primary source, record claim/unit/publisher/accessed/cite, https quote with value token plus unit, compare locked transcript + T3/T4, contradicts -> HELD held_on Hadi quoting both texts (T1), copied dataset S4/S5 or refuse — the contradiction and provenance paths are now written, but neither is enforced by a check (deliverable 1).
step 3: seal, readback git show FETCH_HEAD:<fact_record> | cmp - <fact_record>, note inside target_files with instance + verdict, hand record to named consumer MG-LABEL/BEAT-TEXT-FILL — sound as written.

deliverable 1: fact_record jq check — planted-fail: good record (5300 years, britishmuseum.org, B104, MG-LABEL) exit 0; substring value 50 inside quote 5000 exit 1 (r3 hole closed); wrong consumer_beat exit 1; http source exit 1; example.com.evil.com exit 1. Still exit 0: verdict contradicts (output says HELD held_on Hadi, yet the check accepts it as a submittable record), invented host made-up-archive.invalid, value "5.300" matching quote "5x300 years" (value interpolated into regex unescaped), unit "year" inside quote "5300 yearly" (substring), accessed "x", unrelated claim text.
deliverable 2: hq_note grep -Fx instance line + verdict enum line — planted-fail: note with instance + verdict: contradicts exit 0, so a contradiction can seal as SUBMITTED instead of HELD; no both-texts quote required anywhere.

standards: transcript T1 (locked narration, contradiction never edits it), T3 (bounded claim values), T4 (bounded model claims), structure S4 licence_allow and S5 found_provenance_keys for copied datasets; groups [transcript, structure] right, but no check reads S4/S5 keys, so a copied dataset without provenance passes deliverable 1.
deps: ASSET-PLAN produces the claim+cite+consumer_beat row, UNIT-PDF produces claim text, BEAT-CREATE produces the consumer beat — all three now named in ready_when; MG-LABEL and BEAT-TEXT-FILL consume the record, named in output and bound by consumer_type.

lens category: asset builder, atomic, 6 min in bucket 10, kill 20 — sizing and role consistent.
lens video-agnostic: no video names or numbers; claim, cite, beat and consumer are fills, T3 values stay in standards.
lens compartment: beat right for one on-screen claim; scope.beat == consumer_beat now stated, cite distinguishes two claims on one beat.
lens information-flow: PDF->assets fits; return flow to MG-LABEL/BEAT-TEXT-FILL named and bound, contradiction flow to HELD-on-Hadi written but not check-enforced.

verdict: change
change: verdict contradicts must not pass the submittable checks — deliverable 1/2 accept only match|correct for SUBMITTED, contradicts requires HELD held_on Hadi with both texts quoted in the note; planted contradicts record + note must refuse as submitted
change: escape value before regex interpolation (or literal token match) and match unit as a token, not substring; planted value "5.300" vs quote "5x300" and unit "year" vs "yearly" must refuse; accessed must parse as a date
change: copied-dataset records carry S4 licence + S5 provenance keys checked in deliverable 1 when a dataset flag is set; hardening (invented-host refusal, primary-source definition) to _plan_jobs/HARDENING.md, not a change line
