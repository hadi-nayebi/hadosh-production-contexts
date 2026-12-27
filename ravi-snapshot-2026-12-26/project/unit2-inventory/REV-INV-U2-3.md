# REV-INV-U2-3 — review of INV-U2-3 (bounded backward trace)

2026-12-25 06:11–06:13 EST. No Blender, no ffmpeg, no full CI. Builder self-test
rerun and independent probe `scratch/rev-inv-u2-3/probe.py`, each alone under
cpu.lock nice 15; INV-U2-CONFIRM.json sha256 unchanged by rerun
(9b8acc505307556cd0588331ce85fb4f1da227cd7ed1ee8efbf92786bede8d31).

## Verdict: INV-U2-3 = right way

Both REV-INV-U2-2 defects fixed exactly as prescribed, nothing else changed
(deep-diff of INV-U2-CONFIRM.json vs pre-inv-u2-3 backup: only `job` and
`trace.method` wording).

- Backward `interval_rows` is channel-explicit: owner in expanded identity +
  frame overlap + channel in claimed ∪ CHANNEL_OVERRIDE (U2-42/U2-70/U2-86
  scale), hide_render only as boundary toggle (start within 2 f of row
  start/end). U2-99 bounded to (row_end, row_end+25].
- Builder self-test rerun PASS: 962/962 mapped, 0 uncovered, rows 105/105,
  items 25/26, construction U2-99 202 / U2-102 27 / U2-101 18, Clear 1,005
  apart, shift+30 honesty 37, pacing 83 onsets 9.06/10 s — counts unchanged.
- Independent probe (fakes the builder did not use): rotation_euler and
  hide_viewport inside U2-03 uncovered; mid-row hide_render (U2-42 identity,
  f874 of 841–908) uncovered; U2-99 boundary exact for all 7 exit rows
  (+25 maps, +26 and f2700 do not); scale inside each override row maps to it.
- `trace.method` now states exactly what the code checks.
