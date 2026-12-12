# VERIFY-SKEL-b081-082d — skeleton B081, B082, B082a, B082b, B082c, B082d, muse/sz-next f7ca0b34 (row 5112)

Verdict: PASS on every machine-checkable item; Ravi phone+ear check still owed before any live fast-forward (this job cannot listen, and does not claim to). Read-only: no scene JSON, GitHub or live branch touched; checked the local skel-wt copy of the skeleton tree + stills sheet. Gate sha f7ca0b34f1846157d1608146d27dadd161771f68 matches layered/push_log.json b081-082d entry (validator 0 errors, 33 warnings, 86 beats at that batch).

- Contiguity: B080 ends 527.731 = B081 start; B081 527.731–534.551, B082 –540.502, B082a –548.162, B082b –554.965, B082c –559.546, B082d –564.845 = B083 start. No gaps/overlaps (b076-080/b081-082d/b083-086a.json beats[]); root includes b081-082d.
- Voice: 6 Ravi placeholder wavs present, 12/12 assets (voice+caption) sha256 match fragment; window length == wav duration each (6.370/5.501/7.210/6.353/4.131/4.849 s), so no clipping by the window and no time-stretch. Mean volume −20.6…−19.9 dB, max −2.4…−2.0 dB; speech head 0.06–0.19 s, tail 0.05–0.43 s (B081/B082a/B082b/B082c/B082d tails tight ≈0.05–0.06 s, covered by the 0.45 s gap). Gain 0.891 (−1 dB rule) on all six; words == final_script per asset notes, clone swap still owed.
- Pauses: exactly 0.45 s between consecutive voice windows, including B080→B081 and B082d→B083 — consistent, but under the PACING 0.6–1.2 s band; flag for LAYER pace check, not a skeleton blocker (no word cut: tails + 0.45 s = ≥0.50 s silence).
- Captions: stills/sheets/b081-082d.png read visually — all six cards match written.narration verbatim, white on black, ≤3 lines, legible; black + caption nodes cover exactly the batch (node clock film−2.133333). CPS 14.6–18.1: under the 20 cap, B082a 17.1 and B082d 18.1 over the 17 target.
- Music: no score anchor inside the batch (anchors B049/B078/B087/B095); B078 bar-45 section runs under it, next anchor B087, gain 0.06, duck −6 dB (root music.plan/duck). Coordinator pre-checks (job file): validator 0 errors, identity 526 frames equal, voice RMS in windows −19.3…−16.6 dB — consistent, not re-run.
- Skeleton honesty: ARC-10 sphere (B081–B082c) + ARC-11 thin-out (B082d); caption-on-black is the declared placeholder, picture layers still owed (LAYER jobs), plan_ready=no.

STATS new_items=6 sourced_items=6 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Beat times contiguous 527.731–564.845, flush with B080/B083 — src: skel-wt system/scenes/section-zero/b081-082d.json beats[] (+ neighbours b076-080/b083-086a).
2. 12/12 assets present, sha256 match, wav durations == voice windows, 0.45 s gaps incl. neighbours — src: b081-082d.json assets/audio_runs + files under system/scenes/assets/.
3. Voice mean −20.6…−19.9 dB, max −2.4…−2.0 dB, heads/tails ≥0.05 s — src: ffmpeg volumedetect/silencedetect (−40 dB) on placeholder-ravi/B081,B082,B082a,B082b,B082c,B082d_ravi.wav.
4. Caption cards verbatim vs narration, CPS 14.6–18.1 — src: layered/stills/sheets/b081-082d.png (visual) vs beats[].written.narration.
5. Music continuous under batch (B078 bar-45 anchor, duck −6 dB), batch sha f7ca0b34 validator 0 err/33 warn; phone/ear + live ff remain Ravi's — src: root section-zero-b001-035.final.json music; layered/push_log.json b081-082d entry; job 5112 objective.
