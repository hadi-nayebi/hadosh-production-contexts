"""Blender-side draft setup (run with -P). Applies kit/render_preset exactly, then overrides ONLY the resolution
percentage and the Cycles samples (draft parameters, recorded in the chunk manifest; H149), and points output at draft/<unit>/<chunk>/f_####.png.

Usage (render_chunk.sh builds this):
  blender -b <blend> -t 2 -P draft/draft_preset.py [-f OFFGRID_START] -s FIRST_GRID -e END -j STEP -a \
      -- --unit u2 --chunk c03 --step 3 --percent 40 --samples 1
Never saves the .blend. Refuses (exit 2) if the resulting look differs from the final preset in any row
other than the resolution percentage and samples, or if
our library/file path resolution differs from bpy.path.abspath on any datablock.
"""
import os, sys
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import draft_core as D  # noqa: E402
import render_preset    # noqa: E402  (kit, via draft_core path setup)


def _args():
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    out = {}
    for k in ('--unit', '--chunk', '--step', '--percent', '--samples'):
        if k not in a or a.index(k) + 1 >= len(a):
            raise SystemExit('draft_preset: %s required after --' % k)
        out[k[2:]] = a[a.index(k) + 1]
    for k in ('step', 'percent', 'samples'):
        try:
            out[k] = int(out[k])
        except ValueError:
            raise SystemExit('draft_preset: --%s %r not an int' % (k, out[k]))
    return out


def apply_draft(scene, unit, chunk, root=None, percent=None, samples=None):
    render_preset.apply(scene, threads=2)
    r = scene.render
    r.resolution_percentage = D._pct(percent)
    scene.cycles.samples = D._samples(samples)
    problems = D.preset_diff(render_preset.check(scene), percent, samples)
    if problems:
        raise SystemExit('draft_preset REFUSED: ' + '; '.join(problems))
    folder = D.chunk_folder(root or os.path.join(D.PROJECT, 'draft'), unit, chunk)
    os.makedirs(folder, exist_ok=True)
    r.filepath = os.path.join(folder, 'f_')
    r.use_overwrite = False
    r.use_placeholder = True
    r.use_file_extension = True
    return folder


def bind_scene_inputs(folder, unit, chunk, step=None, percent=None, samples=None):
    """DRAFT-PRESET-3: before any frame is drawn, record every file this render reads (libraries direct +
    indirect, used unpacked images/fonts/volumes/caches/clips, kit/render_preset.py + draft scripts) with its
    SHA-256 in the chunk manifest; a changed/added/removed input supersedes the chunk's frames (draft_core)."""
    blend = bpy.data.filepath
    mism = D.abspath_mismatches(bpy.data, blend, bpy.path.abspath)
    if mism:
        raise SystemExit('draft inputs REFUSED: path rule differs from Blender: ' + '; '.join(mism))
    inputs = D.collect_inputs(bpy.data, blend)
    return D.bind_inputs(folder, unit, chunk, blend, inputs, step, percent, samples)


if __name__ == '__main__':
    a = _args()
    folder = apply_draft(bpy.context.scene, a['unit'], a['chunk'], percent=a['percent'], samples=a['samples'])
    b = bind_scene_inputs(folder, a['unit'], a['chunk'], a['step'], a['percent'], a['samples'])
    print('DRAFT INPUTS', b['inputs'], 'files bound; superseded', len(b['superseded']), flush=True)
    r = bpy.context.scene.render
    print('DRAFT SETUP', folder, r.resolution_x * r.resolution_percentage // 100,
          r.resolution_y * r.resolution_percentage // 100, 'samples', bpy.context.scene.cycles.samples, flush=True)
