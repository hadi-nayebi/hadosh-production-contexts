---
id: JOB-missing-pulses
row: ?
beat: ?
family: ?
stage: observe
status: done
owner: noema
updated: "2026-12-11 15:24 EST"
attempts: 1
report: 
review:
  reviewer: ravi
  ok: ?
  wrong: ?
  effective: no
  sourced_items: ?
  minutes: ?
start: "?"
end: "?"
branch: ?
---

# JOB missing pulses B009 B022 B026 B027 B028 B031 B035

Context: JOB-pulses-b001-035.md + JOB-CONTEXT-ChatGPT-established.md. Rule: one pulse per spoken mention of a visible on-screen thing, peak onset−20ms, amount 0.10 (+10% relative), spacing ≥0.5s, one at a time. Integrated copy only; no GitHub/HQ. Onsets: waveform valley/rise (10/50ms RMS) on actual NEW Ravi wavs B022/B026/B027/B028, clip-start + offset. ±~30ms; listen-verify in player still owed, no film PASS claimed.

## EXECUTE — added (peak = at+0.15 = onset−20ms, attack .15 release .20)
| beat | mention / onset | target (visible evidence) | signal at | peak | gain |
|---|---|---|---|---:|---:|
| B022 | "the GALleon" 132.110 (131.48+0.63) | `galleon` b021-025, time≥127.583, x/y at rest 912.98/319.98 until 132.287, base scale 1.0 | pulse-galleon-b022 [131.94] | 132.090 | 1 |
| B026 | "by SIZE" 162.875 (160.825+2.05); "both SIZE" 165.615 (+4.79) | `label-size` b021-025, opacity 1 from 131.333 | pulse-size-b026 [162.705,165.445] | 162.855 / 165.595 | 1 |
| B026 | "and HIStory" 166.125 (+5.30) | `label-longer-history`, opacity 1 from 138.8 | pulse-history-b026 [165.955] | 166.105 | 1 |
| B027 | "the CENter" 170.100 (167.95+2.15) | `origin-dot` b026-030, time≥166.767, opacity 1 from 166.9, scale base track→1.0 at 167.2 (converted to {base,add}) | pulse-center-b027 [169.93] | 170.080 | 1 |
| B028 | "a caNOE" stressed 172.685 (171.985+0.70) | `canoe` b026-030, canoe-set opacity ~1 from 171.1, base scale 0.94 | pulse-canoe-b028 [172.515] | 172.665 | 0.94 (=+10% relative) |

Spacing vs neighbours: B021 127.790→132.090; 159.440→162.855→165.595→166.105 (0.510, tightest)→170.080→172.665→B028 ring 176.305. All ≥0.5s.

## FAIL — exact reasons, not added (no guessing)
- B009 canoe/yacht/galleon: no individual vessel/numeral nodes in b006-010 (tray/book are baked `views` passes; canoe/yacht/galleon print/numeral nodes live in b011-015 gated on later cues word-*/value-*), and pre-existing Ravi B009 wav is not in integrated/ to measure onset. Needs node split + wav.
- B026 "boats": generic plural, no single exact target node. Not pulsed.
- B027 "arrow"/"each boat": arrows are three groups drawing on 167.483/168.383/169.050 (not at rest, generic); "boat" generic. Centre pulsed instead (exact).
- B028 "kayak": envelope after "and a" (1.40s+) is ~0.03 RMS vs canoe 0.17 — stressed onset not exact-evidence measurable by valley/rise; guessing would break −40..0ms rule. Needs forced alignment/ASR or listen-measure. "arrows" (176.3 area): arrow-kayak/canoe start 177.25, not yet visible, and would collide with existing pulse-origin peak 176.305 (<0.5s).
- B031 "vessel words": generic; `word-chips` group has no box/origin/scale, scaling it would displace all chips; no single exact chip named. Needs designed group pulse.
- B035 "speedboat" (×3): chip-speedboat visible from 196.0, but pre-existing Ravi B035 wav not in integrated/ — onset unmeasurable here; chip also slides in B035 (rest rule). Needs wav + rest-window check.

## VERIFY
JSON parses (b021-025, b026-030). `validate_ravi_zero.py integrated/section-zero-b001-035.final.json` → **41/41 proven Ravi, 0 non-Ravi/unknown, PASS exit 0**. Package/ copy NOT updated — integrator must re-package. Separate player listen/watch verify still owed.

## CONDENSE
Missing-pulse list splits three ways: exact target+measurable onset (add), generic mention/no node (design job), pre-existing wav absent (fetch/align job). Never invent onset or pulse a baked pass.
