---
beat: B048
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B048-ASSETS-HANDOFF
updated: "2026-12-11 22:55 EST"
---
# B048 assets + hand-off spec (shared 2026-12-11 22:55 batch, awaiting Ravi review)

Sources read locally only: queue-2238/B048-planready.md, queue-2245/B048-audio-audit.md, stale local `~/workspace/section-zero/sz-jobs/section-zero/jobs/plans/context/B048.md` (frontmatter `updated: "2026-12-11 15:49"`, plus 21:28 review). Verified against local context copy above; shared 2026-12-11 22:55 batch, awaiting Ravi review; no conditional pass.

## Load-bearing claims (max 3, exact source quotes)

1. Assets are named but beat is unbuilt with no live layers: "not built — live film ends at B039 (head cc698c6); no B048 node in the live fragments. B048 has no live layers yet." and "Assets: CRT mesh.npz / crt.blend (77 parts), room-extension.jpg, voice/entry.wav; void is procedural → rebuild as JSON layer, never a plate"
2. Void/dot must be a JSON-layer rebuild with exact values: "End: dark void, single pale-green dot (193,221,195), radius 2.3→4.95 px, centred (640,360) — src: workshop/void_scene.py:9-38; cut@306,308"
3. Hand-off boundary is unresolved: "plan_ready: no — missing: picture-vs-narration clock conflict (entry runs past 303.98), 0.5 s event table, CPT concepts, C pass every 0.5 s" and "Reconcile B048/B049 boundary: narration ends 303.98, picture ends ~307.9 — C pass to measure the dot-settle / B049-start boundary at 0.5 s."

## Exact assets pass/fail criteria to close plan_ready (assets portion)

PASS only if ALL hold, evidenced in shared `plans/context/B048.md`:
- Each named asset verified on shared `muse/sz-jobs` with exact path + size/hash: CRT `mesh.npz` / `crt.blend` (77 parts), `room-extension.jpg` (1280×720 pano), and the Ravi-only narration clip (see B048-AUDIO-RAVI-AUDIT; `voice/entry.wav` counts only if proven Ravi, reviewer != owner).
- Void/dot JSON-layer spec written (never a plate): centre (640,360), dot radius 2.3→4.95 px, disk/glow colours with explicit channel order, glass-portal alpha ramp and full-void trigger (eye within .15 of glass), camera path (level dolly, focal 1480, entry_start = word "step" − 0.10 s, 6.0 s move + 0.90 s hold).
- Missing asset = named blocker, no local-only substitutes.
FAIL if: any asset path/hash absent or local-only, void built as a plate, colour channel order ambiguous, `computer/reveal.py` (B049+) imported into B048, or assets claimed from names alone. Uncertain = FAIL.

## Exact hand-off pass/fail criteria to close plan_ready (hand-off portion)

PASS only if ALL hold, evidenced in shared `plans/context/B048.md` (mirrored in B049):
- One single B048 end / B049 start picture boundary locked via C pass at 0.5 s from 303.5–308.0 measuring dot-settle vs B049 start, resolving narration end 303.98 vs picture end ~307.9 (final_clock 307.933); boundary decided on picture, not last word.
- OPEN-2 anchor residual resolved (+0.31 s: flash-anchored entry take cut 301.27 vs CLOCK.md 300.96) so all PICTURE cut times share one anchor; 0.5 s event table completed; CPT concepts with C### ids present.
- Hand-off state explicit: void/dot centre+radius at boundary, bracket `[ size, history, speed, ? ]` fully faded out (entry_start−.75→−.13), camera/eye end state handed to B049 numerically.
FAIL if: clock conflict remains, anchor unresolved, C pass/CPT owed, reviewer == owner, or result not in shared 2026-12-11 22:55 batch, awaiting Ravi review. No conditional/rough pass.

## One objectively-incorrect thing

Dot colour channel order is wrong/ambiguous as written: PROPOSED "single pale-green dot (193,221,195)" vs PICTURE "disk BGR (193,221,195) = RGB (195,221,193)" — the same triple cannot be both the RGB value and the BGR value; the asset spec must state one channel order (per 21:28 review wrong=5, also frontmatter gaps_open=9 vs 4 GAPS bullets).

Status: shared-awaiting-review (shared 2026-12-11 22:55 batch, awaiting Ravi review), plan_ready:no, verified:0, gaps_closed:0, duplicates:0.
