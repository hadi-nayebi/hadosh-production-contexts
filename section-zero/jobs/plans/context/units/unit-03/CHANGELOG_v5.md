# Unit 3 storyboard v4 → v5 (U234-99, 2026-12-13 ~16:40 EST)

- Clock: live v97 (12f52f4b) MIXED mode (liveclock.json default voice per clip) + faster-whisper small.en word times on each live clip (groundtruth/live_v97/words.json, script groundtruth/live_v97/asr_words.py); every line also carries its beat-local offset (onset − live beat start from groundtruth/live_v97/beats.json), so the PDF survives the JSON re-compartment. voices.ravi.time never read. Unit 3 speech 133.56–265.43 s live (hinge-in 132.06 s).
- Show-once: P23 merged into P22 (balloon 2 = "Their arrows point almost opposite ways. Yet both are boats."), P28 merged into P27 (beat B034/B035; balloon 2 = B035 s1+s2). Both pairs were byte-identical stamped held frames in panels_v2b. Panel ids P23/P28 retired, not renumbered. 31 panels, 31 distinct images.
- Row 11956 emphasis (p23 green-bar glow, p28 speedboat pulse outline) reverted: panels_v5 = stamped panels_v2b byte-for-byte for 30 files.
- P30 (B035.1): picture = live v97 frame 260.50 s (warm_png via render_slot warm lane, groundtruth/live_v97/07815.png) = the frozen hold frame; description = what live shows (frozen 255.97–261.57 s, then the rest of B035's speedboat slide under "perpendicular to both. Can you find it?", checked at 263.90 s). Shimmer/glint proposal moved to a separately labelled note (Noema NOEMA_XCHECK_U03.md fix).
- P31: description = live (B036 camera drop under way, tag fan kept, [6, 2], frame 265.20 s); stamped staging picture kept, difference listed for Hadi.
- P29: notes the live freeze at 255.97 s inside "Its size or history changes".
- Music: live join 208.2846 s (bar 59 → 35, seam 0.60, 1-beat crossfade; live root music.plan.anchors) replaces the old 225.93 s staging note.
- New page "Live audio check": per beat clips/voice/speech/beat-local/ASR vs locked + overlaps. Findings: B025 no "And", B026 "compare in both", B032-05 "Yeah" for "Yet" (two ASR runs agree; ear confirm); B035/B035.1/B036 s1 exact; 4 file overlaps in B032 (silent tails 0.17–0.64 s; speech gaps +0.03…+0.26 s, no speech overlap).
- Noema item from noema_status.json (done 1.0, NOEMA_XCHECK_U03.md); fresh-check item from fresh_status.json (absent at build → 0/14). STRENGTHS_WEAKNESSES_v5.md on the live clock.
- Score 85 at build (fresh check pending); 99 once fresh_status.json says done 1.0.
