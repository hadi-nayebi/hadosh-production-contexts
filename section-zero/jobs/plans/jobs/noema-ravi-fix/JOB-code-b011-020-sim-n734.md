---
id: N-734
beat: B011-B020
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

# N-734 CODE B011-B020 combined strict simulation (in-memory only)

Ravi-only = zero non-Ravi voice; one non-Ravi clip = hard FAIL.
Strict test: `asset == voices.ravi AND voices.hadi is null AND voices.previous is null`.
Python-read `integrated/section-zero/b011-015.json` + `b016-020.json` and
patches `patch-B011-012-015-strict-n725.json`, `patch-B013-strict-n714.json`,
`patch-B014-strict-n715.json`, `patch-B016-020-strict-n719.json`; applied to a
deep copy in memory only. No files edited, no self-review.

## Claims (3)

1. **Before: 1/10 strict, 9/10 trap = hard FAIL.** Only B015 `voice-15`
   (`asset:ravi-b015`, hadi null) passes. Traps (asset = hadi take, hadi
   non-null): B011 `voice-11-revised`, B012 `voice-12`, B013 `fold-voice-13`,
   B014 `swap-voice-14`, B016 `size-voice`, B017 `era-voice-17`,
   B018 `voice-18-revised`, B019 `recap-voice-19`, B020 `closing-voice-20`;
   each has `voices.ravi: ravi-b0NN`, `previous:null`, no `default` key.
2. **After simulated patches: 10/10 strict, 0 trap, 0 mismatches, 0 missed
   voice entries.** All 10 `audio_runs` voice clips covered (n725: voice-11/12
   applied, voice-15 no-op; n714: voice-13; n715: voice-14; n719: voice-16..20);
   every patch `before` matched the integrated file exactly (asset+voices);
   after: `asset:ravi-b011..ravi-b020`, hadi/previous null on all 10.
   Assets tables already hold only `ravi-b011..b015` / `ravi-b016..b020`.
3. **Missed/inconsistent entries (not selector traps, flag for Ravi).**
   (a) `default:"ravi"` added only by n719 (B016-B020); B011-B015 patches add
   no `default` key — inconsistent if player ever requires it, though strict
   test above passes without it (B015 pattern). (b) Descriptive
   `beats[].audio.voice` strings still cite old non-Ravi files for all 10 beats
   (e.g. B011 `voice-11-revised.wav`, B016 `size-order/voice-16.wav`, even
   strict B015 `arithmetic-first/voice-15.wav`) — documentation only, not the
   selector, but misleading. (c) B015 'twice' picture token still missing
   (per n725), untouched by these voice patches.

## Counts
before strict 1/10 trap 9/10 · after strict 10/10 trap 0/10 · mismatches 0 ·
uncovered voice entries 0 · verified 0 · wrong 0 · duplicates 0 ·
gaps_closed 0 · plan_ready no

## Blocker
Simulation only — Ravi review + apply n714/n715/n719/n725 to live/integrated
files, decide `default` consistency, then player voice-identity check.
Until applied, live B011-B014+B016-B020 remain Ravi-only hard FAIL.
