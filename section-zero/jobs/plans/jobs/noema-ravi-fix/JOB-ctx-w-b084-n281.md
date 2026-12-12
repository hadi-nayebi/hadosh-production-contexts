---
id: N-281
row: CTX-W-B084
beat: B084
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:15 EST"
attempts: 1
report: JOB-ctx-w-b084-n281.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:12"
end: "17:15"
branch: muse/sz-jobs
---

# N-281 W B084 primary observe

ARC: ARC-12 language space (B08x–B09x), translation/text-calculator entry, src: hadi-chat 2026-12-11 16:35 ARC-12 (HADI_ARC_20261211-1635.md); 13-arrow rule IN FORCE for local views, src: hadi-chat 2026-12-11 16:47 ARC-13ARROW. B084 is the single boat→barco landing only — recognizability conclusion is B085, translation step/casa is B086a, must not leak here.

Primary reachable, read text-only, no code run: `assets-intake/computer/notes.py:70`, `Direction-section-transcript.txt:75`, `language_space.py:14-15,86-95,120-155`, `review-clock.json` beat 72, `review-word-timing.json` beat 72, `shot_clock.py` poses, `next-session.md:5`, `revision-review.md:31`; `plans/context/B084.md`, `SOURCE_MAP.md:25`, final_script B084 10:01.3 dur 6.67 (cut): "In English, it's boat. In Spanish, it's barco. See where the Spanish example lands." B084.md: not in live video, narration raw/src none, gaps W unread (this pass closes), C frames unkeyed, H memory-only; computer voice72.wav present.

3 load-bearing claims, 0 duplicates vs B084.md:
1. **Numbering/wording trap — B084 = computer beat 72, and final_script splits its sentence.** Transcript 4:22 / word-timing 72: "Follow the boat direction from English into Spanish. The word changes to barco. We can still recognize what it means." (review-clock 72 = 7.33s vs final 6.67s). Final_script replaces the follow/recognize framing with a landing invitation and moves recognizability to B085. Decision: PLAN ends B084 on the barco tip landing, held readable; do not picture the "still recognizable" verdict or a vessel icon here (that is B085's job), and pulses (English/boat, Spanish/barco, lands) must be measured on the placed Ravi take, not copied from word-timing 72 (barco at ~3.7s into that take).
2. **Motion is overlay zoom/dim, not camera-rig travel.** `shot_clock.py` freezes pose 176.8 for beats 70–76; all B084 movement is in `language_space.py` beat 72: zoom 1→2.05 (inward t 0–.31), focus blends English→Spanish tip (move t .19–.64, 60% toward Spanish), the other 10 of 12 languages dim to 0.41, non-boatness local arrows in English/Spanish fade 40% (t .06–.33) while boatness thickens; labels: boat shows t .035–.12, barco t .40–.50, both pinned to the boatness tip with leader line. `notes.py:70`: "Approach English boat, travel to the matching Spanish direction, and settle on barco." Do not invent a dolly through space; replicate approach→travel→settle with dimming, and note barco label appears mid-beat in primary — final narration says barco second, so label timing must follow Ravi onsets, not t .40 blindly.
3. **Shared-origin schematic is authored, and current cut reportedly removed it — conflict to resolve in PLAN.** Primary: 12 named languages (English, Spanish, Portuguese, French, Arabic, Persian, Hindi, Bengali, Mandarin Chinese, Japanese, German, Swahili) radiate from one common origin; `local_tip` sets varied=1 for boatness in every language (other concepts get sin variation), so barco lands on the identical boatness direction by construction. `next-session.md:5` / `revision-review.md:31`: positions/offsets are schematic authored teaching geometry, not measured similarity. But `SOURCE_MAP.md:25` (R-068) says in the current cut the "B084/B086 shared-origin map removed, separate fans instead". Decision: PLAN must not restore the computer shared-origin composition without checking the current-cut frames (C pass); whichever composition wins, keep the claim honest — same-direction landing is a teaching choice, not data.

Gaps: placed Ravi onsets unmeasured, C cut frames unkeyed (B084.md gaps[1]) incl. shared-origin vs separate-fans conflict above, grounded/primary build files not read this pass, live fragment not re-opened, plan_ready=no, json_writes=0.

STATS: `N-281,B084,W,17:12,17:15,3,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
