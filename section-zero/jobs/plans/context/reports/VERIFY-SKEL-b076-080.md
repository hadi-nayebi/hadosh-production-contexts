# VERIFY-SKEL-b076-080 — skeleton B076, B077, B078, B079, B079a, B080, muse/sz-next 5c7fea0 (row 5111)

Verdict: PASS on every machine-checkable item; Ravi phone+ear check still owed before any live fast-forward (this job cannot listen, and does not claim to). Read-only: no scene JSON, GitHub or live branch touched; checked the local skel-wt copy of the sz-next tree + stills sheet. Gate sha 5c7fea0268c1815ed6ec9b968d1e503233d2b6fb is this batch's commit (layered push_log); sz-next head has since moved on (fa19b6f, CONTEXT_HUB 21:37).

- Contiguity: B075a ends 487.937 = B076 start; B076 487.937–494.656, B077 –501.246, B078 –507.516, B079 –514.846, B079a –520.436, B080 –527.731 = B081 start. No gaps/overlaps (b072-075a/b076-080/b081-082d.json beats[]); root includes b076-080 beats/assets/audio_runs/nodes, film duration 802.859 s.
- Voice: 6 Ravi placeholder wavs present, 12/12 assets (voice+caption) sha256 match fragment; window length == wav duration each (6.270/6.140/5.820/6.880/5.140/6.845 s), so no clipping by the window and no time-stretch. Mean volume −20.8…−20.4 dB, max −2.0 dB all six; speech head 0.07–0.27 s, tail 0.05–0.61 s (B079a 0.051 s and B080 0.056 s tightest). Gain 0.891 (−1 dB rule) on all six; words == final_script per asset notes, clone swap still owed.
- Pauses: exactly 0.45 s between consecutive voice windows, including B075a→B076 and B080→B081 — consistent, but under the PACING 0.6–1.2 s band; flag for LAYER pace check, not a skeleton blocker (no word cut: tightest tail + 0.45 s = ≥0.50 s silence).
- Captions: stills/sheets/b076-080.png read visually — all six cards match written.narration verbatim, white on black, 3 lines each, legible; black + caption nodes cover exactly the batch (node clock film−2.133333). CPS 15.7–16.8: under the 17 target and the 20 cap.
- Music: score anchor INSIDE the batch — B078 starts the bar-45 section (U06 concept map; B049 bar-9 section runs under B076–B077), gain 0.06, duck −6 dB (root music.plan/duck). Ravi's ear check should listen across the B077→B078 seam. Coordinator pre-checks (job file): validator 0 errors (32 warnings at this batch per push_log), identity 526 frames equal, voice RMS in windows −19.3…−16.6 dB — consistent, not re-run.
- Skeleton honesty: plan_ready=no, next=LAYER-B0xx-1..5 on all six (ARC-9 house tour B076–B077, ARC-10 sphere B078–B080); caption-on-black is the declared placeholder, picture layers still owed. Pass → Ravi fast-forwards muse/section-zero-polish to this batch's sha only in film order, after the phone+ear check.

STATS new_items=6 sourced_items=6 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Beat times contiguous 487.937–527.731, flush with B075a/B081 — src: skel-wt system/scenes/section-zero/b076-080.json beats[] (+ neighbours).
2. 12/12 assets present, sha256 match, wav durations == voice windows, 0.45 s gaps incl. neighbours — src: b076-080.json assets/audio_runs + files under system/scenes/assets/.
3. Voice mean −20.8…−20.4 dB, max −2.0 dB, heads 0.07–0.27 s, tails ≥0.051 s — src: ffmpeg volumedetect/silencedetect (−40 dB) on placeholder-ravi/B076,B077,B078,B079,B079a,B080_ravi.wav.
4. Caption cards verbatim vs narration, CPS 15.7–16.8 — src: layered/stills/sheets/b076-080.png (visual) vs beats[].written.narration.
5. Music continuous under batch with B078 bar-45 anchor, duck −6 dB; batch sha 5c7fea0 validator 0 err/32 warn; phone/ear + live ff remain Ravi's — src: root section-zero-b001-035.final.json music; layered/push_log.json b076-080 entry; job 5111 objective.
