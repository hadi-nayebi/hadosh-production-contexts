---
id: N-843
beat: ALL
kind: REVIEW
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

# N-843 REVIEW player-audit spec N-835 — gaps check

Reviewed `JOB-doc-playeraudit-n835.md` against its cited sources
(`JOB-v5-strict-captions.md`: 41/41 by data, captions 35/35, player
wiring owed; `JOB-v5-pulses-chips-live.md`: B015 `eight` 78.022;
`JOB-review-voice-n822.md`: unknown ≠ zero). Spec only reviewed; no
script run, no player PASS claimed, Ravi remains reviewer/runner.
Verdict: fail-closed skeleton is right, but **not yet runnable as a
PASS gate** — three gap classes below can produce a false PASS or an
unactionable false FAIL. plan_ready stays no until Ravi patches them.

## Claim 1 — Voice check proves selection, not voice identity (false-PASS risk)

- URL-matches-ravi-asset + RMS > floor proves a file labelled ravi
  played *something* non-silent. It does not prove the audio inside is
  Ravi: a Hadi-clone take sitting in a ravi-named asset passes every
  check. Hadi's zero rule is about the voice heard, not the filename.
  Add: expected SHA-256 (or fingerprint) per clip from a Ravi-signed
  manifest, asserted against the served bytes; plus ASR transcript of
  each clip vs its narration text (catches wrong-beat/wrong-take swaps
  that duration>0 cannot). Hadi listen stays final gate, as spec says.
- RMS can be satisfied by the music bed if narration is silent/muted.
  Spec must mute/isolate music+SFX during the per-clip play, or assert
  RMS on the narration element's own analyser node, named explicitly.
- `duration > 0` is too weak: assert duration within tolerance of the
  manifest value (truncated/looped clip otherwise passes), and assert
  clip start times are monotonic with no overlap/gap beyond tolerance.
- Negative test runs on "a test harness copy" — a copy can diverge
  from live config and pass while live falls back. Run it against the
  served config object in-page (mutate in memory, never persist), or
  hash-assert copy == served before trusting it.

## Claim 2 — Caption/B015 checks have undefined thresholds and invented requirements

- Undefined numbers make verdicts operator-dependent: pixel-diff
  "threshold", opacity>0 (0.01 opacity is invisible but passes),
  bbox "non-zero size" (2px token passes), RMS "silence floor".
  Pin each: e.g. opacity ≥0.9 at cue+0.5s, token bbox ≥ stated % of
  viewport width, pixel-diff ≥ stated mean-abs-diff, RMS floor in dBFS.
  Ravi sets values; spec must not ship placeholders.
- B015 pixel-diff proves *something changed in the bbox*, not that the
  `twice` token is legibly on screen — wrong token, blur, or caption
  sliding through the bbox all pass. Add OCR/template match for
  "twice" in the cue frame, or downgrade claim wording to
  "change detected" and require Ravi eyeball sign-off on the PNGs as a
  named gate (currently only "for Ravi eyeball check", not blocking).
- Caption sync sampling ("minimum 5, all 35 preferred") contradicts
  the spec's own no-sampling/unknown=FAIL rule in Claim 1. Make all
  35 mandatory or state why 5 is sufficient; "preferred" = silent skip.
- Toggle off/on is asserted but no source cited requires a caption
  toggle to exist — if player has none by design, audit false-FAILs
  forever. Cite the requirement or drop to "if toggle exists".
- Caption legibility untested: no contrast ratio vs background, no
  min font size at 390×844, overlap test only vs visual bbox *centre*
  (caption can cover most of the visual and pass). Add contrast +
  overlap-area fraction limits.
- Seek-timing races unspecified: no wait-for-seeked/buffering settle,
  no clock tolerance. `start+0.3s` sampled early/late flakes both
  ways. Specify: await `seeked`, pause, then sample; state tolerance.

## Claim 3 — Scope/verdict can PASS a broken film; harness underspecified

- Verdict `PASS` covers B001–B035 claims only, yet reads as film PASS.
  B036–B045 empty shells/Hadi-clone risk, B033 hole, B024 yacht,
  total runtime vs 15:00 cap, music continuity, blank beats — none
  checked, and `UNAUDITED` only triggers if B036+ clips are *present
  in player*. Rename verdict `PASS-B001-B035` and require explicit
  whole-film checklist (runtime, beat count/order, no blank beat)
  before any unqualified PASS is reported to Hadi.
- Served-SHA assertion has no mechanism: player may not expose root/
  fragment SHA. Specify how (build stamp endpoint, hash of fetched
  bytes vs repo blob at `--commit`) or the stale-base guard is theatre.
- "Any console error = FAIL" will false-FAIL on favicon/analytics
  noise; needs an allowlist with justification, while keeping
  root/fragment/audio/caption/token errors hard-FAIL as written.
- Headless autoplay/analyser: spec doesn't state autoplay policy
  flags or CORS mode for WebAudio analysis; a tainted/suspended
  AudioContext yields RMS 0 = false FAIL on every clip. Pin launch
  flags and assert `AudioContext.state == running` as a harness
  precheck, reported separately from clip failures.
- No flake policy: one network hiccup = FAIL with no rerun rule.
  State rerun-once-with-fresh-profile, both runs' audit.json kept;
  a check passing only on rerun is reported as flaky, not clean PASS.

## Disposition

N-835 direction endorsed; do not run it as the post-apply gate until
Ravi patches Claims 1–3 (identity manifest, pinned thresholds,
scoped verdict + harness mechanics). No gaps closed by this review;
verified 0, plan_ready no, awaiting Ravi.
