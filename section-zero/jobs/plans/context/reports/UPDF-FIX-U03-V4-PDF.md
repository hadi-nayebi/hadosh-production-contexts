# UPDF-FIX-U03-V4-PDF report — row 11956, 2026-12-13 13:41 EST

## STATS
- gaps_closed=0 json_writes=0 plan_ready=no
- panels_v4: 33 files / 33 distinct md5 (was: no panels_v4; panels_v2b 33 files / 31 distinct, p22=p23 p27=p28 held frames)
- PDF: plans/context/units/unit-03/unit-03-storyboard-v4.pdf 17 pages 12500683B sha256 36379f5ecce9145a3ca7d28ec476bd144e4b32495c2a580ffc752cc9b9646e4a
- desc_v4: 33 panels, balloons max 2/panel, balloon_text verbatim join 33/33, moves/keepout 33/33
- consolidation_v4 score recomputed 92.75 = stored; comic done 0.95, collage done 0.95

## CLAIMS
- panels_v4 = stamped panels_v2b set (31 byte-identical) + storyboard emphasis only on the two held panels: p23 glow on the existing green canoe-hovercraft bar (desc_v4: bar stays on), p28 pulse outline on the speedboat tag (JSON pulse cue say-speedboat-b035 245.98 s). Reproducible via context/units/unit-03/make_panels_v4.py.
- PDF rebuilt from desc_v4.json + panels_v4 via build_pdf_u03_v4.py; all 17 pages rendered and viewed as contact sheet, collage 5/6 and 6/6 viewed full-page: every panel an actual visual, balloons (max 2) sit on the wood above the tray, not covering labels.
- consolidation_v4 comic/collage evidence and appendix_v4 layout note now name panels_v4 33 distinct, so comic done 0.95 matches the landed PDF; score unchanged (emphasis not yet Hadi-stamped, P30 shimmer still PROPOSED in words/badge only).
- Check: md5 distinct count of panels_v4 = 33, PDF sha256 above, by 2026-12-13 14:30 EST.
