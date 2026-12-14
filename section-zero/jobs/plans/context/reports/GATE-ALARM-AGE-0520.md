# GATE-ALARM-AGE-0520 report learn0613-1214
STATS: gaps_closed=0 json_writes=0 rows_finished=5 reviews=4 eff_yes=3 eff_no=1
CLAIMS:
- plans/context/comm_audit.py alarm_escalations(): fault age>90m to named lane emits laned ESC-ALARM-<id> row spec for addressee; <=90m/broadcast none; audit read-only, caller mints.
- Planted --test: 91m mints ESC-ALARM-DASH-9 lane dispatcher, 89m and broadcast 200m mint none; SELFTEST PASS exit0.
- CLI prints ESCALATE lines; audit()['escalations'] carries specs.
