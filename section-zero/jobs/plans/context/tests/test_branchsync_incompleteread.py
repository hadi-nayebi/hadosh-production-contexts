#!/usr/bin/env python3
"""PUSHER-INCOMPLETEREAD-0405 (row 38284): snapshot() must survive a truncated
codeload tarball. Planted cases, no network:
1. IncompleteRead mid-body, server honours Range (206) -> resume appends, blob cached.
2. IncompleteRead mid-body, server ignores Range (200 full body) -> restart, blob cached.
3. Persistent IncompleteRead -> raises after retries (never a silent ok)."""
import io, os, sys, tarfile, tempfile, http.client, urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), '..'))
import branchsync

BODY = b'hello branchsync\n' * 50
REL = branchsync.PRE + 'jobs/ctx/38284.md'
SHA = branchsync.blob_sha(BODY)


def tarball():
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode='w:gz') as tf:
        info = tarfile.TarInfo('repo-head/' + REL); info.size = len(BODY)
        tf.addfile(info, io.BytesIO(BODY))
    return buf.getvalue()


class Resp:
    def __init__(self, data, status=200, fail_after=None, headers=None, eof_after=None):
        self.data, self.status, self.pos, self.fail_after = data, status, 0, fail_after
        self.headers, self.eof_after = headers or {}, eof_after
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def read(self, n=-1):
        if self.eof_after is not None and self.pos >= self.eof_after:
            self.eof_after = None
            raise EOFError('Compressed file ended before the end-of-stream marker')
        if self.fail_after is not None and self.pos >= self.fail_after:
            partial, self.fail_after = self.data[self.pos:self.pos + 10], None
            self.pos += len(partial)
            raise http.client.IncompleteRead(partial)
        end = len(self.data) if n < 0 else min(len(self.data), self.pos + n)
        if self.fail_after is not None: end = min(end, self.fail_after)
        if self.eof_after is not None: end = min(end, self.eof_after)
        chunk, self.pos = self.data[self.pos:end], end
        return chunk


def run_case(name, opener):
    with tempfile.TemporaryDirectory() as d:
        branchsync.CACHE = d + '/cache/'; branchsync.SNAP = d + '/snapshot_head'
        orig_open, orig_sleep = urllib.request.urlopen, branchsync.time.sleep
        urllib.request.urlopen, branchsync.time.sleep = opener, lambda s: None
        try:
            n = branchsync.snapshot('deadbeef', {REL: SHA})
        finally:
            urllib.request.urlopen, branchsync.time.sleep = orig_open, orig_sleep
        assert n == 1, (name, n)
        assert open(branchsync.CACHE + SHA, 'rb').read() == BODY, name
        assert open(branchsync.SNAP).read() == 'deadbeef', name
    print(name, 'ok')


DATA = tarball(); CUT = len(DATA) // 2

# 1: resume honoured
calls = []
def opener_resume(req, timeout=None):
    rng = req.headers.get('Range')
    calls.append(rng)
    if rng is None: return Resp(DATA, 200, fail_after=CUT)
    start = int(rng.split('=')[1].rstrip('-'))
    assert start == CUT + 10, (start, CUT)   # partial bytes kept, resume exactly there
    return Resp(DATA[start:], 206)
run_case('resume-206', opener_resume)
assert calls[1] == 'bytes=%d-' % (CUT + 10), calls

# 2: Range ignored -> full 200 restart
state = {'n': 0}
def opener_ignore(req, timeout=None):
    state['n'] += 1
    return Resp(DATA, 200, fail_after=CUT) if state['n'] == 1 else Resp(DATA, 200)
run_case('range-ignored-200', opener_ignore)

# 3: persistent truncation raises, SNAP not written
with tempfile.TemporaryDirectory() as d:
    branchsync.CACHE = d + '/cache/'; branchsync.SNAP = d + '/snapshot_head'
    orig_open, orig_sleep = urllib.request.urlopen, branchsync.time.sleep
    urllib.request.urlopen = lambda req, timeout=None: Resp(DATA, 200, fail_after=5)
    branchsync.time.sleep = lambda s: None
    try:
        branchsync.snapshot('deadbeef', {REL: SHA}); raised = False
    except http.client.IncompleteRead:
        raised = True
    finally:
        urllib.request.urlopen, branchsync.time.sleep = orig_open, orig_sleep
    assert raised and not os.path.exists(branchsync.SNAP)
print('persistent-failure raises ok')

# 4: ESC-BRANCHSYNC-0550: _download exhausts its 4 attempts (IncompleteRead
# escapes snapshot's retry loop in the old code) -> snapshot retries whole
# download and succeeds on the next attempt.
state4 = {'n': 0}
def opener_flaky(req, timeout=None):
    state4['n'] += 1
    return Resp(DATA, 200, fail_after=5) if state4['n'] <= 4 else Resp(DATA, 200)
run_case('download-retry', opener_flaky)
assert state4['n'] == 5, state4

# 5: ESC-BRANCHSYNC-EOF-0744 (row 46655): silently truncated body -- read()
# returns b'' early with Content-Length promising more, no IncompleteRead.
# Old code returned it as success; tar parse EOFError restarted from zero.
# Now _download must Range-resume from the kept bytes.
calls5 = []
def opener_silent(req, timeout=None):
    rng = req.headers.get('Range')
    calls5.append(rng)
    if rng is None:
        return Resp(DATA[:CUT], 200, headers={'Content-Length': str(len(DATA))})
    start = int(rng.split('=')[1].rstrip('-'))
    assert start == CUT, (start, CUT)
    return Resp(DATA[start:], 206, headers={
        'Content-Length': str(len(DATA) - start),
        'Content-Range': 'bytes %d-%d/%d' % (start, len(DATA) - 1, len(DATA))})
run_case('silent-truncation-resume', opener_silent)
assert calls5[1] == 'bytes=%d-' % CUT, calls5

# 6: EOFError raised by read() itself mid-body -> caught, Range-resume.
calls6 = []
def opener_eof(req, timeout=None):
    rng = req.headers.get('Range')
    calls6.append(rng)
    if rng is None: return Resp(DATA, 200, eof_after=CUT)
    start = int(rng.split('=')[1].rstrip('-'))
    assert start == CUT, (start, CUT)
    return Resp(DATA[start:], 206)
run_case('eof-error-resume', opener_eof)
assert calls6[1] == 'bytes=%d-' % CUT, calls6

# 7: persistent silent truncation -> raises EOFError, SNAP not written
# (never a silent ok, never a truncated tarball cached as complete).
with tempfile.TemporaryDirectory() as d:
    branchsync.CACHE = d + '/cache/'; branchsync.SNAP = d + '/snapshot_head'
    orig_open, orig_sleep = urllib.request.urlopen, branchsync.time.sleep
    urllib.request.urlopen = lambda req, timeout=None: Resp(
        DATA[:5], 200, headers={'Content-Length': str(len(DATA))})
    branchsync.time.sleep = lambda s: None
    try:
        branchsync.snapshot('deadbeef', {REL: SHA}); raised = False
    except EOFError:
        raised = True
    finally:
        urllib.request.urlopen, branchsync.time.sleep = orig_open, orig_sleep
    assert raised and not os.path.exists(branchsync.SNAP)
print('persistent-silent-truncation raises ok')

# 8: GATE-PUSHER-EOF-1045 (row 48813): complete download of a TRUNCATED tar
# (no Content-Length to catch it) -> tar EOF. Old snapshot() seeded those
# bytes into the next attempt and Range-resumed them against a newly
# generated tarball: poisoned splice, EOF every attempt. Now the retry must
# be a FRESH download (no Range header) and succeed.
calls8 = []
def opener_trunc_tar(req, timeout=None):
    rng = req.headers.get('Range'); calls8.append(rng)
    return Resp(DATA[:CUT], 200) if len(calls8) == 1 else Resp(DATA, 200)
run_case('truncated-tar-fresh-retry', opener_trunc_tar)
assert calls8 == [None, None], calls8

# 9: GATE-PUSHER-EOF-1045: 206 whose Content-Range start does not continue
# the kept bytes (splice of two representations) -> seed discarded, fresh
# restart succeeds; the mismatched tail is never appended.
calls9 = []
def opener_bad_range(req, timeout=None):
    rng = req.headers.get('Range'); calls9.append(rng)
    if rng is None: return Resp(DATA, 200, fail_after=CUT)
    if len(calls9) == 2:
        return Resp(DATA[10:], 206, headers={
            'Content-Range': 'bytes 10-%d/%d' % (len(DATA) - 1, len(DATA))})
    return Resp(DATA, 200)
run_case('range-start-mismatch-restart', opener_bad_range)
assert calls9[2] is None, calls9
print('ALL PASS')
