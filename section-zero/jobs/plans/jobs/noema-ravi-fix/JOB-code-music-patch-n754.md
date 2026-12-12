---
id: N-754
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

# N-754 CODE ALL music-gap patch proposal — NONE NEEDED (timeline)

Method: read `JOB-code-music-audit-n747.md`, then independent Python
`json.load` of `integrated/section-zero-b001-035.final.json` + 7 chunks
`integrated/section-zero/b001-005.json` … `b031-035.json`; computed voice
span/gaps and root music coverage. `integrated/` not edited. No self-review.

## Claims (3)

1. **No music timeline gap — patch not needed, `patch-music-n754.json`
   deliberately not created.** Root `music` (asset `workshop-score`,
   gain 0.06) has exactly 1 edit `{bars:[1,69], at:0.03, pre_s:0.03}` →
   coverage starts 0.03−0.03 = **0.000 s**; `generated.end_s` **240.952**
   = root `duration` 240.952; `fadeOut {at:240.052, dur:0.9}` ends
   240.952. Single continuous interval **[0.000, 240.952]**, no seams.
2. **Coverage strictly contains the voice span.** 42 chunk clips = 41 voice
   (incl. `take-30` 188.515–194.835) + 1 sfx (`sfx-shutter-b033`
   210.7009–211.5731), 0 chunk music clips. Voice span **0.000–239.793342**
   (`voice-01` → `voice-035`): head gap 0.000 s, music tail after last
   voice **1.158658 s**. Largest inter-voice gaps, all under the bed:
   1.950 s `voice-20`→`voice-021` (121.825–123.775), 1.146666 s
   `voice-17`→`voice-18`, 1.060 s `voice-04`→`voice-05` — these only
   un-duck (duck hold 1.0 s), they are not music gaps. Adding any patch
   clip would create a duplicate/competing bed, violating the one-score
   rule in root `music.why`.
3. **Remaining defect is asset sync, not patchable with existing assets.**
   `integrated/assets/audio/score/workshop-score.mp3` and
   `workshop-score.analysis.json` are absent, and no `workshop-score*`
   file exists anywhere under `ravi-fix/` (glob = []), so no
   existing-asset patch can fix audibility here; substituting another
   asset would break the declared one-score design. Ravi to sync the
   declared asset (root sha256 in `assets.workshop-score`) and
   listen-check duck/un-duck at the 3 >1 s voice gaps.

Blocker: Ravi review + score asset sync/listen check. plan_ready: no.
