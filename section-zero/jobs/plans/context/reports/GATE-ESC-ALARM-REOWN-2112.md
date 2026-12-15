# GATE-ESC-ALARM-REOWN-2112 (62028) learning-2143
comm_audit.reown_expired_esc wired into consume_mint_acks + CLI; expired ESC re-owned to ack_owner dl+30m cap3, shape lane!=ack_owner fixed, good row untouched. Live 48419 dl22:17, 61579/61673/61720 lane->main dl22:15, expired scan PASS, --test PASS planted.
consumer-check: python3 plans/context/comm_audit.py --reown-expired-esc
{"reowned": [61579, 61673, 61720 lane->main], "refused": []} + 48419 reowned dl22:17 first call
