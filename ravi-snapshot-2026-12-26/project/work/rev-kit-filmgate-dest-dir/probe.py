import sys, os, json, hashlib, tempfile, shutil
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/draft'))
import film_gate as fg
fg.log = lambda rec: None  # never touch the live gate log
results = []
def check(name, cond, extra=''):
    results.append(cond); print(('PASS' if cond else 'FAIL'), name, extra)

with tempfile.TemporaryDirectory() as td:
    src = os.path.join(td, 'out.mp4'); data = b'fake-film-bytes' * 100
    open(src, 'wb').write(data)
    rp = src + '.report.json'
    json.dump({'out_sha256': hashlib.sha256(data).hexdigest()}, open(rp, 'w'))
    fg.report_problems = lambda p: ([], ['c01'], [])

    d = os.path.join(td, 'destdir'); os.makedirs(d)
    check('dir dest rc4', fg.deliver(rp, d) == 4)
    check('dir dest no temp', not os.path.lexists(d + '.film-gate-tmp'))
    check('dir dest trailing slash rc4', fg.deliver(rp, d + '/') == 4)
    link = os.path.join(td, 'linkdir'); os.symlink(d, link)
    check('symlink-to-dir rc4', fg.deliver(rp, link) == 4)
    # refusal before judging: report_problems explodes, dir dest still refuses clean
    fg.report_problems = lambda p: (_ for _ in ()).throw(AssertionError('judged!'))
    check('dir dest refused before judging', fg.deliver(rp, d) == 4)
    fg.report_problems = lambda p: ([], ['c01'], [])

    pf = os.path.join(src, 'x.mp4')  # parent is a file
    check('parent-is-file rc4', fg.deliver(rp, pf) == 4)
    check('parent-is-file no temp', not os.path.lexists(pf + '.film-gate-tmp'))

    # unwritable-parent plant dropped: reviewer runs as uid 0, chmod does not refuse

    honest = os.path.join(td, 'sub', 'copy.mp4')
    check('honest rc0', fg.deliver(rp, honest) == 0)
    check('honest bytes', open(honest, 'rb').read() == data)
    check('honest no temp', not os.path.lexists(honest + '.film-gate-tmp'))
    check('overwrite existing file rc0', fg.deliver(rp, honest) == 0 and open(honest,'rb').read() == data)

print('%d/%d PASS' % (sum(results), len(results)))
sys.exit(0 if all(results) else 1)
