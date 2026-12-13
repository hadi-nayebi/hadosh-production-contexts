# UPDF-APPLY-U01-9 (row 7184) — Google logo on the spoken word

- DONE (JSON only): `b8-google` opacity screen keys 31.7239–32.2295 →
  30.4394–30.9450, revealDown 31.9441–32.2295 → 30.6596–30.9450
  (screen durations/phasing preserved, shift −1.284487 s screen;
  "Google" spoken 30.965–31.145). `b8-crt-diagram` opacity fade
  31.4590–31.9441 → 29.9149–30.4000 screen (shift −1.544059 s), fully
  off 0.039 s before Google starts; `b8-crt-step`'s identical final
  fade segment moved with it (marker overlaying the diagram; leaving
  it would float over the logo until 31.944). Keys written in
  root-film local time via root clock
  [[0,0],[29.4,29.4],[31.35,29.78],[33.466333,31.333]] inverse
  (google opacity local 29.602557334–29.701076923; crt fade local
  29.500338128–29.594871795). Diff = exactly 8 key times, nothing else.
  TARGET-FILE CORRECTION: nodes live in b001-005.json, not the row's
  named b006-010.json (same as rows 7174/7182); playbook_defects=1.
  Default revertible: revert the one staging entry.
- Base/pristine: work/7184-pristine + work/7184-root overlays on
  work/inbox-val; b001-005 sha256 f4af8576… = landed row-7182 spool
  (blob 791bc7e), no later ledger entry touches b001-005, queue was 0.
- Queued once: `1797146292109-UPDF-APPLY-U01-9` (stage_writer enqueue
  --base-from pristine); spool sha256 63e6bdda… (blob 8fbb5f9) != base
  f4af8576… (blob 791bc7e), hash-checked. 0 GitHub calls, live untouched.
- CHECK events re-extract (0.001 s screen sampling): root google
  start 30.440, opacity=1 at 30.945 (≤30.95), revealDown=1 at 30.945,
  crt-diagram off 30.400, crt-step off 30.400, gap 0.039 s.
- CHECK identity outside 29.4–32.3 s: analytic track sampling
  25.0–29.4 + 32.3–36.0, 32,408 samples, 0 mismatches, max diff 0
  (diff scope = 8 key times). Pixel render attempted 4× via
  render_slot heavy + venv-capture: page goto timed out under load
  (load avg 23.7; other lanes' renders timing out too) — VERIFY row
  to re-render pixels.
- CHECK validator --no-smooth: sorted-identical pristine vs root,
  0 new; both 9 errors / 37 warnings, all pre-existing
  (B051–B055 contiguity/variants). Validator only runs after
  scratch-only removal of duplicate asset definitions
  label-void-house/label-void-boatness (b061-065 vs b072-075a,
  identical source/sha) in BOTH scratch roots; that removal was NOT
  enqueued — staging still carries the duplicate defect.
- Evidence: plans/jobs/UPDF-APPLY-U01-9/ (edit_google.py, edit.txt,
  diff.txt, check_google.py, check.txt, identity_analytic.txt,
  identity_png.py, render.log, validator-7184-*.txt).

## STATS
STATS new_items=0 sourced_items=3 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=1 json_writes=1 plan_ready=no

## CLAIMS
1. Google opacity=1 at 30.945 screen, crt off 30.400 before start 30.440: src plans/jobs/UPDF-APPLY-U01-9/check.txt
2. Enqueued spool != base, base = landed 7182 b001-005: src stage queue entry 1797146292109-UPDF-APPLY-U01-9
3. Validator 0 new, sorted-identical; identity analytic 0 mismatches outside window: src plans/jobs/UPDF-APPLY-U01-9/validator-7184-root.txt, identity_analytic.txt
