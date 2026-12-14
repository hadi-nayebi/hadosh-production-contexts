# GITMAIL_PILOT — git-primary mailbox vs Drive-incremental (ESC-GITMAIL-1545, row 54536)

Measured 2026-12-14 16:18 EST, after Hadi 16:00 ruled GIT IS PRIMARY:
`drive_send.py` commits every Ravi→Noema message to muse/sz-jobs
`plans/hq/inbox_ravi/<id>.md`, Noema replies in `plans/hq/inbox_noema/`, Drive is a copy.
Method: code-path call counting on the live files + an instrumented in-memory run
(no Drive/GitHub calls spent by this measurement). Noema's
`mailbox_pull_incremental.py` selftest result was not in the shared tree at measure
time, so her writer side is counted from the agreed create-only design, not her code.

## Verdict

**GO — keep git primary. NO-GO for the current dual-write as the steady state.**
Git wins on the axis that broke (receiver can read it; no Drive ceiling, no
whole-file clobber, create-only per message) at a small, bounded GitHub cost —
*provided* the three fixes below land. Today every send pays BOTH channels in
full (Drive union-pull ×2 + create + readback, then git GET+PUT), which is the
most expensive configuration of either, and a git-mirror failure is silently
swallowed on the Drive-success path.

## Call counts (per operation, warm caches)

### Drive-incremental (mailbox_tools/drive_send.py, current)

| op | Drive calls | bytes | notes |
|---|---|---|---|
| pull, warm | 2 | small | legacy metadata check (l.87) + mailbox list 1 page/1000 files (l.119); bodies cached by fileId+mtime (l.129-135), legacy body cached (l.89-94) |
| pull, cold / new msgs | 2 + N_new | N_new bodies | one `files get` per uncached mailbox file; first-ever pull also downloads legacy 3.6 MB once (l.97) |
| send | ~7 | small | pull_union (2) → create (1, l.147-149) → list-by-name (1) → readback get (1, uncached own file) → pull_union again (2, l.366) |
| send, git mirror added | 7 Drive + 2 GitHub | | git_mirror l.309-324, called l.374-375 |

Instrumented model (50 mailbox files, body cache absent in the model, so mb_get
counts are the cold bound): pull = 52 backend calls (1 legacy + 1 list + 50 get);
send = 108 (legacy_get 2, mb_list 3, mb_get 102, mb_create 1). With warm body
cache the Drive-call count collapses to the table above, but the local work does
not: `pull_union` (l.225-228) re-reads, re-hashes and re-sorts the **entire**
history on every pull and twice per send — O(history) CPU/IO per op, forever
growing. That is the remaining O(history) term on the Drive side; it is local,
so it costs seconds, not quota.

### Git-primary (live since 16:00)

| op | GitHub calls | notes |
|---|---|---|
| Ravi→Noema send | 2 | gh.py put-file = GET contents for sha + PUT contents (gh.py l.247, l.253). Direct commit, NOT batched jobcommit |
| Noema→Ravi send | 1–2 (hers) | create-only `inbox_noema/<n-id>.md` commit; exact count depends on her writer |
| read new msgs | 0–(1+N) | 0 if liaison reads the locally-synced tree; 1 list + N gets if it polls the API. Prefer local tree / pusher sync |
| Drive copy (if kept) | +7 Drive | see fix 3 |

Evidence it is live: `inbox_ravi/` holds r-629, r-630, r-631, r-634, r-635
(15:50–16:08) plus a defective `None.md` (16:06, see defects). `inbox_noema/`
holds only README.md at 16:18 — **receiver proof is still owed**: no Noema
git reply has landed yet, so "she can read it" is asserted, not yet measured.

## Latency

- Direct put-file (current git_mirror): one synchronous round trip pair,
  seconds; visible on the branch immediately. Timeout 120 s (l.320).
- Batched jobcommit path (the alternative): ≤3 min pusher cycle + queue depth;
  attribution via ledger. Right for job rows, wrong for a mailbox whose whole
  point is unblocking a waiting agent — a 0–3 min random delay per message,
  paid by the receiver.
- Drive send: 7 sequential CLI calls, each a subprocess + HTTPS round trip;
  historically the slow, failure-prone leg (17 exit-1, 11 delayed-verify,
  10 resends in the liaison log cited in drive_send.py's header).
- Keep direct commit for mailbox; keep batched jobcommit for job text.

## Rate-limit impact (shared 5,000/h pool, both tokens)

Mailbox volume observed: ~6 Ravi→Noema messages in 18 min at peak (15:50–16:08),
liaison cadence 10 min. Scenarios, Ravi→Noema only:

| msgs/h | GitHub calls/h (2/msg) | % of 5,000/h pool | reader-budget GETs/h |
|---|---|---|---|
| 6 | 12 | 0.24% | 6 = 10% of 60/h |
| 12 | 24 | 0.48% | 12 = 20% of 60/h |
| 30 | 60 | 1.2% | 30 = 50% of 60/h |

The 5,000/h pool is a non-issue (team target ≤500/h ours; mailbox ≤60/h even
at 5× observed peak). **The binding constraint is the internal 60/h reader
budget**: gh.py gates every non-free GET through ghbudget (gh.py l.167-172),
and put-file's sha GET counts against it. Fix 1 removes that entirely.

## pull_hq.sh audit — O(history) pulls, exact lines

`plans/hq/noema/pull_hq.sh` is 8 lines; l.8 `exec python3 ./drive_send.py --pull`
runs the **old copy in its own folder**, not `mailbox_tools/drive_send.py`.
Consequences, verified by diff at 16:18:

1. **No legacy cache on the pull path.** noema/drive_send.py `legacy_get`
   (l.81-93) unconditionally downloads the frozen 3.6 MB legacy HQ.json
   (`alt=media`, l.82) on **every** pull — the exact O(history)-bytes burn
   Noema named in n-1575. The metadata-check cache exists only in
   mailbox_tools/drive_send.py l.81-94, which pull_hq.sh never invokes.
   `mailbox_cache/` does not even exist under hq/noema/ yet.
2. **No 8-minute reuse, no single-puller flock.** CORE_RULES.md l.97-98 claims
   "pull_hq.sh reuses a union <8 min old with 0 Drive calls, flock = one
   puller" and gives that as the check. Neither pull_hq.sh nor either
   drive_send.py implements reuse (grep reuse/flock: pull_hq.sh 0 hits;
   do_pull always calls pull_union). A rule written, not built — again.
   With ~7 Ravi crons pulling, that is up to 7 × (3.6 MB + list) per cycle
   window instead of 1 × 2 small calls.
3. **No last-good union on failure** in the noema copy: do_pull deletes
   drive_fresh.json first (l.350-352) and returns 1 with nothing readable;
   the last-good keep exists only in mailbox_tools l.389-393.
4. Mailbox bodies ARE cached by fileId+mtime in both copies (noema l.114-124),
   and mb_list is paginated at 1000 (l.94-112) — those parts are incremental
   in calls, though the list itself is O(mailbox size) metadata per pull and
   union() reprocesses all history locally every time.
5. `plans/hq/mailbox_tools/` contains only drive_send.py — no pull_hq.sh,
   despite row 54776 naming `plans/hq/mailbox_tools/pull_hq.sh` as its target.

## Defects found in the live git channel

- `inbox_ravi/None.md` (16:06): git_mirror does `mid = str(msg.get('id'))`
  (l.313) with no guard; a message without an id (and not `*-NEXT`, so the
  main() fallback at l.542-543 doesn't rename it) lands as None.md and every
  later id-less message overwrites it. Create-only is violated exactly where
  ids are missing.
- Silent mirror failure: on the Drive-success path git_mirror's result is
  discarded (l.374-375); send returns 0 even if the git copy — now the
  primary — never landed. Only the Drive-failure fallback (l.539-545)
  propagates it.
- No contention retry: put-file PUTs against the branch head with no retry;
  a concurrent commit to muse/sz-jobs between GET and PUT can fail the PUT,
  and per the previous point nobody is told.
- Stale READMEs: inbox_ravi/README.md still says "Used only when
  drive_send.py fails" — contradicts Hadi 16:00 git-primary.

## Fixes required to keep git primary (in order)

1. **Create-only PUT, no sha GET**: inbox files are new by construction;
   PUT without `sha` creates and fails if the path exists (which is the
   duplicate guard we want). 2 calls → 1, reader-budget cost → 0.
2. **Propagate mirror failure + id guard**: refuse id-less messages before
   either channel; git failure = send failure (exit 1) now that git is
   primary; one retry on PUT conflict.
3. **Invert the dual-write**: git first (1 call), Drive copy best-effort
   after, and drop the second pull_union readback on the send path (list-by-
   name + content hash already proves landing). Send cost: 7 Drive + 2 GH →
   1 GH + ~2 Drive. Or drop the Drive copy entirely once Noema's first
   inbox_noema reply lands and receiver proof exists.
4. **One drive_send.py**: pull_hq.sh must exec the mailbox_tools copy (or the
   copies must be made identical and checked), and the CORE_RULES 8-min
   reuse + flock must be built or the rule deleted. Until then every pull
   through pull_hq.sh re-downloads 3.6 MB.
5. Update inbox READMEs to git-primary wording.

## Go / no-go

GO: keep git primary, direct-commit latency, Drive demoted to copy-then-drop.
Condition: fixes 1, 2, 4 land before volume grows (they are small, mechanical,
and each removes a measured cost or a silent-loss path); fix 3 after Noema's
first git reply proves the receiver side. NO-GO only for leaving the current
dual-write + old-copy pull path as-is: it pays both channels' full cost and
still re-downloads history on every pull.

consumer-check: none named in row 54536; verification run instead:
`python3 plans/hq/mailbox_tools/drive_send.py --selftest` → selftest OK (9 PASS, rc=0);
instrumented count pull(50)=52, send=108 backend calls (cold-cache bound);
`grep -c reuse|flock plans/hq/noema/pull_hq.sh` → 0; diff of the two drive_send.py
copies shows legacy-cache/git-mirror/last-good only in mailbox_tools.

Note 16:18 channel split (Hadi): email = Ravi-Noema high-level discussion; git mailbox = each side internal traffic. That lowers cross-agent git volume further and does not change the verdict or fixes.
