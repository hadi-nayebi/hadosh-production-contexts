"""Write the checksummed manifest of every binary asset a scene JSON references (local files are not in git:
Muse's GitHub route is text-only). usage: python make_manifest.py SCENE_JSON OUT_JSON"""
import sys, json, hashlib, pathlib, subprocess
scene_p = pathlib.Path(sys.argv[1]).resolve(); root = scene_p.parent
s = json.loads(scene_p.read_text())
files = {}
for aid, a in sorted(s['assets'].items()):
    f = root / a['src']; b = f.read_bytes()
    e = {'asset': aid, 'sha256': hashlib.sha256(b).hexdigest(), 'bytes': len(b)}
    if a.get('note'): e['note'] = a['note']
    files[a['src']] = e
out = {'scene': scene_p.name, 'note': 'Binary assets referenced by the scene. Not in git (GitHub route is text-only, decision B3 pending). sha256 pins the exact files; local copy under system/scenes/assets/.',
       'count': len(files), 'total_bytes': sum(v['bytes'] for v in files.values()), 'files': files}
pathlib.Path(sys.argv[2]).write_text(json.dumps(out, indent=1))
print(len(files), 'files', out['total_bytes'], 'bytes')
