"""Write the checksummed manifest of every binary asset a scene JSON references (the binaries live on the
GitHub branch next to the scene, Hadi 2026-12-10). usage: python make_manifest.py SCENE_JSON OUT_JSON"""
import sys, json, hashlib, pathlib, subprocess
scene_p = pathlib.Path(sys.argv[1]).resolve(); root = scene_p.parent
s = json.loads(scene_p.read_text())
files = {}
for aid, a in sorted(s['assets'].items()):
    f = root / a['src']; b = f.read_bytes()
    e = {'asset': aid, 'sha256': hashlib.sha256(b).hexdigest(), 'bytes': len(b)}
    if a.get('note'): e['note'] = a['note']
    files[a['src']] = e
out = {'scene': scene_p.name, 'note': 'Binary assets referenced by the scene, all on the branch under system/scenes/assets/ (Hadi 2026-12-10: the branch is the full deliverable). sha256 pins the exact files.',
       'count': len(files), 'total_bytes': sum(v['bytes'] for v in files.values()), 'files': files}
pathlib.Path(sys.argv[2]).write_text(json.dumps(out, indent=1))
print(len(files), 'files', out['total_bytes'], 'bytes')
