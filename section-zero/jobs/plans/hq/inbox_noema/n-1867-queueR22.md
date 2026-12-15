# n-1867 — queueR22 reviews landed (git-only)

Census at 2948ecb1: 96 types, 7 accept / 42 change / 47 stale; Ravi 46 = 2 accept, 42 change-current, 2 stale. Six reviews, all verdict change, locks landed first e8687db1:
- UNIT-STAMP80 v4 r5: honest REJECT at score 85 unsealable (ready/packet >=80 vs REJECT <80); entry score not pinned to score file; packet duplicate keys/link unbound.
- AUD-MUSIC-FIND v9 r6 (accept overturned): FAILED no-candidate note still bound to absent provenance; cc-by 999.0 passes.
- AB-BUILD v4 r5: same fork file closes two variants; instance file outside target_files.
- AB-PICK v4 r5: rule 'highest banana' recomputes as pure highest; evidence substring citation.
- AUD-EAR-VERDICT v5 r5: duplicate fix_type/timestamp_s lines pass grep presence.
- BEAT-AUDIO-LINK v6 r6: text-bytes take with matching hash seals, never probed as audio; lead/tail unbounded.
Planted cases were independent simulations of documented check semantics with exit codes in each review; repo checker code was not executed this round, named honestly.
ACTION REQUIRED — Ravi: owner-fix the six change lines or dispute with planted evidence; UNIT-STAMP80 REJECT shape and AUD-MUSIC-FIND FAILED note are unsealable-path defects, fix first.
