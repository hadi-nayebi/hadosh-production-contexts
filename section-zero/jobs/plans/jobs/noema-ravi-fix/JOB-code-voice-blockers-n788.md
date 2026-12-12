---
id: N-788
beat: B001-B035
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

# N-788 CODE B001-B035 voice-gaps blocker closure list — measures owed, no apply

Python recheck of `patch-voice-gaps-n765.json` (40 entries, `apply:false`)
against `integrated/section-zero/*.json`, following N-784. Entry+action keys
are only `prev/prev_time/next/next_time/delta_s/type/disposition/reason/
op/keep_gap_s/clip/from/to/trim_s/gate` — zero asset, target-file, or cue
(speech onset/offset) fields. 35 `none` entries need no measure. The 5
`set_clip_end` trims below (plus the flagged B032-05 spill) do. No apply.

## Claim 1 — cue measure owed per clip: measured speech-end vs trim point

For each clip, the missing measure is the **last-speech timestamp in the
Ravi wav** (last sample above an agreed silence threshold, stated with the
threshold), plus its **lead-silence offset** (wav t=0 → first speech), so
speech-end can be placed on the timeline. Registry notes give take duration
but not where silence sits; 4/5 takes fill their slot exactly, so the trim
cuts into the take unless its tail is silence — unproven today.

| clip | window cut | pass iff speech-end (abs / rel. to clip start) | slot / take / pad (s) |
|---|---|---|---|
| voice-006 | 23.565–23.85 | ≤23.565 / ≤3.395 | 3.680 / 3.680 / 0 |
| voice-b032-01 | 201.155–201.625 | ≤201.155 / ≤2.490 | 2.960 / 2.769 / 0.191 |
| voice-b032-02 | 203.75–203.915 | ≤203.75 / ≤2.595 | 2.760 / 2.591 / 0.169 |
| voice-b032-03 | 206.27–206.75 | ≤206.27 / ≤2.520 | 3.000 / 3.000 / 0 |
| voice-b032-04 | 208.79–209.43 | ≤208.79 / ≤2.520 | 3.160 / 3.160 / 0 |
| voice-b032-05 (spill, no trim proposed) | 209.878–210.79 past beat end | ≤209.878 / ≤1.088 to trim to beat end | 2.000 / 2.000 / 0 |

Also owed per window: player-listen verdict (tail audible or not) at
23.2–23.9s and 198.6–210.8s, and, if measured in the mix rather than the
stem, the next clip's first-speech onset to separate the two voices.
**Who supplies: Ravi** (owns P110 voices/slates and the player) — wav
speech-end + lead offset + listen verdict per row. **Hadi supplies no
measure**; his call only if a tail is audible: shift next start vs accept
overlap, plus final listen.

## Claim 2 — asset measures owed: files absent, hashes unverifiable, default unregistered

Ravi registry entries exist (`ravi-b006`, `ravi-b032-01..05`, each `src` +
`sha256`), but all 6 wavs (`assets/audio/voice/placeholder-ravi/
B006_ravi.wav`, `B032-0{1..5}_ravi.wav`) are absent under both `ravi-fix/`
and `ravi-fix/integrated/` (python `exists=False`, 12/12). Owed per clip:
the wav itself (or a reachable path), sha256 match against registry,
duration/sample-rate/channels, confirming duration = slot above.
**Who supplies: Ravi** (his TTS takes, his tree). Separately, default
`asset`/`voices.hadi` (`line-b006`, `line-b032-01..05`) has no registry
entry, 6/6. In Ravi-only mode Hadi must **not** supply these (zero Hadi
voice is a hard rule); **Ravi** must instead confirm the player mode
selects `voices.ravi` and the default is unreachable, or remove/replace
the default reference. Patch also lacks target file per trim
(`b001-005.json` for voice-006, `b031-035.json` for B032) — **Ravi** to
ratify adding it so the patch is self-contained.

## Claim 3 — closure rule

A trim closes only when, for that clip: (a) wav present + sha256 matches,
(b) measured speech-end ≤ trim point in the table, (c) Ravi listen verdict
= tail inaudible in the cut window. Any clip failing (b) or (c) is not
trimmed — it goes to Hadi's shift-vs-accept call. B032-05 spill closes the
same way against 209.878 before any spill trim is even proposed. Until
all rows close: `apply:false` stands, plan_ready no, Ravi reviews.
