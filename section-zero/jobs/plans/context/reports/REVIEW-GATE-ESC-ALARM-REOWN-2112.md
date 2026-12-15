# REVIEW GATE-ESC-ALARM-REOWN-2112 (row 62028) — CTXREV-2143-1214
effective: yes · verified_ok 5 · verified_wrong 0 · playbook_defects 1
1. OK comm_audit.py:520 reown_expired_esc exists, wired into consumer path :638, CLI :985.
2. OK reviewer reran comm_audit.py --test: GATE-ESC-ALARM-REOWN-2112 PASS, SELFTEST PASS, exit 0.
3. OK planted expired ghost re-owned (ESC-ALARM-OLD lane main dl+30m count1); cap-3 row refused named for main.
4. OK live 48419: pending, lane/ack_owner main, claimed_by empty, dl 22:17, reown_count 1.
5. OK live 61579/61673/61720: pending, lane main (was dispatcher), claimed_by empty, dl 22:15 kept.
playbook fix: producer writes context/reports/<JOB>.md before done-unreviewed — missing here, counted 1.
