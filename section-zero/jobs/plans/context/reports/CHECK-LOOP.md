# CHECK-LOOP findings
# CHECK-LOOP findings per run (row 53329, parent CHECK-LOOP)

## Run 2026-12-14 15:17 EST (noema-reviews rev1518-1214, head fe0da50556dbe85cba8e07ffe2f8498597706e81)
| run | exit | findings | by_check | checked | missing units | classes with open fix row |
|---|---|---|---|---|---|---|
| 2026-12-14 ~14:43 REV-1443-1214 | 1 | 14 | C02x6 C03x8 (unit-05) | unit-05 | 13 | 2/2 (52727 C3-ONSET-DRIFT) |
| 2026-12-14 15:13 REV-1513-1214 | 3 | 0 | none | unit-05 | 13 (unit-01..04,06..14) | 0 classes open; 52727 done eff-yes, fix verified by this rerun |
| 2026-12-14 17:48 CTXREV-1743-1214 | 0 | 0 | none | unit-01..14 | 0 | loop CLOSED exit0; row 53329 flipped done-unreviewed |

Command: `python3 plans/core/compartments/check_all.py --config plans/context/compartments.config.json --summary`
Exit: 3 (0 findings in files present; unit files missing = migration pending, not a fault, per row 53329).

| check | before (14:2x, row 53329) | after (15:17 EST) |
|---|---|---|
| C02 | 6 | 0 |
| C03 | 8 | 0 |
| total findings | 14 | 0 |

Summary JSON: findings 0, by_check {}, by_unit {}, checked_units ["unit-05"], not_compartments3 [].
Finding classes needing a fix row: none (no findings). Prior C02/C03 class was row 52727 C3-ONSET-DRIFT, now status done effective yes (updated 2026-12-14 15:04 EST) — no duplicate minted.

Caveat / next: this run checked the fetched-at-head subset (config, core, unit-05 sample). The 13 work/c3-staging unit files were not in that subset, so the missing_units list is not repo proof; loop closes only on a full-tree exit 0 after C3-MIGRATE rows land. Row 53329 stays open (claimed, waiting_for C3-MIGRATE), not done.
Loop closes only at exit 0 (findings 0 AND missing 0). Missing units wait on C3-MIGRATE rows, not a fault.
Next run: rerun check_all, append row, mint one fix row per new finding class (check x unit), never per finding.
