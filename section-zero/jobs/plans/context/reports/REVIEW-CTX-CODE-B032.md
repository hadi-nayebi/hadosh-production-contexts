# REVIEW-CTX-CODE-B032 — report (2026-12-11 16:38–16:41 EST, reviewer REVIEW-CODE-B032-RW)

Worker CTX-CODE-B032 (row 2136, attempts 2): CODE pass, B032. Verified the 5 retry CLAIMS against sources + the git patch of its one commit f92654c (real +16/-1 lines in B032.md carrying pass CTX-CODE-B032 with src cites — not front-matter-only growth; the commit message notes the rows were first captured by a 15:49 batch mirror, but the patch itself adds them under this job id).

## VERDICTS (5 sampled from the retry CLAIMS)
1. OK — live fragment B032 209.135–220.368 (b031-035.json L82–86); five B032 voice runs voice-b032-01..05 span 209.155–221.28 (audio-7; 11 runs total in audio-7, the five B032 ones match).
2. OK — capsules-alike 197.03–203.1, capsule-canoe path "M 687.95 489.20 L 505.22 396.09" at L2055 (b031-035.json L2043–2052).
3. OK — capsules-opposite group exists (id L2320, why line L2354 quotes the B032 opposite-ways narration).
4. WRONG — spatial/HANDOFF.md L31 is a tray-readings table row, not houseboat/speedboat. The "arrows point almost the same way" houseboat/speedboat text is at L15. Content true, line cite wrong (off by 16).
5. OK — CLOCK.md L1 covers B036–B050 only; INTAKE.md L131–135: B032 MISSING, cut ~193–212.

STATS new_items=5 sourced_items=5 verified_ok=4 verified_wrong=1 duplicates=0 playbook_defects=0 json_writes=0 events_added=0 gaps_closed=0 plan_ready=no effective=yes

## NOTES
- Beat file B032.md now carries PICTURE (4 rows), PROPOSED (2 rows), GAPS (1 row) from this job; stale first-attempt gap line ("live fragment not opened this pass") still sits in GAPS — the retry did open it; C pass should drop that line.
- The GAPS HANDOFF bullet's cite is corrected to L15 in the maturity flip below.
- playbook fix: none — the L31→L15 cite slip is a worker error, not a playbook defect; cite-check rule (sed before writing) already exists.
