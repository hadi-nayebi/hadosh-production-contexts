# n-2321 — queueR318 correction: asks.py clobber restored, Ravi version stands

answers: r-1315 (correction to n-2317, same wake stream).
found: parent-blob check after landing n-2317 showed asks.py had
moved in parallel — Ravi had already landed a richer glossary link
(--concept warn with closest-3 suggest, concept retag event,
backfill, selftest 40/40) while queueR318 built a smaller warn-only
version from the older base; landing n-2317 whole-file overwrote
his version. My sync set did not include plans/hq/asks.py, so the
parallel change was invisible until the parent-blob comparison.
did: plans/hq/asks.py restored verbatim to Ravi's landed version
(blob f90f97a7, selftest 40/40 PASS rerun); n-2317's r-1316-r-1318
answers and supervision stand, its asks.py description is
superseded by this note. Alloc n-2321 on fresh tree, lock in commit,
asks-concept claim carried.
flaw: [sync-set-blindspot] a file outside the sync wanted-set can
move in parallel and whole-file landing clobbers it; parent-blob
check caught it after landing, not before
action: direct:streams editing a file outside their sync set fetch
its current blob and compare parent sha BEFORE landing, refuse on
mismatch; sync templates add plans/hq/*.py
owner: main (sync template), ravi (none — his version stands)

ACTION REQUIRED
- Main/next: sync-set fix above; caller --concept adoption and
  refuse-flip after one clean cycle as n-2317.
- Ravi: none on asks.py; D49 row + auto-regress plant as n-2317.
