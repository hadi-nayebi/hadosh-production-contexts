#!/usr/bin/env python3
"""REV-U4-FILMGATE-RETIME-REDO independent probe: isolated copy tree, real copies (inode-checked)."""
import ast, glob, hashlib, json, os, shutil, subprocess, sys, tempfile

PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
tmp = tempfile.mkdtemp(prefix='rev-retime-redo-')
proj = os.path.join(tmp, 'proj'); os.makedirs(os.path.join(proj, 'draft', 'u4', 'c01')); os.makedirs(os.path.join(proj, 'kit'))
shutil.copyfile(os.path.join(PROJ,'kit','retime_scene.py'), os.path.join(proj,'kit','retime_scene.py'))
for name in ('film_gate.py', 'retime_record.py'):
    src = os.path.join(PROJ, 'draft', name); dst = os.path.join(proj, 'draft', name)
    shutil.copyfile(src, dst)
    assert os.stat(src).st_ino != os.stat(dst).st_ino, 'hardlink!'
print('copy tree', proj, 'inodes differ OK')
src = os.path.join(proj, 'gen.blend'); out = os.path.join(proj, 'retimed.blend')
rp = os.path.join(proj, 'retimed.retime.json'); rec = os.path.join(proj, 'draft', 'u4', 'c01', 'retime.json')
SRC_B, OUT_B = b'GEN blend bytes v3', b'retimed blend bytes 1950'
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
PIN = '[[119,-9],[1290,-3]]'

def setup(pauses=[[119, -9], [1290, -3]], n0=1962, n1=1950, **over):
    open(src, 'wb').write(SRC_B); open(out, 'wb').write(OUT_B)
    rep = {'src': src, 'dst': out, 'pauses': pauses, 'old_frames': n0, 'new_frames': n1,
           'curve_mismatches': 0, 'src_sha256': sha(src), 'dst_sha256': sha(out),
           'retime_property': {'orig_frames': n0, 'pauses': pauses}}
    rep.update(over)
    for k in [k for k, v in rep.items() if v is ...]:
        del rep[k]
    json.dump(rep, open(rp, 'w'))
    os.utime(src, (1000, 1000))  # src older than report
    if os.path.exists(rec):
        os.remove(rec)
    return rep

def run(*args):
    r = subprocess.run([sys.executable, os.path.join(proj, 'draft', 'retime_record.py'),
                        'u4', 'c01', '--src', src, '--out', out] + list(args),
                       capture_output=True, text=True, timeout=60)
    return r.returncode, (r.stdout + r.stderr).strip(), os.path.exists(rec)

fails = []
def check(name, cond, detail=''):
    print(('PASS' if cond else 'FAIL'), name, detail)
    if not cond:
        fails.append(name)

# good: report newer than output (written after save), pinned
setup(); rc, msg, wrote = run('--expect', '1950', '--pauses', PIN)
check('good pinned hash-bound records', rc == 0 and wrote, msg)
if wrote:
    w = json.load(open(rec))
    check('record hashes/pauses exact', w['source_sha256'] == sha(src) and w['output_sha256'] == sha(out)
          and w['pauses'] == [[119, -9], [1290, -3]] and w['orig_frames'] == 1962 and w['new_frames'] == 1950)

def refuse(name, needle, mutate=None, args=('--expect', '1950', '--pauses', PIN), **over):
    setup(**over)
    if mutate:
        mutate()
    rc, msg, wrote = run(*args)
    check(name, rc == 2 and not wrote and needle in msg, f'rc={rc} wrote={wrote} {msg[:160]}')

refuse('out replaced by unretimed bytes', 'dst_sha256', lambda: open(out, 'wb').write(SRC_B))
refuse('out edited (1 byte appended)', 'dst_sha256', lambda: open(out, 'ab').write(b'x'))
def src_replaced():
    open(src, 'wb').write(b'different GEN'); os.utime(src, (1000, 1000))
refuse('src replaced, old mtime restored', 'src_sha256', src_replaced)
# report hash tampered (one hex char flipped), files untouched
setup(); rep = json.load(open(rp)); rep['dst_sha256'] = ('0' if rep['dst_sha256'][0] != '0' else '1') + rep['dst_sha256'][1:]
json.dump(rep, open(rp, 'w')); os.utime(src, (1000, 1000))
rc, msg, wrote = run('--expect', '1950', '--pauses', PIN)
check('report dst_sha256 tampered', rc == 2 and not wrote and 'dst_sha256' in msg, msg[:160])
setup(); rep = json.load(open(rp)); rep['src_sha256'] = rep['src_sha256'].upper()
json.dump(rep, open(rp, 'w')); os.utime(src, (1000, 1000))
rc, msg, wrote = run('--expect', '1950', '--pauses', PIN)
check('report src_sha256 uppercase (unseen spelling)', rc == 2 and not wrote and 'src_sha256' in msg, msg[:160])
refuse('missing src_sha256 binding', 'src_sha256', src_sha256=...)
refuse('missing dst_sha256 binding', 'dst_sha256', dst_sha256=...)
refuse('short dst_sha256', 'dst_sha256', dst_sha256='abc123')
refuse('non-string dst_sha256', 'dst_sha256', dst_sha256=12345)
refuse('failure report (curve_mismatches>0, no dst hash)', 'curve_mismatches',
       curve_mismatches=3, dst_sha256=...)
# pauses: wrong total and same-total wrong point, duplicate frame (unseen)
refuse('wrong-total pauses [[119,-9]] vs pin (expect matches its own total)', '--pauses', pauses=[[119, -9]], n1=1953, args=('--expect','1953','--pauses',PIN))
refuse('same-total [[119,-12]]', '--pauses', pauses=[[119, -12]])
refuse('same-total [[500,-9],[1290,-3]]', '--pauses', pauses=[[500, -9], [1290, -3]])
refuse('same-total duplicate [[119,-9],[119,-3]] (unseen)', '--pauses', pauses=[[119, -9], [119, -3]])
refuse('reordered pin [[1290,-3],[119,-9]]', '--pauses',
       args=('--expect', '1950', '--pauses', '[[1290,-3],[119,-9]]'))
for bad in ('not json', '[[119.0,-9],[1290,-3]]', '[[true,-9],[1290,-3]]', '[]', '[[119]]',
            '{"119":-9}', '[[119,-9,0],[1290,-3]]', '[[119,"-9"],[1290,-3]]', 'null', '[[119,-9],1290]'):
    refuse(f'malformed --pauses {bad}', '--pauses', args=('--expect', '1950', '--pauses', bad))
# pre-existing refusals unchanged
refuse('wrong --expect', '--expect', args=('--expect', '1949', '--pauses', PIN))
refuse('report names another src', 'names src', src='/elsewhere.blend')
refuse('orig-from-plan property', 'scene property', retime_property={'orig_frames': 1962})

# kit/retime_scene.py ordering (no Blender): src hash before edits/save, dst hash after save, report after dst hash,
# failure branch writes report with no dst_sha256 assignment before it.
code = open(os.path.join(PROJ, 'kit', 'retime_scene.py')).read()
idx = {k: code.index(k) for k in ("src_sha256=sha256_file(src)", 'make_local',
       'save_as_mainfile', "rep['dst_sha256'] = sha256_file(dst)")}
fail_dump = code.index("json.dump(rep, open(report_path, 'w')", code.index('if bad:'))
ok_dump = code.index("json.dump(rep, open(report_path, 'w')", idx["rep['dst_sha256'] = sha256_file(dst)"])
check('retime_scene: src hash < make_local < save < dst hash < report write',
      idx['src_sha256=sha256_file(src)'] < idx['make_local'] < idx['save_as_mainfile']
      < idx["rep['dst_sha256'] = sha256_file(dst)"] < ok_dump, str(idx))
check('retime_scene: failure report written in bad branch, dst hash only after save',
      idx['save_as_mainfile'] > fail_dump and code.count("rep['dst_sha256']") == 1)
# sha256_file itself, extracted by AST (module imports bpy)
tree = ast.parse(code)
fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'sha256_file')
ns = {'hashlib': hashlib}; exec(compile(ast.Module([fn], []), 'x', 'exec'), ns)
check('sha256_file == hashlib on saved bytes', ns['sha256_file'](out) == sha(out))

# census of live shapes vs claimed set (pauses int-pairs; 64-char lowercase hex hashes)
outside = total = 0
for p in sorted(glob.glob(os.path.join(PROJ, 'draft', 'u*', 'c*', 'retime.json'))):
    r = json.load(open(p)); total += 1
    okp = isinstance(r.get('pauses'), list) and all(isinstance(w, list) and len(w) == 2
          and type(w[0]) is int and type(w[1]) is int for w in r['pauses'])
    rep_p = r.get('retime_report', '')
    rep = json.load(open(rep_p)) if os.path.isfile(rep_p) else {}
    okh = all(isinstance(rep.get(k), str) and len(rep[k]) == 64
              and all(c in '0123456789abcdef' for c in rep[k]) for k in ('src_sha256', 'dst_sha256'))
    match = (rep.get('src_sha256') == sha(r['source_blend']) and rep.get('dst_sha256') == sha(r['output_blend'])
             and r['pauses'] == [[119, -9], [1290, -3]]) if rep else False
    print('live record', os.path.relpath(p, PROJ), 'pauses_shape', okp, 'hash_shape', okh, 'hashes_match_files', match)
    outside += 0 if (okp and okh and match) else 1
print(f'census live retime records {total} count_outside {outside}')
check('census: every live record inside claimed shapes, hashes match files', outside == 0 and total >= 1)
print('PROBE RESULT', 'ALL PASS' if not fails else f'FAILURES {fails}')
sys.exit(1 if fails else 0)
