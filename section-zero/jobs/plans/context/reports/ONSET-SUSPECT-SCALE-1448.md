# ONSET-SUSPECT-SCALE-1448 (row 54096) — classification + regen, 2026-12-14 15:43–15:59 EST

Re-measured first: `visual_audio_block.py --check-all` = 187 voiced, fitted 135,
suspect scale<0.90: 23 (B040 B041 B042 B046 B053 B059.1 B078 B079.1 B082 B086.1
B088.1 B091.2 B091.4 B094 B096 B098.2 B103.1 B103.5 B103 B104.5 B107.2 B107.4 B107),
bounds violations 0.

## Classification: 23/23 ASR-table-wrong · 0 take-truncated · 0 wrong-take

Evidence (suspect_classify.py, measured from take + table only):
- Word counts match locked text on 20/23; pace on take energy 2.2–4.6 wps (normal),
  pace on table span 1.75–4.09 wps (implausibly slow) — the table, not the take, is stretched.
- Table span overflows take dur on all 23 (+0.21…+1.41 s); last ONSET itself past
  take end on 19/23. Per-take onset_shift_s 0.10–0.74 s (healthy B001: 0.071).
- Concat bleed, the mechanism: B107.2 table has trailing "I'm going" (next beat),
  B094 trailing "We", B107.4 missing first word "And" (shift 0.739 anchored "the" to 0).
  Old method = faster-whisper base.en on silence-separated concat + midpoint assignment.
- Not truncated: locked words all present, tail RMS −31…−44 dB, speech fills take
  (energy first=0.0, last=dur on all 23 — placeholder Ravi takes have no padding,
  so energy edges alone cannot classify; classifier's first-pass truncated/wrong
  labels from tail/match-offset were wrong and are superseded by this file).
- Not wrong-take: per-take re-ASR recovers the locked words on every beat (below).

## Fix: per-take regen (regen_onsets_pertake.py, tiny.en, asr-venv)

21/23 accepted first pass (ASR=locked words, last end inside take, e.g. B103.5
"Look closer." 0.00–0.76 in 0.896 s take, was scale 0.477). B042/B096 needed
beam5 + initial_prompt=locked (tiny split "houseboat", inserted "the"); both then
exact. B096 "A" is zero-duration at 1.40 (swallowed before "vessel") — anchor
users should treat that one onset as ±0.15 s. Tables keep locked words, onset_shift_s=0,
method string records the regen. No take re-cut, no beat blocked.

## After

`--check-all`: 187 voiced, fitted 112, **suspect 0**, bounds/monotonic violations 0.
Consumer note: C3-MIGRATE rows can now take words from these 23 tables without a
scale<0.90 estimate. Gate so this cannot silently return: row 54736
(--check-all must exit nonzero on suspect>0; it exited 0 with 23 suspects).

consumer-check: C3-MIGRATE rows writing words into unit files; visual_audio_block --check-all
  ran: python3 plans/context/visual_audio_block.py --check-all
  output: check-all: 187 voiced beats, fitted 112, suspect scale<0.90: 0 [] / bounds/monotonic violations: 0 [] / exit 0
  (before regen, same command: fitted 135, suspect 23, exit 0; gate row 54736 made suspect>0 exit 1, planted --selftest 4/4)
