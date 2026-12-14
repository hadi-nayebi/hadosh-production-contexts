# GAPCLOSE-CTXREV1913 producer report (row 25389, 2026-12-13 19:27 EST)
STATS new_items=10 sourced_items=10 events_added=0 gaps_closed=9 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. B007 placeholder fresh scan work/review-6036/B007_ravi.wav sha256 34a3a55cfc8e5df057444678bc30f2a3bbbee43b858d49789140fe8c1cdfe108, 9.760s 48kHz: peak-50dB/20ms first0.100 last8.020 span7.920 pause>=0.15 total0.160 speech7.760, 41syl/7.760=5.28 syl/s in 4.8-5.4 band; -35dB/10ms first0.130 last7.910 span7.780 pause0.210 speech7.570 pace5.42 WATCH, not both >5.5 so no BREACH under r-360 rule.
2. B106 cut cross-check review-cut-2e35928.mp4 segment 718-728s extracted /tmp/b106cut.wav, 10ms RMS: -35dB first721.10 last725.10 reproducing CLOCK row exactly; -40dB rel-peak first721.04 last725.10, -40dBFS first721.05 last725.10, so -40 onset is 0.05-0.06s earlier than -35, offset identical.
3. B106 staging film window 1145.408941-1151.713462 from work/12840/plan.json:3,16 with owner row 12840 status done; locked wording differs from cut line so cut-vs-film offset is not a like-for-like delta.
4. B005/B006/B009/B010/B012 audio gaps closed as PLAN decisions only (approved stretch preserved, slower retake at FINAL-RUN where pace breaches, holds via later JSON pause_after value at timing-end, never stretch/trim); no JSON, asset or live change claimed.
5. B011 pulse closed as PLAN decision adopting tag-hardware-only pulse at element layer; B060 void closed on landed+reviewed b061-void evidence. Build execution remains with its layer rows, not claimed here.
6. Curiosity PROPOSED line added in B006 (prediction hold as viewer choice beat).
