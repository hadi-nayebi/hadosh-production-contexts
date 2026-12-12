# VERIFY-SKEL-b094e-094j — skeleton B094e, B094f, B094g, B094h, B094i, B094j, muse/sz-next 9425fafe (row 5117)

Verdict: PASS on every machine-checkable item; Ravi phone+ear check still owed before any live fast-forward (this job cannot listen, and does not claim to). Read-only: no scene JSON, GitHub or live branch touched; checked the local skel-wt copy of the skeleton tree + stills sheet. Gate sha 9425fafeae075d0a8f0223a7edeefc497b8b6d3d matches layered/push_log.json b094e-094j entry (validator 0 errors, 38 warnings, 113 beats at that batch, film_end 720.517 = last beat end + 1 s pad).

- Contiguity: B094d ends 683.765 = B094e start; B094e 683.765–690.148, B094f –694.986, B094g –700.693, B094h –706.822, B094i –712.518, B094j –719.517 = B095 start. No gaps/overlaps (b093-094d/b094e-094j/b095-099.json beats[]); root references b094e-094j 5× (beats/assets/audio/root children).
- Voice: 6 Ravi placeholder wavs present, 12/12 assets (voice+caption) sha256 match fragment; window length == wav duration each (5.933/4.388/5.257/5.679/5.246/6.549 s), so no clipping by the window and no time-stretch. Mean volume −20.6…−20.0 dB, max −2.3…−2.0 dB; speech head ≈0.07 s, tail 0.05–0.06 s each (tight, covered by the 0.45 s gap). Gain 0.891 (−1 dB rule) on all six; words == final_script per asset notes, clone swap still owed.
- Pauses: exactly 0.45 s between consecutive voice windows, including B094d→B094e (683.565→684.015) and B094j→B095 (719.317→719.767) — consistent, but under the PACING 0.6–1.2 s band; flag for LAYER pace check, not a skeleton blocker (no word cut: tails + 0.45 s = ≥0.50 s silence).
- Captions: stills/sheets/b094e-094j.png read visually — all six cards match written.narration verbatim, white on black, 2–3 lines, legible; black + caption nodes cover exactly the batch (node clock film−2.133333, 681.632–717.384). CPS 15.8–17.9: under the 20 cap, B094j 17.9 over the 17 target.
- Music: no score anchor inside the batch (anchors B049/B078/B087/B095); B087 bar-9 section runs under it, next anchor B095 bar 45, gain 0.06, duck −6 dB (root music.plan/duck). Coordinator pre-checks (job file): validator 0 errors, identity 526 frames equal, voice RMS in windows −19.3…−16.6 dB — consistent, not re-run.
- Skeleton honesty: ARC-14 boatness computed / reverse ness highway (boat+ness add → houseness → things people make → inventions → newness → quality of being); caption-on-black is the declared placeholder, picture layers still owed (LAYER jobs), plan_ready=no.

STATS new_items=6 sourced_items=6 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Beat times contiguous 683.765–719.517, flush with B094d/B095 — src: skel-wt system/scenes/section-zero/b094e-094j.json beats[] (+ neighbours b093-094d/b095-099).
2. 12/12 assets present, sha256 match, wav durations == voice windows, 0.45 s gaps incl. neighbours — src: b094e-094j.json assets/audio_runs + files under system/scenes/assets/.
3. Voice mean −20.6…−20.0 dB, max −2.3…−2.0 dB, heads ≈0.07 s, tails 0.05–0.06 s — src: ffmpeg volumedetect/silencedetect (−40 dB) on placeholder-ravi/B094e,B094f,B094g,B094h,B094i,B094j_ravi.wav.
4. Caption cards verbatim vs narration, CPS 15.8–17.9 — src: layered/stills/sheets/b094e-094j.png (visual) vs beats[].written.narration.
5. Music continuous under batch (B087 bar-9 anchor, duck −6 dB), batch sha 9425fafe validator 0 err/38 warn; phone/ear + live ff remain Ravi's — src: root section-zero-b001-035.final.json music; layered/push_log.json b094e-094j entry; job 5117 objective.
