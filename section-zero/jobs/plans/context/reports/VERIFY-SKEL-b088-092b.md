# VERIFY-SKEL-b088-092b — skeleton B088, B089, B092, B092a, B092b, muse/sz-next d82fa2b4 (row 5115)

Verdict: PASS on every machine-checkable item; Ravi phone+ear check still owed before any live fast-forward (this job cannot listen, and does not claim to). Read-only: no scene JSON, GitHub or live branch touched; checked the local skel-wt copy of the skeleton tree + stills sheet. Gate sha d82fa2b45cfaee9962baa9643aaf99e466d1562c matches layered/push_log.json b088-092b entry (validator 0 errors, 36 warnings, 101 beats at that batch). Note B090/B091 do not exist as beats — batch jumps B089→B092 by design of the script numbering.

- Contiguity: B087 ends 620.866 = B088 start; B088 620.866–625.756, B089 –629.087, B092 –636.818, B092a –644.097, B092b –649.410 = B093 start. No gaps/overlaps (b086b-087/b088-092b/b093-094d.json beats[]); root includes b088-092b in beats/assets/audio/root-children.
- Voice: 5 Ravi placeholder wavs present, 10/10 assets (voice+caption) sha256 match fragment; window length == wav duration each (4.440/2.881/7.281/6.829/4.863 s), so no clipping by the window and no time-stretch. Mean volume −21.0…−19.9 dB, max −2.8…−2.0 dB; speech head 0.07–0.31 s, tail 0.05–0.53 s (B092/B092a/B092b tails tight ≈0.05–0.06 s, covered by the 0.45 s gap). Gain 0.891 (−1 dB rule) on all five; words == final_script per asset notes, clone swap still owed.
- Pauses: exactly 0.45 s between consecutive voice windows, including B087→B088 (620.666→621.116) and B092b→B093 (649.210→649.660) — consistent, but under the PACING 0.6–1.2 s band; flag for LAYER pace check, not a skeleton blocker (no word cut: tails + 0.45 s = ≥0.50 s silence).
- Captions: stills/sheets/b088-092b.png read visually — all five cards match written.narration verbatim, white on black, 2–4 lines, legible; black + caption nodes cover exactly the batch (node clock film−2.133333). CPS 14.1–18.6: under the 20 cap, B092a 17.3 and B092b 18.6 over the 17 target.
- Music: no score anchor inside the batch (anchors B049/B078/B087/B095); B087 bar-9 section runs under it, next anchor B095, gain 0.06, duck −6 dB (root music.plan/duck). Coordinator pre-checks (job file): validator 0 errors, identity 526 frames equal, voice RMS in windows −19.3…−16.6 dB — consistent, not re-run.
- Skeleton honesty: ARC-12 language space (definition→boatness, circular dictionaries); caption-on-black is the declared placeholder, picture layers still owed (LAYER jobs), plan_ready=no.

STATS new_items=5 sourced_items=5 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Beat times contiguous 620.866–649.410, flush with B087/B093 — src: skel-wt system/scenes/section-zero/b088-092b.json beats[] (+ neighbours b086b-087/b093-094d).
2. 10/10 assets present, sha256 match, wav durations == voice windows, 0.45 s gaps incl. neighbours — src: b088-092b.json assets/audio_runs + files under system/scenes/assets/.
3. Voice mean −21.0…−19.9 dB, max −2.8…−2.0 dB, heads/tails ≥0.05 s — src: ffmpeg volumedetect/silencedetect (−40 dB) on placeholder-ravi/B088,B089,B092,B092a,B092b_ravi.wav.
4. Caption cards verbatim vs narration, CPS 14.1–18.6 — src: layered/stills/sheets/b088-092b.png (visual) vs beats[].written.narration.
5. Music continuous under batch (B087 bar-9 anchor, duck −6 dB), batch sha d82fa2b4 validator 0 err/36 warn; phone/ear + live ff remain Ravi's — src: root section-zero-b001-035.final.json music; layered/push_log.json b088-092b entry; job 5115 objective.
