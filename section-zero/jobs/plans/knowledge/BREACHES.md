# BREACHES — open standards breaches in the live film (generated 2026-12-12 06:18 EST by plans/knowledge/obs/std_compact.py)

One row per BREACH an STD job measured. Learning turns top breaches into ATOM rows itself (Stage 1b, next free numeric row, never waits for HQ ack); a fixed breach disappears on the STD re-run. WATCH lines stay in the beat files only.

| beat | rule | measured | band | src |
|---|---|---|---|---|
| B001 | std.pacing.gap | 0.405 s (voice-01 end 4.895 s -> voice-02 start 5.3 s) | 0.6/0.8-1.0/1.2 s | audio_runs on b001-005.json@voice-01/voice-02 (clip times; waveform ce |
| B001 | std.pacing.key_idea_hold | 0.405 s after the opening question | ~1.2 s | audio_runs on b001-005.json@voice-01/voice-02 |
| B001 | std.pacing.min_gap | 0.405 s | >=0.6 s | audio_runs on b001-005.json@voice-01/voice-02 |
| B001 | std.pacing.density | 88.9% worse mode ravi (4.680 s speech / 5.267 s beat 0.000-5.267, takes [voice-01:ravi=ravi-b001], -40 dB 89.2 | <=75% | work/6168/density.py B001 on exact staging tree work/6118/pristine (B0 |
| B002 | std.pacing.density | 79.5% worse mode ravi (3.260 s speech / 4.100 s beat 5.267-9.367, takes [voice-02:ravi=ravi-b002], -40 dB 85.9 | <=75% | work/6168/density.py B002 on exact staging tree work/6118/pristine (B0 |
| B002 | std.narration.speech_wpm | 234 wpm (16 words / 4.10 s) | ≤140 wpm, flag >170 | live fragment b001-005.json beats[B002] start 5.267 end 9.367 + narrat |
| B003 | std.pacing.gap | 0.307 s (voice-02 end 9.06 s -> voice-03 start 9.3666 s) | 0.6/0.8-1.0/1.2 s | audio_runs on b001-005.json@voice-02/voice-03 |
| B003 | std.pacing.key_idea_hold | 0.41 s after the task line (voice-03 end 14.1566 s -> voice-04 start 14.5666 s) | ~1.2 s | audio_runs on b001-005.json@voice-03/voice-04 |
| B003 | std.pacing.min_gap | 0.307 s | >=0.6 s | audio_runs on b001-005.json@voice-02/voice-03 |
| B003 | std.pacing.density | 92.8% worse mode ravi (4.390 s speech / 4.733 s beat 9.367-14.100, takes [voice-03:ravi=ravi-b003], -40 dB 93. | <=75% | density.py (row 6192 frame-count merge): plans/knowledge/obs/density.p |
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
| B005 | std.pacing.voice_pace | 5.81 syl/s (worst playing take B005 mixed; per take, calibrated peak−50 dB scan with −35 dB 10 ms cross-check: | 4.8–5.4 syl/s, fail >5.5 | J0064 pace.py + work/6167/scan.py on exact staging tree work/6167/tree |
| B005 | std.density.event_spacing | 0.128 s between fork-upper 18.83 s and fork-lower 18.9578 s | >=0.5 s apart, <=2/s | section-zero-b001-035.final.json@cues fork-upper/fork-lower |
| B005 | std.motion.stagger | 128 ms between fork-upper 18.83 s and fork-lower 18.9578 s | 30-80 ms apart, run <=0.5 s | section-zero-b001-035.final.json@cues fork-upper/fork-lower |
| B005 | std.motion.settle | 0.156 s between fork-motion 16.1 s and junction-trace 16.2564 s (fork chain landing into B005) | >=0.5 s at rest | section-zero-b001-035.final.json@cues fork-motion/junction-trace |
| B005 | std.legibility.caption_cps | 21.0 CPS (69 chars / 3.28 s, legibility_census; placed span 3.15 s gives 21.9) | <=17 CPS target / 20 CPS cap | legibility_census.py B005 on b001-005.json@voice-05 |
| B006 | std.pacing.key_idea_hold | 0.21 s after the "find the next move" line (voice-006 speech end 23.480 s -> voice-07 speech start 23.685 s) | ~1.2 s | speech.py (waveform) on b006-010.json@audio_runs voice-006/voice-07 |
| B006 | std.pacing.min_gap | 0.21 s | >=0.6 s | speech.py (waveform) on b006-010.json@audio_runs voice-006/voice-07 |
| B006 | std.clutter.at_a_glance | 7 elements (6 layers + 1 text) | <=4 | frame_elements_census.py on b006-010.json@B006 20.3-23.9 |
| B007 | std.pacing.gap_min | 0.21 s | ≥0.6 s | OBS_pacing_2026-12-11.md gap census @B007 line start 23.9 s |
| B007 | std.pacing.density | 75.1% (7.195 s speech / 9.578 s beat 23.900-33.478; both modes play [voice-07:ravi=ravi-b007]; -40 dB cross-ch | <=75% | density.py (row 6192 frame-count merge): plans/knowledge/obs/density.p |
| B007 | std.sync.lip_sync_fence | +107 ms | detect +45/−125 ms, accept +90/−185 ms | sync_census.py on pipeline/wt @pulse-numbers-b007 26.195 s |
| B007 | std.sync.err_late | +107 ms (picture late / sound leads) | err late, never early | sync_census.py on pipeline/wt @pulse-numbers-b007 26.195 s |
| B009 | std.pacing.density | 76.1% worse mode ravi (5.730 s speech / 7.534 s beat 38.578-46.112, takes [voice-09:ravi=ravi-b009], -40 dB 80 | <=75% | density.py (row 6192 frame-count merge): plans/knowledge/obs/density.p |
| B010 | std.pacing.density | 77.4% worse mode ravi (3.640 s speech / 4.700 s beat 46.112-50.812, takes [voice-10:ravi=ravi-b010], -40 dB 83 | <=75% | work/6168/density.py B010 on exact staging tree work/6118/pristine (B0 |
| B011 | std.pacing.gap_before | 0.18 s | 0.6/0.8–1.0/1.2 s | audio_runs voice-10 end 50.8117 → voice-11 start 50.986667 on b011-015 |
| B011 | std.story.payoff_gap | 'name' gap 24.1 s (4 beats) | 60/80–160/180 s | story_census.py on b011-015.json@B011→B015 |
| B012 | std.motion.ease_kind | 1 linear segment starting in beat (59.35->80.2 s, 20.85 s) | entry decelerate / exit accelerate / move standard, linear > | motion_census.py on b011-015.json@59.35s |
| B012 | std.transitions.hold | both sides <0.5 s event-free at B012 boundary (one of 6 failing: B009/B012/B013/B016/B017/B019) | >=0.5 s on at least one side | OBS_transitions_2026-12-11.md + transitions_census.py on b011-015.json |
| B013 | std.motion.ease_kind | 1 linear segment spanning beat (59.35->80.2 s, 20.85 s) | entry decelerate / exit accelerate / move standard, linear > | motion_census.py on b011-015.json@59.35s |
| B013 | std.attention.one_idea | 3 sentences | 1-2 sentences/beat | attention_census.py on b011-015.json@B013 |
| B013 | std.transitions.hold | both sides <0.5 s event-free at B013 boundary (one of 6 failing: B009/B012/B013/B016/B017/B019) | >=0.5 s on at least one side | OBS_transitions_2026-12-11.md + transitions_census.py on b011-015.json |
| B013 | std.story.signpost | 0 spoken signposts (one of 21 beats with none) | >=1 signpost per beat, spoken or visual | story_census.py on b011-015.json@B013 |
| B013 | std.story.setup_payoff | 'twice' planted B013@59.5 s -> payoff B014, gap 7.3 s; 'anything' B013 -> B015 gap 15.4 s | every setup has a payoff beat, gap 60-180 s | story_census.py on b011-015.json@B013 |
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
| B016 | std.legibility.caption_time | 7.40 s on screen | ≥0.83 / ≤7 s | legibility_census.py B016 on b016-020.json@83.612–91.012s |
| B016 | std.attention.one_idea | 3 sentences | 1–2 sentences/beat | attention_census.py on b016-020.json@B016 (83.4–91.8s, 23 words) |
| B016 | std.transitions.hold | B016 among boundaries failing the hold check (B009/B012/B013/B016/B017/B019) | ≥0.5 s event-free on at least one side | transitions_census.py B016 on b016-020.json@B016 |
| B016 | std.story.setup | 'size'→B017, 'larger'/'right'→B018, 'order'→B019 paid; 'carefully'/'choose'/'vessels'/'farther' unclosed | every named setup has a payoff beat | story_census.py on b016-020.json@B016 |
| B016 | std.story.payoff_gap | 'size' gap 8.4 s, 'larger' 15.5 s, 'order' 23.4 s | 60/80–160/180 s | story_census.py on b016-020.json@B016→B017/B018/B019 |
| B016 | std.narration.speech_wpm | 186 wpm (23 words / 7.40 s clip) | 140–170 wpm | audio_runs voice-16 on b016-020.json@83.612–91.012s |
| B016 | std.narration.new_term | new terms 'size'/'vessels' at 165 running wpm, 2.63 s pause before line | new term ≤140 wpm + ≥0.6 s pause | story_census.py + audio_runs on b016-020.json@B016 |
| B017 | std.transitions.hold | B017 among boundaries failing the hold check (B009/B012/B013/B016/B017/B019) | ≥0.5 s event-free on at least one side | transitions_census.py B017 on b016-020.json@B017 + TRANSITIONS.md hold |
| B017 | std.story.setup | 'line'/'show'→B022 paid; 'earlier'/'brings'/'mind' unclosed | every named setup has a payoff beat | story_census.py on b016-020.json@B017 |
| B017 | std.story.payoff_gap | 'line'/'show' gap 39.7 s (B017→B022) | 60/80–160/180 s | story_census.py on b016-020.json@B017→B022 |
| B017 | std.narration.speech_wpm | 216 wpm (22 words / 6.12 s clip) | 140–170 wpm | audio_runs voice-17 on b016-020.json@91.812–97.932s |
| B017 | std.narration.new_term | new term 'earlier era' at 186 running wpm, 0.80 s pause before line | new term ≤140 wpm + ≥0.6 s pause | story_census.py + audio_runs on b016-020.json@B017 |
| B018 | std.pacing.gap_after | 0.50 s (voice-18 end 106.313 → voice-19 start 106.812) | 0.6/0.8–1.0/1.2 s | audio_runs on b016-020.json@106.313–106.812s |
| B018 | std.legibility.caption_time | 7.24 s on screen | ≥0.83 / ≤7 s | legibility_census.py B018 on b016-020.json@99.078–106.313s |
| B018 | std.attention.one_idea | 3 sentences | 1–2 sentences/beat | attention_census.py on b016-020.json@B018 (98.9–106.8s, 24 words) |
| B018 | std.story.signpost | 0 spoken signposts (one of 21 beats with none) | ≥1 spoken or visual | story_census.py on b016-020.json@B018 |
| B018 | std.story.setup | 'smaller'→B025, 'change'→B038 paid; 'left'/'moves'/'saying' unclosed | every named setup has a payoff beat | story_census.py on b016-020.json@B018 |
| B018 | std.story.payoff_gap | 'smaller' gap 53.8 s, 'change' 165.3 s | 60/80–160/180 s | story_census.py on b016-020.json@B018→B025/B038 |
| B018 | std.narration.speech_wpm | 199 wpm (24 words / 7.24 s clip) | 140–170 wpm | audio_runs voice-18 on b016-020.json@99.078–106.313s |
| B019 | std.pacing.gap_before | 0.50 s (voice-18 end 106.313 → voice-19 start 106.812) | 0.6/0.8–1.0/1.2 s | audio_runs on b016-020.json@106.313–106.812s |
| B019 | std.pacing.gap_after | 0.43 s (voice-19 end 114.312 → voice-20 start 114.745) | 0.6/0.8–1.0/1.2 s | audio_runs on b016-020.json@114.312–114.745s |
| B019 | std.pacing.density | 79.6% (6.180 s speech / 7.767 s beat 106.845-114.612; both modes play [voice-19:ravi=ravi-b019]; -40 dB cross- | <=75% | work/6168/density.py B019 on exact staging tree work/6118/pristine (B0 |
| B019 | std.legibility.caption_time | 7.47 s on screen | ≥0.83 / ≤7 s | legibility_census.py B019 on b016-020.json@106.812–114.312s |
| B019 | std.transitions.hold | cue-based both-sides <0.5 s = 0 on re-run, but INDEX/TRANSITIONS census lists B019 among 6 failing boundaries  | ≥0.5 s event-free on at least one side | transitions_census.py B019 on b016-020.json@B019 + plans/knowledge/IND |
| B019 | std.story.payoff_gap | 'meaning' gap 106.8 s in-window; 'order' gap 23.4 s below window | 60/80–160/180 s | story_census.py on b016-020.json@B016→B019 |
| B019 | std.narration.speech_wpm | 184 wpm (23 words / 7.50 s clip) | 140–170 wpm | audio_runs voice-19 on b016-020.json@106.812–114.312s |
| B020 | std.pacing.gap_before | 0.43 s clip gap (voice-19 end 114.312 → voice-20 start 114.745); speech gap 0.94 s cut scan | 0.6/0.8–1.0/1.2 s | audio_runs on b016-020.json@114.312–114.745s + B020.md ## AUDIO lead g |
| B020 | std.pacing.gap_after | 2.46 s speech tail (cut 119.38 → B021 121.84) | 1.5–2.0 s unit boundary | B020.md ## AUDIO tail gap (-35 dB scan) + knowledge/PACING.md:10 |
| B020 | std.pacing.gap_max | max gap 2.46 s | ≤2.0 s unit boundary | B020.md ## AUDIO tail gap |
| B020 | std.legibility.caption_time | 7.08 s on screen | ≥0.83 / ≤7 s | legibility_census.py B020 on b016-020.json@114.745–121.825s |
| B020 | std.story.signpost | 0 spoken signposts (one of 21 beats with none) | ≥1 spoken or visual | story_census.py on b016-020.json@B020 |
| B020 | std.story.setup | 'independently'/'represent' unclosed in live beats; independence question paid by B021 second number | every named setup has a payoff beat | story_census.py on b016-020.json@B020 |
| B020 | std.narration.speech_wpm | 195 wpm (23 words census / 7.08 s clip; 21-word wording = 178 wpm) | 140–170 wpm | audio_runs voice-20 on b016-020.json@114.745–121.825s |
| B020 | std.narration.new_term | 'era'/'independently' introduced with 0.94 s speech pause before line, beat pace 154 wpm | new term ≤140 wpm + ≥0.6 s pause | B020.md ## AUDIO lead gap + attention_census.py on b016-020.json@B020 |
| B021 | std.pacing.gap_before | 2.46 s speech gap (B020 ends cut 119.38 -> B021 starts 121.84), unit boundary | 0.6/0.8-1.0/1.2 s (1.5-2.0 unit boundary) | B021.md ## AUDIO gap in (-35 dB scan) |
| B021 | std.pacing.gap_max | max gap 2.46 s | <=2.0 s unit boundary / <=1.2 s between lines | B021.md ## AUDIO gap in (-35 dB scan) |
| B021 | std.legibility.caption_time | 7.62 s on screen | >=0.83 / <=7 s | legibility_census.py B021 |
| B021 | std.narration.speech_wpm | 278 wpm speech-only (28 words / 6.05 s speech) | 140-170 wpm | B021.md ## AUDIO pace/density (-35 dB scan) |
| B021 | std.narration.new_term | 'plane'/'point' introduced at 212 wpm running, 2.46 s pause before line | new term <=140 wpm + >=0.6 s pause | B021.md ## AUDIO gap in + attention_census.py |
| B022 | std.legibility.caption_time | 7.13 s on screen | >=0.83 / <=7 s | legibility_census.py B022 |
| B022 | std.story.signpost | 0 spoken signposts (one of 21 beats with none) | >=1 spoken or visual | story_census.py on b021-025.json@B022 |
| B022 | std.narration.speech_wpm | 245 wpm clip (26 words / 6.36 s clip) | 140-170 wpm | B022.md voice asset 131.795-138.156 on b021-025.json |
| B022 | std.narration.new_term | 'history' question introduced at 202 wpm running, 0.90 s pause before line | new term <=140 wpm + >=0.6 s pause | B021.md ## AUDIO gap out + attention_census.py |
| B023 | std.pacing.gap_before | 1.37 s (B022 speech ends cut 135.96 -> B023 starts 137.33) | 0.6/0.8-1.0/1.2 s (1.5-2.0 unit boundary) | B023.md ## AUDIO gap before (-35 dB scan) |
| B023 | std.pacing.gap_after | 1.21 s (B023 ends cut 143.78 -> B024 starts 144.99; -40 dB check 1.02 s, threshold-sensitive) | 0.8-1.0 target / 1.2 cap | B023.md ## AUDIO gap after (-35/-40 dB scan) |
| B023 | std.pacing.gap_max | max gap 1.37 s | <=2.0 s unit boundary / <=1.2 s between lines | B023.md ## AUDIO gaps (-35 dB scan) |
| B023 | std.pacing.density | 83.7% (6.280 s speech / 7.500 s beat 139.245-146.745; both modes play [voice-023:ravi=ravi-b023]; -40 dB cross | <=75% | work/6168/density.py B023 on exact staging tree work/6118/pristine (B0 |
| B023 | std.sync.entry | 'More recent designs' fade starts 0.29 s AFTER 'below' (cut fade 142.54 vs word 142.25), completes at 'recent' | entries start >=0.2 s before word | B023.md ## AUDIO label sync (B021-025.md:26 fades + word_times.json) |
| B023 | std.legibility.caption_time | 7.23 s on screen | >=0.83 / <=7 s | legibility_census.py B023 |
| B023 | std.narration.speech_wpm | 216 wpm clip (24 words / 6.67 s Ravi take) | 140-170 wpm | B023.md ours clock voice-023 139.470-146.139 on b021-025.json |
| B023 | std.narration.new_term | era axis introduced at 192 wpm running, 1.37 s pause before line | new term <=140 wpm + >=0.6 s pause | B023.md ## AUDIO gap before + attention_census.py |
| B024 | std.pacing.gap_before | 1.21 s cut (B023 speech ends 143.78 -> B024 starts 144.99; -40 dB cross-check 1.02 s, threshold-sensitive) | 0.6/0.8-1.0/1.2 s (1.5-2.0 unit boundary) | B023.md ## AUDIO gap after (-35 dB scan) |
| B024 | std.pacing.gap_max | max gap 1.21 s | <=2.0 s unit boundary / <=1.2 s between lines | B023.md ## AUDIO gap after (-35 dB scan) |
| B024 | std.story.signpost | 0 spoken signposts (one of 21 beats with none) | >=1 spoken or visual | story_census.py on b021-025.json@B024 |
| B024 | std.narration.speech_wpm | 241 wpm clip (20 words / 4.97 s ravi clip) | 140-170 wpm | B024.md voice asset 147.126-152.096 on b021-025.json |
| B024 | std.narration.new_term | 'yacht' test introduced at 203 wpm running, 1.21 s pause before line | new term <=140 wpm + >=0.6 s pause | B023.md ## AUDIO gap after + attention_census.py |
| B025 | std.pacing.density | 81.6% (6.090 s speech / 7.467 s beat 152.645-160.112; both modes play [voice-025:ravi=ravi-b025]; -40 dB cross | <=75% | work/6168/density.py B025 on exact staging tree work/6118/pristine (B0 |
| B025 | std.legibility.caption_time | 7.37 s on screen | >=0.83 / <=7 s | legibility_census.py B025 |
| B025 | std.narration.speech_wpm | 281 wpm cut speech (26 words / 5.55 s speech) | 140-170 wpm | B025.md ## AUDIO segments (-35 dB scan) |
| B025 | std.narration.new_term | 'runabout'/'motorboat' introduced at 209 wpm running, 1.06 s pause before line | new term <=140 wpm + >=0.6 s pause | B025.md ## AUDIO gaps + attention_census.py |
| B026 | std.sync.entry | ours size-line draw 159.33-161.33 finishes before ours voice-026 onset 161.120 (draw starts 1.79 s before spee | entries start >=0.2 s before the word, err late never early | B026.md ## EVENTS/## AUDIO ours + b021-025.json nodes[id=size-line] tr |
| B026 | std.narration.speech_wpm | 221 wpm clip (23 words / 6.247 s ravi clip; cut 226 wpm) | 140-170 wpm | B026.md asset-voice-ravi on b026-030.json |
| B027 | std.sync.entry | ours arrows group starts 166.733, 1.51 s before voice-027 clip start 168.246 (cut: dot on 'arrow', arrow 1 und | entries start >=0.2 s before the word, err late never early | B027.md ## AUDIO ours + ## EVENTS on b026-030.json@B027 |
| B027 | std.legibility.caption_time | 10.79 s on screen | >=0.83 / <=7 s | legibility_census.py B027 on b026-030.json |
| B027 | std.narration.speech_wpm | 195 wpm (35 words / 10.79 s caption/narration span) | 140-170 wpm | legibility_census.py B027 + attention_census.py on b026-030.json@B027 |
| B028 | std.sync.entry | canoe-set opacity 170.20-171.13 + kayak-set 170.93-171.87 inside B027 window (167.212-171.046), ~8.4-9.3 s bef | entries start >=0.2 s before the word, err late never early; | B028.md ## OUR FRAMES entrance/arrows + b026-030.json nodes canoe-set/ |
| B028 | std.narration.speech_wpm | 207 wpm (20 words / 5.8 s speech) | 140-170 wpm | B028.md ## TX pace (24 syl / 5.8 s) + attention_census.py words=20 on  |
| B029 | std.legibility.caption_time | 8.83 s on screen (132 chars, whole voice clip) | >=0.83 / <=7 s | legibility_census.py B029 on b026-030.json |
| B029 | std.attention.one_idea | 4 sentences | 1-2 sentences/beat, flag >=4 | attention_census.py on b026-030.json@B029 (186.6-195.9s, 25 words) |
| B029 | std.narration.speech_wpm | 185 wpm (25 words / 8.1 s speech) | 140-170 wpm | B029.md ## AUDIO (33 syl / 8.1 s) + attention_census.py words=25 on b0 |
| B030 | std.pacing.density | 75.2% (7.840 s speech / 10.423 s beat 195.945-206.368; both modes play [take-30:ravi=ravi-b030]; -40 dB cross- | <=75% | work/6168/density.py B030 on exact staging tree work/6118/pristine (B0 |
| B030 | std.legibility.caption_time | 8.79 s on screen | >=0.83 / <=7 s | legibility_census.py B030 on b026-030.json |
| B030 | std.narration.speech_wpm | 211 wpm (33 words / 9.4 s speech) | 140-170 wpm | B030.md ## TX pace (42 syl / 9.4 s) + attention_census.py words=33 on  |
| B031 | std.density.new_elements | 12 events, 7 new vessel plaques+rays arrive (coracle first), newL=2, text=12 | <=3-4 new elements per beat | events_census.py+frame_elements_census.py on b031-035.json@B031 + beat |
| B031 | std.density.event_spacing | 12 events, 4.34 ev/s; new chip entries ~0.27-0.37 s apart (chip-coracle/longship/trireme/carrack/speedboat/hou | >=0.5 s between events (<=2/s) | events_census.py on b031-035.json@B031 + nodes chip-* opacity tracks |
| B031 | std.clutter.chunks | 18 elements (3 layers + 15 text), >12 = defect | <=8 chunks | frame_elements_census.py on b031-035.json@B031 |
| B031 | std.clutter.labels | 15 labels | <=6 | frame_elements_census.py on b031-035.json@B031 |
| B031 | std.attention.new_labels | 8 new labels (15 labels total) | <=2 (target 1) | attention_census.py on b031-035.json@B031 |
| B031 | std.narration.speech_wpm | 226 wpm live (7 words / 1.857 s speech; cut 264 wpm, 7/1.59 s) | 140-170 wpm | b026-030.json assets[ravi-b031].note speech span + B031.md ## AUDIO pa |
| B032 | std.pacing.density | 77.2% worse mode ravi (8.668 s speech / 11.233 s beat 209.135-220.368, takes [voice-b032-01..05:ravi=ravi-b032 | <=75% | density.py (row 6192 frame-count merge): plans/knowledge/obs/density.p |
| B032 | std.pacing.voice_pace | 6.02 syl/s (worst playing take B032-01 mixed; per take, calibrated peak−50 dB scan with −35 dB 10 ms cross-che | 4.8–5.4 syl/s, fail >5.5 | J0064 pace.py + work/6167/scan.py on exact staging tree work/6167/tree |
| B032 | std.clutter.chunks | 12 word chips + 12 rays + 3 axis labels visible in frame (census metadata counts only 1 layer/0 text, inherite | <=8 chunks, >12 defect | B032.md ## EVENTS cut labels complete 196.5 + ## ASSETS live-refs (12  |
| B032 | std.clutter.labels | 12 word labels (+3 axis labels) | <=6 labels | B032.md ## EVENTS (12 labels listed) on b031-035.json@B032 word-map |
| B032 | std.legibility.caption_time | 12.97 s voice/caption span | >=0.83 / <=7 s | legibility_census.py B032 on b031-035.json |
| B032 | std.attention.one_idea | 5 sentences | 1-2 sentences/beat, flag >=4 | attention_census.py on b031-035.json@B032 (209.1-220.4s, 36 words) |
| B032 | std.narration.speech_wpm | 189 wpm (36 words / 11.4 s speech) | 140-170 wpm | B032.md ## TX pace (47 syl / 11.4 s) + attention_census.py words=36 on |
| B032 | std.narration.new_term | hovercraft is a new word (no 1D number); live clip before its sentence overlaps it (voice-b032-02 ends 214.405 | new term <=140 wpm + >=0.6 s pause | B032.md ## CONCEPTS FLAG hovercraft new + b031-035.json audio_runs[aud |
| B033 | std.clutter.chunks | 12 word chips + 12 rays + 3 axis labels + 1 picture inset visible in frame (census metadata counts only 2 laye | <=8 chunks, >12 defect | B033.md ## ASSETS (12 chips) + ## EVENTS inset vs frame_elements_censu |
| B033 | std.clutter.labels | 12 word labels (+3 axis labels) | <=6 labels | B033.md ## ASSETS label list on b031-035.json@B033 word-map |
| B033 | std.legibility.caption_time | 8.76 s voice/caption span | >=0.83 / <=7 s | legibility_census.py B033 on b031-035.json |
| B033 | std.narration.speech_wpm | 207 wpm (22 words / 6.37 s speech; monosyllable-heavy lines) | 140-170 wpm | b031-035.json audio-7 speech spans + attention_census.py words=22 on b |
| B034 | std.clutter.chunks | 12 word chips + 12 rays + 3 axis labels visible in frame (census metadata counts only 2 layers/0 text, inherit | <=8 chunks, >12 defect | B034.md ## PICTURE tray contents (12 chips) vs frame_elements_census.p |
| B034 | std.clutter.labels | 12 word labels (+3 axis labels) | <=6 labels | B034.md ## PICTURE/ASSETS chip list on b031-035.json@B034 |
| B034 | std.legibility.caption_time | 7.05 s voice/caption span | >=0.83 / <=7 s | legibility_census.py B034 on b031-035.json |
| B034 | std.narration.speech_wpm | 234 wpm (20 words / 5.12 s speech-only cut segments) | 140-170 wpm | B034.md ## CLOCK segments (-35 dB) + attention_census.py words=20 on b |
| B034 | std.narration.new_term | houseboat/speedboat are new words (no 1D number) introduced at 164 wpm running / 234 wpm speech, no >=0.6 s pa | new term <=140 wpm + >=0.6 s pause | B034.md ## CONCEPTS FLAG + ## CLOCK segments |
| B035 | std.pacing.gap_max | max internal pause 2.38 s (file 5.88-8.26, film 243.70-246.08 mixed; cut 2.37 s 231.07-233.44, untagged, stati | <=1.2 s between lines / <=2.0 s unit boundary | work/6167/scan.py -35 dB on line-b035 + B035.md ## AUDIO pauses |
| B035 | std.clutter.chunks | 12 word chips + 12 rays + 3 axis labels visible in frame (census metadata counts only 1 layer/0 text, inherite | <=8 chunks, >12 defect | B035.md ## OUR FRAMES cut-picture (12 chips) vs frame_elements_census. |
| B035 | std.clutter.labels | 12 word labels + 3 axis labels | <=6 labels | B035.md ## OUR FRAMES cut-picture on b031-035.json@B035 |
| B035 | std.legibility.caption_time | 12.47 s voice/caption span | >=0.83 / <=7 s | legibility_census.py B035 on b031-035.json |
| B035 | std.attention.one_idea | 4 sentences | 1-2 sentences/beat, flag >=4 | attention_census.py on b031-035.json@B035 (237.5-250.6s, 32 words) |
| B035 | std.narration.speech_wpm | 261 wpm mixed (32 words / 7.37 s speech-only -35 dB), 198 wpm ravi (32 / 9.68 s) | 140-170 wpm | work/6167/scan.py -35 dB on line-b035/ravi-b035 + attention_census.py  |
| B036 | std.pacing.density | 78.4% (5.870 s speech on playing Ravi take, -35 dB scan gain 0.891 pauses >=0.15 s excluded / 7.487 s beat 250 | <=75% | review STD-B036 pinned scan (L-172) on B036_ravi.wav + b036-040.json@B |
| B036 | std.clutter.chunks | 12 name chips (prims49-60) + 18 grid polylines + 3 axes + 2 boats + values chip visible at beat start (census  | <=8 chunks, >12 defect | B036.md ## STABLE prims49-67 vs frame_elements_census.py on b036-040.j |
| B036 | std.clutter.labels | 12 chip labels at beat start fading out by 252.333, 0 axis labels live (History/Size missing) | <=6 labels | B036.md ## STABLE prims49-60 + axes no text labels on b036-040.json@B0 |
| B036 | std.motion.interior_stops | points sb/sbChip 21 interior stops each (23 keys, 16.782 s), sbBase/hbBase 19 stops each (21 keys, 4.77 s came | 0 | motion_census.py on b036-040.json $.spaces.b036.points.sb/sbChip/sbBas |
| B036 | std.legibility.caption_time | 7.19 s voice/caption span | >=0.83 / <=7 s | legibility_census.py B036 on b036-040.json (122 chars / 7.19 s) |
| B036 | std.space3d.arrows_labels | rays n=13 width 14 px, axes n=3 widths 3-4 px, leaders n=13 width 2 px, 0 axis labels live in beat, FOV not in | 13 arrows, 5-8 labels, rays >=10 px / axes >=4 px / leaders  | space3d_census.py B036 on b036-040.json (fragment-wide prims) + B036.m |
| B036 | std.narration.speech_wpm | 225 wpm (22 words / 5.870 s pinned speech) | 140-170 wpm | review STD-B036 pinned scan (L-172) + attention_census.py words=22 on  |
| B036 | std.narration.new_term | 'third number'/'perpendicular' new terms introduced at 176 wpm running / 225 wpm speech, pause before perpendi | new term <=140 wpm + >=0.6 s pause | B036.md ## AUDIO word onsets (tray 255.533 -> perpendicular 256.273) + |
| B037 | std.sync.entry | speed-label fade starts film 260.000, 0.14 s AFTER 'SPEED' onset 259.86 (fade 260.0-260.3) | entries start >=0.2 s before the word | prim78 opacity node 257.867-258.167 = film 260.0-260.3 on b036-040.jso |
| B037 | std.space3d.arrows_labels | rays n=13 width 14 px, axes n=3 widths 3-4 px, leaders n=13 width 2 px, 3 axis labels live (History/Size/SPEED | 13 arrows, 5-8 labels, rays >=10 px / axes >=4 px / leaders  | space3d_census.py B037 on b036-040.json (fragment-wide prims) + prims5 |
| B037 | std.narration.speech_wpm | 218 wpm (17 words / 4.67 s speech -35 dB raw) | 140-170 wpm | work/6167/scan.py on B037_ravi.wav + attention_census.py words=17 on b |
| B037 | std.narration.new_term | 'reference speed' new term introduced at 168 wpm running / 218 wpm speech, no >=0.6 s pause before 'reference' | new term <=140 wpm + >=0.6 s pause | B037.md ## AUDIO word onsets + attention_census.py on b036-040.json@B0 |
| B038 | std.pacing.density | 80.6% (7.260 s speech / 9.012 s beat 264.205-273.217, playing take ravi-b038 both modes hadi null, -35 dB afte | <=75% | work/6167/scan.py scan() substitute on B038_ravi.wav (work/6168/densit |
| B038 | std.motion.interior_stops | points sb/sbChip 21 interior stops each (23 keys, 16.782 s), sbBase/hbBase 19 each, smooth(default) per segmen | 0 | motion_census.py on b036-040.json $.spaces.b036.points.sb/sbChip/sbBas |
| B038 | std.legibility.caption_time | 8.56 s voice/caption span | >=0.83 / <=7 s | legibility_census.py B038 on b036-040.json (139 chars / 8.56 s) |
| B038 | std.space3d.arrows_labels | rays n=13 width 14 px, axes n=3 widths 3-4 px, leaders n=13 width 2 px, 1 axis label live, FOV not in JSON (ca | 13 arrows, 5-8 labels, rays >=10 px / axes >=4 px / leaders  | space3d_census.py B038 on b036-040.json (fragment-wide prims) + B038.m |
| B038 | std.narration.speech_wpm | 207 wpm (25 words / 7.260 s speech) | 140-170 wpm | attention_census.py words=25 + density scan speech 7.260 s on b036-040 |
| B039 | std.density.new_elements | 11 new rays + 11 new chips staggered in (2 carried rays/chips on staging; census metadata newL=2 layers) | <=3-4 | B039.md ## STABLE ray stagger + staging b036-040.json b039-map prims ( |
| B039 | std.density.event_spacing | ray starts every 0.315 s (274.117 canoe -> 277.267 cutter), chip fades interleaved | <=2/s, >=0.5 s between events | B039.md ## STABLE stagger (flower.py:29 start=.65+.315*(i-2)) |
| B039 | std.clutter.chunks | ~16 chunks ungrouped at flower complete (13 rays + 11-13 chips + tray/stem, grouped as one 'our map' in B039 P | <=8 chunks, >12 defect | B039.md ## GAPS CLUTTER + ## STABLE prims vs frame_elements_census.py  |
| B039 | std.clutter.labels | 13 name chips on staging (11 live + chip-speedboat/chip-houseboat added row 5367) | <=6 labels | staging b036-040.json chip-* prims + row 5367 review |
| B039 | std.clutter.moving | ~6 concurrent (ray grow 1.05 s / 0.315 stagger = up to 4 growing + up to 2 chip fades 0.52 s) | <=4-5 | B039.md ## STABLE stagger arithmetic |
| B039 | std.clutter.spacing | code plate boxes overlap (galleon-carrack) with 5 px pairs (longship-trireme, yacht-longship), 2 plates above  | >=1 cap-height clear space min | B039.md ## GAPS CLUTTER (flower.py:17,19-23; CLUTTER.md rule 5) |
| B039 | std.motion.interior_stops | points sb/sbChip 21 interior stops each (23 keys, 16.782 s), sbBase/hbBase 19 each, smooth(default) per segmen | 0 | motion_census.py on b036-040.json $.spaces.b036.points.sb/sbChip/sbBas |
| B039 | std.motion.settle | flower completes after beat end: ray-cutter draw full film 278.317, chip-cutter full 278.467, staging B040 sta | >=0.5 s at rest | staging b036-040.json ray-cutter/chip-cutter tracks (node+2.1333) + B0 |
| B039 | std.attention.new_labels | 13 new name chips on staging (census metadata 0) | <=2 (target 1) | staging b036-040.json chip-* prims (row 5367) vs attention_census.py B |
| B039 | std.narration.speech_wpm | 273 wpm (15 words / 3.300 s speech) | 140-170 wpm | attention_census.py words=15 + density.py speech 3.300 s |
| B040 | std.clutter.chunks | ~14 chunks (13 labelled rays ray+leader+plate each + print card, tray/map ground grouped) | <=8 chunks, >12 defect | staging b036-040.json b039-map 58 prims + print-b040 + B040.md clutter |
| B040 | std.clutter.labels | 13 name plates (speedboat..carrack) | <=6 labels | B040.md style.labels/clutter_labels_13 + staging b039-map chip-* sprit |
| B040 | std.legibility.caption_cps | 20.6 CPS (42 chars / 2.036 s voice clip) | <=17 target / 20 cap | legibility_census.py method (chars/voice-clip s) on staging b040-045.j |
| B040 | std.narration.speech_wpm | 259 wpm (8 words / 1.850 s speech, monosyllable-heavy line) | 140-170 wpm | density.py B040 speech 1.850 s + staging narration 8 words |
