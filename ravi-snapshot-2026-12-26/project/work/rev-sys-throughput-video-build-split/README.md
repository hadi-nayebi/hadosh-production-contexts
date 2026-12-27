# REV-SYS-THROUGHPUT-VIDEO-BUILD-SPLIT — verdict: right way

No must-fix. Critical list covered:

- Builder probe re-run diff-empty (`probe-rerun.log`): audit/review-only
  named not improving, build-bearing and 1-build boundary improving with
  reasons empty, empty window not audit-only, other-only no-build named,
  9 hostile split shapes unmeasured by name, compute split sums
  (video_done 12, other 9), line carries split. Probe-before shows the
  old improving/no-split shape.
- Census re-run (`census-rerun.log`): replay identical — video_done 54,
  26.98/h, by_type build 0/research 27/review 27/other 0, verdict
  video_flat_2 with audit/review-only reason. Only live-register counts
  moved (source 1462->1466, research 89->92) from sibling jobs.
- Diff vs `pre/throughput.py` confined to docstring, compute() split,
  judge() honesty block, line() split; nothing in front of Blender or
  delivery; historical jsonl untouched.
- Tests re-run under cpulock: test_throughput ALL PASS (1030 checks,
  `test-rerun.log`, pass count same as builder); consumers
  test_throughput_first_round and roles/test_lanes ALL PASS
  (`consumer1.log`, `consumer2.log`).
- Unseen-spelling census (`plants.py`/`plants.log`): live video-kind
  830, claimed exact {build, research, review}, count_outside 13
  (ops 7, publish 5, research+build 1; 3 distinct), all counted other.
  Reviewer plants the builder did not contain: type builds /
  build+review / other / build+NUL / padded research all other;
  bt bool, bt float-half, bt negative, build_done-only and bt-only
  shapes all fail closed named video_build_done; historical no-split
  window verdict unchanged.

Archive (2 rows, dropped): judge() does not read video_build_per_h
(NaN beside a real build still improving) and line() raises/prints raw
on malformed bt/per_h — dropped because line()'s only live caller is
main() on compute()+judge() output, where bt is always a dict of ints
and per_h finite by construction; no consumer feeds a hand-made split.
Named limits accepted on builder evidence (historical no-split windows
unjudged for builds; publish/ops in other).
