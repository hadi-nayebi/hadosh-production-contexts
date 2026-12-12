# LABEL-EDIT: change what a label or narration line says, or its legibility
Family: EXECUTE single (or a composite step). Output: a row in `EXE-<J>`. Land via `plans/context/stage_writer.py enqueue` on muse/sz-next (no stretch branch).

## Target
- Narration/caption text in JSON: **≤ 0:30 per line** (measured 2:59 for 7 fragments = 0:26 each, P065, n=1).
- On-screen label art (handwritten tray ink, tags): re-typeset with the existing script **≤ 5:00** (IMG-T median 33:40,
  n=2, was for NEW plaque styles; re-running a known style is the fast case, log it).

## Which kind
- **Narration text** (`beats[].narration`, captions): text only, never timing; must equal `final_script.json` exactly.
- **On-screen label**: text is in the image asset → re-typeset (same font, size, ink, plane) → ASSET-SWAP. Contrast/size
  rules: STANDARDS §6 (tray labels: handwritten ink on the tray, no plaque, Hadi 02:27).

## Steps
1. Narration: script asserts old text, sets new, validator. Label: run the style's typeset script with the new text
   (e.g. P048's tray-ink script), then ASSET-SWAP.
2. Label: warm PNG at the label's first readable frame + a phone crop (412 px wide); measure contrast ≥ 4.5:1.

## Done when
Text exact (diff vs source = 0); label readable at phone size every sampled frame; validator 0/0/0.

## Worked example (real)
P065/J0088 03:06:41–03:09:40: narration of B007, B036, B055, B086, B094, B099, B105 set from final_script.json in 7
fragments, validator 0/0/0, commit 6319f25.

## Lessons (edited in place, newest wins)
- A fragment locked by another job can't be edited: list it for that job instead of waiting (P065 → P051 for B015/B027/B030).

## Last step
`sz_job.py job end $J --status done --effective "..." --lesson "LABEL-EDIT: ..."` (COMMON §5).

## CHANGELOG
- 2026-12-12 SWEEP-0135-B: removed: commit on per-stretch branch (three-branch model) → stage_writer enqueue on sz-next
