# REV-U4-C2-PROMOTE-REDO — independent review evidence (Dec 26 2026 ~18:12 EST)

Route: real CLI `prep_c2.py --promote/--verify-only` on temp copies only
(rev_plants.py, rev-plants.log, cpulock); live spec read-only verify only.
Builder plants rerun 10/10. Independent plants 23/23 OK:
good promote (backup live-spec-before-promote holds pre-promote value,
spec-c2-promoted holds copy, SHA256SUMS 6/6 sha256sum -c OK, JSON copied,
non-JSON untouched, identity diff 0, verify-only 0); refuse by name with
live untouched and no backup created: drifted live value, new live file,
drifted copy, deleted copy file, existing backup, missing/malformed/
list/empty-hash/stale prep-state, non-JSON diff (notes.tsv), backup inside
live, missing --backup, unknown --force (rc2). Verify-allow abuse refused:
unallowed diff, wildcard a.json:*, parent path a.json:deep, stale allow;
exact allow passes 1/1.
Retroactive backup: SHA256SUMS 48/48 OK; live-spec 23 + spec-c2 23 files;
backup live-spec vs backup spec-c2 identity diff exactly the 4 named
DECISIONS-APPLIED bookkeeping paths, unallowed 0, 19 JSON judged; current
live vs spec-c2 same 4/0 read-only; backup spec-c2 == current spec-c2;
backup live-spec vs current live differs only by __pycache__ in live.
NOTE.md honest: live-spec post-promote, pre-promote NOT recoverable.
README promote steps exact/sufficient: unconditional prep rerun (prep-state
deleted at prep start, written only on census PASS; none exists now, so a
promote today refuses), dated --backup (1750 dir exists, named in README),
backup-first+hash-verify, drift refuse by file, identity verify 0, explicit
verify-only, live dry runs both ranges, bookkeeping allows exact names.
Archive (dropped): duplicate --allow counts allowed bookkeeping 2 for 1 diff
(prose count, no consumer); verify-only malformed JSON exits 1 with
JSONDecodeError traceback, not a named refusal (fails closed);
extra live-only JSON under a hand-made prep-state writes JSON then fails
identity naming restore-from-backup (unreachable from prep PASS: copy built
from live, same file set, drift hashes refuse any later change).
Verdict: right way. Prior must-fix (no backup / conditional drift /
dryrun-only verify) closed structurally.
