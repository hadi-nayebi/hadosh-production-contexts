# UPDF-CTX-U07-0513 — unit-07 desc_v2 fresh check, 2026-12-13 05:18 EST (row 12145)

## STATS
panels=20 beats=13 sentences=26 moves=20/20 keepout=0/20 balloons_max=2
words=235 defects=6 curiosity=1 json_writes=0
transcript_check_exit=0 consolidation_check_exit=1

## CLAIMS
- transcript_check unit-07: 26 sentences, 20 panels desc_v2.json, 0 defects
  vs TRANSCRIPT_LOCKED.md (exit 0, run this pass).
- consolidation_check unit-07 exit 1: keepout desc_v2.json 20/20 panels
  missing (desc_v1 had 20/20 — regression).
- consolidation_v2.json byte-identical to consolidation_v1.json
  (sha256 271b77e09042…), internal version v1, score 84.5 stale.
- Beat order/anchoring matches locked table; all 13 beat files exist.
- Full findings: context/units/unit-07/desc_check_0513.md; curiosity
  PROPOSED row appended to context/B075.1.md.
