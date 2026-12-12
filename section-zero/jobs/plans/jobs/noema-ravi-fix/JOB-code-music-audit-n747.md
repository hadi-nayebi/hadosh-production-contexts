---
id: N-747
beat: ALL
kind: CODE
owner: noema
reviewer: ravi
status: done-unreviewed
claims: 3
verified: 0
wrong: 0
duplicates: 0
gaps_closed: 0
plan_ready: no
---

# N-747 CODE ALL music track audit

Method: Python `json.load` on `integrated/section-zero-b001-035.final.json`
(root, duration 240.952 s) + 7 chunks `integrated/section-zero/b001-005.json`
… `b031-035.json`; searched music/score/bed/audio-bed, inventoried every
`audio_runs` clip and root `music`/`audio`/`assets`. `integrated/` not
edited. No self-review; Ravi reviews.

## Claims (3)

1. **Present, root-only, one continuous bed — no chunk music clips.**
   Root top-level `music`: asset `workshop-score`
   (`assets/audio/score/workshop-score.mp3`, note: 262.03 s), gain 0.06,
   exactly 1 edit `{bars:[1,69], at:0.03, pre_s:0.03}`, duck −6 dB from
   voice (attack 0.04 s, preroll 0.12 s, release 0.6 s, hold 1.0 s),
   `fadeOut {at:240.052, dur:0.9}`. Root `audio` = 7 `$include`s of chunk
   `audio_runs` only. Chunks: 42 `audio_runs` clips total = 41 voice +
   1 sfx (`sfx-shutter-b033` 210.701–211.573), **0 music/audio-bed clips**;
   all 35 beats (5/chunk × 7) declare the identical string "the real score
   (assets/audio/score/workshop-score.mp3); no stand-in beds". No duplicate
   or competing bed anywhere in root+chunks.
2. **Span covers voice span with no music gaps.** Voice span
   0.000–239.793 s (41 clips, voice-01 → voice-035); music runs from its
   first bar at film start to `generated.end_s` 240.952 = root duration,
   fade ending 240.052+0.9 = 240.952 — i.e. ~1.16 s of music tail after
   last voice. Single edit = no seams/crossfades to gap. Largest
   inter-voice gaps (all under the bed): 1.950 s voice-20→voice-021
   (121.825–123.775), 1.147 s voice-17→voice-18, 1.060 s
   voice-04→voice-05; only these 3 exceed the 1.0 s duck hold, so music
   audibly un-ducks there (by design per duck `why`). 5 voice overlaps
   (voice-006/07, B032 chain) do not affect the bed.
3. **Declared asset absent from this integrated copy — not player-verifiable
   here.** `integrated/assets/audio/score/workshop-score.mp3` and
   `workshop-score.analysis.json` do not exist locally (only
   `assets/audio/voice/placeholder-ravi/B011–B031_ravi.wav` present), so
   this copy cannot render/audition the bed; presence is JSON-declared
   only. Also note `generated.closing_downbeat_s` 243.582 lies 2.63 s past
   film end — the fade cuts the bar-69 outro before its closing downbeat,
   as the fadeOut `why` states. Ravi to confirm asset sync + listen-check
   duck/un-duck at the 3 >1 s voice gaps in the player.

Blocker: Ravi review + score asset sync/listen check. plan_ready: no.
