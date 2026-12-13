# CTX-C-B021 — cut events (C) B021, row 0269 — 2026-12-13 03:02-03:06 EST
- Beat file FIRST: 8 EVENTS rows under ## EVENTS in plans/context/B021.md, each `event | cut t | live t | delta | src` marked CONFIRMED / OFF by x s / MISSING / NEW with `pass: CTX-C-B021`; grep -c 'pass: CTX-C-B021' before=0 after=8. Plus 1 OPEN GAPS line with src and 1 PASSES line.
- Method: direct ffmpeg extraction from review-cut-2e35928.mp4, frames every 0.5 s at cut 121.433-128.933 (CLOCK.md:26 window 121.433-129.367), contact sheet viewed; pre-window chip check frames 119.433-121.433; PICTURE-predicted camera move (B021.md:89-90, twodrev pose held to 122.107, move to 124.807) checked by bracketing frames; neighbours B020/B022 EVENTS read first.
- Headline: cut lift/grid start ~125.933/127.433, so live lift 125.883 and plane-marks 127.683 run ~2 s ahead of cut+2.145; live [8, -5] takeover 129.55 runs +3.472 s behind cut chip completion 123.933+2.145. Cut chip is [8] only until 123.433, contradicting B020.md:53/60 widening at cut 119.97-121.467 (those rows rest on mislabelled c/ frames; direct mp4 frames show no chip at 119.433-120.433, [8] fading in 120.933-121.433).

STATS new_items=9 sourced_items=9 events_added=8 gaps_closed=0 gaps_opened=1 duplicates=0 json_writes=0

CLAIMS:
1. Static tray, [8] only, no camera move, cut 121.433-122.933 CONFIRMED vs live open 123.578 (+2.145) — src: review-cut-2e35928.mp4 frames 121.433-122.933 + plans/context/CLOCK.md:26
2. Chip [8 ] at cut 123.433, [8, -5] complete 123.933; live takeover 129.55 OFF by +3.472 s vs expected 126.078 — src: review-cut-2e35928.mp4 frames 123.433/123.933 + plans/context/B021.md:46
3. PICTURE-predicted camera move on "add" (twodrev 122.107-124.807) OFF: cut static through 125.433, first change 125.933 — src: plans/context/B021.md:89 + plans/context/B021.md:90 + review-cut-2e35928.mp4 frames 124.433-125.933
4. Lift labels gone/vessels raised by cut 125.933, rail+c. 1600 gone 126.433, tilted tray 126.933; live lift 125.883 OFF by -2.195 s vs expected 128.078 — src: review-cut-2e35928.mp4 frames 125.933-126.933 + plans/context/B021.md:44
5. Grid faint cut 127.433, clear 127.933; live plane-marks 127.683 OFF by -1.895 s vs expected 129.578 — src: review-cut-2e35928.mp4 frames 127.433/127.933 + plans/context/B021.md:45
6. Canoe still present cut 128.933/beat end 129.367; live canoe exit 130.433 + plane-labels 130.95 MISSING in cut B021 / NEW live — src: review-cut-2e35928.mp4 frames 128.433/128.933 + plans/context/B021.md:47
7. Neighbour conflict: no [8, -5] before cut 123.433, contradicting B020 chip rows at 119.97-121.467; B022 galleon isolation sits after B021 end — src: review-cut-2e35928.mp4 frames 119.433-121.433 + plans/context/B020.md:60 + plans/context/B022.md:47
