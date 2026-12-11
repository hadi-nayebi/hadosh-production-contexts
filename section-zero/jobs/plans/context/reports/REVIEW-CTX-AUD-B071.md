# REVIEW-CTX-AUD-B071 — reviewing CTX-AUD-B071 (B071, AUD, ARC-9) — ravi — 18:40–18:42
Block written first (18:40, provisional 5/0), amended after verification to 4 ok / 1 wrong. effective: yes (13 sourced items, 7 events, json_writes 0).

1. OK — voice span: silencedetect −35 dB d=0.2 on review-cut-2e35928.mp4 450–465 s reproduces silence end 453.965, inner pause 455.086–455.590, silence start 459.337, next speech 460.362.
2. OK (consistent, word stamps not re-run) — faster_whisper not installed in any VM venv now, so word stamps homes@454.68 / arrows@455.64 / direction@457.34 not reproduced; they fit the silence structure ("…homes." ends before 455.086 pause) and text matches final_script B071 word for word. Pulses stay raw.
3. OK — key claim: final_script.json (.sz_jobs_base/jobs/P062-full-video) B071 start 479.29, src "est>cut" (lines ~683–691) vs cut voice start 453.97 → offset −25.32 s confirmed. (B073/B074 at 468.8–481 not re-checked.)
4. OK — calculator-beats.json key "71" line = "Start from the English map. As we pull back…" (language-space line), not B071 text → old numbering confirmed.
5. OK — RMS (astats): −49.57 / −58.70 / −52.76 dB in pauses, −17.83 dB speech — matches.
WRONG — pace claim 5.54 syl/s "slightly fast": text counts 26 syllables (Pull back from the homes 5 · Their arrows draw together again 9 · and the direction they share comes back into view 12); report used 27, final_script `syl` says 28. 26 / 4.87 s speech = 5.34 syl/s → inside 4.8–5.4 band. No re-take needed for pace.

playbook fix: AUD pace lines must show the per-word syllable count (not copy final_script `syl` or estimate), and CTX.md AUD line should drop the calculator-beats.json R-140 pointer for B05x–B10x (old numbering).
