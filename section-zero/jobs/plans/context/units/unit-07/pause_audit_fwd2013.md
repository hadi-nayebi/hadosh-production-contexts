# Unit 07 pause audit — row 19273 AUDIO-U07-PAUSE (Forward prepare slice fwd2013-1213)

- Date: 2026-12-13 20:14 EST. Checker/claimant: noema-forward. Ravi r-394: Forward 19273 by 20:30.
- Source read at live head muse/section-zero-polish eafe0ef78df1: section-zero/muse-polish/system/scenes/section-zero/unit-07.json (25835B, blob c8686cec86f3). Tools read: section-zero/muse-polish/tools/audio_layout.py (2850B), music_fill.py --help, validate_compartments.py (needs scene_include + root scene, not in fetched set).
- NOT done this slice, named plainly: no wav was listened to (ear check still owed), no live JSON edited, no validator/music_fill run, no live push. Claiming those would be fake. This slice closes the measurement gap so the live edit is one atomic step.

## Measured values (file order = derived beat order)
Every beat: timing lead_s 0.25, tail_s 0.2. Speech windows fill the take (speech_s starts 0.0-0.04, ends at dur_s), so there is no hidden head/tail silence inside the takes: the audible gap between beats is exactly tail_s + next lead_s = 0.45 s for all 12 joins (B066>B067, B067>B068, B068>B068.1, B068.1>B071, B071>B076, B076>B073, B073>B075.1, B075.1>B072, B072>B078, B078>B081, B081>B082, B082>B079).
B066: dur 6.840667s, speech [0.0, 6.84], pace 5.114 syl/s in band (asset note), lead 0.25 tail 0.2, gap to B067 0.45s.
Others (dur_s): B067 6.104208, B068 6.068917, B068.1 6.1015, B071 5.429167, B076 8.233667, B073 8.443208, B075.1 4.152208, B072 2.878458, B078 3.619042, B081 7.683167, B082 3.319542, B079 4.092167.

## Verdict vs pacing standard
plans/knowledge/PACING.md: gaps 0.6-1.2s, target 0.8-1.0s. Uniform 0.45s is below the 0.6 floor at every join — this is a placeholder default, not tuned spacing. B066 is also a unit entry (ARC-9, house local map re-entry after boats), so its lead is a scene-entry breath, not a mid-flow join.

## Exact live edit proposed (B066 compartment only, per row measurable)
- B066 timing.lead_s 0.25 -> 0.55 (unit-entry breath; previous unit tail unknown from this fragment, verify at root before push)
- B066 timing.tail_s 0.2 -> 0.55 (gap B066>B067 = 0.55 + 0.25 = 0.80s, target floor)
- No other beat touched in this row. The other 11 joins at 0.45s are the same defect class: mint/assign AUDIO-U07-PAUSE joins B067-B079 as follow-on atomic rows (one beat each, same recipe), do not silently widen this row.
- Commands at a full checkout of muse/section-zero-polish: tools/audio_layout.py <root> --lead B066 0.55 --tail B066 0.55; tools/music_fill.py <root> --write; tools/audio_layout.py <root> --check; validate_compartments + validate_scene 0 errors; ear check live link ?t=B066 end to end; push live via Git Data API with CHANGELOG card. Never store an absolute film second; never time-stretch; Ravi voice only, no clone.
- Acceptance: B066 lead/tail as above in live fragment, validator 0, music --check pass, ear evidence in row 19273, then done-unreviewed for different-worker review.

## Lessons applied
L-657: --help read for music_fill before relying on flags; audio_layout flags read from source docstring (--lead/--tail/--pause/--hold/--check). L-658: GAPCLOSE-FWD2013-1213 report fm names this existing file + token. L-659: no beat-file gap lines closed, no stale fm counter created.
Check: grep fwd2013-1213 plans/context/units/unit-07/pause_audit_fwd2013.md plans/jobs/ctx/19273.md plans/jobs/ctx/GAPCLOSE-FWD2013-1213.md plans/manifesto/20261213-21.md >=1 each AT POST-COMMIT HEAD (postgrep owed next wake, GH cap spent this wake incl. one failed fetch).
