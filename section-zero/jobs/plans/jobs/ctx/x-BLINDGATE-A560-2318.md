---
id: BLINDGATE-A560-2318
row: x-BLINDGATE-A560-2318
family: FIX
stage: fix
status: done
owner: ravi
updated: "2026-12-19 23:18 EST"
attempts: 1
target_file: "plans/core/jobs/pdf_fresh_check.py + plans/context/pdfscore.py"
consumer: "python3 plans/context/pdfscore.py --test"
---

done 23:18 BLINDGATE-A560-2318

A-560/C178 blind gate: direct-line scorer evidence now records chain_makers + each scorer's identity; pdf_fresh_check.py direct() and pdfscore.py (the scoring path that runs) both refuse a scorer in chain_makers (normalised identity), missing chain/scorer, or nonmaker==blind. Planted: maker blind/nonmaker refused, missing chain/scorer refused, same scorer refused, clean scorers pass. pdfscore --test PASS, pdf_fresh_check selftest 158/158. Existing direct_score evidence (U6/U7/U8) has no chain_makers/scorer recorded, so those scores no longer count until identities are transcribed (U6/U7 FINAL approved 100 unaffected; U8 v36 raw now None/unverified).

consumer-check: python3 plans/context/pdfscore.py --test
PDFSCORE-TEST PASS (2026-12-19 23:17 EST); also pdf_fresh_check selftest PASS 158/158
