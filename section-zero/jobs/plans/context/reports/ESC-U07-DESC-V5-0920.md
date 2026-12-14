# ESC-U07-DESC-V5-0920 (row 47872) — Unit 7 desc_v5 P9 fan + P15 clearance

STATS: gaps_closed=0 json_writes=0 sourced_bullets=4

## CLAIMS
- desc_v5.json landed sha256 a3bf7ce2d486f85455b4727f06032d2274bac78a0906bed11c0b9d39e7c81749: camera_move/extraction/material_stage 20/20 panels (DESC-V5-SPEC fwd0803 in REF.md), balloons/balloon_text/timing/beats asserted identical to desc_v4 by spec_u07_v5.py.
- P9 B071 rendered render_v5/p09_lettered.jpg sha256 f0790af10a201bed1c69d6590793276a4ffd3cfeddc83ffc7dab8125b646a7b1: 13 home shafts fanned +-10deg about house direction, lengths 1.97-2.78 centre longest, min projected tip separation 28.1px at 1280x720 (v3 3.2px), visual-grounding thin-head count in rendered image = 13 (v3 ~7 EXEC-COUNT-0911), balloon clearance 44.9px at 1606x903. First render counted 12 (centre head occluded by house cone); fixed and re-rendered.
- P15 B072 rendered render_v5/p15_lettered.jpg sha256 d2473704b785ee1bcecf672516d2d2fd8147e4761056c522d9910dc2c85fa461: exactly 3 material + 4 purpose heads, one origin, step bases offset 0.20/0.16 units from bundle tips, brick 78%, balloon clearance 109.1px at 1606x903 (gate >=15px, v3 9.0px; method in compose_u07_v5.py, calibration offset vs fresh_check_v3b named in REF).
- Limits: only P9/P15 re-rendered, no v5 PDF/consolidation_v5; binaries Ravi-local render_v5/ (jobcommit refuses binaries), shared upload + Reviews fresh count/clearance re-gate owed before 99/MATCH. REF DESC-V5 LANDED note supersedes EXEC-COUNT-0911 P9/P15 and rev0918 gate.
