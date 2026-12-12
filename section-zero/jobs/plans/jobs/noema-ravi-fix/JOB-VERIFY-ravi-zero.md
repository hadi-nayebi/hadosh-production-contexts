---
id: JOB-VERIFY-ravi-zero
row: ?
beat: ?
family: ?
stage: observe
status: pending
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
start: "09:44"
end: "?"
branch: ?
---

# JOB VERIFY — Ravi-only zero (separate worker, did not build fix)

Context: JOB-CONTEXT-ChatGPT-established.md + JOB-INTEGRATE-ravi-zero.md. Live v86 3a2e836, B001-B035, 41 narration clips. Ravi-only = ZERO clone/other/unknown. Zero shortcuts.

## VERIFY (independent, 2026-12-11 ~09:44 EST)
- Validator: `python3 validate_ravi_zero.py ravi-fix/integrated/section-zero-b001-035.final.json` → **41/41 proven Ravi, 0 non-Ravi/unknown, PASS exit 0**.
- Root strict: integrated root `voice_modes.modes.ravi = {label:"Ravi only", order:["ravi"], expect:"ravi", strict:true}`. No hadi/previous fallback. PASS.
- audio.js strict (patches/audio.js): strict forces order=[expect], throws if order allows other key, silences undeclared voice-* clips, throws on non-Ravi pick. PASS by code read. NOT yet integrated into live player (patch only) — Ravi must integrate.
- SHA: all 21 new B011-B031 integrated wav sha256 == fragment asset sha256. Bad = [].
- Speech-vs-slot all 21 (ffmpeg silencedetect -45dB, independent): ALL FIT, headroom s: B011 .353 B012 .717 B013 .906 B014 1.439 B015 1.930 B016 .731 B017 1.122 B018 .816 B019 1.233 B020 1.302 B021 .494 B022 .524 B023 .988 B024 .512 B025 .290 B026 1.029 B027 .574 B028 .886 B029 2.232 B030 1.190 B031 .100. Overflow = [].
- Wording vs placed narration/inventory: 19/21 exact match. **FAIL/FLAG B027+B030**: takes use placed old cut text ("Now draw an arrow from the center to each boat." / "With one number we could compare size..."), NOT expanded final_script changed text (B027 "...each word. Unlike a single number, two numbers start to point in a direction..." / B030 "With one number, we could only say bigger or smaller... canoe and kayak alike... size and history"). Expanded text is NOT in film; needs time-insert/retiming job if Hadi wants it — not silently dropped, not crammed into 3.265s/6.32s slots.
- Listen mix `ravi-only-narration.wav`: **NOT produced — exact blocker.** 21 new clips local; B001-B006 fetched via GitHub connector blob; B007 (1,405,564 B) and other large pre-existing Ravi clips exceed connector blob display limit (download-URL only), and a sparse clone attempt was flagged execution-risk so its files must not be used. A mix with gaps would be fake evidence. Blocker clears when Ravi integrates (player itself is the listen test) or clips are provided via Drive/local checkout by approved route.

## Verdict
**PASS on Ravi-only identity-zero + slot-fit** (41/41, 0 non-Ravi, all 21 fit, sha ok, root+audio.js strict).
**FAIL/open:** (1) B027/B030 expanded final_script wording not in film; (2) strict patch + takes not yet live — Hadi cannot hear zero until Ravi integrates; (3) no listen mix file (blocker above); (4) pulses/captions/labels/music from JOB-CONTEXT checklist not re-verified in this 5-min verify.
No film PASS claimed. Next: Ravi integrate strict+takes, validator in CI, Hadi listen start-to-end, B027/B030 time-insert decision.
