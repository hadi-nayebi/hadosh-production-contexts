# UPDF-FIX-U14P11-1214 — Unit 14 P11 fix + v4 PDF (2026-12-14 03:41 EST)
STATS new_items=2 sourced_items=2 events_added=0 gaps_closed=0 gaps_opened=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. P11 page lifted fully clear of speech-window icon, centred over timeline/track end, gold glow trail behind, no sliver; balloon/markers/props frozen — src: context/units/unit-14/p11_fix_v4_maker.md; p11_v4.jpg 854605B sha256 9a450474 Drive 1QQvlsS6f7kP4MPivD2uYZ9o6-nLjD062, maker phone-size pixels viewed
2. v4 PDF 6pp 4758751B sha256 3e28df45 Drive 1ZjpcaUSfdLD394QPsuWNKJLluc4K_kne readback byte-identical; other 12 panels sha = v3 manifest; score held 74 cap79 — src: context/units/unit-14/build_pdf_u14_v4.py + desc_v3.json + p11_fix_v4_maker.md
3. visual_gate existence/one-copy PASS; with fresh_check_v3 FAIL only stale P11 OFF (old p11_v3 verdict) — different-worker fresh check + Hadi visual pass owed, maker does not self-confirm — src: build_pdf_u14_v4.py output in p11_fix_v4_maker.md
