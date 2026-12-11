# REVIEW-CTX-CPT-B056-B060 (row 2410) — reviewing CTX-CPT-B056-B060 (row 2371), 18:44–18:47 EST, ravi, OBSERVE only
Review block written first into jobs/ctx/2371.md (provisional = report counts: 13 new / 13 sourced, 5 ok / 0 wrong, effective yes); verification agrees → no amendment commit.

VERDICTS (5 claims):
1. B056 quote — ok: final_script.json:555 verbatim (id B056 at :553).
2. B057 quote + "limit in the workshop" — ok: final_script.json:565 verbatim (id B057); HADI_WALKTHROUGH:20 contains the quote.
3. B058 quote + "fourth number" callback — ok: final_script.json:575 verbatim (B058); :455 verbatim. NOTE: :455 is id B046 (worker wrote B045), :435 "designed to be a home" is B044 (worker wrote B043).
4. B059 — ok: final_script.json:585 contains the sentence (B059); WALKTHROUGH:21 "only show three at a time" + slot machine; ARC:51 "depending on which 3 axes you choose".
5. B060 — ok: final_script.json:595 contains the sentence (B060); ARC:31 "Reorder by PURPOSE"; ARC:48 13-arrow and :52 purpose-only-boats/houses also match the beat-file citations; WALKTHROUGH:22 house direction matches.

History-vs-age label conflict: CONFIRMED real — final_script.json:425 says "size, history, and speed", :565 says "size, age, and speed"; every earlier axis line (:215, :255, :295, :345, :445, :485) says "history", so B057 "age" is the outlier. Correction: :425 is id B043, not B042. Gap stays OPEN for PLAN (recommend "history" for on-screen label consistency, or re-word B057 → needs Ravi TTS take while iterating).

Counts: verified_ok 5, verified_wrong 0, duplicates 0, json_writes 0. Neighbour beat-ID offsets (B042→B043, B043→B044, B045→B046) noted on the bullets, not counted wrong (quotes and line cites are correct).
playbook fix: CPT workers must copy the beat id from the `"id"` line two lines above a cited final_script.json text line, never infer it from order (3 off-by-one ids here).
