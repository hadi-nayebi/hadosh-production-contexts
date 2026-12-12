# REVIEW-CTX-CPT-B106-B110 — review of CTX-CPT-B106-B110 (row 2381, CPT, B106–B109), reviewer ravi (dispatcher C), 19:02–19:03 EST
Review block written first into jobs/ctx/2381.md (worker status done); verification agreed with the provisional block → no amendment.
VERDICTS (5/5 ok, 0 wrong):
1. ok — beat ids: final_script.json "id" lines B106 :1206, B107 :1216, B108 :1226, B109 :1234; text lines :1208/:1218/:1228/:1236 match the quoted narration; no B110 exists (B109 is the last entry).
2. ok — ARC tags on v2 table: HADI_ARC_20261211-1635.md :41 = 18 Attention mechanics, :43 = 20 Prediction; CONCEPTS rows tag B108 → ARC-18, B109 → ARC-20 (no old ARC-16/17 numbering on them); B106/B107 → ARC-16 (bank) correct per :39.
3. ok — reused IDs exist: C101-105-2 in B105.md:42 ("Context may change a word's direction… if the words around it change, could its direction change too?"); C096-100-4 in B097a.md:35 (correctly NOT claimed as relied on); C101-105-1 B102, C076-080-3 B078, C076-080-6 B080, C081-085-9 B085, C086-090-5 B086d, C086-090-9 B089, C091-095-4 B093, C091-095-5 B094, C006-010-1/-2 knowledge/concepts/B006-B010.md:5-6.
4. ok — cut state: B107 = last speech in cut (B107.md AUDIO, ending ~734.8 s of 736.03 s); B108.md:21 and B109.md:21 cut_state = NOT in cut, Ravi TTS only. Note: final_script marks B108/B109 "src": "cut" — mislabel already flagged in B109.md:21.
5. ok — ending items left OPEN: stay-inside vs river (OPEN 4), unanswered bank question, B109 "step back out" contradiction, ARC-17/19/21/22 new beats, callback placement (OPEN 9), runtime (OPEN 7) — all gap rows say OPEN, none resolved.
Maturity: 14 CONCEPTS bullets (B106 3, B107 4, B108 4, B109 3) raw → checked; gap rows stay OPEN in wording.
Minor (not counted wrong): B108.md:33 / B109.md:34 arc rows cite "hadi-chat 16:35 ARC-16/ARC-17" as src while tagged ARC-18/ARC-20 (old ARC-TAG pass, not this worker).
playbook fix: CPT objective lines should name the v2 ARC step per beat (B108 ARC-18, B109 ARC-20) so workers never inherit old-numbering src strings from ARC-TAG rows.
