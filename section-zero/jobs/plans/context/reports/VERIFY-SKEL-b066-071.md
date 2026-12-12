# VERIFY-SKEL-b066-071 — skeleton B066, B067, B068, B071, muse/sz-next fa19b6f (row 5109)

Verdict: PASS on every machine-checkable item; Ravi phone+ear check still owed before any live fast-forward (this job cannot listen, and does not claim to). Read-only: no scene JSON, GitHub or live branch touched; checked the local skel-wt copy of the fa19b6f tree + stills sheet. Job gate sha 3f59e946 is this batch's commit inside 851b83e..fa19b6f (layered LOG 21:19); fa19b6f is the sz-next head (CONTEXT_HUB 21:37). B069/B070 are not in the batch or beat files — batch is the four beats named in the job.

- Contiguity: B065 ends 434.309 = B066 start; B066 434.309–441.039, B067 –446.369, B068 –451.900, B071 –458.041 = B072 start. No gaps/overlaps (b061-065/b066-071/b072-075a.json beats[]); root includes b066-071, film duration 802.859 s.
- Voice: 4 Ravi placeholder wavs present, 8/8 assets (voice+caption) sha256 match fragment; window length == wav duration each (6.280/4.880/5.081/5.691 s), so no clipping by the window and no time-stretch. Mean volume −20.9…−20.3 dB, max −2.1…−2.0 dB; speech head 0.15–0.19 s, tail 0.06–0.35 s (B066 tightest tail). Gain 0.891 (−1 dB rule) on all four; words == final_script per asset notes, clone swap still owed.
- Pauses: exactly 0.45 s between consecutive voice windows, including B065→B066 and B071→B072 — consistent, but under the PACING 0.6–1.2 s band; flag for LAYER pace check, not a skeleton blocker (no word cut: tails + 0.45 s = ≥0.51 s silence).
- Captions: stills/sheets/b066-071.png read visually — all four cards match written.narration verbatim, white on black, ≤3 lines, legible; black + caption nodes cover exactly the batch (node clock film−2.133333). CPS 12.8–17.9: under the 20 cap, B071 marginally over the 17 target.
- Music: no score anchor inside the batch (anchors B049/B078/B087/B095); B049 bar-9 section runs under it, gain 0.06, duck −6 dB (root music.plan/duck). Coordinator pre-checks (job file): validator 0 errors (30 warnings at this batch per push_log), identity 526 frames equal, voice RMS in windows −19.3…−16.6 dB — consistent, not re-run.
- Skeleton honesty: plan_ready=no, next=LAYER-B0xx-1..5 on all four (ARC-9 house tour); caption-on-black is the declared placeholder, picture layers still owed.

STATS new_items=4 sourced_items=4 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Beat times contiguous 434.309–458.041, flush with B065/B072 — src: skel-wt system/scenes/section-zero/b066-071.json beats[] (+ neighbours).
2. 8/8 assets present, sha256 match, wav durations == voice windows, 0.45 s gaps incl. neighbours — src: b066-071.json assets/audio_runs + files under system/scenes/assets/.
3. Voice mean −20.9…−20.3 dB, max ≈−2.0 dB, heads/tails ≥0.06 s — src: ffmpeg volumedetect/silencedetect (−40 dB) on placeholder-ravi/B066,B067,B068,B071_ravi.wav.
4. Caption cards verbatim vs narration, CPS 12.8–17.9 — src: layered/stills/sheets/b066-071.png (visual) vs beats[].written.narration.
5. Music continuous under batch (B049 anchor, duck −6 dB), batch sha 3f59e946 validator 0 err/30 warn; phone/ear + live ff remain Ravi's — src: root section-zero-b001-035.final.json music; layered/push_log.json b066-071 entry; job 5109 objective.
