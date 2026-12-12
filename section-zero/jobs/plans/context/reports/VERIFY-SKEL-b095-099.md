# VERIFY-SKEL-b095-099 — skeleton B095, B096, B097, B097a, B099, muse/sz-next c32135f2 (row 5118)

Verdict: PASS on every machine-checkable item; Ravi phone+ear check still owed before any live fast-forward (this job cannot listen, and does not claim to). Read-only: no scene JSON, GitHub or live branch touched; checked the local skel-wt copy of the skeleton tree + stills sheet. Gate sha c32135f2ff5c1e563e0a90703d3c97806af7dcb1 matches layered/push_log.json b095-099 entry (validator 0 errors, 39 warnings, 118 beats at that batch). Note B098 does not exist as a beat — batch jumps B097a→B099 by design of the script numbering.

- Contiguity: B094j ends 719.517 = B095 start; B095 719.517–726.487, B096 –733.177, B097 –741.627, B097a –749.951, B099 –757.986 = B102 start. No gaps/overlaps (b094e-094j/b095-099/b102-109.json beats[]); root includes b095-099 in beats/assets/audio/root-children. (push_log film_end 758.986 = B099 end +1.0 s tail, not a beat gap.)
- Voice: 5 Ravi placeholder wavs present, 10/10 assets (voice+caption) sha256 match fragment; window length == wav duration each (6.520/6.240/8.000/7.874/7.585 s), so no clipping by the window and no time-stretch. Mean volume −20.6…−20.0 dB, max −2.1…−2.0 dB; speech head 0.07–0.27 s, tail 0.06–0.49 s (B097a/B099 tails tight ≈0.06 s, covered by the 0.45 s gap). Gain 0.891 (−1 dB rule) on all five; words == final_script per asset notes, clone swap still owed.
- Pauses: exactly 0.45 s between consecutive voice windows, including B094j→B095 (719.317→719.767) and B099→B102 (757.786→758.236) — consistent, but under the PACING 0.6–1.2 s band; flag for LAYER pace check, not a skeleton blocker (no word cut: tails + 0.45 s = ≥0.51 s silence).
- Captions: stills/sheets/b095-099.png read visually — all five cards match written.narration verbatim, white on black, 3–4 lines, legible, ARC-15 header; black + caption nodes cover exactly the batch (node clock film−2.133333). CPS 16.9–17.2: under the 20 cap, B095 17.2 and B097a 17.1 marginally over the 17 target.
- Music: score anchor AT B095 (bar 45, U08 story/attention section start), no further anchor inside the batch; gain 0.06, duck −6 dB (root music.plan/duck). Coordinator pre-checks (job file): validator 0 errors, identity 526 frames equal, voice RMS in windows −19.3…−16.6 dB — consistent, not re-run.
- Skeleton honesty: ARC-15 directions keep producing (sentence→story→prompt→book direction); caption-on-black is the declared placeholder, picture layers still owed (LAYER jobs), plan_ready=no.

STATS new_items=5 sourced_items=5 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Beat times contiguous 719.517–757.986, flush with B094j/B102 — src: skel-wt system/scenes/section-zero/b095-099.json beats[] (+ neighbours b094e-094j/b102-109).
2. 10/10 assets present, sha256 match, wav durations == voice windows, 0.45 s gaps incl. neighbours — src: b095-099.json assets/audio_runs + files under system/scenes/assets/.
3. Voice mean −20.6…−20.0 dB, max −2.1…−2.0 dB, heads/tails ≥0.06 s — src: ffmpeg volumedetect/silencedetect (−40 dB) on placeholder-ravi/B095,B096,B097,B097a,B099_ravi.wav.
4. Caption cards verbatim vs narration, CPS 16.9–17.2 — src: layered/stills/sheets/b095-099.png (visual) vs beats[].written.narration.
5. Music anchor at B095 bar 45 under batch (duck −6 dB), batch sha c32135f2 validator 0 err/39 warn; phone/ear + live ff remain Ravi's — src: root section-zero-b001-035.final.json music; layered/push_log.json b095-099 entry; job 5118 objective.
