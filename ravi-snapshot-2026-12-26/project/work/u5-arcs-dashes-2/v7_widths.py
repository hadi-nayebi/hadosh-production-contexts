"""U5-ARCS-DASHES-2: screen widths of the v7 bend pieces measured with the real
screen-floors check on the v7 dump + ref blend geometry. GEN rebuilds the same
world geometry rigidly rotated (F1) with the camera path rotated with it, so v7
screen widths carry to GEN up to the camera-rig refit deviation."""
import hashlib, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'unit3-build'))
import check_screen_floors as C, screen_floors_geom as G
names = ['Common run', 'Glow run | canoe', 'Glow run | houseboat', 'Mean • shaft',
         'Mean • head', 'Arc | canoe 32', 'Arc | houseboat 32', 'Shaft | canoe', 'Head | canoe']
blend = os.path.join(ROOT, 'unit5-build/ref/u5-v7-build-ref.blend')
geom = G.extract(blend, os.path.join(ROOT, 'work/u5-arcs-dashes-2/scratch'), names)
els = []
for n in names:
    g = geom[n]
    if n in ('Mean • head', 'Head | canoe'):
        els.append(dict(object=n, kind='head', **C.head_from_verts(g['verts'], n)))
    else:
        els.append(dict(object=n, kind='line', **C.line_from_mesh(g['verts'], n)))
sha = hashlib.sha256(open(blend, 'rb').read()).hexdigest()
table = C.finish_table(els, [{'path': 'unit5-build/ref/u5-v7-build-ref.blend', 'sha256': sha}])
dump = C.load_dump(os.path.join(ROOT, 'unit5-build/dump'), 'v7', names)
ok, problems, stats = C.check_screen_floors(table, dump)
print('ok', ok)
for p in problems: print('FAIL', p)
for n, st in stats.items():
    print(n, {k: st[k] for k in ('frames_drawn', 'frames_judged', 'min_width_px',
          'min_width_frame', 'min_length_px', 'min_base_px', 'frames_below') if k in st})
