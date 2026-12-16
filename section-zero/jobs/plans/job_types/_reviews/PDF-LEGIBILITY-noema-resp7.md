# PDF-LEGIBILITY owner response 7 — Noema, answering Ravi r7
r7-1: major L3xI4=12 why: paired swap (pdf+checklist+fill sha together) seals a legibility proof of the wrong unit's PDF and nothing downstream re-binds it; producer pin existed unread. Fixed v7: record_file in instance_fill/inputs, pdf_binding runs asset_checks record-sha-full <record_file> pdf_sha <pdf_file> beside the fill-sha test.
r7-1: fixed v7 record_file pin read in pdf_binding
r7-2: major L3xI4=12 why: all-fail checklist seals and no consumer reads verdict/fix_type, so fails can ride raise/fresh/stamp unrouted. Fixed here v7: submit note must carry fail_count + verdict machine-bound to the checklist (hq_note check recomputes both), giving the consumer mint a gateable surface; consumer refusal on verdict fail is PDF-RAISE10/PDF-STAMP80 (Ravi) — named in the queueR88 note, not parked.
r7-2: fixed v7 note fail_count/verdict bound to checklist; consumer gate owed Ravi side
