# U6-LIGHT-SWEEP-2 — declarations redo (REV-U6-LIGHT-SWEEP must-fix)

Declarations only; glow geometry, timing, path, length and peak alpha stand.
Endpoint alpha lifted from zero to 0.0015 (axis-dash precedent, invisible)
so compare gen_only alpha rule holds on every in-span frame; max per-frame
alpha step stays 0.15.

- 28 Light on segment entries: kind removed_v6/must_not_draw_gen, channel
  presence, family-union spans covering compare-drawn frames (short step
  union, long direction union, per review spans).
- Glow run step original GEN 1843 1871 and Glow run house mean GEN 1873
  1894: gen_only presence entries, spans equal to glow drawn_runs.
- check.py (work/u6-light-sweep/check.py) routes every Light/Glow entry
  through compare_u6 bucket predicates (drift-guarded against consumer
  source) and fails on inert or missing entries; inert-entry plants for
  both families refused by name. Result: glow=2 removed=28 gen_only=2
  inert=0 hostile=7.
- Dryrun chunk 1836-2323 PASS, spec paths dereferenced 837.
- Hadi flicker-vs-sweep flag from round one stands unchanged.
