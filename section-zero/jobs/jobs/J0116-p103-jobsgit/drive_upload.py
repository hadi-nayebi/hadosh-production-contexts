#!/usr/bin/env python3
"""P103: upload heavy files that job docs reference to Drive Section Zero/working/jobs/<group>/ and write DRIVE_FILES.md."""
import json, os, subprocess, pathlib
G = '/opt/hatch/bin/hatch_gws_cli'; WORKING = '1uXbAfotBjZzkuk0Z75pWkmcpOViMZFdC'
PL = pathlib.Path.home() / 'workspace/section-zero/polish/plans'
refs = json.load(open('/tmp/drive_refs.json'))
def run(*a):
    r = subprocess.run([G, 'drive', *a], capture_output=True, text=True)
    if r.returncode: raise SystemExit(r.stderr[:400] + r.stdout[:400])
    return json.loads(r.stdout)
def folder(name, parent):
    q = f'"{parent}" in parents and name="{name}" and mimeType="application/vnd.google-apps.folder" and trashed=false'
    f = run('files', 'list', '--params', json.dumps({'q': q, 'fields': 'files(id,name)'}))['files']
    if f: return f[0]['id']
    return run('files', 'create', '--json', json.dumps({'name': name, 'parents': [parent], 'mimeType': 'application/vnd.google-apps.folder'}))['id']
jobs = folder('jobs', WORKING); groups = {}; out = []
for rel, docs in sorted(refs.items()):
    parts = rel.split('/'); g = parts[1].split('-')[0] if parts[0] == 'jobs' else parts[0]
    if g not in groups: groups[g] = folder(g, jobs)
    r = run('+upload', str(PL / rel), '--parent', groups[g])
    fid = r.get('id') or r.get('file', {}).get('id')
    out.append((rel, f'https://drive.google.com/file/d/{fid}/view', sorted(set(docs))))
    print(rel, fid, flush=True)
md = ['# Heavy files referenced by job documents → Drive', '',
      'Binaries never go on the job branch. Each local path mentioned in a doc is uploaded to Drive',
      f'[Section Zero/working/jobs](https://drive.google.com/drive/folders/{jobs}) (one subfolder per job or stage).', '',
      '| local path (as written in docs) | Drive | mentioned in |', '|---|---|---|']
md += [f'| `{r}` | [open]({u}) | {", ".join(d)} |' for r, u, d in out]
(PL / 'DRIVE_FILES.md').write_text('\n'.join(md) + '\n'); print('jobs folder', jobs, 'files', len(out))
