# CTX-HAND-B036-B037 — report (HAND pass, B036>B037 edge)

Job row 1716, RETRY of the 13:23 attempt (killed by dispatcher cron timeout; that attempt
checked only cut frames 243.6/244.0 and wrote no report). Start 13:29:54 EST, end 13:32 EST.
OBSERVE ONLY. json_writes=0. Authority read: y (glaze/scene/scene.py recipe reused from
STABLE/EVENTS; live fragment b036-040.json via L-pass STABLE sync blob d36ccde9, re-read
times only — gh.py fallback per CTX.md 13:07 lesson, not retried).

## Edge definition
- Cut edge: B036 voice ends 243.16, B037 voice "Let" starts 243.94; beat boundary
  final_clock 243.867; B037 cut start 244.04 (CLOCK.md rows B036/B037).
- Film edge: B036 ends / B037 starts film 258.122 (live b036-040.json beats[]).
- Fresh cut frames this pass: plans/jobs/CTX-HAND-B036-B037/f243.6.jpg, f244.0.jpg,
  f244.5.jpg, f245.0.jpg (ffmpeg -ss on review-cut-2e35928.mp4, 1280x720).

## HANDOFF table — last 0.5 s of B036 vs first 0.5 s of B037 (cut vs live)
| prop | cut B036 end (243.6) | cut B037 start (244.04–244.5) | live at film edge 258.122 | verdict |
|---|---|---|---|---|
| Chip [6,2,…] → [6,2,0] | […] at 243.6 | [6,2,0] already at 244.0 (f244.0.jpg) | [6,2,0] on since 255.933 (prim67 in 255.733–255.933) | ✓ state matches at edge; cut flip window tightened 243.6–244.0 (was 244.1); live completes it 2.19 s before the edge, cut 0.04 s before — no pop at edge, live early |
| Flat grid on tray | full at 243.6 and 244.0 | fading 244.0–244.5, gone by 244.5 (f244.5.jpg: only faint tray lines) | full, opacity 1, never fades (prims 28–48, no end key) | ⚠ BREAK 0.5 s after edge: at the exact edge both show the grid, then cut removes it and live keeps it — live B037 opens with a grid the cut has already removed |
| Boats (speedboat + houseboat) | on tray, tags speedboat/houseboat present | on tray at 244.5 and 245.0, tags present | on tray (prims 63/64, on since 251.233), no tags | ✓ positions continuous; ⚠ tags missing live on both sides of edge (consistent omission, parity gap carried across) |
| Camera | settled low 3/4, window behind (by 243.1–243.6) | fixed, same framing 244.0–245.0 | fixed since film 255.503 (last key node 253.3697) | ✓ continuous, no move across edge either side |
| Room / book / key card / tray | static | static | static (prims 0–26, no tracks) | ✓ |
| Vertical Speed axis | green arrow up from origin at 243.6/244.0 | dashed axis present at 244.04, growing with dotted drop lines by 245.0 | ABSENT at edge; prim 61 fades in 258.600–258.900 | ⚠ POP just after edge: cut has the axis at the boundary, live has none until 0.48 s in |
| History / Size axis labels | not legible in edge frames 243.6–245.0 (axis arrows visible, no text plaques) | not legible 244.5/245.0 | missing live (only b036-lblSpeed asset) | ~ no visible break at edge (absent both sides at the edge); earlier 239.1 labels must fade with the grid — flag, not proven here |
| Bare-tray gap | — | cut: grid gone 244.5 → lift starts 244.9–245.0 (0.4–0.5 s empty tray) | none — grid stays, lift is B038 | ⚠ live never has the bare-tray beat the cut plays across this edge |

## What this closes / opens
- Closes: chip-flip timing (244.1 → 243.6–244.0); grid fade-out end (244.6 → ≤244.5);
  edge continuity verdict (continuous at the boundary itself, breaks open 0.5 s in).
- Opens (gaps for PLAN, not this pass): live grid fade-out 258.6–259.1 film to match cut
  244.0–244.5; live speed-axis fade-in retime to the edge (cut has it at 244.04);
  History/Size label fade with grid — needs 0.1 s frames 243.0–244.6 to confirm when
  the text leaves.

## Handoff rows added
- B036.md ## HANDOFF: 8 rows (table above, cut side) — added if time remained after report+flip.
- B037.md ## HANDOFF: same 8 rows (live side) — added if time remained after report+flip.

## Playbook defects
- None new. Note: the 13:23 kill confirms CTX.md 13:02 lesson — report + row flip first,
  beat-file edits only with ≥60 s left.

STATS new_items=8 sourced_items=8 events_added=0 gaps_closed=2 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Chip flips [6,2,…] → [6,2,0] in cut 243.6–244.0 (was: […] 243.6, [6,2,0] 244.1) — src: plans/jobs/CTX-HAND-B036-B037/f243.6.jpg ([…]) + f244.0.jpg ([6,2,0])
2. Cut flat grid is gone by 244.5 (was: gone 244.6) — src: plans/jobs/CTX-HAND-B036-B037/f244.5.jpg (only faint tray lines) vs f244.0.jpg (grid full)
3. Cut dashed vertical Speed axis is present at B037 start 244.04 and growing with dotted drop lines by 245.0 — src: plans/jobs/CTX-HAND-B036-B037/f245.0.jpg; B037.md EVENTS (cut_244.04.jpg "already up")
4. Live chip [6,2,0] is on 2.19 s before the film edge (in 255.733–255.933) while the cut chip completes 0.04 s before the cut edge — state matches at the edge, live early — src: live b036-040.json prims[66,67].tracks.opacity (STABLE B036.md); f244.0.jpg
5. Live grid never fades and live speed axis is absent at the film edge (fades in 258.600–258.900), so the edge is continuous at the boundary but breaks 0.5 s into B037 — src: live b036-040.json prims[28–48] (no end key) + prim[61] (STABLE B037.md); f244.5.jpg
