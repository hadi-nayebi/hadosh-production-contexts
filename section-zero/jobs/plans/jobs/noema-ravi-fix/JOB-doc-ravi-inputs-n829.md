---
id: N-829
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

# N-829 DOC Ravi inputs checklist (single page)

Sources: N-813 (batch verdict/asks), N-819 (apply order), N-822
(voice/B036 synthesis); captions G1–G4 wording from N-807 as cited
therein. No new evidence, no apply, no self-review. Until an input
below lands, re-running gates is fake-effective (N-813/N-822).

## Claim 1 — Voice inputs Ravi must supply (N-813, N-822)

- [ ] 6 missing Ravi wavs: `B006_ravi.wav`, `B032-01_ravi.wav`,
  `B032-02_ravi.wav`, `B032-03_ravi.wav`, `B032-04_ravi.wav`,
  `B032-05_ravi.wav` (absent 12/12 checks, N-806 via N-822).
- [ ] Speech-end/lead measures + listen verdicts for the 5 gated
  trims (N-765, `apply:false`); listen gates 23.2–23.9s and
  198.6–210.8s (N-819). Ears, not JSON, decide.
- [ ] Ruling on B032-05 spill [208.79, 210.79] past 209.878 beat
  end — no trim proposed (N-822).
- [ ] Confirm Ravi-only selects `voices.ravi` and default Hadi
  asset (`line-b006` / `line-b032-01..05`, still 6/6) is
  unreachable in Ravi-only mode (N-822).

## Claim 2 — Rulings Ravi must make (N-813, N-819)

- [ ] B007 previous-null ruling — decides n762 op3 (ops1–2
  unconditional); precondition for atomic n743+n762 apply (N-819).
- [ ] Name/ratify apply set + order: manifest regen (n778 in,
  n759 superseded/do-not-apply, counts 21→22 / 11→12) →
  `patch-root-include-n742.json` → n743+n762 together (n762 alone
  = 5/41) → `patch-B015-twice-n778.json` (NOT n759; then player
  frames 78.912/79.5/80.9/81.1s) → `patch-voice-gaps-n765.json`
  → `patch-captions-root-n741.json` last, disabled (N-819).
- [ ] Captions: 4 decisions — (a) render source `written.caption`
  vs derived `written.narration`; (b) per-clip timing/split rule
  (`split_rule` UNDECIDED; B032 5 clips, B033 4 clips);
  (c) whether player reads root `captions` (if not, player change
  is Ravi's); (d) style/legibility + default on/off (N-807).
- [ ] Captions gates G1–G4 all pass before `enabled:true`:
  G1 validator fails on null caption (NOT RUN); G2 caption ==
  placed take == locked script per voice mode (BLOCKED-RAVI);
  G3 ear/ASR coverage B001–B010/B032–B035 + B027/B030 expanded +
  per-clip split (NOT RUN/BLOCKED); G4 in-player render visible +
  timed + phone-legible, Hadi listen final (NOT RUN). Any
  unchecked = stay disabled; regenerate n741 hashes/timings after
  prior patches land (N-819).

## Claim 3 — b036 sync, then one audit; verdict

- [ ] Synced live `b036-040` + `b041-045` JSON + root include
  (snapshot ends at B035, 0/10 beat files, 0 voice entries —
  Ravi-only there is UNTESTABLE, not PASS), then per-clip
  voice-identity audit B036–B045 (N-822).
- [ ] Then: one apply (not piecemeal) + 41/41-and-beyond player
  voice-identity audit; one non-Ravi clip = hard FAIL; Hadi
  listen is final gate (N-813/N-819/N-822).

Verdict: blocker is Ravi inputs/rulings above, not Noema
evidence. verified 0, gaps_closed 0, plan_ready no.
