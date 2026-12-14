#!/usr/bin/env python3
"""mailbox_pull_incremental.py — incremental (quota-cheap) mailbox puller.

Problem (v28 quota/channel design): drive_send_MAILBOX.pull_union() calls
legacy_get() (re-downloads the whole legacy HQ.json archive) plus mb_get()
for every mailbox file on every pull, times every lane/watchdog. Cost per
pull is O(history) connector calls and grows with every message ever sent,
which burned the Muse connector daily quota.

This wrapper keeps the exact same read semantics — union(legacy archive,
mailbox files), ordered by time, deduped by (id, body hash), same-id
collisions renumbered <id>.2, <id>.3 ... with `renumbered_from`, never
dropped — but makes the connector cost O(new messages):

  * Legacy archive: downloaded ONCE ever, cached forever in
    mailbox-cache/legacy.json. Only --refresh-legacy re-downloads it
    (legacy HQ.json is a read-only archive since 2026-12-14; refresh is
    for the day someone proves it changed, not for routine pulls).
  * Mailbox bodies: cached by FILENAME in mailbox-cache/files/<name>
    (filenames are create-only and immutable: <id>__<from>__<utc-ms>.json,
    so filename presence == body known; no revalidation needed).
  * Per pull: ONE folder list call + one download per previously-unseen
    filename. Steady state with no new mail = 1 call total.
  * Output: drive_fresh.json, same shape as drive_send_MAILBOX --pull
    (a JSON list of messages, indent=2), so existing readers don't change.
  * Every pull prints its connector call count (list + downloads).

Backend is injectable: any object with
    list_mailbox()          -> [{'id': ..., 'name': ..., 'mt': ...}, ...]
    download_mailbox(file)  -> message dict
    download_legacy()       -> list of message dicts
DriveBackend below implements that over the same hatch_gws_cli calls and
constants as drive_send_MAILBOX.py (FILE_ID, MAILBOX_ID, CLI). The
self-test injects a fake in-memory backend and never touches Drive.

Usage:
  mailbox_pull_incremental.py [--refresh-legacy] [--out PATH]
                              [--cache-dir PATH]
  mailbox_pull_incremental.py --selftest     # offline, fake backend

Exit 0 = pull ok / selftest passed; 1 = pull or selftest failed.
"""
import argparse
import copy
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))

# Same constants as drive_send_MAILBOX.py (copied, not imported, so this
# file stays standalone-runnable from hidden_files/ with no side effects).
FILE_ID = '1Y5vRRoQM7WdBWpLSlboyd58L4EDOdVFV'      # legacy HQ.json — read-only archive
MAILBOX_ID = '1gxWo__E4zCYKfa-djfpjb_7plobOlHQx'   # Drive folder HQ-mailbox (create-only files)
CLI = '/opt/hatch/bin/hatch_gws_cli'
STRIP = ('retrieved_at', 'drive_resource_modified_at', 'drive_resource_created_at')
# Mailbox filename pattern: <id>__<from>__<utc-ms>.json
NAME_RE = re.compile(r'^[^/\\]+__[^/\\]+__\d{10,}\.json$')

DEFAULT_CACHE_DIR = os.path.join(HERE, 'mailbox-cache')
DEFAULT_OUT = os.path.join(HERE, 'drive_fresh.json')


# ---------------------------------------------------------------- union
# Reuse drive_send_MAILBOX.union when importable (single source of truth
# for ordering/dedupe/renumber); fall back to an identical local copy so
# this wrapper still works if copied elsewhere on its own. Importing that
# module makes no Drive calls.
try:
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    from drive_send_MAILBOX import union as _union  # noqa: E402
except Exception:  # pragma: no cover - standalone fallback
    import datetime as dt
    import hashlib

    def _utcms_of(name):
        m = re.search(r'__(\d{10,})\.json$', name)
        return int(m.group(1)) if m else 0

    def _at_ms(at):
        m = re.search(r'(\d{4}-\d{2}-\d{2})[ T](\d{2}:\d{2})(:\d{2})?', str(at or ''))
        if not m:
            return None
        from zoneinfo import ZoneInfo
        t = dt.datetime.strptime(m.group(1) + ' ' + m.group(2) + (m.group(3) or ':00'),
                                 '%Y-%m-%d %H:%M:%S')
        return int(t.replace(tzinfo=ZoneInfo('America/New_York')).timestamp() * 1000)

    def _content_hash(m):
        text = ''
        for k in ('body', 'text'):
            v = m.get(k)
            if isinstance(v, str) and v.strip():
                text = v
                break
        if text:
            s = ' '.join(text.split())
        else:
            s = json.dumps({k: v for k, v in m.items()
                            if k not in ('at', 'claimed_at') + STRIP},
                           sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(s.encode()).hexdigest()

    def _union(legacy, mailbox):
        items, last = [], 0
        for i, m in enumerate(legacy):
            t = _at_ms(m.get('at'))
            last = max(last, t) if t is not None else last
            items.append((last, 0, i, m))
        for j, (name, m) in enumerate(sorted(mailbox, key=lambda x: (_utcms_of(x[0]), x[0]))):
            m = dict(m)
            m.setdefault('mailbox_file', name)
            items.append((_utcms_of(name) or (_at_ms(m.get('at')) or 0), 1, j, m))
        items.sort(key=lambda x: (x[0], x[1], x[2]))
        out, seen, by_id = [], set(), {}
        for _, _, _, m in items:
            mid = str(m.get('id', ''))
            h = _content_hash(m)
            if (mid, h) in seen:
                continue
            seen.add((mid, h))
            if mid and mid in by_id:
                n = by_id[mid] + 1
                while f'{mid}.{n}' in by_id:
                    n += 1
                by_id[mid] = n
                m = dict(m, id=f'{mid}.{n}', renumbered_from=mid)
                by_id[m['id']] = 1
            elif mid:
                by_id[mid] = 1
            out.append(m)
        return out


# ---------------------------------------------------------------- Drive backend
def _cli(args, timeout=180):
    r = subprocess.run([CLI, 'drive'] + args, capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout, r.stderr


def _json_from(s):
    starts = [i for i in (s.find('['), s.find('{')) if i >= 0]
    if not starts:
        raise ValueError('no JSON in CLI output')
    return json.loads(s[min(starts):])


def _clean(m):
    if isinstance(m, dict):
        for k in STRIP:
            m.pop(k, None)
    return m


class DriveBackend:
    """Raw (uncached) Drive access. All caching lives in IncrementalPuller,
    so every call this class makes is a real connector call — that is what
    the puller counts. Mirrors drive_send_MAILBOX.DriveBackend's CLI calls,
    minus its mb_get side-cache (filename caching here supersedes it)."""

    def download_legacy(self):
        rc, out, err = _cli(['files', 'get', '--params',
                             json.dumps({'fileId': FILE_ID, 'alt': 'media'})])
        if rc:
            raise RuntimeError('legacy get failed ' + err[-300:])
        d = _json_from(out)
        for k in ('body', 'content', 'data', 'result'):
            if isinstance(d, dict) and 'messages' not in d and k in d:
                d = d[k] if isinstance(d[k], (dict, list)) else json.loads(d[k])
        if isinstance(d, dict):
            d.pop('retrieved_at', None)
        return list(d if isinstance(d, list) else d['messages'])

    def list_mailbox(self):
        q = f'"{MAILBOX_ID}" in parents and trashed=false'
        files, token = [], None
        while True:
            p = {'q': q, 'pageSize': 1000, 'orderBy': 'createdTime',
                 'fields': 'nextPageToken,files(id,name,modifiedTime)'}
            if token:
                p['pageToken'] = token
            rc, out, err = _cli(['files', 'list', '--params', json.dumps(p)])
            if rc:
                raise RuntimeError('mailbox list failed ' + err[-300:])
            d = _json_from(out)
            files += [{'id': f['id'], 'name': f['name'], 'mt': f.get('modifiedTime', '')}
                      for f in d.get('files', [])]
            token = d.get('nextPageToken')
            if not token:
                return files

    def download_mailbox(self, f):
        rc, out, err = _cli(['files', 'get', '--params',
                             json.dumps({'fileId': f['id'], 'alt': 'media'})])
        if rc:
            raise RuntimeError(f"mailbox get {f['name']} failed " + err[-200:])
        return _clean(_json_from(out))


# ---------------------------------------------------------------- puller
class PullStats:
    def __init__(self):
        self.list_calls = 0
        self.legacy_downloads = 0
        self.mailbox_downloads = 0
        self.cache_hits = 0

    @property
    def total_calls(self):
        return self.list_calls + self.legacy_downloads + self.mailbox_downloads

    def __str__(self):
        return (f'calls={self.total_calls} (list={self.list_calls} '
                f'legacy_downloads={self.legacy_downloads} '
                f'mailbox_downloads={self.mailbox_downloads} '
                f'cache_hits={self.cache_hits})')


def _atomic_write_json(path, obj):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(os.path.abspath(path)),
                               prefix='.tmp-', suffix='.json')
    try:
        with os.fdopen(fd, 'w') as fh:
            json.dump(obj, fh, indent=2, ensure_ascii=False)
        os.replace(tmp, path)  # a killed pull never leaves a torn cache entry
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise


def _read_json(path):
    with open(path) as fh:
        return json.load(fh)


class IncrementalPuller:
    """backend: injectable object with list_mailbox/download_mailbox/
    download_legacy. cache_dir holds legacy.json + files/<filename>."""

    def __init__(self, backend, cache_dir=DEFAULT_CACHE_DIR, out_path=DEFAULT_OUT):
        self.backend = backend
        self.cache_dir = cache_dir
        self.files_dir = os.path.join(cache_dir, 'files')
        self.legacy_path = os.path.join(cache_dir, 'legacy.json')
        self.out_path = out_path

    def _legacy(self, stats, refresh_legacy):
        if not refresh_legacy and os.path.exists(self.legacy_path):
            try:
                cached = _read_json(self.legacy_path)
                if isinstance(cached, list):
                    stats.cache_hits += 1
                    return cached
            except (ValueError, OSError):
                pass  # torn/corrupt cache: fall through and re-download once
        legacy = self.backend.download_legacy()
        stats.legacy_downloads += 1
        _atomic_write_json(self.legacy_path, legacy)
        return legacy

    def _mailbox_body(self, f, stats):
        name = f['name']
        # Cache key is the filename itself; refuse anything that could
        # escape files_dir (mailbox names are create-only and well-formed).
        if os.path.basename(name) != name or name in ('', '.', '..'):
            raise ValueError(f'unsafe mailbox filename: {name!r}')
        path = os.path.join(self.files_dir, name)
        if os.path.exists(path):
            try:
                body = _read_json(path)
                if isinstance(body, dict):
                    stats.cache_hits += 1
                    return body
            except (ValueError, OSError):
                pass  # torn/corrupt entry: re-download just this file
        body = self.backend.download_mailbox(f)
        stats.mailbox_downloads += 1
        _atomic_write_json(path, body)
        return body

    def pull(self, refresh_legacy=False):
        """-> (union_messages, stats). Writes drive_fresh.json-compatible
        output to out_path (pass out_path=None to skip writing)."""
        stats = PullStats()
        legacy = self._legacy(stats, refresh_legacy)
        listing = self.backend.list_mailbox()   # the one list call per pull
        stats.list_calls += 1
        mailbox = [(f['name'], self._mailbox_body(f, stats)) for f in listing]
        messages = _union(legacy, mailbox)
        if self.out_path:
            _atomic_write_json(self.out_path, messages)
        return messages, stats


def do_pull(backend=None, cache_dir=DEFAULT_CACHE_DIR, out_path=DEFAULT_OUT,
            refresh_legacy=False):
    puller = IncrementalPuller(backend or DriveBackend(), cache_dir, out_path)
    try:
        messages, stats = puller.pull(refresh_legacy=refresh_legacy)
    except Exception as e:
        print('pull failed', e)
        return 1
    print('shape list count', len(messages),
          'last', [m.get('id') for m in messages[-3:]], str(stats))
    return 0


# ---------------------------------------------------------------- selftest
class FakeBackend:
    """In-memory backend. Counts every call so the test proves quota cost,
    not just output. No Drive access."""

    def __init__(self, legacy, files):
        self.legacy = copy.deepcopy(legacy)
        self.files = [{'id': f'F{i + 1}', 'name': name, 'msg': copy.deepcopy(msg)}
                      for i, (name, msg) in enumerate(files)]
        self.calls = {'list': 0, 'legacy': 0, 'mailbox': 0}

    def add(self, name, msg):
        self.files.append({'id': f"F{len(self.files) + 1}", 'name': name,
                           'msg': copy.deepcopy(msg)})

    def list_mailbox(self):
        self.calls['list'] += 1
        return [{'id': f['id'], 'name': f['name'], 'mt': ''} for f in self.files]

    def download_mailbox(self, f):
        self.calls['mailbox'] += 1
        return copy.deepcopy(next(x['msg'] for x in self.files if x['id'] == f['id']))

    def download_legacy(self):
        self.calls['legacy'] += 1
        return copy.deepcopy(self.legacy)


def selftest():
    ok = True

    def check(name, cond, detail):
        nonlocal ok
        ok &= bool(cond)
        print(f'{"PASS" if cond else "FAIL"} {name}: {detail}')

    legacy = [{'id': 'n-1529', 'from': 'noema', 'at': '2026-12-14 12:30 EST', 'body': 'question'},
              {'id': 'r-586', 'from': 'ravi', 'at': '2026-12-14 12:31 EST', 'body': 'answer'}]
    be = FakeBackend(legacy, [
        ('r-587__ravi__1797270000001.json',
         {'id': 'r-587', 'from': 'ravi', 'at': '2026-12-14 12:55 EST', 'body': 'mailbox one'}),
        # same id, different body -> must renumber to n-1531.2, never drop
        ('n-1531__noema-main__1797270000100.json',
         {'id': 'n-1531', 'from': 'noema-main', 'body': 'first'}),
        ('n-1531__noema-learning__1797270000200.json',
         {'id': 'n-1531', 'from': 'noema-learning', 'body': 'second'}),
    ])

    with tempfile.TemporaryDirectory() as td:
        cache_dir = os.path.join(td, 'mailbox-cache')
        out_path = os.path.join(td, 'drive_fresh.json')
        puller = IncrementalPuller(be, cache_dir=cache_dir, out_path=out_path)

        # Pull 1 (cold cache): legacy + every mailbox file downloaded.
        msgs1, s1 = puller.pull()
        print(f'pull1 {s1} union={len(msgs1)} ids={[m.get("id") for m in msgs1]}')
        check('first pull downloads legacy+all files',
              s1.list_calls == 1 and s1.legacy_downloads == 1
              and s1.mailbox_downloads == 3 and s1.total_calls == 5
              and be.calls == {'list': 1, 'legacy': 1, 'mailbox': 3},
              f'stats={s1} backend_calls={be.calls}')
        check('union ordered, collision renumbered .2',
              [m.get('id') for m in msgs1] == ['n-1529', 'r-586', 'r-587', 'n-1531', 'n-1531.2']
              and msgs1[-1].get('renumbered_from') == 'n-1531',
              f'ids={[m.get("id") for m in msgs1]}')
        check('cache layout: legacy + bodies by filename',
              os.path.exists(os.path.join(cache_dir, 'legacy.json'))
              and sorted(os.listdir(os.path.join(cache_dir, 'files'))) == [
                  'n-1531__noema-learning__1797270000200.json',
                  'n-1531__noema-main__1797270000100.json',
                  'r-587__ravi__1797270000001.json'],
              f'cache={sorted(os.listdir(os.path.join(cache_dir, "files")))}')
        check('drive_fresh.json written, list shape',
              isinstance(_read_json(out_path), list) and len(_read_json(out_path)) == 5,
              f'out={out_path} count={len(_read_json(out_path))}')

        # Pull 2 (warm, nothing new): list only, zero downloads.
        msgs2, s2 = puller.pull()
        print(f'pull2 {s2} union={len(msgs2)}')
        check('second pull downloads 0 known files (list only)',
              s2.list_calls == 1 and s2.legacy_downloads == 0
              and s2.mailbox_downloads == 0 and s2.total_calls == 1
              and be.calls == {'list': 2, 'legacy': 1, 'mailbox': 3}
              and msgs2 == msgs1,
              f'stats={s2} backend_calls={be.calls}')

        # Two new files arrive; pull 3 downloads exactly those two.
        be.add('r-588__ravi__1797270000300.json',
               {'id': 'r-588', 'from': 'ravi', 'body': 'new one'})
        be.add('n-1532__noema__1797270000400.json',
               {'id': 'n-1532', 'from': 'noema', 'body': 'new two'})
        msgs3, s3 = puller.pull()
        print(f'pull3 {s3} union={len(msgs3)} ids={[m.get("id") for m in msgs3]}')
        check('third pull downloads exactly the 2 new files',
              s3.list_calls == 1 and s3.legacy_downloads == 0
              and s3.mailbox_downloads == 2 and s3.total_calls == 3
              and be.calls == {'list': 3, 'legacy': 1, 'mailbox': 5}
              and [m.get('id') for m in msgs3][-2:] == ['r-588', 'n-1532'],
              f'stats={s3} backend_calls={be.calls}')
        check('legacy never re-downloaded across pulls 1-3',
              be.calls['legacy'] == 1, f"legacy_downloads_total={be.calls['legacy']}")

        # --refresh-legacy is the ONLY path that re-downloads the archive.
        _, s4 = puller.pull(refresh_legacy=True)
        print(f'pull4(refresh-legacy) {s4}')
        check('--refresh-legacy re-downloads legacy exactly once, mailbox still cached',
              s4.legacy_downloads == 1 and s4.mailbox_downloads == 0
              and be.calls == {'list': 4, 'legacy': 2, 'mailbox': 5},
              f'stats={s4} backend_calls={be.calls}')

    print('selftest', 'OK' if ok else 'FAILED')
    return 0 if ok else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--selftest', action='store_true',
                    help='offline self-test with a fake backend (no Drive access)')
    ap.add_argument('--refresh-legacy', action='store_true',
                    help='re-download the legacy HQ.json archive (default: cached forever)')
    ap.add_argument('--cache-dir', default=DEFAULT_CACHE_DIR,
                    help=f'cache directory (default {DEFAULT_CACHE_DIR})')
    ap.add_argument('--out', default=DEFAULT_OUT,
                    help=f'union output path (default {DEFAULT_OUT})')
    args = ap.parse_args(argv)
    if args.selftest:
        return selftest()
    return do_pull(cache_dir=args.cache_dir, out_path=args.out,
                   refresh_legacy=args.refresh_legacy)


if __name__ == '__main__':
    sys.exit(main())
