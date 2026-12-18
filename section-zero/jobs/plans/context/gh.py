#!/usr/bin/env python3
"""Minimal GitHub REST helper using the stored custom.github-pat token.
Usage:
  gh.py GET <path>                      e.g. /user, /repos/o/r/branches/b
  gh.py PUT|POST|PATCH|DELETE <path> <json-file-or-'-'>
  gh.py put-file <owner/repo> <branch> <repo_path> <local_file> <message> [--author-name N] [--author-email E]
        (text or binary; author/committer default "Muse (Ravi)" <ravi@muse.section-zero>, never the
         token owner - without this GitHub credits the commit to Hadi)
  gh.py get-file <owner/repo> <branch> <repo_path> <local_out>
        (>512k fetched via the blob API by sha, never contents/GraphQL text;
         byte length asserted == size and blob sha asserted, else refused
         and nothing written -- A-973, Noema n-2944)

Full output (TOOLS-GH-FULL-2257): the generic path prints at most 20000 chars by
default, which makes large responses (e.g. compare) unparseable JSON. Opt out with
  gh.py --full GET <path>               print the whole {"status","body"} JSON, no truncation
  gh.py --out <file> GET <path>         write the whole JSON to <file>, print
                                        {"status": st, "out": <file>, "bytes": n}
  GH_FULL_OUTPUT=1 gh.py GET <path>     env equivalent of --full
  GH_OUTPUT_FILE=<file> gh.py GET ...   env equivalent of --out
(--full/--out are also accepted after the path: gh.py GET <path> --full)
"""
import base64, json, os, sys, time, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response

HOSTS = ["api.github.com", "uploads.github.com"]
DEFAULT_AUTHOR = ("Muse (Ravi)", "ravi@muse.section-zero")

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a):
        raise RuntimeError("redirect refused, verify the endpoint")

CALLERS_LOG = os.path.expanduser("~/workspace/goals/section-zero-polish-through-language-space/hidden_files/gitq/CALLERS.log")

def _log(method, path, status, remaining):
    """GITQ-1837: one line per API call so we can see who spends the 5,000/hr quota."""
    try:
        caller = os.environ.get("GH_CALLER") or os.path.basename(sys.argv[0] or "?")
        os.makedirs(os.path.dirname(CALLERS_LOG), exist_ok=True)
        with open(CALLERS_LOG, "a") as f:
            # SWEEP-0135-D: always America/New_York. time.strftime used the process TZ, so callers without
            # TZ set (the VM is UTC) logged UTC and others EST in the same file (1,688 UTC-stamped lines
            # 20:39-00:37 EST mixed in), which made every per-window caller count false.
            import datetime as _dt
            from zoneinfo import ZoneInfo as _Z
            ts = _dt.datetime.now(_Z("America/New_York")).strftime('%Y-%m-%dT%H:%M:%S')
            f.write(f"{ts}\t{caller}\t{method}\t{path.split('?')[0][:120]}\t{status}\t{remaining}\n")
    except Exception:
        pass

import re as _re

# ESC-GH-STAMP-GATE-0310 (row 35201, n-1194): future-stamp gate at the shared
# commit helper, mirroring jobcommit.py future_updated_gate/future_body_stamp.
# Direct-token commits (contents PUT, GraphQL createCommitOnBranch, tree
# items with inline content) bypassed jobcommit, so 9 future stamps landed
# 02:00-03:00 despite its gate. Any non-GET payload carrying a future
# front-matter updated stamp (>2 min ahead of America/New_York now) or a
# future done/done-partial/done-unreviewed body stamp (>5 min ahead) is
# REFUSED here, before any GitHub call. Payload texts are scanned raw and,
# for base64 content/contents fields, decoded. Selftest (no network):
#   gh.py selftest-future-stamp
def _future_stamp_offenders(text, now=None):
    import datetime as _dt
    from zoneinfo import ZoneInfo as _ZI
    now = now or _dt.datetime.now(_ZI("America/New_York")).replace(tzinfo=None)
    out = []
    for m in _re.finditer(r'^updated:\s*"?(\d{4}-\d{2}-\d{2} \d{2}:\d{2})', text, _re.M):
        try: stamp = _dt.datetime.strptime(m.group(1), '%Y-%m-%d %H:%M')
        except ValueError: continue
        if (stamp - now).total_seconds() > 120:
            out.append('updated "' + m.group(1) + '"')
    # PUSHER-STAMP-ISOLATE-0426: a dateless body stamp belongs to the file's
    # own id family and date. jobs/ctx/11652.md (id TLDR-0416, updated
    # 2026-12-13) carries 'done 04:48 TLDR-0416'; read as today it refused
    # every pusher batch 04:16-04:30 on 2026-12-16. Only refuse when the
    # stamp id is the same family as the file id (TLDR- vs TLDR-B/TLDR-P vs
    # MAIN/LIAISON) AND the file's updated date is today (or absent).
    fm_id = _re.search(r'^id:\s*(\S+)', text, _re.M)
    fm_upd = _re.search(r'^updated:\s*"?(\d{4}-\d{2}-\d{2})', text, _re.M)
    def _fam(i):
        return _re.sub(r'\d+[a-z]?$', '', i or '')
    for ln in text.splitlines():
        m = _re.match(r'\s*done(?:-partial|-unreviewed)?\s+(\d{2}):(\d{2})\b\s*(\S+)?', ln)
        if m:
            if fm_id and m.group(3) and _fam(m.group(3)) != _fam(fm_id.group(1)):
                continue
            if fm_upd and fm_upd.group(1) != now.strftime('%Y-%m-%d'):
                continue
            t = now.replace(hour=int(m.group(1)), minute=int(m.group(2)), second=0, microsecond=0)
            if (t - now).total_seconds() > 300:
                out.append('body stamp "' + ln.strip()[:60] + '"')
    return out

def _payload_texts(body, key=None):
    if isinstance(body, dict):
        for k, v in body.items():
            yield from _payload_texts(v, k)
    elif isinstance(body, (list, tuple)):
        for v in body:
            yield from _payload_texts(v, key)
    elif isinstance(body, str):
        yield body
        if key in ("content", "contents") and len(body) >= 8:
            try:
                yield base64.b64decode(body, validate=True).decode("utf-8", "ignore")
            except Exception:
                pass

def future_stamp_gate(body, now=None):
    """Return the first future-stamp offender in a commit payload, or None."""
    if body is None: return None
    for text in _payload_texts(body):
        bad = _future_stamp_offenders(text, now=now)
        if bad: return bad[0]
    return None

def _pin_selftest_caller():
    """47437-R filename partial (n-1427/r-550, learn0947-1214): selftests stub
    transport, so their verdict must not depend on argv0 -- copied as
    verify_gh.py, FIX-2235 build-worker gate refused the pass cases.
    Pin GH_CALLER for the stubbed calls; returns previous value to restore."""
    prev = os.environ.get("GH_CALLER")
    os.environ["GH_CALLER"] = "selftest"
    return prev
def _restore_caller(prev):
    if prev is None: os.environ.pop("GH_CALLER", None)
    else: os.environ["GH_CALLER"] = prev

def _selftest_future_stamp():
    """Planted refuse/pass test. Stubs _raw_call/_log: zero GitHub calls."""
    import datetime as _dt
    from zoneinfo import ZoneInfo as _ZI
    now = _dt.datetime.now(_ZI("America/New_York")).replace(tzinfo=None)
    fut = (now + _dt.timedelta(minutes=60)).strftime('%Y-%m-%d %H:%M')
    fut_hm = (now + _dt.timedelta(minutes=60)).strftime('%H:%M')
    clean = '---\nstatus: done-unreviewed\nupdated: "' + now.strftime('%Y-%m-%d %H:%M') + ' EST"\n---\ndone-unreviewed ' + now.strftime('%H:%M') + '\n'
    planted_upd = '---\nstatus: claimed\nupdated: "' + fut + ' EST"\n---\nbody\n'
    planted_body = '---\nstatus: done-unreviewed\n---\ndone-unreviewed ' + fut_hm + '\n'
    cases = [
        ("planted updated, contents PUT (base64)", "PUT", "/repos/o/r/contents/plans/jobs/ctx/1.md",
         {"message": "x", "content": base64.b64encode(planted_upd.encode()).decode()}, 423),
        ("planted body stamp, GraphQL variables (base64)", "POST", "/graphql",
         {"query": "mutation{createCommitOnBranch}", "variables": {"input": {"fileChanges":
          {"additions": [{"path": "plans/jobs/ctx/1.md",
                          "contents": base64.b64encode(planted_body.encode()).decode()}]}}}}, 423),
        ("planted updated, tree item inline content", "POST", "/repos/o/r/git/trees",
         {"tree": [{"path": "plans/jobs/ctx/1.md", "content": planted_upd}]}, 423),
        ("clean payload passes to transport stub", "PUT", "/repos/o/r/contents/plans/jobs/ctx/1.md",
         {"message": "x", "content": base64.b64encode(clean.encode()).decode()}, 200),
        # PUSHER-STAMP-ISOLATE-0426 replay: TLDR-0416b queue entry, old row
        # 11652 (updated 3 days ago) with dateless future-looking body stamp
        # must PASS; same stamp dated today must still REFUSE; a stamp from
        # another id family quoted in the file must PASS.
        ("replay TLDR-0416b old-date row passes", "POST", "/repos/o/r/git/trees",
         {"tree": [{"path": "plans/jobs/ctx/11652.md", "content":
           '---\nid: TLDR-0416\nupdated: "' + (now - _dt.timedelta(days=3)).strftime('%Y-%m-%d') + ' ' + fut_hm + '"\n---\ndone ' + fut_hm + ' TLDR-0416\n'}]}, 200),
        ("same-day future body stamp still refused", "POST", "/repos/o/r/git/trees",
         {"tree": [{"path": "plans/jobs/ctx/11652.md", "content":
           '---\nid: TLDR-0416\nupdated: "' + now.strftime('%Y-%m-%d %H:%M') + '"\n---\ndone ' + fut_hm + ' TLDR-0416\n'}]}, 423),
        ("other-family stamp quoted passes", "POST", "/repos/o/r/git/trees",
         {"tree": [{"path": "plans/jobs/ctx/2.md", "content":
           '---\nid: MAIN-0426\nupdated: "' + now.strftime('%Y-%m-%d %H:%M') + '"\n---\ndone ' + fut_hm + ' TLDR-0416\n'}]}, 200),
    ]
    global _raw_call, _log
    real_raw, real_log = _raw_call, _log
    _raw_call = lambda method, path, body=None: (200, {"stub": True})
    _log = lambda *a: None
    _prev_caller = _pin_selftest_caller()
    ok = True
    try:
        for name, method, path, body, want in cases:
            st, res = call(method, path, body)
            verdict = "PASS" if st == want else "FAIL"
            ok = ok and st == want
            print(f"selftest-future-stamp: {verdict} {name}: status={st} want={want} "
                  f"msg={str(res.get('message', res))[:110]}")
    finally:
        _raw_call, _log = real_raw, real_log
        _restore_caller(_prev_caller)
    print("selftest-future-stamp: " + ("ALL PASS (0 GitHub calls; transport stubbed)" if ok else "FAILURES"))
    return 0 if ok else 1


# GATE-REVIEW-CLAIM-ENFORCE-0843 redo (row 47437-R, r-546 eff-no 09:20,
# learn0927-1214): lane_queue flip-check was a voluntary CLI with no caller
# in any flip path, so a direct-token flip under a live other review claim
# was still not refused (43531 case). jobcommit.py already refuses such
# flips (review_claim_flip_gate, row 46194), but direct-token commits
# bypass jobcommit -- exactly the hole ESC-GH-STAMP-GATE-0310 closed for
# future stamps above. Same wiring here: call() scans every non-GET
# payload (raw + base64 content/contents) for a ctx-row front matter with
# status: done while review_claimed_by is live (<=40m) and the flipper
# identity (fm reviewed_by/reviewer) does not match the claim on
# lane-alias tokens; refused 423 before any GitHub call. Own-claim,
# expired/unparseable-claim and done-unreviewed producer flips pass,
# mirroring jobcommit. Selftest (no network):
#   gh.py selftest-review-claim-flip
_REVIEW_CLAIM_ALIASES = [
    {'learning', 'learn'}, {'reviews', 'review', 'rev'}, {'context', 'ctx'},
    {'teamwork'}, {'dispatcher', 'disp'}, {'dashboard', 'dash'}, {'manifesto'},
    {'execute', 'exec'}, {'forward', 'fwd'}, {'main'},
]
def _fmval(text, key):
    m = _re.search(r'(?m)^' + key + r':\s*"?([^"\n]*)"?\s*$', text)
    return m.group(1).strip() if m else ''
def _identity_tokens(s):
    return set(_re.findall(r'[a-z]+', (s or '').lower())) - {'ravi', 'noema'}
def _expand_aliases(tokens):
    out = set(tokens)
    for group in _REVIEW_CLAIM_ALIASES:
        if tokens & group: out |= group
    return out
def _review_claim_flip_offender(text, now=None):
    import datetime as _dt
    from zoneinfo import ZoneInfo as _ZI
    if _fmval(text, 'status') != 'done': return None
    claim_by = _fmval(text, 'review_claimed_by')
    if not claim_by: return None
    m = _re.search(r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2})', _fmval(text, 'review_claimed_at'))
    if not m: return None
    now = now or _dt.datetime.now(_ZI("America/New_York")).replace(tzinfo=None)
    try: at = _dt.datetime.strptime(m.group(1), '%Y-%m-%d %H:%M')
    except ValueError: return None
    if (now - at).total_seconds() > 40 * 60: return None
    flipper = _fmval(text, 'reviewed_by') or _fmval(text, 'reviewer')
    if _expand_aliases(_identity_tokens(claim_by)) & _expand_aliases(_identity_tokens(flipper)):
        return None
    rid = _fmval(text, 'id') or _fmval(text, 'row') or '?'
    return (f"{rid} status done flip under live review claim by {claim_by} "
            f"at {m.group(1)} EST (<=40m), flipper {flipper or '?'} does not match")
def review_claim_flip_gate(body, now=None):
    """Return the first live-other-claim flip offender in a payload, or None."""
    if body is None: return None
    for text in _payload_texts(body):
        bad = _review_claim_flip_offender(text, now=now)
        if bad: return bad
    return None
def _selftest_review_claim_flip():
    """Planted refuse/pass test. Stubs _raw_call/_log: zero GitHub calls."""
    import datetime as _dt
    from zoneinfo import ZoneInfo as _ZI
    now = _dt.datetime.now(_ZI("America/New_York")).replace(tzinfo=None)
    live = (now - _dt.timedelta(minutes=1)).strftime('%Y-%m-%d %H:%M')
    old = (now - _dt.timedelta(minutes=41)).strftime('%Y-%m-%d %H:%M')
    def row(status, claim, at, flipper):
        return ('---\nid: PLANTED-43531\nrow: 43531\nstatus: ' + status +
                '\nreview_claimed_by: "' + claim + '"\nreview_claimed_at: "' + at +
                ' EST"\nreviewed_by: ' + flipper + '\n---\nbody\n')
    cases = [
        ("planted other-claim flip, GraphQL base64 (43531)", "POST", "/graphql",
         {"query": "mutation{createCommitOnBranch}", "variables": {"input": {"fileChanges":
          {"additions": [{"path": "plans/jobs/ctx/43531.md",
                          "contents": base64.b64encode(row('done','reviews',live,'dashboard').encode()).decode()}]}}}}, 423),
        ("planted other-claim flip, contents PUT base64", "PUT", "/repos/o/r/contents/plans/jobs/ctx/43531.md",
         {"message": "x", "content": base64.b64encode(row('done','reviews',live,'noema-execute').encode()).decode()}, 423),
        ("own-claim flip passes", "PUT", "/repos/o/r/contents/plans/jobs/ctx/43531.md",
         {"message": "x", "content": base64.b64encode(row('done','reviews',live,'noema-reviews').encode()).decode()}, 200),
        ("expired claim flip passes", "PUT", "/repos/o/r/contents/plans/jobs/ctx/43531.md",
         {"message": "x", "content": base64.b64encode(row('done','reviews',old,'dashboard').encode()).decode()}, 200),
        ("producer done-unreviewed under live claim passes", "PUT", "/repos/o/r/contents/plans/jobs/ctx/43531.md",
         {"message": "x", "content": base64.b64encode(row('done-unreviewed','reviews',live,'learning').encode()).decode()}, 200),
    ]
    global _raw_call, _log
    real_raw, real_log = _raw_call, _log
    _raw_call = lambda method, path, body=None: (200, {"stub": True})
    _log = lambda *a: None
    _prev_caller = _pin_selftest_caller()
    ok = True
    try:
        for name, method, path, body, want in cases:
            st, res = call(method, path, body)
            verdict = "PASS" if st == want else "FAIL"
            ok = ok and st == want
            print(f"selftest-review-claim-flip: {verdict} {name}: status={st} want={want} "
                  f"msg={str(res.get('message', res))[:110]}")
    finally:
        _raw_call, _log = real_raw, real_log
        _restore_caller(_prev_caller)
    print("selftest-review-claim-flip: " + ("ALL PASS (0 GitHub calls; transport stubbed)" if ok else "FAILURES"))
    return 0 if ok else 1

# FIX-2235 (Hadi 22:34): build workers never write to GitHub; readers share a 60/h budget.
_BUILD = _re.compile(r'^(SKEL|EXEC|ATOM|ALT|TX|LAYER|PLAN|VERIFY|REVIEW|CTX|RECIPE|OBSERVE)', _re.I)
_FREE = {"pusher", "stage-writer"}

# GATE-GH-WAKECAP-0527 (watchdog n-1264 / Main n-1266, dl05:45): GH cap breach
# repeated same hour (Main n-1260 GH6/5, Execute n-1263 GH6/5) = prior fix
# failed. Mechanical gate: when GH_WAKE_COUNTER points at the wake's counter
# file, call() hard-refuses (423, before transport) once the counter reaches
# GH_WAKE_CAP (default 5); otherwise it increments the counter itself, so
# callers must NOT also increment. Reserve the last slot for postgrep: a
# mid-wake Ravi arrival queues to the next wake instead of spending past cap.
# No env = no gate (Ravi/dispatcher paths unchanged).
def wake_cap_gate(counter_path=None, cap=None):
    path = counter_path or os.environ.get("GH_WAKE_COUNTER")
    if not path:
        return None
    cap = int(cap or os.environ.get("GH_WAKE_CAP", "5"))
    try:
        n = int(open(path).read().strip() or 0)
    except Exception:
        n = 0
    if n >= cap:
        return (f"GATE-GH-WAKECAP-0527: REFUSED call {n+1} - wake cap {cap} reached "
                f"(counter {path}={n}); reserve slot is postgrep, queue new work to next wake")
    with open(path, "w") as f:
        f.write(str(n + 1))
    return None

def _selftest_wake_cap():
    """Planted refuse/pass test. Stubs _raw_call/_log: zero GitHub calls."""
    import tempfile
    global _raw_call, _log
    real_raw, real_log = _raw_call, _log
    _raw_call = lambda method, path, body=None: (200, {"stub": True})
    _log = lambda *a: None
    _prev_caller = _pin_selftest_caller()
    ok = True
    try:
        with tempfile.TemporaryDirectory() as td:
            counter = os.path.join(td, "gh_calls.txt")
            os.environ["GH_WAKE_COUNTER"] = counter
            os.environ["GH_WAKE_CAP"] = "5"
            open(counter, "w").write("5")
            st, res = call("GET", "/rate_limit")
            c1 = st == 423 and "WAKECAP" in str(res.get("message", ""))
            print(f"selftest-wake-cap: {'PASS' if c1 else 'FAIL'} planted call6 refused status={st}")
            open(counter, "w").write("4")
            st, res = call("GET", "/rate_limit")
            c2 = st == 200 and open(counter).read().strip() == "5"
            print(f"selftest-wake-cap: {'PASS' if c2 else 'FAIL'} call5 passes+increments status={st}")
            st, res = call("GET", "/rate_limit")
            c3 = st == 423
            print(f"selftest-wake-cap: {'PASS' if c3 else 'FAIL'} next call refused status={st}")
            del os.environ["GH_WAKE_COUNTER"]
            st, res = call("GET", "/rate_limit")
            c4 = st == 200
            print(f"selftest-wake-cap: {'PASS' if c4 else 'FAIL'} no-env unaffected status={st}")
            ok = c1 and c2 and c3 and c4
    finally:
        _raw_call, _log = real_raw, real_log
        _restore_caller(_prev_caller)
        os.environ.pop("GH_WAKE_COUNTER", None); os.environ.pop("GH_WAKE_CAP", None)
    print("selftest-wake-cap: " + ("ALL PASS (0 GitHub calls; transport stubbed)" if ok else "FAILURES"))
    return 0 if ok else 1



# A-973 (Noema n-2944): GraphQL Blob text truncates near 512k and the
# contents API returns empty content above 1 MB, so a checker input fetched
# that way (asks.jsonl 916435 B, HQ.json 2388567 B) reads as truncated and
# resp_bind_check falsely REJECTED a good pair. get-file therefore routes
# >512k through the blob API by sha and asserts len == size (byteSize) and
# the blob sha on EVERY fetch; a mismatch raises and nothing is written, so
# a truncated input can never reach a checker. Selftest (no network):
#   gh.py selftest-get-file
BLOB_ROUTE_BYTES = 512 * 1024

class FetchTruncated(ValueError):
    pass

def _blob_sha(data):
    import hashlib
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()

def _assert_whole(data, sha, size, what):
    if size is not None and len(data) != size:
        raise FetchTruncated(
            f"{what}: truncated fetch {len(data)} of {size} bytes; "
            "refusing, checker must not see a cut input (A-973)")
    if sha and _blob_sha(data) != sha:
        raise FetchTruncated(
            f"{what}: blob sha mismatch ({_blob_sha(data)[:10]} != {sha[:10]}); "
            "refusing a fetch that is not the pinned bytes (A-973)")
    if size is None and not sha:
        raise FetchTruncated(f"{what}: no size and no sha to assert wholeness; refusing (A-973)")
    return data

def fetch_file_bytes(repo, branch, rpath, call_fn=None):
    """(bytes, sha) for rpath@branch, whole or FetchTruncated. call_fn is the
    transport (method, path) -> (status, dict); defaults to call()."""
    call_fn = call_fn or call
    st, cur = call_fn("GET", f"/repos/{repo}/contents/{rpath}?ref={branch}")
    if st != 200 or not isinstance(cur, dict):
        raise FetchTruncated(f"get-file {rpath}: contents GET {st}: {cur!r:.200}")
    sha, size = cur.get("sha"), cur.get("size")
    content = cur.get("content") or ""
    if isinstance(size, int) and size <= BLOB_ROUTE_BYTES \
            and cur.get("encoding") == "base64" and (content or size == 0):
        try:
            data = base64.b64decode(content)
        except Exception as ex:
            raise FetchTruncated(f"get-file {rpath}: undecodable contents payload: {ex}")
        if len(data) == size:
            return _assert_whole(data, sha, size, f"get-file {rpath}"), sha
        # cut contents payload: fall through to the blob API, never return it
    if not sha:
        raise FetchTruncated(f"get-file {rpath}: >512k or cut payload but no blob sha to refetch; refusing (A-973)")
    st, blob = call_fn("GET", f"/repos/{repo}/git/blobs/{sha}")
    if st != 200 or not isinstance(blob, dict) or "content" not in blob:
        raise FetchTruncated(f"get-file {rpath}: blob GET {st}; refusing a partial input (A-973)")
    bsize = blob.get("size")
    if isinstance(size, int) and isinstance(bsize, int) and size != bsize:
        raise FetchTruncated(f"get-file {rpath}: size disagreement contents {size} vs blob {bsize}; refusing (A-973)")
    try:
        data = base64.b64decode(blob["content"])
    except Exception as ex:
        raise FetchTruncated(f"get-file {rpath}: undecodable blob payload: {ex}")
    return _assert_whole(data, sha, size if isinstance(size, int) else bsize,
                         f"get-file {rpath} (blob)"), sha

def _selftest_get_file():
    """Planted fake-transport cases (A-973): >512k whole via blob, truncated
    refused, small unchanged. Zero GitHub calls."""
    big = (b'{"id": "A-851"}\n' * 60000)[:916435]   # asks.jsonl size in n-2944
    small = b"hello checker\n"
    def transport(full, contents_cut=None, blob_cut=None, calls=None):
        sha = _blob_sha(full)
        def fn(method, path):
            if calls is not None: calls.append(path)
            if "/contents/" in path:
                payload = full if contents_cut is None else full[:contents_cut]
                return 200, {"sha": sha, "size": len(full), "encoding": "base64",
                             "content": base64.b64encode(payload).decode()}
            assert "/git/blobs/" + sha in path, path
            payload = full if blob_cut is None else full[:blob_cut]
            return 200, {"sha": sha, "size": len(full), "encoding": "base64",
                         "content": base64.b64encode(payload).decode()}
        return fn
    checks = []
    calls = []
    data, sha = fetch_file_bytes("o/r", "b", "plans/hq/asks.jsonl",
                                 transport(big, contents_cut=512 * 1024, calls=calls))
    checks.append((">512k cut contents -> blob API returns whole 916435",
                   data == big and any("/git/blobs/" in c for c in calls)))
    try:
        fetch_file_bytes("o/r", "b", "plans/hq/HQ.json",
                         transport(big, contents_cut=0, blob_cut=512 * 1024))
        checks.append(("truncated blob (byteSize mismatch) raises", False))
    except FetchTruncated:
        checks.append(("truncated blob (byteSize mismatch) raises", True))
    calls = []
    data, _ = fetch_file_bytes("o/r", "b", "x.md", transport(small, calls=calls))
    checks.append(("small file unchanged, no blob call",
                   data == small and not any("/git/blobs/" in c for c in calls)))
    try:
        fetch_file_bytes("o/r", "b", "x.md",
                         transport(small, contents_cut=5, blob_cut=5))
        checks.append(("small truncated everywhere raises, never passes", False))
    except FetchTruncated:
        checks.append(("small truncated everywhere raises, never passes", True))
    ok = True
    for name, passed in checks:
        ok = ok and passed
        print(f"selftest-get-file: {'PASS' if passed else 'FAIL'} {name}")
    print("selftest-get-file: " + ("ALL PASS (0 GitHub calls; transport stubbed)" if ok else "FAILURES"))
    return 0 if ok else 1

def call(method, path, body=None):
    _wc = wake_cap_gate()
    if _wc:
        _log(method, path, 423, "refused")
        return 423, {"message": _wc}
    if method != "GET":
        _rcf = review_claim_flip_gate(body)
        if _rcf:
            _log(method, path, 423, "refused")
            return 423, {"message": "GATE-REVIEW-CLAIM-ENFORCE-0843: REFUSED before GitHub call - "
                         + _rcf + "; let the claim holder flip it or wait out the 40m claim (L-757)"}
        _fut = future_stamp_gate(body)
        if _fut:
            _log(method, path, 423, "refused")
            import datetime as _dt
            from zoneinfo import ZoneInfo as _ZI
            return 423, {"message": "ESC-GH-STAMP-GATE-0310: REFUSED before GitHub call - "
                         + _fut + " is in the future (America/New_York now "
                         + _dt.datetime.now(_ZI("America/New_York")).strftime('%Y-%m-%d %H:%M')
                         + "); stamp from the clock at write, never an estimated end, then commit again"}
    caller = os.environ.get("GH_CALLER") or os.path.basename(sys.argv[0] or "?")
    if caller not in _FREE and _BUILD.match(caller):
        if method != "GET":
            _log(method, path, 423, "refused")
            return 423, {"message": "FIX-2235: build workers never write to GitHub. Prepare the change locally and run "
                         "~/workspace/section-zero/polish/plans/context/stage_writer.py enqueue <JOB-ID> ... "
                         "(staging) or jobcommit.py (text). The single writer lands it."}
    if caller != "stage-writer" and method != "GET" and "/git/refs/heads/muse/sz-next" in path:
        _log(method, path, 423, "refused")
        return 423, {"message": "FIX-2235: only stage_writer.py moves muse/sz-next. Enqueue your change: "
                     "~/workspace/section-zero/polish/plans/context/stage_writer.py enqueue <JOB-ID> --root <dir> --msg ... <files>"}
    if caller not in _FREE and method == "GET" and not path.startswith("/rate_limit"):
        try:   # every reader GET (library or CLI, any caller name) shares the 60/h reader budget
            sys.path.insert(0, os.path.expanduser("~/workspace/section-zero/polish/plans/context"))
            import ghbudget
            if not getattr(_raw_call, "_in_gate", False):
                return ghbudget.gated(_raw_call, caller)(method, path, body)
        except ImportError:
            pass
    return _raw_call(method, path, body)

def _raw_call(method, path, body=None):
    url = path if path.startswith("https://") else "https://api.github.com" + path
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    req.add_header("User-Agent", "muse-ravi")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    add_surrogate_to_request(req, "custom.github-pat", allowed_hosts=HOSTS)
    try:
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=120) as r:
            _log(method, path, r.status, r.headers.get("X-RateLimit-Remaining", ""))
            return r.status, read_json_response(r)
    except urllib.error.HTTPError as e:
        try: payload = json.loads(e.read().decode() or "{}")
        except Exception: payload = {}
        _log(method, path, e.code, e.headers.get("X-RateLimit-Remaining", "") if e.headers else "")
        return e.code, payload

def emit(st, res, full=False, out=None):
    """Print {"status": st, "body": res}. Default caps at 20000 chars (legacy);
    full=True prints it whole so it always parses as JSON; out=<path> writes it
    whole to that file and prints {"status", "out", "bytes"} instead."""
    text = json.dumps({"status": st, "body": res})
    if out:
        with open(out, "w") as f:
            f.write(text)
        print(json.dumps({"status": st, "out": out, "bytes": len(text.encode())}))
    elif full:
        print(text)
    else:
        print(text[:20000])
    return 0 if st < 300 else 1

def _output_opts(a):
    """Strip --full / --out <file> (leading, or trailing after the path) and the
    GH_FULL_OUTPUT / GH_OUTPUT_FILE env equivalents. Returns (args, full, out)."""
    full = os.environ.get("GH_FULL_OUTPUT", "").lower() in ("1", "true", "yes")
    out = os.environ.get("GH_OUTPUT_FILE") or None
    rest = []
    i = 0
    while i < len(a):
        if a[i] == "--full":
            full = True; i += 1; continue
        if a[i] == "--out" and i + 1 < len(a):
            out = a[i + 1]; i += 2; continue
        rest.append(a[i]); i += 1
    return rest, full, out

def main(a):
    a, full, out = _output_opts(a)
    if a and a[0] == "selftest-future-stamp":
        return _selftest_future_stamp()
    if a and a[0] == "selftest-review-claim-flip":
        return _selftest_review_claim_flip()
    if a and a[0] == "selftest-wake-cap":
        return _selftest_wake_cap()
    if a and a[0] == "selftest-get-file":
        return _selftest_get_file()
    if a[0] == "put-file":
        repo, branch, rpath, local, msg = a[1:6]
        name, email, rest = DEFAULT_AUTHOR[0], DEFAULT_AUTHOR[1], a[6:]
        i = 0
        while i < len(rest):
            if rest[i] == "--author-name" and i + 1 < len(rest): name = rest[i + 1]; i += 2; continue
            if rest[i] == "--author-email" and i + 1 < len(rest): email = rest[i + 1]; i += 2; continue
            print(json.dumps({"status": 0, "error": f"unknown option {rest[i]}"})); return 1
        if not name.strip() or not email.strip():
            print(json.dumps({"status": 0, "error": "author name/email must not be empty"})); return 1
        raw = open(local, "rb").read()
        _fut = future_stamp_gate({"content": base64.b64encode(raw).decode()})
        if _fut:  # refused before ANY GitHub call, incl. the sha GET below
            print(json.dumps({"status": 423, "error": "ESC-GH-STAMP-GATE-0310: REFUSED before GitHub call - "
                              + _fut + " is in the future; stamp from the clock at write, then commit again"}))
            return 1
        st, cur = call("GET", f"/repos/{repo}/contents/{rpath}?ref={branch}")
        who = {"name": name, "email": email}
        body = {"message": msg, "branch": branch, "author": who, "committer": who,
                "content": base64.b64encode(raw).decode()}
        if st == 200 and isinstance(cur, dict) and cur.get("sha"):
            body["sha"] = cur["sha"]
        st, res = call("PUT", f"/repos/{repo}/contents/{rpath}", body)
        out = {"status": st, "commit": (res.get("commit") or {}).get("sha"), "path": rpath} if st in (200, 201) else {"status": st, "error": res}
        print(json.dumps(out)); return 0 if st in (200, 201) else 1
    if a[0] == "get-file":
        repo, branch, rpath, out = a[1:5]
        try:   # A-973: whole bytes asserted before the file is touched
            data, sha = fetch_file_bytes(repo, branch, rpath)
        except FetchTruncated as ex:
            print(json.dumps({"status": 0, "error": str(ex)})); return 1
        open(out, "wb").write(data)
        print(json.dumps({"status": 200, "sha": sha, "bytes": len(data)})); return 0
    if len(a) < 2 or a[0] in ("-h","--help","help"):  # usage guard REV-0443
        print(__doc__ or "usage: gh.py [--full|--out FILE] GET <path>"); return 0 if a and a[0] in ("-h","--help","help") else 2
    method, path = a[0].upper(), a[1]
    body = None
    if len(a) > 2:
        body = json.load(sys.stdin if a[2] == "-" else open(a[2]))
    st, res = call(method, path, body)
    return emit(st, res, full=full, out=out)

if __name__ == "__main__":
    # FIX-2235: CLI GETs are gated inside call() like every other reader
    sys.exit(main(sys.argv[1:]))
