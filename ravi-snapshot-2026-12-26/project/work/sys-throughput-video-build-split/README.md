# SYS-THROUGHPUT-VIDEO-BUILD-SPLIT

Throughput counted every done video-kind job alike, so audits plus their
own reviews read as film throughput. The window in `census.log` replays
video_done 54 at video_per_h 26.98, made of research 27 and review 27
with build 0, and the old judge called it improving (`census-before.log`,
reasons empty). After the fix the same replay names an audit/review-only
window in verdict_reasons and does not read improving (`census.log`).

## Fix (ops/throughput.py only, plus its test)

- `compute()` splits video_done into `video_done_by_type`
  (build/research/review/other) and adds `video_build_done` and
  `video_build_per_h`. Exact type spellings only: every other spelling
  (the live census in `census.log` shows ops, publish and
  research+build beside the three named types; padded, case-variant,
  missing, non-string and unhashable types in `probe.log`) lands in
  other, never dropped and never silently a build. The split sums to
  video_done (probe: video_done 12, other 9).
- `judge()` honesty block: a window with done video jobs and zero
  builds names the audit/review-only (or no-build, when other is
  present) window in verdict_reasons and never reads improving. A
  build-bearing window is unchanged (probe: improving, reasons empty;
  the one-build boundary still improves; an empty window is not
  audit-only). A window dict with neither split field is a
  historical/test shape and blocks nothing, so historical
  throughput.jsonl lines stay readable; a present-but-malformed or
  disagreeing split is named in verdict_unmeasured and blocks,
  fail closed (probe hostile shapes).
- `line()` carries the split beside video_per_h.

Ops metric only: no Blender/draft gate, no historical jsonl rewriting,
no register kind/type change.

## Proof

- Known-bad first: `probe-before.log` (audit/review-only and hostile
  shapes read improving; no split fields) and `census-before.log`
  (replay verdict improving, reasons empty).
- After: from PROJ `python3 work/sys-throughput-video-build-split/probe.py`
  prints probe ALL PASS (`probe.log`, re-run diff-empty).
- Census/replay: from PROJ `python3 work/sys-throughput-video-build-split/census.py`
  (`census.log`, re-run diff-empty): source jobs and video-kind count,
  every live video type spelling, the window done set by type, replay
  split and verdict.
- Permanent cases in ops/test_throughput.py its own section; from OPS
  `python3 test_throughput.py` prints ALL PASS (1030 checks) in
  `test.log`. Consumers test_throughput_first_round.py and
  roles/test_lanes.py also ALL PASS (run beside, not stored).
- Live open-window line in `live-line.log` carries the split and names
  the current audit/review-only window.
- Diff confined to ops/throughput.py and ops/test_throughput.py
  (`pre/` holds the before copies).

## Named limits

- A window dict with neither split field (historical jsonl, older test
  shapes) is not judged for builds: the split was not measured then,
  and inventing it would rewrite history. Every window compute()
  produces now carries the split, so the next appended line is judged.
- Publish/ops video jobs count in other, per the task's
  build/research/review/other split; a publish-only window reads
  no-build with its counts named, never audit/review-only.
