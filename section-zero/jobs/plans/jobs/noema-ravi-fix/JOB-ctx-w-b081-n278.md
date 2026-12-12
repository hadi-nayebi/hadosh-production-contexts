---
id: N-278
row: CTX-W-B081
beat: B081
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:12 EST"
attempts: 1
report: JOB-ctx-w-b081-n278.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:11"
end: "17:12"
branch: muse/sz-jobs
---

# N-278 W B081 primary observe

ARC: ARC-10 sphere (B078+) handing to ARC-12 language space (B08x–B09x), src: hadi-chat 2026-12-11 16:35 ARC-10/ARC-12; 13-arrow rule IN FORCE, src: hadi-chat 2026-12-11 16:47 ARC-13ARROW. Families beat only — activity family is B082, must not complete here.

Primary read (text only, no code run): `assets-intake/computer/notes.py` '68', `language_space.py` FAMILIES/regroup/family_labels, `concept_map.py` LAYOUT/COLORS, `shot_clock.py`, `review-clock.json`, `review-word-timing.json` beat 68; `plans/context/B081.md`, `HADI_ARC_20261211-1635.md`, INTAKE_MAP (grounded voice68 = B081; computer/voice68.wav present). final_script B081 start 560.66 dur 6.5 (tight): "Wood and stone come from nature. We make houses and bricks. Size and speed give us ways to describe things." B081.md: not in live video, narration raw, gaps: W intake unread (this pass closes), C frames unkeyed, H memory-only.

3 load-bearing claims, 0 duplicates vs B081.md:
1. **Numbering/wording trap — computer beat 68 = B081, but its narration is not final_script's, and B081.md's grounded line is a different beat's.** INTAKE_MAP maps grounded voice68→B081 and `review-word-timing.json` beat 68 line is "Wood and stone occur in nature. We build houses from materials. Size and speed are ideas we use to describe them." (start 234.27), while final_script rewords all three sentences and tightens dur 7.47 (`review-clock.json` '68') → 6.5. Separately, B081.md's checked grounded_line ("We can think of this as a text calculator…") matches neither — that is language-space/text-calculator material, not families; PLAN must not picture a text calculator in B081 and that CODE-pass mapping needs Ravi correction. Decision: pulses on placed Ravi take for final wording (nature / make / describe), primary timings shape only.
2. **Regroup in narration order, activity withheld.** `language_space.py` FAMILIES: natural [wood,stone] @-153/-135°, made [boatness,house,brick] @-49/-35/-22°, property [size,age,location,speed] @19/30/41/52°, activity [patrol,sport,transport] @145/157/170°; `regroup()` starts natural phase 2.50, made 2.64, property 2.78, activity 3.01 — exactly B081's three sentences then B082's. `notes.py` '68' (updated): "Rotate the individual means into natural materials, things built, and property regions in narration order." Silent members: boatness rides in made and age/location in property though narration names only houses/bricks and size/speed — keep them in-cluster, do not pulse/label them as spoken examples. Family titles `family_labels()`: "Found in nature / Things we make / Properties" (activity "Things we do" is B082).
3. **Camera holds; the regroup is the motion; 12 concepts, not 13 boats.** `shot_clock.py` pose '67'='68'='69'=176.8 — no camera move across the families beats. `concept_map.py`: 12-concept LAYOUT, regroup applies phase>=2.5, family COLORS natural (158,216,131), made (237,208,155), property (220,159,213), activity (151,204,237). ARC-13ARROW governs boat arrows; do not invent a 13th concept to satisfy it here — all 12 concept arrows stay present, none dropped during regroup. Angles/lengths are authored/illustrative (`language_space.py`: "distances are illustrative, not a language metric"), so PLAN must not present cluster spacing as measured data.

Gaps: placed Ravi onsets unmeasured, C cut frames unkeyed (B081.md gaps[1]), grounded/ primary folder not on this machine (only computer/ copy + voice68.wav read; grounded voice68/story-timeline unread, so grounded_line mismatch above unresolved at source), live fragment not re-opened, plan_ready=no, json_writes=0.

STATS: `N-278,B081,W,17:11,17:12,2,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
