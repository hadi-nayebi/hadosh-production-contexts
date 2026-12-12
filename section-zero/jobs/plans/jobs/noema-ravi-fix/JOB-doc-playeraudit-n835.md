---
id: N-835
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

# N-835 DOC player-audit script spec — exact checks Ravi runs post-apply

Spec only. No apply, no script run, no PASS claimed. Ravi (reviewer/
integrator) runs this against the live player after applying the
strict/captions/B015 patch; Noema does not self-verify. Sources:
`JOB-v5-strict-captions.md` (41/41 by data, captions 35/35,
player wiring owed), `JOB-v5-merge.md` (B015 token in root+fragment),
`JOB-review-voice-n822.md` (unknown ≠ zero). Rule throughout:
**any missing/unreadable/unknown input = FAIL, never skip/conditional.**

## Inputs / harness (assert before any check)

- Args: `--url <live-player-url> --commit <applied-sha> --out audit.json --frames frames/`.
  Fail if served root/fragment SHA ≠ `--commit` (no stale-base audit).
- Headless browser, fresh profile/no cache, viewport 1280×720 + 390×844,
  capture console errors + failed requests; any error on root, fragment,
  audio, caption, or token asset = FAIL.
- Script emits `audit.json` `{commit, checks:[{id,pass,evidence}], verdict}`
  + frame PNGs; exit 0 only if every check passes, else exit 1 listing
  every failing id. No partial-pass exit.

## Claim 1 — Voice: 41/41 Ravi in the player, zero fallback

1. Enumerate narration clips from live root+fragments in play order;
   assert count == 41 for B001–B035 scope (print beat/clip list; a
   different count = FAIL, not a new baseline). B036+ clips, if present
   in player, are enumerated and held to the same rule — unenumerated
   scope must be printed as `UNAUDITED`, blocking whole-film PASS.
2. Config: assert `voice_modes.modes.ravi.order == ["ravi"]` exactly and
   strict/fail-closed on; assert no `hadi`/`previous` entry reachable in
   ravi mode and default `asset`/`voices.hadi` never selected.
3. Per clip (41/41, no sampling): selected voice id == ravi, resolved
   audio URL matches the ravi asset for that beat, HTTP 200, decoded
   duration > 0, and in-player seek-to-clip + play yields non-silent
   output (analyser RMS > silence floor for ≥0.3s) with `currentSrc`
   unchanged. Missing wav, fallback pick, silence, or src swap = FAIL
   naming the clip. One non-Ravi clip = hard FAIL (Hadi zero rule).
4. Negative test: temporarily request an undeclared/non-ravi voice in a
   test harness copy; assert strict throws/silences, never falls back.
5. Evidence: 41-row table `beat, clip, voice, url, duration, rms, pass`.
   Script PASS still requires Hadi listen as final gate.

## Claim 2 — Captions: wired, exact, visible, in sync

1. Data: for B001–B035 assert `written.caption` present 35/35 and
   `caption == narration` byte-exact per beat (diff printed on mismatch).
2. Player: seek to each beat midpoint; assert caption DOM node exists,
   is visible (computed display/visibility/opacity, bbox inside viewport,
   non-zero size), and its rendered text == that beat's caption.
3. Sync: at beat start−0.2s caption ≠ new beat text; at start+0.3s it ==
   new beat text (sample B001, B015, B027, B030, B035 minimum, all 35
   preferred). Stale/lagging caption = FAIL.
4. Layout: at both viewports, caption bbox does not overflow viewport,
   overlap the beat's main visual bbox centre, or clip text
   (`scrollHeight <= clientHeight`); save midpoint frame per sampled beat.
5. Toggle off hides, toggle on restores same text; captions survive
   seek backward/forward without duplication.

## Claim 3 — B015 frames: 'twice' token actually on screen

1. Data: assert B015 token node present in root and `b011-015` fragment,
   asset declared once, cue time `T` read from JSON (script prints T;
   do not hard-code). Known live pulse anchor to cross-check, not
   replace T: B015 `eight` pulse 78.022 (`JOB-v5-pulses-chips-live.md`).
2. Asset: token image loads (200, `naturalWidth>0`, no console error).
3. Frames: capture player at `T−0.5s`, `T+0.1s`, `T+0.5s`, and cue end
   `−0.1s` (both viewports). Assert token element visible at the three
   in-cue frames (opacity>0, bbox in viewport, non-zero size), absent/
   hidden at `T−0.5s`, and pixel-diff in token bbox between pre-cue and
   `T+0.1s` frames > threshold (proves picture, not just DOM).
4. No regression in same frames: B015 caption visible+exact (Claim 2),
   narration clip is the ravi pick (Claim 1), no other token/chip
   displaced off-viewport.
5. Evidence: 4+ frame PNGs named `b015_{pre,cue,mid,end}_{viewport}.png`
   + bbox/opacity/diff numbers in `audit.json` for Ravi eyeball check.

## Verdict rule

`PASS` iff Claims 1–3 all pass on the applied commit in the player,
evidence files attached to HQ; otherwise `FAIL` with failing ids.
Data-only validator PASS, DOM-only presence, or sampled clips ≠ PASS.
plan_ready: no until Ravi runs it post-apply and Hadi listens.
