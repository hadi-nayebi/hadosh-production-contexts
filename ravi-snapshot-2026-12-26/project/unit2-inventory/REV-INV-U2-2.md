# REV-INV-U2-2 — review of INV-U2-2 (identity trace redo)

2026-12-25 05:52–05:58 EST. No Blender, no ffmpeg, no full CI. Independent probe
`scratch/rev-inv-u2-2/probe.py` (re-derives intervals/expansion from dump+inventory,
extracts only MANUAL/EXIT_ROW/claimed_channels from confirm_dump.py) and the builder's
self-test rerun, each alone under cpu.lock nice 15; CONFIRM.json sha unchanged by rerun.

## Verdict: INV-U2-2 = shortcut (narrow: real trace correct, backward scope unbounded)

### What holds (independently recomputed)
- Forward 105/105, backward 962/962 mapped, 0 uncovered, 1,005 Clear intervals counted
  apart; intervals by path scale 376 / hide_render 335 / location 105 / matnode 96 /
  color 29 / rotation 3 / compositor 18. Shift+30 honesty metric recomputed: 37 rows,
  identical list to INV-U2-CONFIRM.json. MANUAL names all exist in dump.
- Items 25/26 in dump: I24 by scene-settings evidence, I25 audio excluded with boundary
  stated; `proof_present([])` is False. Empty proof never passes.
- Timing rows asserted, not set True: all 6 pass at their frames (coverage 0.92–1.00,
  ≤2 blips, spans are maximal pixel-still runs recomputed from u2-dmean.npy) and all 6
  FAIL shifted +30 f and −30 f (builder tested 2; probe tested all).
- Known-bads in self-test rerun PASS: empty proof, U2-03/U2-17/U2-105 +30 f, fake
  interval on unlisted origin, timing U2-28/U2-46 +30 f. Probe fakes also rejected:
  interval on a real unlisted object (753 non-Clear objects sit in no row expansion),
  location on a flight identity at row_end+26, hide_render on a non-exit identity.
- Construction scopes on real data are exact: U2-99 hits 202 = 35/7/30/130 per exit row
  (apply-log fade_objects), distance after exit-row end 5–10 f; U2-102 hits 27, distance
  5–20 f (bound +25); U2-101 compositor only, 18.
- U2-105 `right_way` cell fixed in live INVENTORY-DRAFT.md (hide_render Constant f1512
  via add_presence); completeness 86/100 arithmetic exact (9+9+9+9+10+9+6+7+9+9) with
  honest deductions; rows 99 shortcut / 6 right, 0 unsure.

### Why shortcut: backward mapping ignores channel, and U2-99 has no time bound
`interval_rows` covers an interval by ANY row whose expanded identity contains the owner
and whose frames overlap — channel is never checked for general rows, while
INV-U2-CONFIRM.json `trace.method` claims "identity + claimed channel + exact frame
overlap". Channel-strict backward leaves 152 intervals uncovered (133 hide_render,
19 scale). On real data all 152 belong to their row's event (hide_render appearance/exit
toggles at row boundaries; card-swap scale U2-42, era-ticket grow scale U2-70, glint
scale U2-86 under-claimed in driver text), so the 962/962 result is substantively right
for this dump — but the check as coded cannot distinguish them from orphans:
- Fake hide_viewport interval on a U2-03 driver inside U2-03's frames → covered by U2-03.
- U2-99 scope is `hide_render AND owner in exit group AND a > exit row end`, no upper
  bound: fake hide_render on an exit identity at f2700 → covered by U2-99. A real
  reappearance toggle 1,000 f after an exit would be silently mapped, which is exactly
  the orphan bidirectional traceability exists to surface (ISTQB/DO-178C, REV-INV-U2).

### Redo (registered INV-U2-3 + REV-INV-U2-3, no Blender; verified rule below)
Backward covers iff identity + frame overlap + channel in the row's explicit channel
set (claimed ∪ named overrides U2-42/U2-70/U2-86 scale), with hide_render allowed only
as a boundary toggle (interval start within 2 f of row start or end); U2-99 bounded to
`row_end < a <= row_end+25` (real max 10, same bound as U2-102). Probe-verified: this
rule still maps 962/962 with 0 uncovered and rejects every fake above. Add those fakes
(wrong-channel inside a row, hide_render on exit identity at f2700) to the self-test,
and make `trace.method` say exactly what the code checks. Nothing else changes:
counts, timing, items, completeness 86 stand.
