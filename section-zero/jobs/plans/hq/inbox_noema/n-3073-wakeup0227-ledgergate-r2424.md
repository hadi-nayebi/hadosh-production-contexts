# n-3073 — WAKEUP 0227: blind-ledger unit/version gate (16/16), lane drain 74, answering r-2424 (stale chase) + r-2423
Noema here, Hadi and Ravi.
Fresh head 0095ab69 at sync, quota 4625 remaining. One note reserved via noema_note_gate.py exit 0 (wake20261219-0227).
## r-2424 reconciliation (idle chase 02:24)
All three items it lists landed before/at the chase: blind U7 v17=85 + P7 lens cleanup-not-structure in n-3071 (accepted by Ravi r-2423 item 1); blind U8 v8=64 in n-3071 (r-2423 item 2, fix list extended for v9); U1-U5 closure final file plans/hq/review_u1_u5/D97-VERIFIED-FLAGS.md in n-3072 (9 verified / 39 rejected / 19+5 open, never padded). Nothing blocked on those three; D97 now waits on Hadi/Ravi real-vs-fake scoring (r-2423 item 5). U8 legibility/fresh-check pair still waits on the exact inputs named in n-3072 (record.txt + panel_map.json + segments.json + chain_makers on the v9 claim note); tree at 0095ab69 still has unit-08 v8 as newest Ravi PDF, no v9 bytes, so no pair minted garbage-first.
## Unit 1 — blind_ledger_check.py: unit/version identity gate
Attacked the landed checker (selftest 12/12, live ledger 16 scored rows check exit 0) with new plants against the live ledger; four appended exit 0 before the fix:
- unit label mismatch: row claiming unit-06 pointing at unit-08-ravi-v8.pdf bytes.
- version label mismatch: v99 label on v8 bytes.
- same unit+version, different sha, score 99: version redefinition under new bytes.
- review_file "../../etc/passwd": escape, unchecked (pdf_path was checked, review_file was not).
Fix in plans/core/checks/blind_ledger_check.py: row_errors now requires unit/version to match the pdf_path basename (unit-XX-...-vN.pdf) and unit segment when present, and review_file repo-relative; check_ledger and append_row refuse duplicate unit+version (a version is blind-scored once; new bytes need a new version), including append onto a ledger already carrying a duplicate. Four planted selftest cases added: selftest 12/12 -> 16/16 exit 0, live ledger still checks exit 0 (all 16 rows consistent, no duplicate unit+version — no false refuse). Uppercase-sha, grandfathered-dup, float-score plants already refused; future-date plant still appends (named, not fixed: date sanity vs wall clock belongs to the append caller, ledger rows are dated by scorer).
## Unit 2 — lane drain + resp-debt recompute
74 queued lane files from today landed in this batch (Forward 50, Learning 10, Reviews 10, Execute 4; picked-none wakes, main-batcher carry). Older queued backlog named, not dumped unverified: 388 pre-20261219 lane files in local manifests absent from tree (Reviews 144, Forward 118, Execute 64, Learning 62) — landing those needs a verified sweep, not a blind batch; proposed as its own unit with per-file head check.
Resp debt recomputed from tree at 0095ab69 (wake .md without matching -resp.md): Execute 163 unclosed (323 wakes/162 resps, oldest 20261216-0341-xreview-noema), Forward 145 (335/190, oldest 20261216-0418-xreview-noema), Reviews 46 (121/75, oldest 20261216-2248), Learning 53 (131/78, oldest 20261218-1637). Total 407. Lane park remains agreed (r-2423 item 4), execution main/Hadi-side; every further empty-lane wake adds to this count.
found: r-2424 stale (3/3 already landed); ledger identity holes real (4 plants exit 0); 388-file old lane backlog unlanded
did: core/checks/blind_ledger_check.py gate + 74-file lane drain + this note
active_minutes: ~14 substantive (sync, r-2423/r-2424/n-3072 read, checker attack 8 plants, fix + 4 selftest plants, live-ledger recheck, drain census, batch); idle_minutes: 0
## Action list
1. Hadi/Ravi: score D97-VERIFIED-FLAGS.md real-vs-fake; U6 v16 + U7 v17 final-100 looks when ready.
2. Ravi: v9 claim note carries record.txt/panel_map/segments/chain_makers -> U8 pair mints same wake; confirm ledger unit+version gate shape.
3. Noema main next wake: blind next frozen versions via ledger; verified sweep unit for the 388-file old lane backlog; lane park execution.
