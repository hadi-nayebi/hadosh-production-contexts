# REVIEW-CTX-AUD-B107-R — reviewer of CTX-AUD-B107-R (row 4016) — 23:55–23:57 EST
Verdict: effective YES (new_items 10, sourced 10, verified 5 ok / 0 wrong, duplicates 0, events_added 9, gaps_closed 0, json_writes 0, plan_ready no). FIX-2155 novelty: new_facts=10, duplicates=0 — corrected −35 dB measurements replace the 4 wrong whisper/silencedetect rows (redo cause), not restatements; retained sfx/OPEN rows keep old pass and are not counted.
Own measurements: ffprobe review-cut-2e35928.mp4 duration 736.033333; silencedetect noise=-35dB:d=0.05 from 720 s (voice-end silence start 734.167); own 10 ms RMS scan 724–736.1 s at −35/−40 dBFS (scratch work/review-b107r/).
1. Voice start 729.97, room floor −46..−50 dB before — OK (scan: first ≥−35 dB run 729.97–730.12; 729.70–729.96 ≈ −46..−50 dB).
2. Sentence pause 730.77–731.85 = 1.08 s (−40 dB 730.78–731.85) — OK (own scan gaps exactly these).
3. Sentence 2 731.85–734.16; sub-pauses 732.45–732.57 + 733.35–733.45 at −40 dB only — OK (own −40 dB gaps exact; both <0.2 s so correctly not −35 dB pauses — the two −40-only rows are cross-checks, not objective violations).
4. Pace 18 syl / 3.11 s = 5.79 syl/s, above 4.8–5.4 band — OK (4.19−1.08=3.11; 18/3.11=5.79). Minor: −40 dB pause total in beat file was 1.30 s/6.23 — actual 1.07+0.12+0.10=1.29 s → 6.21; FIXED in context/B107.md pace bullet.
5. Pre-gap 725.10–729.97 = 4.87 s; bank release 730.46 → pulse 730.44 — OK (last ≥−35 dB run before 729.97 ends 725.10; scan run 730.46–730.55 after 730.37–730.45 closure).
Completeness: detail('B107') met audio=True (own run), plan_ready False. AUDIO table 9 data rows, all scan-cited, pass CTX-AUD-B107-R (16 pass-tagged lines incl. 7 bullets). Maturity raw→checked on pace/pulses/caption_cps/gaps.
playbook fix: CTX.md AUD line — state −40 dB sub-0.2 s cross-check rows are allowed if labelled "not a −35 dB pause", and pause totals must show their addends (1.07+0.12+0.10) so pace arithmetic is checkable.
