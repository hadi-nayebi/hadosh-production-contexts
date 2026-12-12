---
id: JOB-v5-pulses-chips-live
row: ?
beat: ?
family: ?
stage: observe
status: done
owner: noema
updated: "2026-12-11 15:24 EST"
attempts: 1
report: 
review:
  reviewer: ravi
  ok: ?
  wrong: ?
  effective: no
  sourced_items: ?
  minutes: ?
start: "10:25"
end: "?"
branch: ?
---

# JOB v5 pulses/chips vs live 3f47149

Pending: compare live `3f47149` pulses/chips vs v4 fixes; apply only still-missing exact fixes to `integrated-v5/section-zero/*.json` (root untouched — strict worker owns it). 5-min cap, 2026-12-11 ~10:25 EST. Context: JOB-pulses-b001-035, JOB-missing-pulses, JOB-chips-b031-035, JOB-live-3f47149-audit.

## Observe (live fetched at exact SHA, saved integrated-v5/live/)
- **B011–B020 pulses ALREADY retimed live by Ravi** (forced alignment, his takes): B012 at 55.338, B013 four 60.443/eight 61.673, B014 canoe 73.51, B015 eight 78.022, B017 size 95.692, B020 galleon 119.13; all amount .10/attack .15/release .20. v4 times differ (different takes) — **NOT overwritten**.
- **B026–B030 live reworked**: rings shifted to pulse-origin 182.57/pulse-yacht 187.37 (B027 expansion), `p054c-pulse-pair` single B030 kayak-pair pulse, word cues w27-*/w30-* present (w27-center 169.7057). v4 B026 size/history, B028 canoe pulses absent live; B027 center absent.
- **Still stale live**: B007 amount .14/attack .08 cue 26.115 (peak +210ms late), B010 .16/.08; B031–035 all .15/.08/.35, kayak-b032 active 0.36s after canoe; **chips still h39–42 cap~20** (all 14 boxes old), word-chips leaders old.
- b021-025 not fetched (1.15MB connector limit); its only v4 pulse (B021 numbers) was PASS untouched, labels axis fix unverified live.

## Execute (integrated-v5/section-zero/, from live copies)
- b006-010: cue say-numbers-b007 26.115→25.815 (peak onset−20ms), say-four-b010 47.195→47.125 (peak kept); amount/attack/release →.10/.15/.20.
- b031-035: amount→.10 (kayak-b032→0, spacing), attack/release→.15/.20, cues −70ms (peak preserved, live cues already +10.7s shifted); **14 chip boxes → v4 cap34 h68 boxes, word-chips children → v4 leaders** (chip times identical live/v4). Chip asset files: use v4 `integrated/chips-b031-035/assets/...` webp + root sha update by integrator (root not touched here).
- b026-030: added `pulse-center-b027` at w27-center−0.17=169.5357 (peak cue−20ms), attached origin-dot scale add (base track preserved).
- b011-015, b016-020: live copies unchanged.
- NOT applied: v4 B026 size/history + B028 canoe pulses (live timing/wording changed, no exact live onset cue — would be guessing); B009/B035 pulses (known FAIL).

## Verify
All 5 fragments parse OK. No validator/root run (strict worker root). In-player pulse/chip verify still owed; B021-025 labels unverified.

## Condense
Live already had Ravi-retimed B011–B030 pulses — v4 pulse times must NOT be re-applied over his takes. Still-missing were shape (amount/attack), B007 timing, kayak spacing, chips cap34, B027 center.
