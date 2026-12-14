#!/usr/bin/env python3
"""fetch_gate.py — GATE-FETCH-COMPLETE-0013 (M-09): before any validator
verdict on a fetched tree is reported, the tree must match its manifest:
same file count, every file present with matching size + sha256.
Truncated/empty blobs (GraphQL 512KB cap, contents >1MB) are refused.

  fetch_gate.py manifest <dir> <manifest.json>   # write manifest of a tree
  fetch_gate.py check <dir> <manifest.json>      # exit 0 complete, 3 refused
  fetch_gate.py --test                           # planted truncated refused,
                                                 # complete passes
Manifest: {"files": {relpath: {"size": n, "sha256": hex}}}
Consumer: the fetch+validate path runs `check` first; a refusal means the
fetch is re-done, never validated as-is.
"""
import hashlib, json, os, sys, tempfile

def _hash(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()

def build_manifest(root):
    files = {}
    for dp, _, fns in os.walk(root):
        for fn in sorted(fns):
            p = os.path.join(dp, fn)
            files[os.path.relpath(p, root)] = {'size': os.path.getsize(p), 'sha256': _hash(p)}
    return {'files': files}

def check(root, manifest):
    """Return list of refusal reasons; [] = complete."""
    want = manifest.get('files', {})
    got = build_manifest(root)['files']
    reasons = []
    if len(got) != len(want):
        reasons.append(f'file count {len(got)} != manifest {len(want)}')
    for rel, meta in sorted(want.items()):
        g = got.get(rel)
        if g is None:
            reasons.append(f'missing {rel}')
        elif g['size'] != meta['size']:
            reasons.append(f'truncated/size {rel}: {g["size"]} != {meta["size"]}')
        elif meta['size'] > 0 and g['size'] == 0:
            reasons.append(f'empty blob {rel}')
        elif g['sha256'] != meta['sha256']:
            reasons.append(f'sha256 mismatch {rel}')
    for rel in sorted(set(got) - set(want)):
        reasons.append(f'unexpected extra {rel}')
    return reasons

def check_bytes(data, size=None, sha256=None, git_blob_sha=None):
    """GATE-FETCH-WIRE-0213: refusal reasons for one fetched blob ([] = complete).
    A truncated fetch (len != declared size) or a hash mismatch is refused
    BEFORE the consumer writes it into the validator mirror."""
    reasons = []
    if size is not None and len(data) != size:
        reasons.append(f'truncated/size {len(data)} != {size}')
    if size and len(data) == 0:
        reasons.append('empty blob')
    if sha256 is not None and hashlib.sha256(data).hexdigest() != sha256:
        reasons.append('sha256 mismatch')
    if git_blob_sha is not None and hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest() != git_blob_sha:
        reasons.append('git blob sha mismatch')
    return reasons

def test():
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, 'a.txt'), 'w').write('hello\n')
        os.makedirs(os.path.join(d, 'sub'))
        open(os.path.join(d, 'sub', 'big.bin'), 'wb').write(b'x' * 600_000)
        man = build_manifest(d)
        ok_complete = check(d, man) == []
        print('FETCH-COMPLETE complete', 'PASS' if ok_complete else 'FAIL')
        # planted truncation: GraphQL-cap style cut + an emptied blob
        open(os.path.join(d, 'sub', 'big.bin'), 'wb').write(b'x' * 524_288)
        open(os.path.join(d, 'a.txt'), 'w').write('')
        reasons = check(d, man)
        ok_trunc = len(reasons) == 2 and all('big.bin' in r or 'a.txt' in r for r in reasons)
        print('FETCH-COMPLETE truncated', 'PASS' if ok_trunc else 'FAIL', reasons)
        os.remove(os.path.join(d, 'a.txt'))
        ok_missing = any('missing a.txt' in r for r in check(d, man))
        print('FETCH-COMPLETE missing', 'PASS' if ok_missing else 'FAIL')
        return ok_complete and ok_trunc and ok_missing

if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['--test']:
        sys.exit(0 if test() else 1)
    if len(a) == 3 and a[0] == 'manifest':
        json.dump(build_manifest(a[1]), open(a[2], 'w'), indent=1, sort_keys=True)
        print(f'manifest: {len(build_manifest(a[1])["files"])} files -> {a[2]}'); sys.exit(0)
    if len(a) == 3 and a[0] == 'check':
        reasons = check(a[1], json.load(open(a[2])))
        if reasons:
            print('FETCH INCOMPLETE — refused, do not validate:', *reasons, sep='\n  ', file=sys.stderr)
            sys.exit(3)
        print('fetch complete: count+size+sha256 match manifest'); sys.exit(0)
    print(__doc__, file=sys.stderr); sys.exit(2)
