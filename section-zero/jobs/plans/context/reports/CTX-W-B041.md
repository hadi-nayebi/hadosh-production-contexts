# CTX-W-B041 report  commit 7d44d69  start=11:56:59 end=11:58:18 minutes=1.3
playbook defects: 1) no rule to re-check B036 offset at later beats (offset drifts: film 282.558 → cut 272.1 vs spec 264.3–268.5); 2) need ChatGPT→our beat-id table.
STATS new_items=17 sourced_items=17 duplicates=0 playbook_defects=2
CLAIMS:
1. B041 narration "Which two arrows still point almost the same way?" runs 4:24.300–4:28.467. src: review/spec.json beats."41"
2. ChatGPT clock B041 = 267.6667–271.8333. src: review/final_clock.json "41"
3. Houseboat and cutter ~2.20° apart in 3D, closest pair. src: flower/README.md line 3
4. Cutter pin [789,569] speed_offset −1.11; houseboat pin [782.80,571.86] −1.14. src: flower/vessels.json
5. Cut 264.5 no cutter chip; 266.5 cutter chip + two photo thumbnails bottom-left. src: polish/review-cut-2e35928.mp4 @264.5, @266.5
