# U04-PANELS-PROPOSED-2256 producer report — row 10081, 2026-12-13 18:10 EST

STATS: panels_v2 13/18 distinct md5 -> panels_v5 18/18 distinct md5; groundtruth/v1 15/18 distinct; desc_v6 keepout 18/18 (P11/P12 13 boxes each); PDF 18 pages, visual gate True, score 93.6; json_writes=0.

CLAIMS:
- Measured this run: panels_v2 duplicates p10=p13=p18 (md5 f4daed25...), p11=p12 (1f1ecf81...), p14=p15=p16 (a11ff320...); groundtruth/v1 itself 15/18 distinct (p11=p12 44fd8530..., p14=p15=p16 2a6ef4af...), so faithful distinct panels could not come from those frames.
- Superseding art was already in place and stamped (v4 stamp, v6 consolidation): panels_v5 18/18 distinct md5, P11-P18 labelled NEW VISUAL in the PDF (B043 cutter on coast P11/P12, B044 purpose-home P13, B046 fourth-number slot P16, B048 step inside computer P18). No pixel-tweak distinctness.
- This run added the missing documentation: a PANELS (row 10081) line on the PDF status page (build_pdf_u04_v6.py) and full md5 evidence in consolidation_v6.json visuals item (printed in the appendix), then re-issued plans/context/units/unit-04/unit-04-storyboard-v6.pdf (sha256 8b54b4f9b41d0eeaeee39e0a3c5f7fc1b7b76e6dc5f1074160014411637a2b1c, was 65e3a196...; 18 pages, gate True, raw/score 93.6, build_v6.log 18/18 panels keep-outs clear, balloons_drawn_v6.json unchanged sha256 a479ceef...). Page 1 rendered at 60 dpi and checked: note inside the cover box, What's-left list intact.
- Binary PDF re-issued locally in the unit-04 directory per existing pipeline; text files committed via jobcommit. Row flipped done-unreviewed, claimed_by dispatcher kept.
