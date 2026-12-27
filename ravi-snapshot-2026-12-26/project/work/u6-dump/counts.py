"""U6-DUMP evidence counts: print every number quoted in work/u6-dump/README.md.
Run from PROJ: python3 work/u6-dump/counts.py"""
import hashlib, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


keep = json.load(open(os.path.join(ROOT, 'unit6-build/ref/build-objects.json')))
print('keep', len(keep['keep']), 'collections', len(keep['collections']) + 1,
      'frames', keep['frames'], 'camera', keep['camera'])
print('items', sum(len(v) for v in keep['collections'].values()))
census = json.load(open(os.path.join(ROOT, 'work/u6-gen-inputs/inventory.json')))['census']
print('source objects_total', census['objects_total'], 'grid_pieces', census['grid_pieces'],
      'scene_items', census['scene_items'], 'drawn_items', census['drawn_items'])
head = json.load(open(os.path.join(ROOT, 'unit6-build/dump/v5g.json')))
for k in ('label', 'look_mode', 'eval_mode', 'n_frames', 'frame_start', 'frame_end',
          'not_evaluated', 'sha256_before', 'sha256_after'):
    v = head.get(k)
    print('dump', k, len(v) if isinstance(v, list) else v)
print('dump keys', len(head.get('keys') or []), 'channels', len(head.get('channels') or []))
inv = json.load(open(os.path.join(ROOT, 'unit6-build/dump/dump-v5g.json')))
print('inv objects', len(inv.get('objects') or []), 'collections', len(inv.get('collections') or []))
for rel in ('unit6-build/ref/u6-v5g-build-ref.blend',
            'unit6-ravi-v2/v5-prep/Direction-06-Ravi-v5g-baked.blend',
            'unit6-build/dump/dump-v5g.json', 'unit6-build/dump/v5g.json',
            'unit6-build/dump/v5g.mw.f32', 'unit6-build/dump/v5g.col.f32',
            'unit6-build/dump/v5g.pres.u8', 'unit6-build/dump/v5g.ch.f32'):
    p = os.path.join(ROOT, rel)
    print('file', rel, os.path.getsize(p), sha(p))
