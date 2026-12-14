# JSONC-VALIDATOR-GAPS producer report 2026-12-14 02:32 EST (row 26497)
STATS: probe_missing_classes.py work/26497-root 5/5 probes error exit 0 (was 0/5 exit 1);
test_compartments.py 53/53 planted/positive pass exit 0 with per-case progress lines;
clean-tree validator output byte-identical pristine vs patched (12 errors/15 warnings,
all pre-existing row-33258 audio defects, 0 new); staging queue 1797233575336-JSONC-VALIDATOR-GAPS,
2 files, spool!=base (validate_compartments.py 0925d7c486bc!=0fda83b1c4cb,
test_compartments.py 4966b34dbe51!=5788dd236153).
CLAIMS: tools/validate_compartments.py ERRORs on class 15 pulse word_index out of range,
23 line_id != beat id, 24 stored root runtime_s/total_s, 31 variant end_state != rejoin_state,
8 variant option beat compartment contract (hold_s=0 etc.), via shared _beat_contract_errors
also applied to standalone section-zero/unit-*.json sets not yet in the film (probe plants
15/23 in unit-05.json, not root-reachable on staging); tools/test_compartments.py gains the
5 planted cases + per-case [n] PASS/FAIL progress line. Row 26497 flipped done-unreviewed.
consumer-check: probe 5/5 exit 0; suite 53/53 exit 0 (commands in row 26497 report).
