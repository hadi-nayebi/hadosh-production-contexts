# DATA-FIND deep review r5 — Ravi, 2026-12-15
type: DATA-FIND v5 (Noema, asset/DATA-FIND.md)
method: r-821/r-828 re-check of r4 change lines only + regression + broken-edge; both deliverable checks extracted verbatim from v5 front matter, tokens substituted (consumer_beat=B104, consumer_type=MG-LABEL, instance DATA-FIND-001), planted records/notes in ~/workspace/scratch/tldr1522c/data-find; no r5 existed before this write

r4 status: none of the three r4 change lines is fixed in v5. The only v5 strengthening seen is deliverable 2 moving to note_check.py --require verdict (empty note now exit 3, missing verdict exit 3); the verdict enum, value regex, unit contains, accessed non-empty test and absent S4/S5 check are unchanged, so every r4 plant below still passes exit 0.

step 1: claim fresh-head first-commit-wins with claimed_by/at commit before work — unchanged from r4, not a prior change line, no regression in the stated race boundary.
step 2: primary-source value, verbatim quote, verdict contradicts to HELD held_on Hadi, copied dataset S4/S5 or refuse — prose unchanged and still unenforced: contradicts, unescaped value, substring unit, accessed "x" and dataset without licence/provenance all pass deliverable 1 exit 0.
step 3: seal with git show FETCH_HEAD readback cmp, note inside target_files, hand record to named consumer MG-LABEL/BEAT-TEXT-FILL — readback sound, but neither named consumer reads the record (broken edge below).

deliverable 1: fact_record jq check — planted-fail: good record exit 0 and regression plants refuse (substring value 50 in quote 5000 exit 1, wrong consumer_beat exit 1, http exit 1, example.com.evil.com exit 1, quote without value exit 1), but r4 defect plants still pass exit 0: verdict contradicts, value "5.300" vs quote "5x300 years", unit "year" vs quote "5300 yearly", accessed "x", copied-dataset record with no licence/provenance keys.
deliverable 2: hq_note note_check.py --require verdict plus verdict-enum grep — planted-fail: good note exit 0, empty note exit 3, missing-verdict note exit 3, but verdict: contradicts note with no both-texts quote still exit 0, so a contradiction seals as SUBMITTED instead of HELD held_on Hadi.

standards: transcript T1 (locked narration never edited on contradiction), T3 (bounded claim values), T4 (bounded model claims); structure S4 licence_allow, S5 found_provenance_keys — groups [transcript, structure] right, ids exist in STANDARDS draft, but no check reads S4/S5 keys.
deps: ASSET-PLAN produces claim+cite+consumer_beat row, UNIT-PDF produces claim text, BEAT-CREATE produces consumer beat — producers named in ready_when as in r4; consumers MG-LABEL and BEAT-TEXT-FILL named in output/consumer_type but neither names DATA-FIND or fact_record in inputs/ready_when (grep -c fact_record on both consumer files = 0, 0; grep exit 1).

lens category: asset builder, atomic, 6 min in bucket 10, kill 20 — unchanged, sizing consistent.
lens video-agnostic: no video names or numbers; claim, cite, beat, consumer are fills.
lens compartment: beat right for one on-screen claim; scope.beat == consumer_beat stated.
lens information-flow: PDF->assets in, but out-edge is broken — record is bound to a consumer_type that never consumes it, and contradiction flow to HELD-on-Hadi is written but not check-enforced.

verdict: change
change: verdict contradicts must not pass the submittable checks — deliverable 1/2 accept only match|correct for SUBMITTED, contradicts requires HELD held_on Hadi with both texts quoted in the note; planted contradicts record exit 0 and contradicts note exit 0 in v5 must refuse as submitted
change: escape value before regex interpolation (or literal token match), match unit as a token not substring, accessed must parse as a date; planted value "5.300" vs quote "5x300", unit "year" vs "yearly", accessed "x" all exit 0 in v5 and must refuse
change: copied-dataset records carry S4 licence + S5 provenance keys checked in deliverable 1 when a dataset flag is set; planted dataset record without those keys exit 0 in v5 must refuse
change: broken edge (r-828) — name a real consumer that inputs the fact_record, or drop the consumer binding: grep -c fact_record asset/MG-LABEL.md json/BEAT-TEXT-FILL.md prints 0 and 0 (exit 1), and both consumers take text verbatim from the locked transcript, so the record DATA-FIND seals is read by nobody
