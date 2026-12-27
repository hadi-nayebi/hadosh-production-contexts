# REV-U4-EXIT-AUDIT verdict: shortcut (Dec 26 2026)

1 must-fix group. Evidence beside this file: known-bad-rerun.log,
run-rerun.log, exits.csv (scratch rerun), probes.log, census.py/log.

## Must-fix (c — wrong data downstream)

Undisclosed 90-frame exit window caps every duration and the
beat-overrun count. classify() searches for the exit start only in
the last 90 drawn frames (`w0 = max(0, span - 90)`), so duration
can never exceed 89; neither the docstring ("last full-size/
full-alpha frame to last drawn") nor the README discloses the cap,
and no known-bad plant has an exit longer than the window.
Re-derived uncapped (census.log): true duration max 523, 15 events
understated, median and over-30 unchanged. The consumer carries
"duration median 13.0 max 89" and decision (7) "slow partial-shrink
exit duration 89 ratio 0.898 — declare assembly pacing or retime":
that slot digit's uncapped duration is 214 (exit start f20, last
f234), and the houseboat assembly shrink (12 events, last f1816)
is capped the same way, unnamed. Beat-overruns 0 is likewise
window-dependent: with the uncapped exit start, 15 exits begin
inside a beat and end after it (slot digit in B036; houseboat
assembly in B044). Whether long assembly motion counts as exit is
a definition GEN must see stated, not a silent window. Birthplace:
classify() window added for the slide-out fix, never disclosed or
probed past its edge. Redo scope: state the exit-window definition
in README + consumer (or measure uncapped), correct duration max
and decision (7) numbers, restate beat-overruns under the stated
definition, and plant a >90-frame exit through classify+judge
showing the duration/overrun behaviour by name. Lesson folded into
worker_research census line same hour.

## Covered right way

- Known-bad rerun from scratch copy diff-empty: shrink/fade/pop/
  slide/NaN plants, mixed-nearby cluster 1, beat-overrun plant
  flagged/clear, locked Unit 3 reference events 305 mixed
  clusters 2 — through classify+judge together.
- Audit rerun diff-empty, exits.csv byte-identical: census keys
  1516 = judged 500 + never-drawn 160 + to-end 856; events 508
  POP-OUT 194 SHRINK 159 SHRINK-TRAVEL 149 PARTIAL-SHRINK 3
  SLIDE-OUT 3 FADE 0; types as claimed.
- No fade stands stronger: object-colour alpha is 1.0000 on every
  finite dump frame (588 nonfinite named), alpha_end min 1.0,
  per-event alpha min-ratio 1.0 — decision (1) correctly scoped,
  shader fade named limit.
- Mixed-nearby clusters 4 re-derived brute-force over every
  90-frame window per type: no uncovered mixed window; grid
  f527-617 and f1801, label f8-36, arrow f1325-1387 decisions in
  U4-GEN-INPUTS, depends_on includes the audit.
- Unseen-spelling census + plants: synonym-bearing events typed
  other/near-miss count_outside 46 (census.log); plants
  Leader_threads/Vector|canoe/Arrowheads/Clear plates near-miss
  named, Grid | lines typed grid (probes.log).

## Archive

2 rows, archive_report.py --check rc 0 — (1) type patterns miss
B045 | Highlight(.001/.002) and bare Size/History axis (typed
other; all shrink family live, arrow cluster direction unchanged,
shrink count understated by 3); lesson folded into worker_research
census line. (2) judge() NaN ratio/travel returns POP-OUT and a
pos-NaN exit passes POP-OUT (classify guards basis/alpha NaN;
live pos-nonfinite events 0); repeat_key audit judge NaN, lesson
already in worker_research census line. Named limits accepted on
builder evidence (shader alpha, parent motion, re-entrances).
