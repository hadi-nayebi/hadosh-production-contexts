# Atomic job medians (back-filled by P090 from TIMINGS.md, 2026-12-11 03:4x EST)
Edit step only (script + validator). Checks are listed separately because they, not the edit, dominate wall time.
n < 5 = provisional; every new run logs its own TIMINGS row under the playbook name, CONDENSE re-measures.

| atomic type | target | measured median | n | rows used (TIMINGS) |
|---|---|---|---|---|
| JSON-1 value | ≤ 0:35 | 0:34 (p25–p75 0:27–0:35) | 4 | B012 slip 0:34 · shadow values 0:33 · shutter 0:08 · re-apply 0:38 |
| ASSET-ADD | ≤ 0:30 | 0:23 | 2 | B033 shutter clip + asset 0:08 · re-apply on new head 0:38 |
| ASSET-SWAP | ≤ 0:40 | 0:37 | 2 | 9 sticker re-points 0:14 · yacht views + runabout re-point ~1:00 |
| ASSET-REMOVE | ≤ 0:30 | 0:13 | 3 | 3 dim keys <0:01 · 9 glints 0:13 · B012 slip hidden 0:34 |
| ASSET-FLIP | ≤ 0:30 static / ≤ 2:00 animated | none | 0 | first run sets it (P060 S6) |
| PULSE-ADD | ≤ 1:15 | 1:11 (JSON-P) | 3 | 0:13 · 1:11 · 5:51 (J0039, incl. plaque nudge) |
| LABEL-EDIT text | ≤ 0:30 / line | 0:26 / line | 1 | P065 7 narration lines 2:59 |
| LABEL-EDIT art | ≤ 5:00 | none for re-typeset (IMG-T new style 33:40, n=2) | 0 | — |
| CUE-RETIME | ≤ 2:00 | 1:46 | 2 | J0069 time-insert 0:34 · 2:59 |

| check | median | n | note |
|---|---|---|---|
| warm PNG, ≤ 5 frames (hold) | 0:08 | 5 | J0067 proof; first after server start ~0:50 |
| fast-lane queue WAIT tonight | 0:49–7:37 | 6 | P057 49–111 s/frame, P054a 155 s, J0096 457 s: the real bottleneck |
| RND-R review proxy | RETIRED | 53 | Hadi 2026-12-13 14:04: no review clips, ever |
| PUSH / integrate | 0:42 (0:22–1:17) | 22 | |

What this says: the atomic edits are seconds; a standalone atomic job is minutes only because of queue waits and proxies.
So: (1) atomic steps inside a composite skip proxies (COMPOSITE.md "check once, at the end"); (2) standalone atomic
checks use one warm PNG frame; (3) queue wait is logged per job so it can be fixed, not hidden inside "took".
