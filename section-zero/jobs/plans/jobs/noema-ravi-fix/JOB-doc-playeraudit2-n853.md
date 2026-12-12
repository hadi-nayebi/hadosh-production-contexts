---
id: N-853
beat: ALL
kind: DOC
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

# N-853 DOC player-audit v2 — pinned thresholds draft (from N-843)

Draft patch to `JOB-doc-playeraudit-n835.md` answering every gap in
`JOB-review-playeraudit-n843.md`. Spec only: no script run, no PASS
claimed, Ravi ratifies/edits every number below before this is a gate
(numbers are proposals, not sourced requirements). Rule unchanged:
**missing/unreadable/unknown = FAIL, never skip/conditional/sample.**

## Claim 1 — Voice identity, not filename (N-843 Claim 1)

- Ravi-signed manifest required input: per clip (41/41, B001–B035)
  `{beat, clip, sha256, duration_s, narration_text}`. Missing manifest
  or any missing field = FAIL before playback. Assert SHA-256 of
  served bytes == manifest (a Hadi-clone take in a ravi-named asset
  fails); URL/voice-id match alone no longer passes.
- ASR transcript per clip vs `narration_text`: normalized word error
  rate ≤ 0.15 and no content-word substitution of numbers/negations;
  above = FAIL naming clip (catches wrong-beat/wrong-take swaps).
  ASR unavailable = FAIL, not skip.
- Duration: `|decoded − manifest| ≤ max(0.25s, 2% of manifest)`;
  clip start times strictly monotonic, overlap/gap vs schedule ≤0.1s.
- RMS on the narration element's own analyser node only, music+SFX
  muted for the per-clip play: RMS ≥ −40 dBFS sustained ≥0.3s within
  the clip, and pre-clip baseline ≤ −60 dBFS (proves signal is the
  clip, not the bed). `currentSrc` unchanged throughout.
- Negative test runs against the served config object in-page
  (mutate in memory, never persist): undeclared/non-ravi voice must
  throw/silence, never fall back. No harness copy unless its hash ==
  served config hash, asserted and printed.
- One non-Ravi clip = hard FAIL (Hadi zero rule). Hadi listen remains
  final gate after script PASS.

## Claim 2 — Captions/B015: every threshold pinned (N-843 Claim 2)

- Visibility (all 35 beats, both 1280×720 and 390×844 — sampling and
  "preferred" deleted): computed opacity ≥ 0.9 at cue+0.5s, bbox fully
  inside viewport, bbox width ≥ 20% and height ≥ 2.5% of viewport,
  rendered text byte-exact vs `written.caption == narration` (35/35).
- Legibility: caption text/background contrast ratio ≥ 4.5:1, font
  size ≥ 14px at 390×844, caption∩main-visual overlap area ≤ 10% of
  visual bbox area (centre test deleted), `scrollHeight <= clientHeight`.
- Sync timing, all 35: await `seeked` event, pause, then sample;
  caption ≠ new text at start−0.2s, == new text at start+0.3s, clock
  tolerance ±0.05s; buffering not settled within 5s = FAIL (named).
- Toggle: **dropped as a requirement** — no source cited requires a
  caption toggle. If a toggle exists in the served player, test
  off-hides/on-restores; absence is printed `NO-TOGGLE`, not FAIL.
  Ravi reinstates only with a cited requirement.
- B015 `twice` token (cue `T` from JSON, cross-check `eight` pulse
  78.022): in-cue frames opacity ≥ 0.9, bbox width ≥ 5% of viewport
  width, pixel mean-abs-diff in bbox pre-cue vs T+0.1s ≥ 12/255,
  **and** OCR/template match reads "twice" in the T+0.5s frame
  (pixel-diff alone = "change detected", never token PASS). OCR
  unavailable = FAIL. Ravi eyeball sign-off on the PNGs is a named
  blocking gate, not advisory.

## Claim 3 — Scoped verdict + harness mechanics (N-843 Claim 3)

- Verdict renamed: `PASS-B001-B035` / `FAIL` only. Unqualified film
  PASS additionally requires a whole-film checklist, each item
  checked not assumed: total runtime ≤ 15:00, beat count/order vs
  manifest, no blank beat (every beat: visual bbox non-empty +
  narration or declared silence), B036–B045 state printed explicitly
  (empty-shell/Hadi-clone risk, B033 hole, B024 yacht each named
  PASS/FAIL/UNAUDITED — UNAUDITED blocks film PASS), music present
  start-to-end (RMS ≥ −50 dBFS in every 5s window outside declared
  gaps). Any unchecked item = film verdict `UNAUDITED`, never PASS.
- Served-SHA mechanism: hash fetched root+fragment bytes and compare
  to repo blob hashes at `--commit` (or build-stamp endpoint if Ravi
  adds one); mismatch/unhashable = FAIL. No mechanism, no audit.
- Console errors: hard FAIL for root/fragment/audio/caption/token
  errors; allowlist only favicon + analytics beacons, each allowlisted
  entry printed with justification in `audit.json`. Any other error
  = FAIL.
- Harness prechecks (reported separately from clip failures, but
  blocking): autoplay policy flag pinned in launch args, CORS mode
  stated, `AudioContext.state == "running"` asserted before Claim 1;
  precheck failure = `HARNESS-FAIL`, never counted as clip FAIL/PASS.
- Flake policy: exactly one rerun with fresh profile on FAIL; both
  runs' `audit.json` + frames kept and attached to HQ. Pass-on-rerun
  is reported `FLAKY-PASS`, not clean PASS; two FAILs = FAIL.

## Disposition

v2 closes N-843's three gap classes on paper only: identity manifest
+ ASR, all thresholds pinned with all-35 mandatory, scoped verdict +
harness/flake rules. gaps_closed stays 0 until Ravi ratifies the
numbers, supplies/signs the clip manifest, and runs it post-apply;
verified 0, plan_ready no, awaiting Ravi.
