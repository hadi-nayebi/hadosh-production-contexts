"""Authoring tool (run once, locally): convert ChatGPT's 1D-Approved timeline.json (read as DATA only)
into a muse-scene/2 scene for a span of the opening. Nothing here runs at render time; the output
JSON is the source of truth afterwards and is edited directly.

usage: python convert_1d_opening.py SRC_DIR OUT_JSON ASSET_DIR --groups beat-01,beat-02,... [--drop meaning]
"""
import argparse, json, hashlib, shutil, pathlib, copy

ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('assets')
ap.add_argument('--groups', required=True)
ap.add_argument('--drop', default='meaning')
ap.add_argument('--duration', type=float, required=True)
ap.add_argument('--audio-end', type=float, default=None)
a = ap.parse_args()
src = pathlib.Path(a.src); out = pathlib.Path(a.out); adir = pathlib.Path(a.assets)
tl = json.loads((src / 'timeline.json').read_text())
want = a.groups.split(','); drop = [d for d in a.drop.split(',') if d]
used = set()

def keep(n):
    return not any(d in n.get('id', '') for d in drop)

def conv(n):
    m = {}
    for k, v in n.items():
        if k == 'children':
            m['children'] = [conv(c) for c in v if keep(c)]
        elif k == 'css':
            m['style'] = v
        elif k == 'type' and v == 'registeredViews':
            m['type'] = 'views'   # generic player type: pose-indexed list of registered stills
        elif k == 'views':
            m['views'] = v
            for vw in v: used.add(vw[0])
        elif k == 'mask':
            m['mask'] = v; used.add(v)
        elif k == 'tracks':
            t = {}
            for tk, tv in v.items():
                t['blur' if tk == 'penumbra' else tk] = tv
            m['tracks'] = t
        else:
            m[k] = v
    if 'asset' in n: used.add(n['asset'])
    for f in n.get('frames', []): used.add(f[1])
    if n.get('type') == 'atlas' and 'asset' not in n:
        raise SystemExit('atlas without asset ' + n['id'])
    return m

top = tl['root']['children']
groups = [conv(n) for n in top if n['id'] in want]
audio = []
for n in top:
    if n['type'] == 'audio' and keep(n):
        t0, t1 = n['time']
        if not isinstance(t0, (int, float)) or t0 >= a.duration: continue
        if a.audio_end is not None: t1 = min(t1, a.audio_end)
        audio.append({'id': n['id'], 'asset': n['asset'], 'time': [t0, t1], 'sourceStart': n.get('sourceStart', 0), 'gain': n.get('gain', 1)})
        used.add(n['asset'])

assets = {}
for aid in sorted(used):
    s = tl['assets'][aid]['src']
    dst = adir / s
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src / s, dst)
    rel = dst.relative_to(out.parent) if dst.is_relative_to(out.parent) else dst
    assets[aid] = {'src': rel.as_posix(), 'sha256': hashlib.sha256(dst.read_bytes()).hexdigest()}

scene = {
    'format': 'muse-scene/2', 'fps': 30, 'size': [1280, 720], 'duration': a.duration, 'background': '#020409',
    'provenance': 'Converted from ChatGPT Section-Zero-1D-Approved-Editable.zip timeline.json (Drive 1MHu2QqBtLNQc0u7HjopI3GjlLQ1eer45); groups ' + a.groups + '; layers dropped: ' + ','.join(drop),
    'assets': assets, 'cues': tl['cues'], 'tracks': tl['tracks'], 'audio': audio,
    'root': {'id': 'film', 'type': 'group', 'children': groups},
}
out.write_text(json.dumps(scene, indent=1))
print('wrote', out, len(assets), 'assets', len(audio), 'audio clips')
