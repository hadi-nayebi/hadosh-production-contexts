# REVIEW-CTX-AUD-B075a — review of CTX-AUD-B075a (row 2356) — 19:25–19:27 EST
Verdict: effective **no** (2/5 wrong > 1/5 limit) · verified_ok 3 · verified_wrong 2 · gaps_closed 0 · playbook_defects 1 · plan_ready no · json_writes 0

| # | Worker claim | Verdict | Evidence |
|---|---|---|---|
| 1 | B075a absent from cut, because grounded B075 offset 7.67 + 6.8 = 14.47 = B076 start | **WRONG evidence, conclusion CONFIRMED** | grounded.timing.json keys "75"/"76" are grounded-section numbering (lines "A vessel made to travel on water…" / "Most people think of a boat…"), not final_script B075/B076. Re-grounded: final_script.json B075a kind new, src est (B075 est>cut, B076 cut); cut 10 ms level scan at 16 kHz, −35 dB (−40 cross-check): B075 speech 507.81–513.93 s, next speech 514.96 s (B076), gap 1.03 s — no room for a 4.4 s line |
| 2 | Take 4.596 s, 48 kHz; manifest pace 5.38, 22 syl, −20.2 LUFS | OK | ffprobe + J0084 tmp/B075a.res.json |
| 3 | Wording = P056; est 4.0 (4.4) s, 14 words | OK | VOICE_BATCH_arc-v4.md:14; final_script B075a speech 4.4 dur 5.2 |
| 4 | Whisper word times → pulse table | **PLAYBOOK DEFECT** (left raw) | CTX.md AUD forbids whisper word times; pause positions agree with level scan, onsets unverified |
| 5 | Speech 0.08→4.43 s, pause 2.45–2.75 | OK (±0.03 s) | −35 dB: 0.11→4.43; −40 dB: 0.08→4.47; pauses ≥0.2 s: 1.81–2.02 and 2.43–2.76 (worker counted only one). Pace span basis 22/4.32 = 5.09 syl/s, in band |
| — | "No clone take of P056 wording exists" | **WRONG** | RESOURCES R-105 lists a B075a clone-voice wav in Drive Section Zero/working/ (wording unverified) |

Beat file context/B075a.md: 6 rows → checked (take, wording_check, syllables, pace, score_duck, sfx), 2 → WRONG (audio_source, voice_mode), word_times + pulse_table stay raw. New OPEN gap: measure the R-105 clone wav and check its wording.
Next: an AUD re-pass on B075a should fetch the R-105 wav and derive pulse onsets from the waveform, not whisper.
