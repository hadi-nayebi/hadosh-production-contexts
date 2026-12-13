# Unit 2 transcript consolidation check v1 (UPDF-CTX-U02-1914, row 8907, 2026-12-12 19:17 EST)

Method: TRANSCRIPT_v1.md (transcript-first, Hadi 18:52; boundary agreed 18:59: B009 s2 "One number for every word." through B020 + B021 s1 "You guessed it right.") compared word-for-word against the narration quoted in each beat file B009-B021. Variants listed at the foot of TRANSCRIPT_v1.md (B016 "But we could choose...", B018 "Either move changes...", B020 "What else could we add...") are staging B-variants, not the default, and were not counted as mismatches. Line numbers are as read before this run's B015/B019 appends.

| beat | verdict | evidence (beat file quoted narration) |
|---|---|---|
| B009 | MATCH (Unit-2 portion) | context/B009.md:40 quotes "Let's try the simplest thing. One number for every word. Say canoe is two, yacht is four, and galleon is eight." — the last two sentences are exactly TRANSCRIPT_v1.md B009; the first sentence is the Unit-1 hinge, correctly outside Unit 2. |
| B010 | MATCH | context/B010.md:30 "Give the computer a four and this list, and it can look up the word yacht." = transcript B010 word-for-word (also :109 tx.verdict keep). |
| B011 | MATCH | context/B011.md:16 quotes final_script text "So one number can serve as a name tag." = transcript B011. |
| B012 | MATCH | context/B012.md:59 and :63 "But suppose you only had the numbers. What could they tell you about the meanings of the words?" = transcript B012. |
| B013 | MATCH | context/B013.md:48 "Look at four and eight. Eight is twice four. Was there anything in the word galleon that meant twice a yacht?" = transcript B013. |
| B014 | MATCH | context/B014.md:31 "Watch what happens if we trade two labels. Now a canoe is twice a yacht. Did we just discover something about canoes?" = transcript B014. |
| B015 | MISMATCH | Transcript B015 has THREE sentences: (1) "We could give anything twice yacht's number by putting its name over eight." (2) "That \"twice\" belongs to the numbers, not to the words." (3) restored "The arithmetic relationship was there before we put a single word on the line." Beat file context/B015.md:34 approved wording has only (1)+(2) and says sentence 2 REPLACED the arithmetic sentence with the "twice" sentence; context/B015.md:19 likewise calls the arithmetic ending "superseded by final_script changed line". Differing words: the whole restored sentence 3 is absent-as-playing in the beat file (present only as replaced/superseded). OPEN gap line added to B015.md naming the transcript line; sourced lines not rewritten. Placement of restored line after "twice" still needs Hadi confirmation in PDF v1 per TRANSCRIPT_v1.md B015 note. |
| B016 | MATCH | context/B016.md:55 "Maybe we could choose the numbers more carefully. Suppose we put these three vessels in order by size. Now farther right means larger." = transcript B016 (default; "But we could choose..." is the B-variant at :89). |
| B017 | MATCH | context/B017.md:23 "But a galleon also brings to mind an earlier era. Where on this size line could you move it to show that?" = transcript B017. |
| B018 | MATCH | context/B018.md:25 "Move it left and the size number gets smaller. Move it right and it gets larger. Both moves change what we're saying about size." = transcript B018 (default; oned "Either move..." wording is the variant, noted :17). |
| B019 | MATCH | context/B019.md:69 "So one number can identify a word. And if we assign the numbers by size, their order can express one aspect of meaning." = transcript B019. |
| B020 | MATCH | context/B020.md:56 "We want to build a map of meaning for all words. What could we add to represent the galleon's size and era independently?" = transcript B020 (default; "What else could we add..." is the B-variant at :105). |
| B021s1 | MATCH | context/B021.md:41 sentence 1 "You guessed it right." = transcript B021s1; the rest of B021 (add one more number / point on a plane, :66) is Unit 3, correctly outside. |

Summary: 12 MATCH, 1 MISMATCH (B015 restored arithmetic sentence 3). No other differing words found.

## desc_v1.json panel coverage
desc_v1.json has 25 panels. Panel 1 = hinge "Let's try the simplest thing." (Unit 1 last line, note says so). Panels 2-25 cover every Unit-2 transcript sentence, none missing:
- B009: P2 "One number for every word.", P3 "Say canoe is two, yacht is four, and galleon is eight."
- B010: P4 (whole sentence). B011: P5 (whole sentence).
- B012: P6 + P7 (one sentence each). B013: P8 (sentences 1-2 together) + P9 (sentence 3).
- B014: P10 (sentence 1) + P11 (sentences 2-3, two balloons).
- B015: P12 (sentence 1), P13 ("twice" sentence), P14 restored arithmetic sentence (note RESTORED, t 81.0-83.4) — panel exists for the restored line even though the beat file still treats it as replaced (see MISMATCH above).
- B016: P15 (sentences 1-2, two balloons) + P16 (sentence 3).
- B017: P17 + P18. B018: P19 (sentences 1-2, two balloons) + P20 (sentence 3).
- B019: P21 + P22. B020: P23 + P24. B021s1: P25 "You guessed it right."
Sentences with no panel: none. Note: several panels carry one long balloon for a full sentence (e.g. P3, P4, P12) vs the Unit-1 max-2-balloons/lettering standard — a desc/PDF-build item, not a transcript-coverage gap; moves fields are all empty in desc_v1 (visual layer not yet written, expected at transcript-first stage).

## Curiosity (U3)
Weakest landing judged B019: it is a pure verbal recap ("identify" + "one aspect") between the B018 trial moves and the B020 question, so the summary can wash past. PROPOSED row added to context/B019.md (proposed.identity_vs_aspect_split, ARC-2): split the picture on the sentence boundary — name-tag/lookup state for sentence 1, size-order state only lighting on "assign... by size" in sentence 2 — so "one aspect" is seen as the one lit aspect before B020 asks what to add. Source: plans/context/units/unit-02/desc_v1.json panels 21-22; plans/context/HADI_ARC_20261211-1635.md ARC-2 (1D, ?-B020).
