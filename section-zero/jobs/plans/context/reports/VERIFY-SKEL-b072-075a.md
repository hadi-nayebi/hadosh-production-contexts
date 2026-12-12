# VERIFY-SKEL-b072-075a — skeleton B072, B073, B074, B075, B075a, muse/sz-next 655a1b5 (row 5110)

Verdict: PASS on every machine-checkable item except caption pace (below); Ravi phone+ear check still owed before any live fast-forward (this job cannot listen, and does not claim to). Read-only: no scene JSON, GitHub or live branch touched; checked the local skel-wt copy + stills sheet. Gate sha 655a1b5c4204117f01663965fe9cfa74c46ab2d4 is this batch's commit (layered/push_log.json: validator 0 errors, 31 warnings, 74 beats, film_end 488.937).

- Contiguity: B071 ends 458.041 = B072 start; B072 458.041–465.891, B073 –471.701, B074 –477.711, B075 –482.891, B075a –487.937 = B076 start. No gaps/overlaps (b066-071/b072-075a/b076-080.json beats[]); film duration 802.859 s.
- Voice: 5 Ravi placeholder wavs present, 10/10 assets (voice+caption) sha256 match fragment; window length == wav duration each (7.400/5.360/5.560/4.730/4.596 s), so no clipping by the window and no time-stretch. Mean volume −21.1…−20.1 dB, max −2.1…−2.0 dB; speech head 0.07–0.24 s, tail 0.06–0.36 s (B075a tightest tail, 0.056 s). Gain 0.891 (−1 dB rule) on all five; words == final_script per asset notes, clone swap still owed.
- Pauses: exactly 0.45 s between consecutive voice windows, including B071→B072 and B075a→B076 — consistent, but under the PACING 0.6–1.2 s band; flag for LAYER pace check, not a skeleton blocker (no word cut: tails + 0.45 s = ≥0.51 s silence).
- Captions: stills/sheets/b072-075a.png read visually — all five cards match written.narration verbatim, white on black, ≤3 lines, legible; black + caption nodes cover exactly the batch (node clock film−2.133333). CPS 17.6–20.5: B073 20.5 is over the 20 cap, B075 19.7 / B074 18.0 over the 17 target — pace flag for LAYER, words themselves intact.
- Music: no score anchor inside the batch (anchors B049/B078/B087/B095); B049 bar-9 section runs under it, gain 0.06, duck −6 dB (root music.plan/duck). Coordinator pre-checks (job file): validator 0 errors, identity 526 frames equal, voice RMS in windows −19.3…−16.6 dB — consistent, not re-run.
- Skeleton honesty: plan_ready=no, next=LAYER-B0xx-1..5 on all five (ARC-9 house tour); caption-on-black is the declared placeholder, picture layers still owed.

STATS new_items=5 sourced_items=5 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Beat times contiguous 458.041–487.937, flush with B071/B076 — src: skel-wt system/scenes/section-zero/b072-075a.json beats[] (+ neighbours).
2. 10/10 assets present, sha256 match, wav durations == voice windows, 0.45 s gaps incl. neighbours — src: b072-075a.json assets/audio_runs + files under system/scenes/assets/.
3. Voice mean −21.1…−20.1 dB, max ≈−2.0 dB, heads/tails ≥0.056 s — src: ffmpeg volumedetect/silencedetect (−40 dB) on placeholder-ravi/B072,B073,B074,B075,B075a_ravi.wav.
4. Caption cards verbatim vs narration, CPS 17.6–20.5 (B073 over 20 cap) — src: layered/stills/sheets/b072-075a.png (visual) vs beats[].written.narration.
5. Music continuous under batch (B049 anchor, duck −6 dB), batch sha 655a1b5 validator 0 err/31 warn; phone/ear + live ff remain Ravi's — src: root section-zero-b001-035.final.json music; layered/push_log.json b072-075a entry; job 5110 objective.
