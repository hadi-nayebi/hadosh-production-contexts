#!/usr/bin/env python3
"""J0121: bring pipeline/wt (system/, tools/) to a given branch head by blob compare (EXE-wt-refresh method, J0054).
Atomic per file (temp + os.replace); old copies saved under wt_before/.
P134: files that were on the previous head and are gone on the new one (e.g. slate PNGs removed by slate_drop) are
MOVED to wt_before/ (recoverable), so pipeline/wt never keeps stale files. Untracked local files (never on a branch,
e.g. old score-bed WAVs) are left in place. Previous head = pipeline/wt/.wt_state.json (written on every run), else the
newest wt_refresh_<sha>.json here.
  python3 refresh_wt.py [branch] [--dry]   (default muse/section-zero-polish)
"""
import sys, os, json, base64, pathlib, importlib.util
H = pathlib.Path.home() / 'workspace/section-zero/polish'
spec = importlib.util.spec_from_file_location('sz', H / 'pipeline/wt/tools/sz_job.py'); sz = importlib.util.module_from_spec(spec); spec.loader.exec_module(sz)
args = [x for x in sys.argv[1:] if not x.startswith('--')]; DRY = '--dry' in sys.argv
br = args[0] if args else sz.INTEGRATION
wt = pathlib.Path(os.environ.get('SZ_WT') or H / 'pipeline/wt'); bak = pathlib.Path(os.environ.get('SZ_WT_BAK') or pathlib.Path(__file__).parent / 'wt_before')
def tracked(rel): return rel.startswith(sz.TREE_DIRS) or rel in ('CHANGELOG.json', 'CHANGELOG.md')
STATE = wt / '.wt_state.json'
def prev_head():
    if STATE.is_file():
        try: return json.loads(STATE.read_text())['head']
        except Exception: pass
    logs = sorted(pathlib.Path(__file__).parent.glob('wt_refresh_*.json'), key=lambda p: p.stat().st_mtime)
    for p in reversed(logs):
        try: return json.loads(p.read_text())['head']
        except Exception: continue
    return None
c = sz.head(br); files = sz.tree_of(c)
ph = prev_head(); old = sz.tree_of(ph) if ph and ph != c else (files if ph == c else {})
removed = sorted(r for r in old if tracked(r) and r not in files and (wt / r).is_file())
diff = []
for rel, sha in files.items():
    if not (rel.startswith(sz.TREE_DIRS) or rel in ('CHANGELOG.json', 'CHANGELOG.md')): continue  # Ravi 06:29: top-level changelog too
    p = wt / rel
    if not p.is_file() or sz.bsha(p.read_bytes()) != sha: diff.append((rel, sha))
print('head', c[:7], 'files', len(files), 'differ/missing', len(diff), 'removed on branch', len(removed),
      f'(previous head {ph[:7]})' if ph else '(no previous head known: nothing deleted)')
if DRY:
    for r, _ in diff: print('  would update', r)
    for r in removed: print('  would remove', r)
    sys.exit()
for rel, sha in diff:
    p = wt / rel; p.parent.mkdir(parents=True, exist_ok=True)
    if p.is_file():
        b = bak / rel; b.parent.mkdir(parents=True, exist_ok=True); b.write_bytes(p.read_bytes())
    data = base64.b64decode(sz.api('GET', f'/git/blobs/{sha}')['content'])
    assert sz.bsha(data) == sha, rel
    tmp = p.with_name(p.name + '.tmp_j0121'); tmp.write_bytes(data); os.replace(tmp, p)
    print('  updated', rel)
for rel in removed:
    p = wt / rel; b = bak / rel; b.parent.mkdir(parents=True, exist_ok=True); os.replace(p, b)
    print('  removed', rel, '-> wt_before/')
STATE.write_text(json.dumps({'head': c, 'branch': br}))
json.dump({'head': c, 'updated': [r for r, _ in diff], 'removed': removed}, open(pathlib.Path(__file__).parent / f'wt_refresh_{c[:7]}.json', 'w'), indent=1)
