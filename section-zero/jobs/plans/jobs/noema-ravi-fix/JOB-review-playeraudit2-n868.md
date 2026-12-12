---
id: N-868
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

# N-868 REVIEW player-audit v2 (N-853)

Reviewed: `JOB-doc-playeraudit2-n853.md` (local hidden_files/ravi-fix).
Checks requested: (a) thresholds concrete/checkable, (b) Ravi-only zero
rule present. No script run, no player audit performed by this review.

## Verdict: PASS (as draft spec) — BLOCKED as executable gate

Passes both requested checks on paper. Not plan_ready, gaps_closed 0:
numbers are explicitly unratified proposals, the Ravi-signed manifest
does not yet exist in the doc, and nothing has been run. Calling this
an audit PASS would be a defect; N-853 itself correctly refuses that.

## Claim 1 — Thresholds concrete/checkable: PASS

Every former vague term now has a number, unit, scope, and failure
action. Spot-verified in text: ASR WER ≤0.15 + no number/negation
substitution; duration |decoded−manifest| ≤ max(0.25s, 2%); schedule
overlap/gap ≤0.1s; narration RMS ≥−40 dBFS sustained ≥0.3s, baseline
≤−60 dBFS, music/SFX muted, own analyser node; captions all-35 at
1280×720 AND 390×844 (sampling deleted), opacity ≥0.9 at cue+0.5s,
bbox ≥20%×2.5% viewport, contrast ≥4.5:1, font ≥14px, overlap ≤10%
area, sync −0.2s/+0.3s ±0.05s, buffering >5s = FAIL; B015 `twice`
opacity/bbox/pixel-diff ≥12/255 AND OCR read (diff alone never PASS);
film scope runtime ≤15:00, music RMS ≥−50 dBFS per 5s window.
Missing/unreadable/unknown = FAIL throughout; ASR/OCR unavailable =
FAIL, not skip. Toggle correctly dropped absent a cited requirement
(`NO-TOGGLE` printed, not silently passed).

Residual checkability nits for Ravi ratification (not blockers to the
draft): ASR/OCR engine+version unpinned (WER/OCR results are
engine-dependent — pin before gate use); RMS window/hop for
"sustained ≥0.3s" unstated; contrast sampling method (which bg pixels)
unstated; WER normalization rules referenced but not enumerated.

## Claim 2 — Ravi-only zero rule: PASS, present and strengthened

Explicit: "One non-Ravi clip = hard FAIL (Hadi zero rule)"; 41/41
B001–B035 manifest with per-clip sha256 asserted against served bytes
(filename/voice-id match explicitly demoted — a Hadi-clone take in a
ravi-named asset fails); negative test on served config in-page
(undeclared/non-ravi voice must throw/silence, never fall back);
scoped verdict `PASS-B001-B035` only, B036–B045 empty-shell/Hadi-clone
risk + B033 hole + B024 yacht each named, UNAUDITED blocks film PASS;
Hadi listen remains final gate after script PASS. No conditional/
sample/rough pass path found.

## Claim 3 — Blockers before this is a gate

1. Ravi ratifies/edits every proposed number (doc states proposals,
   not sourced requirements) and pins ASR/OCR engine + RMS/contrast
   measurement details above.
2. Ravi supplies/signs the 41-clip manifest (beat/clip/sha256/
   duration/narration_text); absent manifest = FAIL by its own rule.
3. Served-SHA mechanism (root+fragment hash vs repo blob at --commit,
   or build-stamp endpoint) implemented; "no mechanism, no audit."
4. Run post-apply with harness prechecks (autoplay flag, CORS,
   AudioContext running), console-error allowlist printed, one-rerun
   flake policy (`FLAKY-PASS` ≠ clean PASS), audit.json+frames to HQ,
   Ravi eyeball on B015 PNGs, then Hadi listen.

verified 0 (review of a draft, nothing executed), plan_ready no,
awaiting Ravi ratification. Reviewer ≠ author-of-record for gate use:
Ravi is named reviewer and must ratify before any PASS claim.
