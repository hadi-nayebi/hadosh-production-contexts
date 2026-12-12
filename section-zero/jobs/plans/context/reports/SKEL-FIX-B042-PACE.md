# SKEL-FIX-B042-PACE — row 5853, B042 pace/gap fix
2026-12-12 01:37-01:38 EST. Enqueued to staging muse/sz-next via stage_writer.py only, id 1797057505604-SKEL-FIX-B042-PACE (2 files, based 2); NOT landed yet, zero GitHub/gh.py, nothing live.
New Ravi TTS take speed 115, same words "Look at the houseboat and the cutter.", never time-stretched, never clone; 48 kHz mono pcm_s24le, -20.19 LUFS, peak -2.25 dBFS, dur 2.275708 s, sha256 1e5588557ab42efa53970a1e0bf262119e96439e3b0cd81da524866a2676262c.
Pace PASS: hand 9 syl (Look1 at1 the1 house-boat2 and1 the1 cut-ter2); silencedetect -35 dBFS d=0.05 silences lead 0.068 + internal 0.053/0.125/0.074 + trail 0.172 = 0.493 s, net speech 1.783 s -> 5.05 syl/s, inside 4.8-5.4 (was 5.73).
Gaps PASS 0.650/0.650 (same method): B041 speech end 283.347833 (clip 281.173 + span 2.174833) -> B042 onset 283.997833 (clip 283.929687 + lead 0.068146); B042 speech end 286.033604 (clip + 2.103917) -> B043 onset 286.683604 (lead 0, clip shifted +0.017604, end 291.792104).
JSON b040-045: B041 end/B042 start 284.0->283.929687, B042 end/B043 start 286.666->286.683604 (contiguity kept), voice-b042 [283.929687, 286.205395], ravi-b042 sha256/note updated. Base pristine = staging rem (fragment 50b53a7c, wav 69a6c5a2, no queued copy); spool sha fragment 1b4df2c6 != base, wav 0b7a7438 != base (hash-checked, real diff both).
Notes: EXEC-B042 ring peaks 284.44/285.62 predate this take — VERIFY-B042 sync census to re-check; B041 deliberate 1.64 s search-silence intent still recorded in fragment _why, this job pinned the 0.650 measured band per row 5853. No ear/phone/ASR (subagent cannot listen); Ravi checks before live.
STATS new_items=2 sourced_items=2 events_added=0 gaps_closed=2 duplicates=0 playbook_defects=0 json_writes=1 plan_ready=no
CLAIMS:
1. Pace 5.05 syl/s in band — src: ffmpeg silencedetect -35dBFS d=0.05 on mirror B042_ravi.wav, 9 hand syl / 1.783 s net.
2. Gaps 0.650 in / 0.650 out — src: same silencedetect on B041/B042/B043 wavs + fragment clip times above.
3. Words unchanged, Ravi only — src: TTS input == narration in b040-045.json B042; voices.ravi only.
4. Real diff enqueued — src: stage spool sha vs base sha above, enqueue id 1797057505604-SKEL-FIX-B042-PACE.
