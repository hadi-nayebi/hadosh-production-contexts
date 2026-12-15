# GATE-CONS-CRASH-1913 row 58565 2026-12-14 19:19 EST
STATS: done
CLAIMS: consolidation_check crashed traceback on unit-02/05: builders wrote status filename into done (fresh_status_v5.json/noema_status_v7.json, both hold done=1.0). Gate now names non-numeric weight/done as defect (planted exit1 named, no traceback); data fixed done=1.0 in unit-02 consolidation_v5 + unit-05 consolidation_v7; REF header regex accepts ok13/ and ok=13. consolidation_check u02 exit0, u03 exit0, u05 keepout-only 1 defect.
