# BREACHES — open standards breaches in the live film (generated 2026-12-12 05:17 EST by plans/knowledge/obs/std_compact.py)

One row per BREACH an STD job measured. Learning turns top breaches into ATOM rows itself (Stage 1b, next free numeric row, never waits for HQ ack); a fixed breach disappears on the STD re-run. WATCH lines stay in the beat files only.

| beat | rule | measured | band | src |
|---|---|---|---|---|
| B001 | std.pacing.gap | 0.405 s (voice-01 end 4.895 s -> voice-02 start 5.3 s) | 0.6/0.8-1.0/1.2 s | audio_runs on b001-005.json@voice-01/voice-02 (clip times; waveform ce |
| B001 | std.pacing.key_idea_hold | 0.405 s after the opening question | ~1.2 s | audio_runs on b001-005.json@voice-01/voice-02 |
| B001 | std.pacing.min_gap | 0.405 s | >=0.6 s | audio_runs on b001-005.json@voice-01/voice-02 |
| B001 | std.pacing.density | 82% film-wide (OBS_pacing census); B001 speech 4.895/5.267 s = 93% | <=75% | OBS_pacing_2026-12-11 + audio_runs on b001-005.json@voice-01 |
| B002 | std.pacing.density | film 82% | ≤75% | OBS_pacing_2026-12-11.md film-wide gap census (128 gaps) |
| B002 | std.narration.speech_wpm | 234 wpm (16 words / 4.10 s) | ≤140 wpm, flag >170 | live fragment b001-005.json beats[B002] start 5.267 end 9.367 + narrat |
| B003 | std.pacing.gap | 0.307 s (voice-02 end 9.06 s -> voice-03 start 9.3666 s) | 0.6/0.8-1.0/1.2 s | audio_runs on b001-005.json@voice-02/voice-03 |
| B003 | std.pacing.key_idea_hold | 0.41 s after the task line (voice-03 end 14.1566 s -> voice-04 start 14.5666 s) | ~1.2 s | audio_runs on b001-005.json@voice-03/voice-04 |
| B003 | std.pacing.min_gap | 0.307 s | >=0.6 s | audio_runs on b001-005.json@voice-02/voice-03 |
| B003 | std.pacing.density | 82% film-wide (OBS_pacing census); B003 speech 4.79/4.73 s = ~100% | <=75% | OBS_pacing_2026-12-11 + audio_runs on b001-005.json@voice-03 |
| B003 | std.clutter.at_a_glance | 5 elements (4 layers + 1 text) | <=4 | frame_elements_census.py on b001-005.json@B003 9.367-14.1 |
| B003 | std.legibility.label_words | 7 words in raw on_screen_text string | <=3 words | legibility_census.py B003 on b001-005.json@beats[B003] |
| B003 | std.legibility.label_chars | 59 chars in raw on_screen_text string | <=20 chars | legibility_census.py B003 on b001-005.json@beats[B003] |
| B004 | std.pacing.gap | 0.410 s before (voice-03 end 14.1566 s -> voice-04 start 14.5666 s) and 1.060 s after (voice-04 end 15.6066 s  | 0.6/0.8-1.0/1.2 s | audio_runs on b001-005.json@voice-03/voice-04/voice-05 (clip times; wa |
| B004 | std.pacing.min_gap | 0.410 s | >=0.6 s | audio_runs on b001-005.json@voice-03/voice-04 |
| B004 | std.density.event_spacing | 0.11 s between card-reveal 14.71 s and pencil-entry 14.82 s | >=0.5 s | root cues on b001-005.json@card-reveal/pencil-entry |
| B004 | std.sync.entry_lead | card-reveal 14.71 s, 0.143 s AFTER word onset 14.5666 s (pencil-entry 14.82 s, 0.253 s after) | entry start <= word - 0.2 s | root cues + audio_runs on b001-005.json@card-reveal/pencil-entry/voice |
| B004 | std.motion.stagger | 110 ms between card-reveal 14.71 s and pencil-entry 14.82 s | 30-80 ms apart, run <=0.5 s | root cues on b001-005.json@card-reveal/pencil-entry |
| B004 | std.motion.settle | 0.156 s between fork-motion 16.1 s and junction-trace 16.2564 s | >=0.5 s at rest before pulse/move | root cues on b001-005.json@fork-motion/junction-trace |
| B004 | std.legibility.caption_cps | 20.1 CPS (22 chars / 1.1 s) | <=17 CPS target / 20 CPS cap | legibility_census.py B004 on b001-005.json@voice-04 |
| B005 | std.pacing.gap | 1.06 s before (voice-04 end 15.6066 s -> voice-05 start 16.6666 s) and 0.353 s after (voice-05 end 19.8166 s - | 0.6/0.8-1.0/1.2 s | audio_runs on b001-005.json@voice-04/voice-05/voice-006 |
| B005 | std.pacing.key_idea_hold | 0.353 s after the trouble line (voice-05 end 19.8166 s -> voice-006 start 20.17 s) | ~1.2 s | audio_runs on b001-005.json@voice-05/voice-006 |
| B005 | std.pacing.min_gap | 0.353 s | >=0.6 s | audio_runs on b001-005.json@voice-05/voice-006 |
| B005 | std.pacing.density | 78% (speech 3.15 s / beat 4.03 s); film-wide 82% | <=75% | audio_runs on b001-005.json@voice-05 + OBS_pacing_2026-12-11 |
| B005 | std.pacing.voice_pace | 6.0 syl/s (19 syllables / 3.15 s speech; clip span 3.28 s gives 5.8) | 4.8-5.4 syl/s | audio_runs on b001-005.json@voice-05 + narration syllable count |
| B005 | std.density.event_spacing | 0.128 s between fork-upper 18.83 s and fork-lower 18.9578 s | >=0.5 s apart, <=2/s | section-zero-b001-035.final.json@cues fork-upper/fork-lower |
| B005 | std.motion.stagger | 128 ms between fork-upper 18.83 s and fork-lower 18.9578 s | 30-80 ms apart, run <=0.5 s | section-zero-b001-035.final.json@cues fork-upper/fork-lower |
| B005 | std.motion.settle | 0.156 s between fork-motion 16.1 s and junction-trace 16.2564 s (fork chain landing into B005) | >=0.5 s at rest | section-zero-b001-035.final.json@cues fork-motion/junction-trace |
| B005 | std.legibility.caption_cps | 21.0 CPS (69 chars / 3.28 s, legibility_census; placed span 3.15 s gives 21.9) | <=17 CPS target / 20 CPS cap | legibility_census.py B005 on b001-005.json@voice-05 |
| B006 | std.pacing.key_idea_hold | 0.21 s after the "find the next move" line (voice-006 speech end 23.480 s -> voice-07 speech start 23.685 s) | ~1.2 s | speech.py (waveform) on b006-010.json@audio_runs voice-006/voice-07 |
| B006 | std.pacing.min_gap | 0.21 s | >=0.6 s | speech.py (waveform) on b006-010.json@audio_runs voice-006/voice-07 |
| B006 | std.pacing.density | 86% (B006 speech 3.11/3.60 s; film-wide 82%) | <=75% | OBS_pacing_2026-12-11 + speech.py on b006-010.json@voice-006 |
| B006 | std.clutter.at_a_glance | 7 elements (6 layers + 1 text) | <=4 | frame_elements_census.py on b006-010.json@B006 20.3-23.9 |
| B007 | std.pacing.gap_min | 0.21 s | ≥0.6 s | OBS_pacing_2026-12-11.md gap census @B007 line start 23.9 s |
| B007 | std.pacing.density | 82% film-wide | ≤75% | OBS_pacing_2026-12-11.md (house gap census, 128 gaps) |
| B007 | std.sync.lip_sync_fence | +107 ms | detect +45/−125 ms, accept +90/−185 ms | sync_census.py on pipeline/wt @pulse-numbers-b007 26.195 s |
| B007 | std.sync.err_late | +107 ms (picture late / sound leads) | err late, never early | sync_census.py on pipeline/wt @pulse-numbers-b007 26.195 s |
| B011 | std.pacing.gap_before | 0.18 s | 0.6/0.8–1.0/1.2 s | audio_runs voice-10 end 50.8117 → voice-11 start 50.986667 on b011-015 |
| B011 | std.pacing.voice_pace | 4.39 syl/s (10 syl / 2.28 s clip) | 4.8–5.4 syl/s | audio_runs voice-11 on b011-015.json@50.987–53.267s |
| B011 | std.story.payoff_gap | 'name' gap 24.1 s (4 beats) | 60/80–160/180 s | story_census.py on b011-015.json@B011→B015 |
| B012 | std.pacing.density | 96% (5.04 s speech / 5.23 s beat) | <=75% | audio_runs voice-12 on b011-015.json@54.278-59.512s |
| B012 | std.pacing.voice_pace | 4.56 syl/s (23 syl / 5.04 s clip) | 4.8-5.4 syl/s | audio_runs voice-12 on b011-015.json@54.178-59.218s |
| B012 | std.density.event_spacing | 3 events, 0.57 ev/s | <=2/s (>=0.5 s apart) | events_census.py + sync_census.py on b011-015.json@B012 (all 3 pulses  |
| B012 | std.density.one_pulse | 3 pulses at one instant (pulse-2-b012, pulse-4-b012-13, pulse-8-b012-15 @55.488 s) | 1 pulse per onset, never two at once | sync_census.py on b011-015.json@55.488s |
| B012 | std.sync.pulse_spacing | 0.000 s between pulse peaks (55.488 → 55.488, twice) | >=0.5 s apart | sync_census.py on b011-015.json@55.488s |
| B012 | std.motion.ease_kind | 1 linear segment starting in beat (59.35->80.2 s, 20.85 s) | entry decelerate / exit accelerate / move standard, linear > | motion_census.py on b011-015.json@59.35s |
| B012 | std.transitions.hold | both sides <0.5 s event-free at B012 boundary (one of 6 failing: B009/B012/B013/B016/B017/B019) | >=0.5 s on at least one side | OBS_transitions_2026-12-11.md + transitions_census.py on b011-015.json |
| B013 | std.pacing.density | 85% (6.23 s speech / 7.30 s beat) | <=75% | audio_runs voice-13 on b011-015.json@59.512-66.812s |
| B013 | std.pacing.voice_pace | 4.01 syl/s (25 syl / 6.23 s clip; 4.31 on 5.8 s speech) | 4.8-5.4 syl/s | audio_runs voice-13 on b011-015.json@60.078-66.308s |
| B013 | std.motion.ease_kind | 1 linear segment spanning beat (59.35->80.2 s, 20.85 s) | entry decelerate / exit accelerate / move standard, linear > | motion_census.py on b011-015.json@59.35s |
| B013 | std.attention.one_idea | 3 sentences | 1-2 sentences/beat | attention_census.py on b011-015.json@B013 |
| B013 | std.transitions.hold | both sides <0.5 s event-free at B013 boundary (one of 6 failing: B009/B012/B013/B016/B017/B019) | >=0.5 s on at least one side | OBS_transitions_2026-12-11.md + transitions_census.py on b011-015.json |
| B013 | std.story.signpost | 0 spoken signposts (one of 21 beats with none) | >=1 signpost per beat, spoken or visual | story_census.py on b011-015.json@B013 |
| B013 | std.story.setup_payoff | 'twice' planted B013@59.5 s -> payoff B014, gap 7.3 s; 'anything' B013 -> B015 gap 15.4 s | every setup has a payoff beat, gap 60-180 s | story_census.py on b011-015.json@B013 |
| B014 | std.pacing.density | 88% (7.13 s clip / 8.13 s beat) | ≤75% | audio_runs voice-14 on b011-015.json@66.945–74.075s |
| B014 | std.legibility.caption_time | 7.13 s on screen | ≥0.83 / ≤7 s | legibility_census.py B014 on b011-015.json@66.945–74.075s |
| B014 | std.attention.one_idea | 3 sentences | 1–2 sentences/beat | attention_census.py on b011-015.json@B014 (66.8–74.9s, 22 words) |
| B014 | std.story.setup | 'watch' planted B014@66.8s, payoff B038@264.2s, reuses=1; 'labels'/'canoes' unclosed | every named setup has a payoff beat | story_census.py on b011-015.json@B014 |
| B014 | std.story.payoff_gap | 'watch' gap 197.4 s (24 beats) | 60/80–160/180 s | story_census.py on b011-015.json@B014→B038 |
| B015 | std.pacing.gap_after | 2.62 s (voice-15 end ~80.99 → voice-16 start 83.612) | 0.6/0.8–1.0/1.2 s | audio_runs on b011-015.json@81.0s + b016-020.json@83.6s |
| B015 | std.pacing.gap_max | max gap 2.62 s | ≤1.2 s | audio_runs on b011-015.json@74.945–83.41s |
| B015 | std.motion.ease_kind | linear segment 59.35–80.2 s (>0.3 s) spanning beat | entry decelerate / exit accelerate / move standard | motion_census.py on b011-015.json@74.945–80.2s |
| B015 | std.legibility.caption_cps | 21.9 CPS (130 chars / 5.95 s) | ≤17 target / 20 cap | legibility_census.py B015 on b011-015.json@74.945–83.41s |
| B015 | std.story.signpost | 0 spoken signposts | ≥1 spoken or visual | story_census.py on b011-015.json@B015 |
| B015 | std.narration.window_wpm | 171 wpm over ≥30 s window B011–B015 (93 words / 32.6 s) | 110–140 target, flag >170 | narration_census.py + attention_census.py words/durations on b011-015. |
| B015 | std.narration.speech_wpm | 232 wpm (23 words / 5.95 s speech clip) | 140–170 wpm | audio_runs voice-15 on b011-015.json@75.037–80.99s |
| B015 | std.narration.new_term_rate | quoted 'twice' first naming, beat running 163 wpm, gap after clip 2.62 s | beat ≤140 wpm + ≥0.6 s pause after term | narration_census.py + audio_runs on b011-015.json@B015 |
| B016 | std.pacing.gap_before | 2.63 s (voice-15 end 80.986 → voice-16 start 83.612) | 0.6/0.8–1.0/1.2 s | audio_runs on b011-015.json+b016-020.json@80.986–83.612s |
| B016 | std.pacing.gap_max | max gap 2.63 s | ≤1.2 s | audio_runs on b016-020.json@83.412–91.778s |
| B016 | std.pacing.density | 88% (7.40 s clip / 8.37 s beat) | ≤75% | audio_runs voice-16 on b016-020.json@83.612–91.012s |
| B016 | std.legibility.caption_time | 7.40 s on screen | ≥0.83 / ≤7 s | legibility_census.py B016 on b016-020.json@83.612–91.012s |
| B016 | std.attention.one_idea | 3 sentences | 1–2 sentences/beat | attention_census.py on b016-020.json@B016 (83.4–91.8s, 23 words) |
| B016 | std.transitions.hold | B016 among boundaries failing the hold check (B009/B012/B013/B016/B017/B019) | ≥0.5 s event-free on at least one side | transitions_census.py B016 on b016-020.json@B016 |
| B016 | std.story.setup | 'size'→B017, 'larger'/'right'→B018, 'order'→B019 paid; 'carefully'/'choose'/'vessels'/'farther' unclosed | every named setup has a payoff beat | story_census.py on b016-020.json@B016 |
| B016 | std.story.payoff_gap | 'size' gap 8.4 s, 'larger' 15.5 s, 'order' 23.4 s | 60/80–160/180 s | story_census.py on b016-020.json@B016→B017/B018/B019 |
| B016 | std.narration.speech_wpm | 186 wpm (23 words / 7.40 s clip) | 140–170 wpm | audio_runs voice-16 on b016-020.json@83.612–91.012s |
| B016 | std.narration.new_term | new terms 'size'/'vessels' at 165 running wpm, 2.63 s pause before line | new term ≤140 wpm + ≥0.6 s pause | story_census.py + audio_runs on b016-020.json@B016 |
| B017 | std.pacing.density | 86% (6.12 s clip / 7.10 s beat) | ≤75% | audio_runs voice-17 on b016-020.json@91.812–97.932s |
| B017 | std.sync.pulse | pulse-guide-b017 peak 95.842 vs 'SIZE' onset 95.795 = +47 ms | −40..0 ms | sync_census.py on b016-020.json@B017 |
| B017 | std.transitions.hold | B017 among boundaries failing the hold check (B009/B012/B013/B016/B017/B019) | ≥0.5 s event-free on at least one side | transitions_census.py B017 on b016-020.json@B017 + TRANSITIONS.md hold |
| B017 | std.story.setup | 'line'/'show'→B022 paid; 'earlier'/'brings'/'mind' unclosed | every named setup has a payoff beat | story_census.py on b016-020.json@B017 |
| B017 | std.story.payoff_gap | 'line'/'show' gap 39.7 s (B017→B022) | 60/80–160/180 s | story_census.py on b016-020.json@B017→B022 |
| B017 | std.narration.speech_wpm | 216 wpm (22 words / 6.12 s clip) | 140–170 wpm | audio_runs voice-17 on b016-020.json@91.812–97.932s |
| B017 | std.narration.new_term | new term 'earlier era' at 186 running wpm, 0.80 s pause before line | new term ≤140 wpm + ≥0.6 s pause | story_census.py + audio_runs on b016-020.json@B017 |
| B018 | std.pacing.gap_after | 0.50 s (voice-18 end 106.313 → voice-19 start 106.812) | 0.6/0.8–1.0/1.2 s | audio_runs on b016-020.json@106.313–106.812s |
| B018 | std.pacing.density | 91% (7.24 s clip / 7.97 s beat) | ≤75% | audio_runs voice-18 on b016-020.json@99.078–106.313s |
| B018 | std.legibility.caption_time | 7.24 s on screen | ≥0.83 / ≤7 s | legibility_census.py B018 on b016-020.json@99.078–106.313s |
| B018 | std.attention.one_idea | 3 sentences | 1–2 sentences/beat | attention_census.py on b016-020.json@B018 (98.9–106.8s, 24 words) |
| B018 | std.story.signpost | 0 spoken signposts (one of 21 beats with none) | ≥1 spoken or visual | story_census.py on b016-020.json@B018 |
| B018 | std.story.setup | 'smaller'→B025, 'change'→B038 paid; 'left'/'moves'/'saying' unclosed | every named setup has a payoff beat | story_census.py on b016-020.json@B018 |
| B018 | std.story.payoff_gap | 'smaller' gap 53.8 s, 'change' 165.3 s | 60/80–160/180 s | story_census.py on b016-020.json@B018→B025/B038 |
| B018 | std.narration.speech_wpm | 199 wpm (24 words / 7.24 s clip) | 140–170 wpm | audio_runs voice-18 on b016-020.json@99.078–106.313s |
| B019 | std.pacing.gap_before | 0.50 s (voice-18 end 106.313 → voice-19 start 106.812) | 0.6/0.8–1.0/1.2 s | audio_runs on b016-020.json@106.313–106.812s |
| B019 | std.pacing.gap_after | 0.43 s (voice-19 end 114.312 → voice-20 start 114.745) | 0.6/0.8–1.0/1.2 s | audio_runs on b016-020.json@114.312–114.745s |
| B019 | std.pacing.density | 97% (7.50 s clip / 7.77 s beat) | ≤75% | audio_runs voice-19 on b016-020.json@106.812–114.312s |
| B019 | std.legibility.caption_time | 7.47 s on screen | ≥0.83 / ≤7 s | legibility_census.py B019 on b016-020.json@106.812–114.312s |
| B019 | std.transitions.hold | cue-based both-sides <0.5 s = 0 on re-run, but INDEX/TRANSITIONS census lists B019 among 6 failing boundaries  | ≥0.5 s event-free on at least one side | transitions_census.py B019 on b016-020.json@B019 + plans/knowledge/IND |
| B019 | std.story.payoff_gap | 'meaning' gap 106.8 s in-window; 'order' gap 23.4 s below window | 60/80–160/180 s | story_census.py on b016-020.json@B016→B019 |
| B019 | std.narration.speech_wpm | 184 wpm (23 words / 7.50 s clip) | 140–170 wpm | audio_runs voice-19 on b016-020.json@106.812–114.312s |
| B020 | std.pacing.gap_before | 0.43 s clip gap (voice-19 end 114.312 → voice-20 start 114.745); speech gap 0.94 s cut scan | 0.6/0.8–1.0/1.2 s | audio_runs on b016-020.json@114.312–114.745s + B020.md ## AUDIO lead g |
| B020 | std.pacing.gap_after | 2.46 s speech tail (cut 119.38 → B021 121.84) | 1.5–2.0 s unit boundary | B020.md ## AUDIO tail gap (-35 dB scan) + knowledge/PACING.md:10 |
| B020 | std.pacing.gap_max | max gap 2.46 s | ≤2.0 s unit boundary | B020.md ## AUDIO tail gap |
| B020 | std.pacing.density | 79% (7.08 s clip / 8.97 s beat); speech-only 71% | ≤75% | audio_runs voice-20 on b016-020.json@114.745–121.825s + B020.md ## AUD |
| B020 | std.sync.pulse | pulse-galleon-b020 peak 119.280 vs GAL-leon's onset 119.374 = −94 ms | −40..0 ms | sync_census.py on b016-020.json@B020 |
| B020 | std.legibility.caption_time | 7.08 s on screen | ≥0.83 / ≤7 s | legibility_census.py B020 on b016-020.json@114.745–121.825s |
| B020 | std.story.signpost | 0 spoken signposts (one of 21 beats with none) | ≥1 spoken or visual | story_census.py on b016-020.json@B020 |
| B020 | std.story.setup | 'independently'/'represent' unclosed in live beats; independence question paid by B021 second number | every named setup has a payoff beat | story_census.py on b016-020.json@B020 |
| B020 | std.narration.speech_wpm | 195 wpm (23 words census / 7.08 s clip; 21-word wording = 178 wpm) | 140–170 wpm | audio_runs voice-20 on b016-020.json@114.745–121.825s |
| B020 | std.narration.new_term | 'era'/'independently' introduced with 0.94 s speech pause before line, beat pace 154 wpm | new term ≤140 wpm + ≥0.6 s pause | B020.md ## AUDIO lead gap + attention_census.py on b016-020.json@B020 |
| B021 | std.pacing.gap_before | 2.46 s speech gap (B020 ends cut 119.38 -> B021 starts 121.84), unit boundary | 0.6/0.8-1.0/1.2 s (1.5-2.0 unit boundary) | B021.md ## AUDIO gap in (-35 dB scan) |
| B021 | std.pacing.gap_max | max gap 2.46 s | <=2.0 s unit boundary / <=1.2 s between lines | B021.md ## AUDIO gap in (-35 dB scan) |
| B021 | std.pacing.density | 76% (6.05 s speech / 7.93 s beat) | <=75% | B021.md ## AUDIO pace/density (-35 dB scan) |
| B021 | std.pacing.voice_pace | 5.8 syl/s cut take (35 syl / 6.05 s speech, upper bound - threshold trims consonants) | 4.8-5.4 syl/s | B021.md ## AUDIO pace/density |
| B021 | std.legibility.caption_time | 7.62 s on screen | >=0.83 / <=7 s | legibility_census.py B021 |
| B021 | std.narration.speech_wpm | 278 wpm speech-only (28 words / 6.05 s speech) | 140-170 wpm | B021.md ## AUDIO pace/density (-35 dB scan) |
| B021 | std.narration.new_term | 'plane'/'point' introduced at 212 wpm running, 2.46 s pause before line | new term <=140 wpm + >=0.6 s pause | B021.md ## AUDIO gap in + attention_census.py |
| B022 | std.pacing.density | 82% (6.36 s clip / 7.73 s beat) | <=75% | B022.md voice asset 131.795-138.156 on b021-025.json |
| B022 | std.pacing.voice_pace | 4.32 syl/s cut take (32 syl / 7.4 s speech) | 4.8-5.4 syl/s | B022.md TX-B022 pace (final_script syl/speech) |
| B022 | std.legibility.caption_time | 7.13 s on screen | >=0.83 / <=7 s | legibility_census.py B022 |
| B022 | std.story.signpost | 0 spoken signposts (one of 21 beats with none) | >=1 spoken or visual | story_census.py on b021-025.json@B022 |
| B022 | std.narration.speech_wpm | 245 wpm clip (26 words / 6.36 s clip) | 140-170 wpm | B022.md voice asset 131.795-138.156 on b021-025.json |
| B022 | std.narration.new_term | 'history' question introduced at 202 wpm running, 0.90 s pause before line | new term <=140 wpm + >=0.6 s pause | B021.md ## AUDIO gap out + attention_census.py |
| B023 | std.pacing.gap_before | 1.37 s (B022 speech ends cut 135.96 -> B023 starts 137.33) | 0.6/0.8-1.0/1.2 s (1.5-2.0 unit boundary) | B023.md ## AUDIO gap before (-35 dB scan) |
| B023 | std.pacing.gap_after | 1.21 s (B023 ends cut 143.78 -> B024 starts 144.99; -40 dB check 1.02 s, threshold-sensitive) | 0.8-1.0 target / 1.2 cap | B023.md ## AUDIO gap after (-35/-40 dB scan) |
| B023 | std.pacing.gap_max | max gap 1.37 s | <=2.0 s unit boundary / <=1.2 s between lines | B023.md ## AUDIO gaps (-35 dB scan) |
| B023 | std.pacing.density | 89% (6.67 s Ravi take 139.470-146.139 / 7.50 s beat; cut speech 80%) | <=75% | B023.md ours clock voice-023 on b021-025.json |
| B023 | std.sync.entry | 'More recent designs' fade starts 0.29 s AFTER 'below' (cut fade 142.54 vs word 142.25), completes at 'recent' | entries start >=0.2 s before word | B023.md ## AUDIO label sync (B021-025.md:26 fades + word_times.json) |
| B023 | std.legibility.caption_time | 7.23 s on screen | >=0.83 / <=7 s | legibility_census.py B023 |
| B023 | std.narration.speech_wpm | 216 wpm clip (24 words / 6.67 s Ravi take) | 140-170 wpm | B023.md ours clock voice-023 139.470-146.139 on b021-025.json |
| B023 | std.narration.new_term | era axis introduced at 192 wpm running, 1.37 s pause before line | new term <=140 wpm + >=0.6 s pause | B023.md ## AUDIO gap before + attention_census.py |
| B024 | std.pacing.gap_before | 1.21 s cut (B023 speech ends 143.78 -> B024 starts 144.99; -40 dB cross-check 1.02 s, threshold-sensitive) | 0.6/0.8-1.0/1.2 s (1.5-2.0 unit boundary) | B023.md ## AUDIO gap after (-35 dB scan) |
| B024 | std.pacing.gap_max | max gap 1.21 s | <=2.0 s unit boundary / <=1.2 s between lines | B023.md ## AUDIO gap after (-35 dB scan) |
| B024 | std.pacing.density | 84% (4.97 s ravi-b024 clip 147.126-152.096 / 5.90 s beat) | <=75% | B024.md voice asset times b021-025.json |
| B024 | std.pacing.voice_pace | 4.19 syl/s cut take (26 syl / 6.2 s speech) | 4.8-5.4 syl/s | B024.md TX-B024 pace (final_script syl/speech) |
| B024 | std.story.signpost | 0 spoken signposts (one of 21 beats with none) | >=1 spoken or visual | story_census.py on b021-025.json@B024 |
| B024 | std.narration.speech_wpm | 241 wpm clip (20 words / 4.97 s ravi clip) | 140-170 wpm | B024.md voice asset 147.126-152.096 on b021-025.json |
| B024 | std.narration.new_term | 'yacht' test introduced at 203 wpm running, 1.21 s pause before line | new term <=140 wpm + >=0.6 s pause | B023.md ## AUDIO gap after + attention_census.py |
| B025 | std.pacing.density | 77% (5.55 s speech / 7.19 s cut span 150.89-158.08) | <=75% | B025.md ## AUDIO cut speech span (-35 dB scan) |
| B025 | std.pacing.voice_pace | 6.5 syl/s cut take (36 syl / 5.55 s speech) | 4.8-5.4 syl/s | B025.md ## AUDIO pace (-35 dB scan) |
| B025 | std.legibility.caption_time | 7.37 s on screen | >=0.83 / <=7 s | legibility_census.py B025 |
| B025 | std.narration.speech_wpm | 281 wpm cut speech (26 words / 5.55 s speech) | 140-170 wpm | B025.md ## AUDIO segments (-35 dB scan) |
| B025 | std.narration.new_term | 'runabout'/'motorboat' introduced at 209 wpm running, 1.06 s pause before line | new term <=140 wpm + >=0.6 s pause | B025.md ## AUDIO gaps + attention_census.py |
| B026 | std.pacing.density | 88% (6.247 s ravi-b026 clip / 7.10 s beat; cut speech span 6.11 s) | <=75% | B026.md ## ASSETS asset-voice-ravi + attention_census.py on b026-030.j |
| B026 | std.pacing.voice_pace | 4.42 syl/s cut take (27 syl / 6.11 s speech; 4.77 excl. 0.45 s sentence pause) | 4.8-5.4 syl/s | B026.md ## AUDIO pace (cut) + TX-B026 pace |
| B026 | std.sync.entry | ours size-line draw 159.33-161.33 finishes before ours voice-026 onset 161.120 (draw starts 1.79 s before spee | entries start >=0.2 s before the word, err late never early | B026.md ## EVENTS/## AUDIO ours + b021-025.json nodes[id=size-line] tr |
| B026 | std.narration.speech_wpm | 221 wpm clip (23 words / 6.247 s ravi clip; cut 226 wpm) | 140-170 wpm | B026.md asset-voice-ravi on b026-030.json |
| B027 | std.pacing.density | 88% (10.79 s caption/narration span / 12.33 s beat) | <=75% | legibility_census.py B027 on b026-030.json@B027 (167.2-179.5s) |
| B027 | std.sync.entry | ours arrows group starts 166.733, 1.51 s before voice-027 clip start 168.246 (cut: dot on 'arrow', arrow 1 und | entries start >=0.2 s before the word, err late never early | B027.md ## AUDIO ours + ## EVENTS on b026-030.json@B027 |
| B027 | std.legibility.caption_time | 10.79 s on screen | >=0.83 / <=7 s | legibility_census.py B027 on b026-030.json |
| B027 | std.narration.speech_wpm | 195 wpm (35 words / 10.79 s caption/narration span) | 140-170 wpm | legibility_census.py B027 + attention_census.py on b026-030.json@B027 |
| B028 | std.pacing.density | 81% (5.718 s ravi-b028 clip / 7.07 s beat; speech 5.8 s = 82%) | <=75% | B028.md ## ASSETS ravi-b028 + attention_census.py on b026-030.json@B02 |
| B028 | std.pacing.voice_pace | 4.14 syl/s (24 syl / 5.8 s speech) | 4.8-5.4 syl/s | B028.md ## TX pace |
| B028 | std.sync.entry | canoe-set opacity 170.20-171.13 + kayak-set 170.93-171.87 inside B027 window (167.212-171.046), ~8.4-9.3 s bef | entries start >=0.2 s before the word, err late never early; | B028.md ## OUR FRAMES entrance/arrows + b026-030.json nodes canoe-set/ |
| B028 | std.narration.speech_wpm | 207 wpm (20 words / 5.8 s speech) | 140-170 wpm | B028.md ## TX pace (24 syl / 5.8 s) + attention_census.py words=20 on  |
| B029 | std.pacing.density | 87% (8.1 s speech / 9.33 s beat; voice clip 186.69-195.52 = 8.83 s) | <=75% | B029.md ## AUDIO conflict row (33 syl, speech 8.1 s) + b026-030.json@B |
| B029 | std.pacing.voice_pace | 4.07 syl/s (33 syl / 8.1 s speech, ours wording) | 4.8-5.4 syl/s | B029.md ## AUDIO conflict row |
| B029 | std.legibility.caption_time | 8.83 s on screen (132 chars, whole voice clip) | >=0.83 / <=7 s | legibility_census.py B029 on b026-030.json |
| B029 | std.attention.one_idea | 4 sentences | 1-2 sentences/beat, flag >=4 | attention_census.py on b026-030.json@B029 (186.6-195.9s, 25 words) |
| B029 | std.narration.speech_wpm | 185 wpm (25 words / 8.1 s speech) | 140-170 wpm | B029.md ## AUDIO (33 syl / 8.1 s) + attention_census.py words=25 on b0 |
| B030 | std.pacing.density | 83% (8.626 s ravi-b030 clip / 10.42 s beat) | <=75% | B030.md ## ASSETS voice-live take-30 [196.4323,205.0585] on b026-030.j |
| B030 | std.pacing.voice_pace | 4.47 syl/s (42 syl / 9.4 s speech) | 4.8-5.4 syl/s | B030.md ## TX pace/OPEN |
| B030 | std.legibility.caption_time | 8.79 s on screen | >=0.83 / <=7 s | legibility_census.py B030 on b026-030.json |
| B030 | std.narration.speech_wpm | 211 wpm (33 words / 9.4 s speech) | 140-170 wpm | B030.md ## TX pace (42 syl / 9.4 s) + attention_census.py words=33 on  |
| B031 | std.density.new_elements | 12 events, 7 new vessel plaques+rays arrive (coracle first), newL=2, text=12 | <=3-4 new elements per beat | events_census.py+frame_elements_census.py on b031-035.json@B031 + beat |
| B031 | std.density.event_spacing | 12 events, 4.34 ev/s; new chip entries ~0.27-0.37 s apart (chip-coracle/longship/trireme/carrack/speedboat/hou | >=0.5 s between events (<=2/s) | events_census.py on b031-035.json@B031 + nodes chip-* opacity tracks |
| B031 | std.clutter.chunks | 18 elements (3 layers + 15 text), >12 = defect | <=8 chunks | frame_elements_census.py on b031-035.json@B031 |
| B031 | std.clutter.labels | 15 labels | <=6 | frame_elements_census.py on b031-035.json@B031 |
| B031 | std.attention.new_labels | 8 new labels (15 labels total) | <=2 (target 1) | attention_census.py on b031-035.json@B031 |
| B031 | std.narration.speech_wpm | 226 wpm live (7 words / 1.857 s speech; cut 264 wpm, 7/1.59 s) | 140-170 wpm | b026-030.json assets[ravi-b031].note speech span + B031.md ## AUDIO pa |
| B032 | std.pacing.density | 124% (5 voice clips sum 13.88 s: 2.96+2.76+3.00+3.16+2.00 / 11.23 s beat; clips overlap each other by 0.17-0.6 | <=75% | b031-035.json audio_runs[audio-7] voice-b032-01..05@209.155-221.28, be |
| B032 | std.pacing.voice_pace | per-take 6.0 / 5.6 / 4.9 / 4.4 / 2.9 syl/s (B032-01..05; aggregate 47 syl / 11.4 s speech = 4.12 syl/s) | 4.8-5.4 syl/s | B032.md ## HADI voice pace + ## TX pace (speech-only, -35 dB scan valu |
| B032 | std.clutter.chunks | 12 word chips + 12 rays + 3 axis labels visible in frame (census metadata counts only 1 layer/0 text, inherite | <=8 chunks, >12 defect | B032.md ## EVENTS cut labels complete 196.5 + ## ASSETS live-refs (12  |
| B032 | std.clutter.labels | 12 word labels (+3 axis labels) | <=6 labels | B032.md ## EVENTS (12 labels listed) on b031-035.json@B032 word-map |
| B032 | std.sync.pulse_spacing | canoe->kayak pulses 209.865->210.225 = 0.36 s apart | >=0.5 s apart | sync_census.py on b031-035.json@B032 |
| B032 | std.legibility.caption_time | 12.97 s voice/caption span | >=0.83 / <=7 s | legibility_census.py B032 on b031-035.json |
| B032 | std.attention.one_idea | 5 sentences | 1-2 sentences/beat, flag >=4 | attention_census.py on b031-035.json@B032 (209.1-220.4s, 36 words) |
| B032 | std.narration.speech_wpm | 189 wpm (36 words / 11.4 s speech) | 140-170 wpm | B032.md ## TX pace (47 syl / 11.4 s) + attention_census.py words=36 on |
| B032 | std.narration.new_term | hovercraft is a new word (no 1D number); live clip before its sentence overlaps it (voice-b032-02 ends 214.405 | new term <=140 wpm + >=0.6 s pause | B032.md ## CONCEPTS FLAG hovercraft new + b031-035.json audio_runs[aud |
| B033 | std.pacing.density | 80% (3 own voice clips sum 7.85 s: 1.755+1.910+4.185 / 9.87 s beat; B032-05 tail also overlaps beat start to 2 | <=75% | b031-035.json audio_runs[audio-7] voice-b033-01/02+voice-033b@221.5-22 |
| B033 | std.pacing.voice_pace | per-take 4.83 / 3.95 / 5.22 syl/s (8 syl/1.655 s, 5/1.267 s, 18/3.446 s; aggregate 31 syl / 6.37 s speech = 4. | 4.8-5.4 syl/s | b031-035.json audio-7 clip why speech spans (file offsets) + B033.md # |
| B033 | std.clutter.chunks | 12 word chips + 12 rays + 3 axis labels + 1 picture inset visible in frame (census metadata counts only 2 laye | <=8 chunks, >12 defect | B033.md ## ASSETS (12 chips) + ## EVENTS inset vs frame_elements_censu |
| B033 | std.clutter.labels | 12 word labels (+3 axis labels) | <=6 labels | B033.md ## ASSETS label list on b031-035.json@B033 word-map |
| B033 | std.legibility.caption_time | 8.76 s voice/caption span | >=0.83 / <=7 s | legibility_census.py B033 on b031-035.json |
| B033 | std.narration.speech_wpm | 207 wpm (22 words / 6.37 s speech; monosyllable-heavy lines) | 140-170 wpm | b031-035.json audio-7 speech spans + attention_census.py words=22 on b |
| B034 | std.clutter.chunks | 12 word chips + 12 rays + 3 axis labels visible in frame (census metadata counts only 2 layers/0 text, inherit | <=8 chunks, >12 defect | B034.md ## PICTURE tray contents (12 chips) vs frame_elements_census.p |
| B034 | std.clutter.labels | 12 word labels (+3 axis labels) | <=6 labels | B034.md ## PICTURE/ASSETS chip list on b031-035.json@B034 |
| B034 | std.sync.pulse | pulse-houseboat-b034 +88 ms (detectable, inside ITU accept +90/-185), pulse-speedboat-b034 +93 ms (OUTSIDE ITU | -40..0 ms house / +45/-125 detect / +90/-185 accept | sync_census.py on b031-035.json@B034 (231.143 vs onset 231.055; 231.95 |
| B034 | std.legibility.caption_time | 7.05 s voice/caption span | >=0.83 / <=7 s | legibility_census.py B034 on b031-035.json |
| B034 | std.narration.speech_wpm | 234 wpm (20 words / 5.12 s speech-only cut segments) | 140-170 wpm | B034.md ## CLOCK segments (-35 dB) + attention_census.py words=20 on b |
| B034 | std.narration.new_term | houseboat/speedboat are new words (no 1D number) introduced at 164 wpm running / 234 wpm speech, no >=0.6 s pa | new term <=140 wpm + >=0.6 s pause | B034.md ## CONCEPTS FLAG + ## CLOCK segments |
