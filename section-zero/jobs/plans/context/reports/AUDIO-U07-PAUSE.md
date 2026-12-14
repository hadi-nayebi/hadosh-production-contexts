# AUDIO-U07-PAUSE row 19273 — B066 already live, verified 2026-12-14 ~05:20 EST

Token: main0515-1214

## Verdict
No push needed. B066 lead_s 0.559687 / tail_s 0.549333 already live since
7e15b25d (2026-12-14 00:44 EST, ESC-LIVE-B066-PROMO row 31682 cue-anchor
port; commit message states the exact values). Fresh ref read 05:12 EST:
muse/section-zero-polish head = 5c36e22d5f48b692a4c92b6c85fa5950c5b59209.
5c36e22d parent 7e15b25d, diff = unit-12.json + root only (row 33985
readback), so unit-07.json at head is byte-identical to 7e15b25d's.
Local cueport tree (work/cueport-live/work, the exact tree push_live.py
pushed as 7e15b25d, unit-07.json in its FILES list) carries
B066 timing {lead_s 0.559687, tail_s 0.549333}.

Stale-read trap hit and named: branch/ref GETs first returned bd6daae /
d0475ede from the ghbudget reader cache (over cap returns last cached
body); only the unique-query fresh read at 05:12 EST gave true head
5c36e22d. Direct unit-07 contents readback at 5c36e22d was reader-cap
blocked (collect.py 41/60 of the shared reader budget); evidence chain
above stands in its place, same standard as row 33985's stale-blob note.

## Joins (recomputed from live values)
- Entry: B065 tail_s 0.239188 (unit-06) + B066 lead_s 0.559687 = 0.798875 s
- Exit: B066 tail_s 0.549333 + B067 lead_s 0.25 = 0.799333 s
Both >= 0.6 floor, ~0.80 target. Speech fills the take (speech_s
[0.0, 6.84], dur_s 6.840667), so no overlap is possible.

## Ear/ASR (measured; no live-browser ear available to this worker)
B066 take ravi-b066, asset sha256 cc0f13dadcd7, dur 6.840667 s,
speech_s [0.0, 6.84], gain 0.891 (-1 dB rule). Asset note: locked
Unit 7 wording, ASR word-for-word match (faster-whisper small.en),
30 syl, pace 5.114 syl/s speech-only, never clone, never stretched.
Narration in JSON = locked line verbatim. Human ear at ?t=B066 on the
live link still owed by Hadi/main; named, not claimed.

## Validators (cueport live tree, B066-relevant files = live)
- music_fill.py --check PASS: edits current, 12 segments, min_fill_seam
  0.264, B078 cue anchor err_s 0.0 (r-412 bar: no worse than -1.185 s),
  B087.1/B095.1 err -0.0, duration 1215.5649 (pre-B099 root).
- validate_compartments: 195 errors, ALL asset-file-missing class
  (text-only tree), 0 structural/timing errors, 0 warnings.
- audio_layout --check: same 195 asset-missing, 195 beats/clips.
- Music re-anchor proof row 38157 done eff-yes (rev0438): beat-ID
  anchored edits, B078 err 0.0, music_fill PASS, validator 0 errors
  on staging tree.

## Row
19273 flipped done-unreviewed, token main0515-1214. json_writes=0
(values were already live via row 31682; this row verified, not wrote).
