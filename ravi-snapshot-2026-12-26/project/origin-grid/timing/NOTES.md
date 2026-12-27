# Grid timing investigation (Hadi Dec 24 01:31)

- 01:33 start. T1 est 20, T2 est 15 (parallel), T3 10, T4 20, T5 45, T6 15. 2x deadlines logged per block.
- 01:40 EST T1 done (words via faster-whisper on delivered/voice audio, events.json, timeline-u4/u5/u6.png). Finding: U6 D2 pulse word map stale (+13-15 f). T2 done 01:34 (child). T3/T4 written into TIMING-TABLE (in progress). T5 started: run_u5.sh (B then C retime on copies), est 15 min.
B start 01:40:03 EST (log times below are UTC)
B end 06:49:01 rc=0
C start 06:49:01
C end 06:50:51 rc=1
C start 06:51:12
- 01:51 EST: B retime OK (k=0.425, 511 s). C first try NO SCALE PASSES (side-on before 2875 runs off frame at any size) -> C appear 2875, hold 1.8 s, relaunched. critical-path.json updated to T1-T6 + committed (dashboard order 01:44).
C end 06:54:50 rc=0
render U5-B-timing start 01:57:00
render U5-B-timing end 01:58:42
render U5-C-timing start 01:58:56
render U5-C-timing end 02:00:29
U6 retime start 02:00:43
U6 retime end 02:07:02 rc=0
render U6-D2-timing start 02:07:02
render U6-D2-timing end 02:08:27
- 02:08 EST T5 done: 3 proof clips (proofs/U5-B-timing.mp4, U5-C-timing.mp4, U6-D2-timing.mp4). T6 review child launched, est 15.
- 02:19 EST T6 review done (REVIEW.md): B PASS, C FLAG (ring edge-on at phone size), D2 picture PASS; U6 proof seam click fixed with 40 ms fades, seam jump re-measured.
R1 U5 v6 start (est 14) 11:53:29
- 11:58 EST R4 kit guard edited (OPEN_TO_FULL 36, MIN_HOLD 60, SETTLE_AFTER 20, short_hold reason; upper limit removed); selftest waits for slot. Plan R1-R6 in ops plan.json/critical-path.json.
- 11:58 EST Hadi corrections (11:55): grid = concept; shared look, per-grid timing/pulses/size/orientation; no film-wide numbers; not slanted. Runner told to stop after R1 (R2 U6 v5 and R3 U4 v4b NOT started: U4 v4b dims whole grid ~25% = symptom; D2 to be re-specced per event). R1 render left to finish as a baseline candidate for B/C.
- 12:04 EST dashboard orders 11:59 carried out: (1) R2 Unit 6 v5 and R3 Unit 4 v4b HELD until per-grid decision notes land in origin-grid/timing/PER-GRID.md (not present at this check); neither render started and no v5/v4b deliverable exists. R1 Unit 5 v6 left running to finish first. (2) plan.json block R4 renamed to "Rollout: kit numbers as defaults only, per-grid reasons required (not rules); selftest"; R2/R3 notes updated with the PER-GRID hold.
- 12:10 EST STOP order (Hadi 12:09 grid grammar redesign): no build running at this check (R1 finished 12:06, Unit-05-Ravi-v6.mp4 kept as baseline, not deliverable); R2/R3 not started. Kit edit (defaults-only, per-event pulses list) kept, selftest not yet run. Design pass starts: origin-grid/grammar/GRAMMAR-PLAN.md.
- 12:14 EST GRAMMAR design pass done (no renders): origin-grid/grammar/GRAMMAR-PLAN.md + STORYBOARD.png (15 beats, U4-U6, OBJ vs TASTE marked). Cause found for contrast drops: per-frame cap under dimmest shaft; U4 v4b static fade dims centre to 76-77% light. Re-estimate sent to parent; build waits for go. R2/R3/R5/R6 superseded by G-blocks.
- 12:16 EST GRAMMAR-PLAN updated for Hadi 12:14/12:15: grid vocabulary (7 variations), two-way passage 17.3 s -> 24.8 s with pauses P1-P5 (+255 f total, U5 3095->3350), dashed-straight handover, no transcript change, U6 music in-point +8.5 s.
GG2 kit start 12:16:39 est 30

## 12:23 EST — GG7 Unit 4 per-grid spec (from grammar/U4-CONTRAST.md; U4 own renderer, kit cap not the cause)
- Event: U4 source grid at the tray origin, ~f77 open → hold → exit after "without touching size or history".
- Contrast hold f176–200: compensate line colour/width as the lines go edge-on so on-screen line contrast holds at the hold level (~40, measured); removes the −23% drop f176→184. Reason: steady contrast while on.
- Hold: full colour/width through the end of "without touching size or history" (tray space still being talked about); remove the keyed dim starting f497.
- Exit: one smooth fade fully to zero right after that phrase; remove the ghost f543–1801 and the one-frame width cut at 1801–1802. Reason: grid leaves when narration leaves its space; no invisible tail, no sharp end.
- Edges: screen-space (camera window) edge-only fade, body light unchanged. v4b whole-grid dim (71–74% kept) is out.
- Pulses unchanged ("grid" f155, phrase ~f470). Picture timing otherwise unchanged; audio bit-identical.
- Review checks: hold contrast variation ≤ encode noise (method of u4_contrast.py), edges ≤3/255, grid light back to background floor (~300 k) after exit, no ghost.
- GG2 status 12:23: kit selftest running in the render slot (started ~12:17, run.log still empty, timeout 900 s).

## ~12:37 EST — GG2 kit end (est 30, start ~12:12, end 12:37; within 2×)
- Full selftest (render, 11m47s): a–f and h PASS (edge-on 35.1°, soft-edge worst step 1.62, worst end 0.03; cap='event', event_floor 0.491 over f46–118, 0 frames below floor = steady contrast). Only fail: g_late (a pulse word spoken before the grid appears was not refused — a real objective fault).
- Fix: Spec.check now refuses a pulse word earlier than appear. Re-proved code-only (grammar/selftest/gcheck.py): quiet/late/in-word refused; long, no-pulse, multi-pulse allowed; short hold gives advisory note only. ALL True. Rendering parts untouched by the fix, so no re-render.
- GG3 start 12:37 (est 165, 2× = 330): camera probe f1640–1724 first.

## 12:46 EST — scope change: J01 only (Hadi 12:42–12:43 atomic jobs)
- Stopped: G3 full-U5 bake (old pacing, killed), no children running (U5 v7 audio child finished 12:37 with old pacing — superseded by pacing v2; files u5-v7-*.wav are NOT to be used).
- J01 start 12:46 (est 45, 2× = 90): look-back proof on a copy of v6 (frames 2820–3095), timing parameterised via env J01_T (grammar/j01_lookback.py). Common grid at the distant origin 2841→dissolve 2948–2992; solid shafts → dashed 2872–2912; curved lines (full-bend state from f1840) fade in 2900–2950; dashes vanish behind curves 2950–2990 tip side last; local grid builds from 2944 and holds past the end; curves hand back to solid shafts 3040–3072 so the U6 join frame is unchanged. Output origin-grid/grammar/j01/U5-lookback-proof-J01.mp4 (v6 audio slice).

## J01 look-back proof — block log (Dec 24, EST)
- 13:20 first chain failed: "slot never free (20 min)" (U6 v5 prep / GG7 held slot). 13:19 dashboard order: one bounded flock wait per step (-w 3600), no 60 s re-queue loops; chain run_queue_j01_ab.sh (J01 first, then A/B).
- 13:20–13:24 J01 render 2820–3105 done (286 f, 9.53 s): origin-grid/grammar/j01/U5-lookback-proof-J01.mp4. Contact sheet j01/contact.png.
  Faults found: common grid C3 goes edge-on in the orbit (bright streak f2935–2960); landed grid runs off frame (edge band 190/255) and does not match U6 #14 (match_u6.py: mask IoU 0.05, U6 grid p99 38 vs J01 173).
- 14:00 J07 order: landed-map grid = Unit 6 #14 frame (unit6-ravi-v2/v5-prep/u6-frame-in-u5.json, origin at 640,360, same lens, z_axis False, floor 0.108). j01_lookback.py takes J01_MAP/J01_MAP_FLOOR; common grid dissolve moved earlier to 2920–2960 (before edge-on). Chain j01/run_j01b.sh → U5-lookback-proof-J01b.mp4 (new name; v1 kept). Est build 7 + render 4 min, queued behind A/B build (in slot since ~13:58). A/B render deferred until J01b is done (critical-path order).
- 14:02–14:41 J01b ran (chain queued before the 14:19 hold; it took the slot by itself when GG7's step freed it): build 14:02→14:38 incl. lock wait (bake 547 s; LM 61 computed + 93 held frames, fast bake), render 14:38→14:41.
  Result U5-lookback-proof-J01b.mp4, 286 f. Match vs U6 v5 probe-f0001.png: grid origin projected 640.0,360.0 (U6 640,360); best alignment shift 0,0 px; 98.7% of J01 grid pixels lit in U6; grid bbox 118,176–1157,553 vs 106,168–1166,559; median line value 14 vs 15 /255, max 49 vs U6 49.6 measured; edge band 2/255. PASS.
  Flags: U6 f1 has ~2,970 bright px of dashed scene axes at the hub that U5's last frame lacks (U6-side join check, J07). Common grid still a faint edge-on sliver 2935–2945 while dissolving (edge_on_min 0.12°), no longer a bright streak.
- A/B build stopped at 2x (14 min vs 7 est, ~14:15): cause = old bake ~1.9 s/frame x ~1,260 event frames; fix = fast=True. Not restarted (parent hold 14:19).
