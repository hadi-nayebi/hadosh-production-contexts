# J0045 — HQ m-muse-008/009 + m-muse-006 take check (3b6aeac7, 2026-12-11 00:49:24–00:58:19 EST)
## HQ
- m-muse-008 (pause B094e–B094l), commit 7ac6ec2; superseded by m-muse-009 (full amendment: B094e–j replaced by P034 texts, B094k/l cancelled, B055 added with ≤8.4 s / drop "Here" rule, B094g tight), commit c398687. Both byte-preserving inserts, read back identical, earlier messages unchanged, parse OK. Batch = 28 lines.
## m-muse-006 takes (Drive working folder)
| file | SHA-256 vs HQ | format | ASR (faster-whisper base.en) | file LUFS / peak | head / tail silence (−50 dB) |
|---|---|---|---|---|---|
| B015-02_voice.wav | match | 48 kHz 24-bit mono | exact | −18.9 / −0.1 dBFS | 0.25 / 0.30 s |
| B027_voice.wav | match | 48 kHz 24-bit mono | exact; 0.70 s gap between sentences | −18.9 / −0.6 | 0.23 / 0.30 s |
| B030_voice.wav | match | 48 kHz 24-bit mono | exact ("1 number" = ASR digit form of "One") | −17.8 / −0.7 | 0.35 / 0.25 s |
Head/tail silence is 0.23–0.35 s (Codex's 100 ms padding + the model's own lead-in); fine for placement by onset, trim not required. Peak −0.1 dBFS on B015-02 is pre-gain; placed gain 0.77 keeps it clear.
## Placement in context (scratch scenes only, live scene untouched; audio rendered by player audio.js via capture2 --audio-only)
- B015: voice-15 ends 78.902 (fade 20 ms), new take speech onset 79.232, gain 0.7717 (matched to voice-15). Sentence-2 level −13.5 vs sentence-1 −13.7 dB RMS in mix: matched.
- B027: speech onset 168.22, gain 0.7694; PREVIEW ONLY: every voice clip ≥171.9 s shifted +1.6 s (plan §3 Δ; real insert needs P014/P005). Level −14.0 vs B028 −13.8: matched. Music not shifted in the preview.
- B030: speech onset 188.665, gain 0.6683 (−21.3 LUFS effective, plan step 5). New line −13.4 dB vs old −15.6: old take was ~2 dB under B028/B029; new matches them.
- Mix true peak −1.2 dBFS in all six renders.
## Clips (BEFORE live v23 → 1 s gap → AFTER preview; still frame + small header/caption)
- B015 https://drive.google.com/file/d/1lmGeTCDjNSBPa4BuWHAaSnF3E5URlYqm/view
- B027 https://drive.google.com/file/d/11eDYFBApaHflrNb1XP1fjvP9mOrc8M9U/view
- B030 https://drive.google.com/file/d/1I7V7rHHJMV9aMwhNcuFCalCSNGveNQz4/view
Not checked: word stress by ear (no human listening possible here); pulses/visuals not re-timed (still frame only).
