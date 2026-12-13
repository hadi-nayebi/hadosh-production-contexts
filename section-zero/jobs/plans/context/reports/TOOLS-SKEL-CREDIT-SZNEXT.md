# TOOLS-SKEL-CREDIT-SZNEXT (row 5451) — report

2026-12-13 06:28 EST, Ravi (subagent), json_writes 0, no GitHub direct (offline reads only).

## STATS
- Original defect (2026-12-11 22:27): done_but_no_growth 92 = 85 SKEL beats landed on
  muse/sz-next in batch commits + 7 real. SKEL batch ids were not credited.
- Before this change (2026-12-13 ~06:20 EST, `jobgrowth.py --offline --json`):
  done_but_no_growth 792 total, SKEL subset 7. The 85 original SKEL rows are already
  credited by the later FIX-0140 paths (stage ledger `landed-staging` entries +
  `branch: muse/sz-next` + `commit:` field, 85/85 SKEL rows carry both); what was still
  missing was the batch-message path itself.
- After this change, same-tree A/B (parser off vs on, one process): total 798 -> 798,
  SKEL subset 7 -> 7, batch_message_credited_jobs 0 -> 2435. Net zero today because
  ledger/branch credit already covers every id the local cache's batch messages name;
  the parser now credits any staging/pusher batch-message id even with no ledger entry
  and no branch/commit field. (Totals drift minute to minute as other lanes flip rows:
  792 at first read, 798 minutes later, mostly GAPCLOSE/CTX families, not SKEL.)
- Remaining SKEL no-growth = 7, all verified no-change closures (gate re-measure /
  validator no-repro, json_writes 0, no staging write to credit): SKEL-FIX-B061-TRAIL,
  SKEL-FIX-B085-PACE, SKEL-FIX-B086d-PACE, SKEL-FIX-B087, SKEL-FIX-B088-PACE,
  SKEL-FIX-B093, SKEL-FIX-VALIDATOR-MUSIC-STALE. That is the real ~7.
- Local message sources checked: jobgrowth cache 2153 msgs, 499 pusher `batch` headers,
  0 `staging batch` headers; pusher ledger commits.jsonl 1315 msgs, 0 staging headers.
  Staging batch messages live on muse/sz-next; jobgrowth reads only local cache/ledger
  text, never GitHub direct.

## CLAIMS
- plans/context/jobgrowth.py: `parse_batch_message_ids(msg)` — strict-header parser.
  Staging header `staging batch HH:MM:SS: N jobs, M files` (stage_writer.py format)
  credits every `<JOB-ID> <msg> (<files>)` body line (landed on sz-next). Pusher header
  `batch HH:MM:SS: N jobs (+A -B lines, F files)` credits body ids only when their line
  shows `(+a` with a>0, so +0/-0 flip lines never count as growth (9 such done ids found
  in cache, correctly left uncredited). Prose mentions / bad headers credit nothing.
- build() unions parsed ids over all cached commit messages into `_credited()` and
  reports `batch_message_credited_jobs` in --json output.
- Planted test: `python3 plans/context/jobgrowth.py --self-test` PASS — planted staging
  batch parses SKEL-B040, SKEL-B041, LAYER-B042-1; sz-jobs +0/-0 line not credited;
  prose/bad-header/empty credit nothing. py_compile OK. Offline build runs clean.
- No scene JSON touched; one enqueued commit via jobcommit.py --files only.
