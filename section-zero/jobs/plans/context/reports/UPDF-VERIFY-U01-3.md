# UPDF-VERIFY-U01-3 — verify row 7172 (row 7173)

Producer report, 2026-12-13 19:43 EST. json_writes 0. Zero GitHub calls.
Scene JSON read-only (staged root scratch/7172-root, post-APPLY); no live edit.

## Real frame check
Rendered 4 frames 1280×720 from scratch/7172-root via tools/render_slot.sh
(heavy lane, venv-capture python; queue wait behind Blender, scene load
680.6 s under load): f684 22.8 s, f687 22.9 s, f688 22.933 s, f689 22.967 s
(row times 22.8/22.95 bracketed by f688/f689). Evidence: scratch/7173/
(f684_22.8s.png, f687_22.9s.png, f688_22.933s.png, f689_22.967s.png,
contact_crop.jpg, render_frames.py).
Pixel diff vs groundtruth/v1/p08.jpg (meanabs/255): 22.8 = 2.280 (0.894%),
22.967 = 2.282 (0.895%), both ≤1%; px differing >32/255: 0.0003% @22.8,
0.0033% @22.967 (jpg/grade residual + the dot itself).
f684 md5 75f030269a57 equals row 7171's f684 — picture unchanged by the
cue-only APPLY, as 7172's 109/109 identity render claimed.
Eyeball (CRT crop): fork diagram on CRT at 22.8, no dot; junction dot
glow present at 22.967.

## Dot on "next" (ear/ASR + keys)
- Captions (plans/context/units/unit-01/groundtruth/captions.json, B006
  ASR words): "next" 22.87–23.07, "move." 23.07–23.43.
- Staged b001-005.json keys: b7-crt-diagram time [22.356489443,
  23.900033333], opacity→0.95 and revealDown→1 by 22.776233333;
  b7-crt-step time [22.916233333, 23.900033333], opacity 0→1 over
  22.916233333→23.020558978, x 939→960 / y 506→495 by 23.376398931.
  Ancestor crt-text group has no clock.
- Dot key 22.916 = +0.046 s after "next" onset, inside the word; full
  opacity 23.021 still inside "next". Frame-to-frame: f684≡f687
  (0 px>32), f687→f688 0 px>32 (ramp start), f688→f689 25 px>32,
  bbox x942–949 y368–374 (fork junction).
- Root cues re-read in staged final.json: screen-diagram 22.36,
  screen-step 22.92; offsets vs screen 0.000/0.000 (was −0.5702/−0.5705
  pre-APPLY per row 7172 offsets.txt).

## Verdict
PASS. Table row appended to plans/context/units/unit-01/VERIFY.md.
No -R redo minted. Curiosity: PROPOSED dot-legibility line added to
plans/context/B006.md (dot's first change is 25 px in 8×7 bbox — nearly
invisible on phone; A/B pulse/ring alternate, ARC-1).

## STATS
STATS new_items=2 sourced_items=6 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

## CLAIMS
- Frames 22.8/22.967 vs p08 meanabs 0.894%/0.895% ≤1% (scratch/7173 PNGs vs groundtruth/v1/p08.jpg)
- Dot key 22.916 inside "next" 22.87–23.07, +0.046 s after onset (captions.json B006 + staged b001-005.json b7-crt-step)
- Dot first visible change f688→f689: 25 px>32, bbox x942–949 y368–374; f684≡f687
- Cues screen-diagram/screen-step = 22.36/22.92, offset 0.000/0.000 in staged final.json
