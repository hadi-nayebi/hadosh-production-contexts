# C8 — pauses (U4-16, 26, 29, 34, 36, 43, 51)

Code/audio-plan only, no render. Voice whole takes moved only; music untouched.
Net **+20f, 1908 → 1928**. Hadi's-call intra-take split (+28f) NOT included.

## Pause list (kit/timing.py remap_fn format, original numbering)

`pauses.json`: `[(318,+10), (655,-27), (760,+8), (1160,+9), (1272,-9), (1272,-8), (1514,+17), (1785,+20)]`

Same list goes to `kit/audio.build_unit_audio(pauses=...)` (Unit 3
`build_audio_u3v1.py` PAUSES convention) and to assembly frame remap
(hold = repeat frame P; trim = drop P+1..P+|d|), **except** `[1272,-8]`:
that entry is realised by the key pull (`apply.py`), not by dropping frames.
Dropping it at assembly too would double-count and break the 1928 length.
For the `[1272,-9]` trim: in the pulled render the still frames before the
cutter exit are 1264–1272 — drop those 9. Rendered 1273–1281 is exit
animation, not still.

| Row | Moment | Entry | Gap before → after | Target | Still proof (Cut 16, changed px \|diff\|>8, of 921,600) |
|---|---|---|---|---|---|
| U4-16 | after "below." | hold F318 +10 | 0.48 → **0.81s** | sentence 0.70–0.95 ✓ | F303–321 diffs 15–25px (codec noise); F322 rises 59→223… |
| U4-26 | after "speed?" | trim F655 −27 (drop 656–682) | 2.49 → **1.59s** | question ~1.6 ✓ | dropped frames all **0px**; still F628–648 & 655–684 = 0, blip F649–654 ≤41px avoided, motion resumes F686 |
| U4-29 | after "too." | hold F760 +8 | 0.63 → **0.90s** | idea 1.10–1.50 ✗ flag | F754–769 = 0px; blip F770–771 28px; motion F784 |
| U4-34 | after "speed." | hold F1160 +9 | 0.50 → **0.80s** | sentence ✓ | F1140–1169 all 0px |
| U4-36 | after "up?" | trim F1272 −9 + key pull −8 | 2.15 → **1.58s** | question ~1.6 ✓ | original F1273–1280 ≤1px, F1281 80px (exit first visible); still through F1280 |
| U4-43 | after "changes." | hold F1514 +17 | 0.53 → **1.10s** | idea 1.10–1.50 ✓ | F1513–1518 = 0px, F1519 4px |
| U4-51 | after "three." | hold F1785 +20 | 0.55 → **1.22s** | section 1.10–1.50 ✓ | F1783–1788 diffs 1–8px; motion F1789 (80px) |

Frame-diff: full Unit 4 decoded from `cut16-build/out/Direction-Units-01-06-Cut-16.mp4`
(film frames 8250–10157), per-frame counts in `framediff.json`.
P choices: each P is inside the still, after the previous take's speech end and
before the next take's start, so the intended take actually moves. In
particular U4-43 P=1514, not 1516: B046 starts F1515, and P≥1515 would leave
the speech gap unchanged. U4-26 P=655 so every dropped frame is exactly 0px.

## Voice takes (whole, moved only; u4-strips.json)

B036 1→1, B037 143→143, B038 328→338, B039 525→535, B040 709→692,
B041 778→769, B042 902→893, B043 983→974, B044 1167→1167, B045 1335→1318,
B046 1515→1515, B047 1633→1633, B048 1793→1813. Unit end 1908→1928;
20f tail after B048 preserved.

## Key pull (apply.py)

Pulls ONLY keys in F1280–1348 by −8f (handles too), idempotent via scene
prop `c8_key_pull_done`, saves in place. Tested on
`work/project/opening/Picture-04-C8.blend` (fresh: **68 keys, 11 actions**;
re-run skips) and `Picture-04-C8-afterC3.blend` (C3 first, then C8:
**62 keys**). Before/after fcurve diff over all 1,658 curves: only in-range
keys moved, values unchanged, no collisions/order inversions (asserted in
script). Objects: B036 | Speed axis, B043 | Patrol course, B044 | Home,
B045 | size / SIZE / Size, Coordinate register, Corner | Copper rivet,
Function | Home, Function | Patrol, and material `Speed grid | size` Glow
(Arrowhead.001, B045 | Highlight). No blink/overshoot introduced: values and
relative key spacing inside the range are unchanged.

## Flags for coordinator / Hadi

1. **U4-29 result 0.90s is below the idea-shift target** (1.10–1.50s). +8 is
   the inventory/plan value; reaching 1.10s needs +14. Not changed.
2. **After C3, the literal F1280–1348 range breaks the tag exits C3 just
   harmonised.** C3 set Function | Patrol / Function | Home exits to
   F1279–1293 (14f); the pull moves only the F1293 end keys → F1279–1285
   (**6f exits**). Patrol course is fine (C3 1287–1301 → 1279–1293, 14f).
   Recommend coordinator widen the pull range to include F1279 (one-line
   `LO` change in apply.py) or accept 6f tag exits. Delivered literal per task.
3. **Segments crossing F1348 stretch by 8f** (keys after 1348 stay): Home
   location move F1337–1363 → 1329–1363 (26f→34f; start stays synced to
   "Move", final F1320, but the move now takes 8f longer to arrive),
   B045 size/Size scale 17f→25f, SIZE scale and size Glow plateaus +8f.
   Inherent in the specified pull range.
4. **Cutter exit now starts on "up?"** Original exit visible F1281, speech
   ends ~F1270.5; −17 total puts exit start at final F1264, exactly the
   "up?" word frame (F1264), ~6f before speech ends. Inherent in
   trim-9 + pull-8 with B044 unmoved; the shrink's first frames are tiny
   (80px). Flagged, not changed.
5. **Merge order vs C7:** apply.py pulls whatever keys are in F1280–1348 at
   run time. If C7's glow retime runs first and moves the Glow keys
   (F1337/1348) out of range, they won't be pulled. Run C8 pull before C7,
   or accept.
6. Assembly must not drop frames for the `[1272,-8]` entry (see top), and
   the 9f still trim drops pulled-render F1264–1272.
