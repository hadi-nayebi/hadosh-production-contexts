# CTX-CODE-B030 — report

- start: 2026-12-11 15:49 EST, end: 2026-12-11 15:51 EST (worker, 2.5-min cap)
- job: plans/jobs/ctx/2134.md, beat B030, pass CODE (retry; prior attempt timed out 15:40 with no report — started fresh from the beat file)
- Sources: twodrev/fabrication/remap/build.py (CODE, N==30 block), twodrev/timeline.json beat-30, twodrev/README.md, twodrev/transcript.txt, INTAKE.md L129. Live fragment NOT opened (b026-030.json 404 per beat file); cut frames NOT read (C pass owns events). Knowledge loads PACING/DENSITY/CLUTTER/SYNC/MOTION not read this pass (time cap) — gap, not a break claim.
- PICTURE rows pasted into plans/context/B030.md (5 rows) + SOURCES READ + PASSES line. Code scene time 183.03–189.20 s (30 fps) is NOT cut time; cut B030 start 200.11 is final_script est, unmeasured (CLOCK.md has no B030 row).

STATS new_items=5 sourced_items=5 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

## CLAIMS
1. Code beat-30 runs firstFrame 5491, frameCount 185, sentence "Canoe and kayak line up for size. Follow their other number and you can tell them apart." — src: assets-intake/twodrev/timeline.json:687-691
2. Point model: canoe (2,6), kayak (2,4.5), yacht (4,1), galleon (7,3.75); code asserts canoe and kayak share the size coordinate (raw x equal) — src: assets-intake/twodrev/fabrication/remap/build.py:79,84
3. At N==30 a purple vertical same-size guide runs from the size axis up to the canoe point, appearing at the word "canoe", with a purple foot dot on the axis — src: assets-intake/twodrev/fabrication/remap/build.py:139-140
4. At N==30, at the word "other", purple horizontal era guides run from the era axis to the canoe and kayak points — src: assets-intake/twodrev/fabrication/remap/build.py:141-143
5. CONFLICT (cut wins): the cut's B030 narration "With a direction, we can see that the canoe and kayak are alike in more than one way" (beat-file title; final_script.json:293 per B030.md CONCEPTS) is NOT the code's beat-30 sentence (claim 1) — code wording is the older take; logged OPEN in B030.md GAPS — src: assets-intake/twodrev/timeline.json:690 vs plans/context/B030.md:1
