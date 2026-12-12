# VERIFY-SKEL-b056-060 — skeleton B056–B060, muse/sz-next fa19b6f (row 5107)

Verdict: PASS on every machine-checkable item; Ravi phone+ear check still owed before any live fast-forward (this job cannot listen, and does not claim to). Read-only: no scene JSON, GitHub or live branch touched; checked the local skel-wt copy of the fa19b6f tree + stills sheet. Job gate sha fb3864d is this batch's commit inside 851b83e..fa19b6f (LOG 21:19); fa19b6f is the sz-next head (CONTEXT_HUB 21:36).

- Contiguity: B055 ends 368.063 = B056 start; B056 368.063–374.658, B057 –380.508, B058 –387.468, B059 –394.298, B060 –400.598 = B061 start. No gaps/overlaps in beat times (b051-055/b056-060/b061-065.json beats[]).
- Voice: 5 Ravi placeholder wavs present, sha256 all match fragment assets; window length == wav duration each (6.145/5.400/6.510/6.380/5.850 s), so no clipping by the window and no time-stretch. Raw RMS −20.6…−20.2 dB, peak −2.05…−2.12 dB, 0 full-scale samples; speech head 0.14–0.22 s, tail 0.07–0.29 s (B058 tightest). Gain 0.891 (−1 dB rule) on all five.
- Pauses: exactly 0.45 s between consecutive voice windows, including B055→B056 and B060→B061 — consistent, but under the PACING 0.6–1.2 s band; flag for LAYER pace check, not a skeleton blocker (no word is cut: tails above + 0.45 s = ≥0.52 s silence).
- Captions: stills/sheets/b056-060.png read visually — all five cards match written.narration verbatim, white on black, 3 lines max, legible; black node + caption nodes cover exactly the batch (node clock film−2.133333). CPS 16.1–17.9: under the 20 cap, B056/B059/B060 marginally over the 17 target.
- Music: no score anchor inside the batch; B049 bar-9 section runs under it, gain 0.06, duck −6 dB (root music.plan/duck). Coordinator pre-checks (job file): validator 0 errors, identity 526 frames equal, voice RMS in windows −19.3…−16.6 dB.
- Skeleton honesty: plan_ready=no on all five, next=LAYER-B0xx-1..5 — caption-on-black is the declared placeholder, picture layers still owed; nothing here is final picture.

STATS new_items=5 sourced_items=5 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Beat times contiguous 368.063–400.598, flush with B055/B061 — src: skel-wt system/scenes/section-zero/b056-060.json beats[] (+ neighbours).
2. 10/10 assets present, sha256 match, wav durations == voice windows — src: b056-060.json assets/audio_runs + files under system/scenes/assets/.
3. Voice RMS −20.6…−20.2 dB raw, peak ≈−2.1 dB, no full-scale samples, heads/tails ≥0.07 s — src: measured 24-bit wavs B056–B060_ravi.wav.
4. Caption cards verbatim vs narration, CPS 16.1–17.9 — src: stills/sheets/b056-060.png vs beats[].written.narration.
5. Music continuous under batch (B049 anchor, duck −6 dB); phone/ear + live ff remain Ravi's — src: root section-zero-b001-035.final.json music; job 5107 objective.
