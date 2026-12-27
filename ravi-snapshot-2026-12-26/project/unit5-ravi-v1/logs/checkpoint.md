10:13:40 start J4 coordinator
10:18:43 inspect done; u5lib tested (shift_segment Print accent 00 +3 ok, signature unchanged); U5-51 dropped: existing Keystone amber-edge warm 2732-2792 on 'understood' visible in Cut 16 (35,757 px change, max 93 levels) — inventory missed it. Spawning per-fix workers.
05:3x spawned 13 per-fix workers: W03 W20 W21 W45 W46 W47 W48 W49 (accent timing shifts), W06 W27 (glows), W12 (SPEEDBOAT grow; W14 HOUSEBOAT follows using W12's tag_grow.py), W24 W34 (pauses). U5-51 = no change (existing warm).
10:24:36 W46 W49 W21 W47 W20 W48 W03 done (code-verified, 186-263 s each). Flag: W03 OOM-killed once with 6+ parallel Blender loads (~600 MB each); Unit 4 render survived. Lesson: cap parallel Blender verify workers (~4) by memory.
10:26:38 W45 (lettering only +4; card already on word) W27 (peak 0.6, +16.6 luma) W24 (hold F821 +6, voice sample 1313600) W34 (hold F1439 +4, voice 2313600; no still frame inside gap, 4f picture lag over tail max 8 levels) done. Waiting W06, W12; then W14.
10:27:00 W06 glow on heads REJECTED by coordinator: on cream paper the amber lightens heads toward the paper (contrast 53 -> 25 levels), so it hides the key shapes instead of accenting them; not applied; becomes a Hadi question (alt: origin pulse like U5-27).
10:31:38 merged 9 applies (2.6-4.9 s each); landings verified (all 0/-1 f), other curves signature identical. Segment seam check FAILS for splicing: unchanged frames differ from Cut 16 by max 31-101 luma (mean 0.07-0.6) -> decision: one full-unit re-render after W12/W14 (Unit 3 precedent), est ~8 min at -t 1/2 workers.
10:32:09 W12 merged; W06 rejected; W14 spawned (houseboat, must settle before drop ~F485).
10:39:19 W14 merged; scans + landings rechecked
10:39:27 clean bed u5-clean-bed.wav matches my pause map (821+6, 1439+4, 3085 f) -> no rebuild. Starting full re-render.
10:50:55 full render done 674 s (172/133/229/140 at -t 1)
10:57:17 assembled 3085 f 18.6 MB (358 s)
11:01:39 QA, doc, job-queue done
11:03:45 strips done; J4 complete
11:39:32 W12L leader fix + questions text + U4 join check done (edit 8 s, sig check 33 s, proof 9 s, renders 10+8 s, assembly 220 s, pixel checks ~4 min, questions ~2 min, doc append+readback ok). Wall 11:22:40-11:40 UTC (~18 min vs 20 est). Flag: Unit 4 v1 last frame darker than Cut 16 -> join step 3.23/992px.
