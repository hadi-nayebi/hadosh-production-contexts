#!/usr/bin/env python3
"""PUSH-EVERYTHING-NOW (Hadi 22:18 Dec 25 2026): list every text file Ravi made, map to repo paths,
secret-scan, and list exclusions. Writes include.json, excluded.json, secret_hits.json, stats.json."""
import os, re, json, hashlib, sys, fnmatch, collections
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
H = os.path.expanduser('~')
src = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'push_sync.py')).read()
m = re.search(r"^SECRET = (re\.compile\(.*\))\s*$", src, re.M)
SECRET = eval(m.group(1), {'re': re})
EXTRA_SECRET = re.compile(r'(ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|AKIA[0-9A-Z]{16}|sk-[A-Za-z0-9]{32,}|xox[bpas]-[A-Za-z0-9-]{20,})')
TXT = {'.py','.json','.md','.txt','.csv','.sh','.log','.yaml','.yml','.jsonl','.tsv','.srt','.diff','.patch',
       '.toml','.cfg','.ini','.out','.ranges','.html','.js','.css','.svg','.ass','.vtt','.xml','.r','.sql','.mmd','.dot',
       '.gitignore','.example'}
TXT_NAMES = {'SHA256SUMS','README','Makefile','t_start'}
SKIP_DIRS = {'.git','__pycache__','venv','.venv','site-packages','node_modules','dist-packages'}
SKIP_REL = ['project/work/ci-snapshot', 'project/work/ci-scratch']   # frozen CI copies of the tree itself
SECRET_NAME = ['.env','*.env*','credentials*','*secret*','*.pem','*.key','id_rsa*','*.netrc','*token*']
MAXB = 20_000_000
ROOTS = [('project', H+'/workspace/projects/section-zero-blender'),
         ('goal', H+'/workspace/goals/section-zero-blender-film'),
         ('skills', H+'/workspace/custom-skills'),
         ('connectors', H+'/workspace/custom-connectors'),
         ('self/memory', H+'/memory')]
SELF_FILES = [('self/SOUL.md', H+'/SOUL.md'), ('self/IDENTITY.md', H+'/IDENTITY.md'), ('self/AGENTS.md', H+'/AGENTS.md'),
              ('self/MEMORY.md', H+'/MEMORY.md'), ('self/TOOLS.md', H+'/TOOLS.md'),
              ('self/dreams/alignment/derived/ALIGNMENT_SYNTHESIS.md', H+'/dreams/alignment/derived/ALIGNMENT_SYNTHESIS.md')]
inc, exc, hits, skipdirs = [], [], [], collections.Counter()
def consider(rpath, p):
    name = os.path.basename(p)
    if os.path.islink(p) or not os.path.isfile(p): return
    sz = os.path.getsize(p)
    ext = os.path.splitext(name)[1].lower()
    if any(fnmatch.fnmatch(name.lower(), g) for g in SECRET_NAME) and ext not in ('.py','.md'):
        hits.append({'path': rpath, 'why': 'secret-like filename'}); return
    if name == 'USER.md':
        exc.append({'path': rpath, 'local': p, 'size': sz, 'why': 'USER.md not pushed (undecided)'}); return
    is_txt = ext in TXT or name in TXT_NAMES or (ext == '' and sz < 200_000)
    if not is_txt:
        exc.append({'path': rpath, 'local': p, 'size': sz, 'why': 'binary/media ' + (ext or 'noext')}); return
    if sz > MAXB:
        exc.append({'path': rpath, 'local': p, 'size': sz, 'why': 'text over 20 MB'}); return
    b = open(p, 'rb').read()
    try: t = b.decode('utf-8')
    except UnicodeDecodeError:
        exc.append({'path': rpath, 'local': p, 'size': sz, 'why': 'not UTF-8'}); return
    h = SECRET.search(t) or EXTRA_SECRET.search(t)
    if h:
        hits.append({'path': rpath, 'why': 'secret-like value at offset %d' % h.start()}); return
    inc.append({'path': rpath.replace(':', '-'), 'local': p, 'size': sz,
                'blob': hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()})
for top, root in ROOTS:
    for dp, dn, fn in os.walk(root):
        rel = os.path.relpath(dp, root)
        rtop = top if rel == '.' else top + '/' + rel
        keep = []
        for d in dn:
            rp = rtop + '/' + d
            if d in SKIP_DIRS or any(rp == s or rp.startswith(s + '/') for s in SKIP_REL) or d.startswith('staged-'):
                n = sum(len(f) for _, _, f in os.walk(os.path.join(dp, d)))
                skipdirs[rp] += n
            else: keep.append(d)
        dn[:] = keep
        for f in fn: consider(rtop + '/' + f, os.path.join(dp, f))
for rp, p in SELF_FILES: consider(rp, p)
inc.sort(key=lambda x: x['path'])
assert len({x['path'] for x in inc}) == len(inc)
json.dump(inc, open('include.json', 'w'), indent=0)
json.dump(exc, open('excluded.json', 'w'), indent=0)
json.dump(hits, open('secret_hits.json', 'w'), indent=1)
json.dump(dict(skipdirs), open('skipped_dirs.json', 'w'), indent=1)
by = collections.Counter(x['path'].split('/')[0] for x in inc); bs = collections.Counter()
for x in inc: bs[x['path'].split('/')[0]] += x['size']
print(json.dumps({'include': len(inc), 'MB': round(sum(x['size'] for x in inc)/1e6, 1), 'by_top': by,
  'MB_by_top': {k: round(v/1e6, 1) for k, v in bs.items()}, 'excluded': len(exc), 'secret_hits': len(hits),
  'skipped_dirs': len(skipdirs), 'skipped_dir_files': sum(skipdirs.values())}, indent=0))
