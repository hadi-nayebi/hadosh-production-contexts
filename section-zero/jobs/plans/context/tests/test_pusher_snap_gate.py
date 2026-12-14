#!/usr/bin/env python3
"""GATE-PUSHER-EOF-1045 (row 48813): pusher.snap_pull planted cases, no network.
1. Good snapshot passes first try, no sleep.
2. Truncated snapshot (EOFError) then good -> one backoff retry, passes.
3. Persistent EOFError -> Stop REFUSED after attempts (cycle refused, entries
   back in queue) -- never a silent 'fail' note with pulled-0 push."""
import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), '..'))
import pusher


class FakeSync:
    def __init__(self, outcomes): self.outcomes, self.calls = list(outcomes), 0
    def snapshot(self, head, rem):
        self.calls += 1
        out = self.outcomes.pop(0)
        if isinstance(out, Exception): raise out
        return out


sleeps = []
good = FakeSync([7])
assert pusher.snap_pull(good, 'head', {}, sleep=sleeps.append) == 7
assert good.calls == 1 and sleeps == []
print('good-snapshot ok')

sleeps = []
flaky = FakeSync([EOFError('Compressed file ended before the end-of-stream marker'), 3])
assert pusher.snap_pull(flaky, 'head', {}, sleep=sleeps.append) == 3
assert flaky.calls == 2 and sleeps == [2], (flaky.calls, sleeps)
print('truncated-then-good retry ok')

sleeps = []
bad = FakeSync([EOFError('truncated'), EOFError('truncated again')])
try:
    pusher.snap_pull(bad, 'head', {}, sleep=sleeps.append); raised = None
except pusher.Stop as ex:
    raised = str(ex)
assert raised and 'REFUSED' in raised and 'never push on unpulled tree' in raised, raised
assert bad.calls == 2 and sleeps == [2], (bad.calls, sleeps)
print('persistent-truncation refused ok:', raised[:110])
print('ALL PASS')
