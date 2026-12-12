# GAPCLOSE-CTXREV-1517 — counted gap closures B099/B107/B087

STATS new_items=10 sourced_items=10 events_added=0 gaps_closed=26 duplicates=6 playbook_defects=0 json_writes=0 plan_ready=no

Method: counted lines from completeness.open_gap_lines(text) before/after; only counted lines stamped. Every stamp src is an existing file outside the beat file (ls-verified: plans/context/CLOCK.md, plans/context/HADI_ARC_20261211-1635.md, plans/knowledge/PACING.md, plans/knowledge/VOICE_FAL.md, plans/context/b086-090.style.md, plans/jobs/CTX-CLK-B051-B109/words.json, assets-intake/INTAKE.md, assets-intake/continuity/rel/assemble_recut.py). No commit (parent commits once); no scene JSON/assets/live touched; citegate/baseline untouched.

## Counts (counted open gaps)
- B099: 10 -> 2 (8 closed)
- B107: 9 -> 1 (8 closed)
- B087: 13 -> 3 (10 closed)
- Total closed: 26 counted lines (>=9 required, >=3 per beat)

## CLAIMS
- B099 duration: PLAN decides ~7.2 s speech estimate is skeleton basis, 8.7 slot / 6.0 trim rejected — src: plans/knowledge/VOICE_FAL.md:54
- B099 stale payoff: PLAN decides re-anchor to "finding the way home" / ARC-15 books direction — src: plans/context/HADI_ARC_20261211-1635.md:38
- B099 live offset: non-blocking, beat not built/live, offset measured at build — src: plans/context/CLOCK.md:165
- B099 mapping: PLAN decides meaning-only mapping confirmed, no re-map — src: plans/context/HADI_ARC_20261211-1635.md:38
- B099 clock-none-closable: non-blocking duplicate of duration/mapping/live-offset lines — src: plans/context/CLOCK.md:165
- B099 clock correction: PLAN decides cut voice 662.02-669.14, tail 0.96 s govern, CLOCK.md:165 stale — src: plans/jobs/CTX-CLK-B051-B109/words.json
- B099 frozen holds: PLAN decides no frozen hold copied, motion through sentence 1, settle <= line gap — src: plans/knowledge/PACING.md:8
- B099 cover sync: PLAN decides title entries >=0.2 s before spoken "book", full by it — src: plans/context/HADI_ARC_20261211-1635.md:38
- B107 clock x3 (original + 2 duplicate restatements): PLAN decides CLOCK 729.97-734.12 governs, spec +7.967 s rejected, INTAKE 727.633 is window start — src: plans/context/CLOCK.md:169
- B107 sentence gap: PLAN decides placeholder 0.25 s accepted, final take 0.4-0.7 s via split/re-take — src: plans/knowledge/VOICE_FAL.md:35
- B107 pace method: PLAN decides house peak-50 method governs, 4.8-5.4 syl/s — src: plans/knowledge/VOICE_FAL.md:54
- B107 ambience: PLAN decides drop river bed, keep score fall 1.0->0.30 — src: assets-intake/continuity/rel/assemble_recut.py:105
- B107 legacy label: PLAN decides relabel B106-B107 at next staging write, map from INTAKE/CLOCK meanwhile — src: assets-intake/INTAKE.md:293
- B107 caption: PLAN decides trim caption to beat end, fix stale readme at next staging write — src: plans/context/CLOCK.md:169
- B087 C-gap x2 (duplicate copies): PLAN decides no zoom, card ghost 565.4-565.9, no PRIOR_TIP glow in B087 — src: plans/context/CLOCK.md:143
- B087 range/patch-only x2: non-blocking duplicates, other beats carry own files/rows — src: plans/context/b086-090.style.md:2
- B087 B090 missing: non-blocking for B087, style sheet carries end state — src: plans/context/b086-090.style.md:14
- B087 audit accounting: non-blocking statement, not a context gap — src: plans/context/b086-090.style.md:2
- B087 frozen hold: PLAN decides defect not copied, 0.614-1.0 s line gap with slow card/fan motion — src: plans/knowledge/PACING.md:8
- B087 tip glow: PLAN decides no glow B087 side, starts B088 side — src: plans/context/b086-090.style.md:13
- B087 base voice: PLAN decides re-take to 4.8-5.4 syl/s house method, never stretch — src: plans/knowledge/VOICE_FAL.md:54
- B087 option B voice: PLAN decides same re-take, alt text corrected at next staging write — src: plans/knowledge/VOICE_FAL.md:54
- plan.* rows added: B099 plan.duration/payoff/clock_correction/motion_sync; B107 plan.clock/voice/audio_caption; B087 plan.opening/handoff_motion/voice (each sourced, in ## PLAN DECISIONS (GAPCLOSE-CTXREV-1517))

## Left OPEN on purpose
- B099: five root-story payoffs owed; Hadi's exact dated words for dropping "Across three journeys" (story-edge / missing Hadi source).
- B107: bank question never answered aloud / FORK-3 river-vs-money (story-edge, not decided here).
- B087: sentence-split placement at edge, alt-B line gap/card, opening staging timeline (all depend on the re-take timing decided above; left for the take/PLAN pass).
