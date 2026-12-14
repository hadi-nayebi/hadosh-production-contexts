# GATE-BINARY-QUEUE-0643 — jobcommit refuses binary --files at enqueue (row 46020)

Producer report, 2026-12-14 08:01 EST, Learning lane worker. Context only, json_writes=0, zero GitHub calls.

## What changed
- plans/context/jobcommit.py only (pusher.py untouched): new binary_offenders()/refuse_binary() — any --files entry whose bytes are non-UTF8 or contain a NUL byte refuses with exit 29, naming the pusher non-UTF8 skip (pusher.py data.decode() except UnicodeDecodeError: continue) and the Drive/shared-pack route for binary evidence. Directories expand the way gitq.enqueue expands them (.pyc excluded there). Gate runs right after arg parse (before claim/normalize/held-locally; --job-only drops --files so it is exempt) and again on the whole commit set at enqueue, so a binary held in <row>.files from before this gate also refuses.
- Planted tests: test_binary_queue_gate() (binary png refused, UTF-8 text passes, directory holding a png refused, main() wiring exit 29 for png / gate-pass for text) behind new --test (self-contained planted tests: binary + body-future-stamp + esc-claim) and --test-binary-queue. --test-atom-src-cite stays separate because it reads live beat files; it currently FAILS on stale fixtures vs current B047/B048 lines, pre-existing and unrelated to this row.

## CHECK results
- python3 plans/context/jobcommit.py --test -> exit 0:
  - planted binary png: REFUSED [(planted.png, 'non-UTF8 at byte 0')]
  - planted text md: PASS []
  - planted dir holding png: REFUSED
  - planted binary png via main --files: exit 29 (want 29), refusal names pusher non-UTF8 skip
  - planted text md via main --files: exit 1 (no such job; binary gate passed)
  - BINARY-QUEUE-GATE-TEST PASS / BODY-FUTURE-STAMP-TEST PASS / ESC-CLAIM-GATE PASS / jobcommit --test PASS
- pusher.py has no --test flag (running it would start a push cycle, so it was not run); its planted test is --selftest-noema-pull: NOEMA-PULL-SELFTEST PASS checks=14/14, exit 0.
- consumer-check: python3 plans/context/jobcommit.py --test
  jobcommit --test PASS

## STATS
STATS new_items=1 sourced_items=1 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=yes

## CLAIMS
1. Binary/non-UTF8 --files entries refuse at enqueue with exit 29 naming the pusher non-UTF8 skip, text files pass: src plans/context/jobcommit.py binary_offenders/refuse_binary/test_binary_queue_gate, --test output above 2026-12-14.
2. pusher.py silently skips non-UTF8 files at push, which is the defect this gate closes at enqueue: src plans/context/pusher.py decode/continue sites named in row 46020.
3. pusher planted selftest passes and pusher has no --test flag: src plans/context/pusher.py --selftest-noema-pull run 2026-12-14, checks=14/14.
