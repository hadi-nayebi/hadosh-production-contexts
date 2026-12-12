# CTX-AUD-B075a-R B075a 21:14-21:17
REDO by 10 ms RMS level scan only (16 kHz mono, fixed -35 dB, cross-check -40 dB, pause >=0.2 s). Cut 480-495 s: B075 481.93-486.19, B076 487.21, gap 1.02 s, B075a absent. Take voice 0.11-4.43 (-40: 0.08-4.47), pauses 1.81-2.02 + 2.43-2.76. Rewrote word_times->voice_start_end_levelscan and pulse_table (0.98/2.10/3.12/4.10) in B075a.md ## AUDIO first; +1 proposed_idea_aud. Gaps: clone wav R-105 wording, pulse targets/picture, beat length (pre-existing OPEN).
STATS new_items=3 sourced_items=3 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Cut B075 ends 486.19, B076 starts 487.21, gap 1.02 s, no B075a - src: review-cut-2e35928.mp4 480-495 s 10 ms scan -35 dB
2. Take voice 0.11-4.43 s at -35 dB, 0.08-4.47 at -40 dB - src: _archive-2026-12-11-reset/jobs/J0084-voice-ravi-full/wav/B075a_voice.wav 10 ms scan
3. Pauses >=0.2 s at -35 dB: 1.81-2.02 and 2.43-2.76 - src: same take scan
4. Pulse onsets from vowel rises: CAT 0.99, BOATS 2.11, diRECtions 3.12, KINDS 4.11 (pulses -20 ms) - src: same take scan 10 ms dB series
5. completeness detail('B075a') met audio=True - src: context/completeness.py detail run 21:17
