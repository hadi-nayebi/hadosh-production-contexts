# C3-CONFIG-CHECKED-1643 (row 55364, learning-1643)
consumer-check: python3 plans/core/compartments/check_all.py --config plans/context/compartments.config.json
exit 3 (migration pending), findings 0, checked_units [unit-01, unit-03, unit-05], missing 11. Before: checked [unit-05] only, missing 13 (landed unit-01/03 behind absent work/c3-staging pointer).
