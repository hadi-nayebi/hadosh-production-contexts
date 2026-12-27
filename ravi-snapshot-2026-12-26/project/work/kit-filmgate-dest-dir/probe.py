import hashlib, json, os, sys, tempfile
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/draft'))
import film_gate as fg
fg.log = lambda rec: None
fg.report_problems = lambda rp: ([], ['u3 c01'], [])
d = tempfile.mkdtemp(prefix='fgdest-')
src = os.path.join(d, 'out.mp4'); open(src, 'wb').write(b'picture-bytes')
rep = src + '.report.json'
json.dump({'out_sha256': hashlib.sha256(b'picture-bytes').hexdigest()}, open(rep, 'w'))
destdir = os.path.join(d, 'destdir'); os.makedirs(destdir)
for label, dest in [('directory dest', destdir),
                    ('parent is a file', os.path.join(src, 'x.mp4')),
                    ('honest dest', os.path.join(d, 'sub', 'copy.mp4'))]:
    try:
        rc = fg.deliver(rep, dest)
        print(label, 'rc', rc)
    except Exception as e:
        print(label, 'CRASH', type(e).__name__, e)
    print(label, 'tmp left:', os.path.exists(dest + '.film-gate-tmp'))
print('honest bytes ok:', open(os.path.join(d, 'sub', 'copy.mp4'), 'rb').read() == b'picture-bytes')
