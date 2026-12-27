"""kit/photo_apply.py: apply a re-exposed photograph to a built GEN blend (U3-PHOTO-APPLY).

Why this exists (SCREENSHOT-TRACE G2, work/u3-c5-photo-prep/README.md): the B033
photo print's picture is a packed image rendered by the old compositor from old
boat positions. GEN moves the boats and renders Cycles, so the print must show
an exposure re-rendered from the GEN scene itself (unit3-build/photo_reexpose.py,
judged by unit3-build/check_photo_reexpose.py). This module is the apply step:
it points the print material's image node at the exposure file, packs it into
the blend, and writes an apply record binding every input that decided the
picture. The library is never touched, so earlier chunks (which never show the
print) keep their manifests and pins.

Why apply-after-build, not a build_unit layer: the exposure is rendered FROM
the chunk blend that contains the capture frame, so that blend must be built
first. A build-time layer refusing a missing exposure would deadlock the first
C5 build; a layer silently keeping the packed picture would draft the old
image. The C5 order is: build blend -> dump -> re-expose -> check -> apply
(this module, inside Blender) -> redraw draft -> record the plain-Python
`check` below beside the draft. No apply record = the check FAILs by name, so
the old packed picture cannot reach delivery.

Render kind: draft builds apply the draft exposure (512x288, samples 1, the
draft policy), the final queue applies the final exposure (1280x720) to the
final blend before rendering. The kind is an explicit argument, recorded in
the apply record, and `check --kind` refuses a record of the other kind.

Usage inside Blender (apply, saves the blend in place, writes the record):
  blender -b <GEN.blend> --factory-startup -t 2 --python-exit-code 1 \
    -P kit/photo_apply.py -- apply --spec unit3-build/spec/photo.json \
    --kind draft [--exposure-dir work/u3-photo-reexpose]
Usage in plain Python (judge, exit 0 PASS / 1 FAIL by name):
  python3 kit/photo_apply.py check --spec unit3-build/spec/photo.json \
    --kind draft --blend <GEN.blend> [--record <blend>.photo-apply.json]

Method: reproducible builds -- the output (blend + record) is bound to every
input that decides it (spec entry, exposure manifest, exposure image bytes,
source blend bytes); a re-run after any input changes refuses instead of
keeping stale output (https://reproducible-builds.org). Shared library assets
stay linked; the one material that must differ gets a local copy in the shot
(Blender manual, Linked Libraries / Library Overrides).
"""
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KINDS = ('draft', 'final')
SPEC_KEYS = {'_note', 'material', 'surfaces', 'capture_frame', 'capture_source',
             'exposure_dir', 'manifest', 'images', 'resolutions', 'source_blend'}
# source_blend (optional, Dec 26 2026, Hadi 18:28 "the photo is missing" in Unit 5): a print shown in a LATER
# unit is exposed from another unit's blend (Unit 5 Memory 01 = Unit 3 C5, Memory 02 = Unit 4 C1). Then the
# manifest is bound to that source blend, not to the shot that shows the print.
OPTIONAL_SPEC_KEYS = {'_note', 'source_blend'}
OPTIONAL_RECORD_KEYS = {'source_blend', 'source_blend_sha256', 'stale_binding'}
RECORD_KEYS = {'job', 'kind', 'spec', 'spec_sha256', 'material', 'surfaces',
               'capture_frame', 'exposure_manifest', 'exposure_manifest_sha256',
               'image', 'image_sha256', 'old_image', 'applied_material', 'blend',
               'blend_sha256_before', 'blend_sha256_after', 'already_applied',
               'source_blend', 'source_blend_sha256', 'stale_binding'}


class PhotoApplyError(Exception):
    """Refusal by name: the message says exactly what is wrong."""


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def _is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def _rel_path(v, what):
    if not isinstance(v, str) or not v or os.path.isabs(v):
        raise PhotoApplyError('%s must be a non-empty project-relative path, got %r' % (what, v))
    parts = v.replace('\\', '/').split('/')
    if '..' in parts or '' in parts:
        raise PhotoApplyError('%s must not contain .. or empty components: %r' % (what, v))
    return v


def validate_spec(spec):
    """The spec entry, judged exactly: unknown/missing keys and wrong shapes refuse."""
    if not isinstance(spec, dict):
        raise PhotoApplyError('photo spec must be a JSON object, got %r' % type(spec).__name__)
    extra = sorted(set(spec) - SPEC_KEYS)
    missing = sorted((SPEC_KEYS - OPTIONAL_SPEC_KEYS) - set(spec))
    if extra:
        raise PhotoApplyError('photo spec has unknown keys %s (builder would ignore them)' % extra)
    if missing:
        raise PhotoApplyError('photo spec is missing keys %s' % missing)
    if not isinstance(spec['material'], str) or not spec['material']:
        raise PhotoApplyError('photo spec material must be a non-empty string, got %r' % (spec['material'],))
    surfaces = spec['surfaces']
    if (not isinstance(surfaces, list) or not surfaces
            or any(not isinstance(s, str) or not s for s in surfaces)
            or len(set(surfaces)) != len(surfaces)):
        raise PhotoApplyError('photo spec surfaces must be a non-empty list of unique names, got %r' % (surfaces,))
    if not _is_int(spec['capture_frame']) or spec['capture_frame'] < 1:
        raise PhotoApplyError('photo spec capture_frame must be a positive int, got %r' % (spec['capture_frame'],))
    if not isinstance(spec['capture_source'], str) or not spec['capture_source']:
        raise PhotoApplyError('photo spec capture_source must name where the frame was derived from')
    _rel_path(spec['exposure_dir'], 'photo spec exposure_dir')
    if 'source_blend' in spec:
        _rel_path(spec['source_blend'], 'photo spec source_blend')
    _rel_path(spec['manifest'], 'photo spec manifest')
    for field in ('images', 'resolutions'):
        v = spec[field]
        if not isinstance(v, dict) or sorted(v) != sorted(KINDS):
            raise PhotoApplyError('photo spec %s must have exactly the kinds %s, got %r'
                                  % (field, list(KINDS), v))
    for kind in KINDS:
        _rel_path(spec['images'][kind], 'photo spec images.%s' % kind)
        r = spec['resolutions'][kind]
        if (not isinstance(r, list) or len(r) != 2
                or any(not _is_int(x) or x < 1 for x in r)):
            raise PhotoApplyError('photo spec resolutions.%s must be [width, height] positive ints, got %r'
                                  % (kind, r))
    return spec


def load_spec(path):
    try:
        with open(path) as f:
            spec = json.load(f)
    except (OSError, ValueError) as e:
        raise PhotoApplyError('photo spec unreadable: %s (%s)' % (path, e))
    return validate_spec(spec)


def validate_kind(kind):
    if kind not in KINDS:
        raise PhotoApplyError('render kind must be one of %s, got %r' % (list(KINDS), kind))
    return kind


def exposure_paths(spec, exposure_dir=None):
    """(manifest_path, {kind: image_path}) absolute, from the spec entry."""
    base = os.path.join(ROOT, exposure_dir or spec['exposure_dir'])
    return (os.path.join(base, spec['manifest']),
            {k: os.path.join(base, spec['images'][k]) for k in KINDS})


def validate_manifest(spec, manifest, kind, source_blend_sha256, image_path):
    """Judge the exposure manifest against the spec entry and the actual bytes.

    Every mismatch refuses by name: wrong capture frame, exposure rendered
    from another blend, wrong-kind image, image bytes changed since exposure.
    Returns the manifest's image entry for `kind`.
    """
    validate_kind(kind)
    if not isinstance(manifest, dict):
        raise PhotoApplyError('exposure manifest must be a JSON object, got %r' % type(manifest).__name__)
    frame = manifest.get('capture_frame')
    if not _is_int(frame) or frame != spec['capture_frame']:
        raise PhotoApplyError('exposure capture_frame %r != spec capture_frame %d '
                              '(wrong-frame exposure refused)' % (frame, spec['capture_frame']))
    if manifest.get('blend_sha256') != source_blend_sha256:
        raise PhotoApplyError('exposure was rendered from blend %s, not this blend %s '
                              '(stale exposure refused)'
                              % (str(manifest.get('blend_sha256'))[:12], source_blend_sha256[:12]))
    camera = manifest.get('camera')
    if not isinstance(camera, str) or not camera:
        raise PhotoApplyError('exposure manifest names no camera: %r' % (camera,))
    images = manifest.get('images')
    if not isinstance(images, dict) or sorted(images) != sorted(KINDS):
        raise PhotoApplyError('exposure manifest images must have exactly the kinds %s, got %r'
                              % (list(KINDS), sorted(images) if isinstance(images, dict) else images))
    entry = images[kind]
    if not isinstance(entry, dict):
        raise PhotoApplyError('exposure manifest images.%s must be an object, got %r' % (kind, entry))
    if entry.get('path') != spec['images'][kind]:
        raise PhotoApplyError('exposure manifest images.%s path %r != spec %r'
                              % (kind, entry.get('path'), spec['images'][kind]))
    if entry.get('resolution') != spec['resolutions'][kind]:
        raise PhotoApplyError('exposure images.%s resolution %r != spec %r '
                              '(wrong render-kind exposure refused)'
                              % (kind, entry.get('resolution'), spec['resolutions'][kind]))
    if not os.path.isfile(image_path):
        raise PhotoApplyError('exposure image missing: %s' % image_path)
    actual = sha256_file(image_path)
    if entry.get('sha256') != actual:
        raise PhotoApplyError('exposure image %s sha256 %s != manifest %s '
                              '(image changed since exposure)'
                              % (image_path, actual[:12], str(entry.get('sha256'))[:12]))
    return entry


def load_manifest(path):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError) as e:
        raise PhotoApplyError('exposure manifest unreadable: %s (%s)' % (path, e))


def check_record(spec, spec_path, kind, blend_path, record, exposure_dir=None):
    """Plain-Python judge: does this blend carry the applied exposure of `kind`?

    The record is the evidence apply wrote after asserting the swap inside
    Blender; here every binding is re-checked against live bytes. A missing
    record is the known-bad: the old packed picture may still be showing.
    Returns a list of problems (empty = PASS).
    """
    validate_kind(kind)
    if record is None:
        return ['no photo-apply record for %s: the old packed picture may still be showing '
                '(run kit/photo_apply.py apply --kind %s inside Blender first)' % (blend_path, kind)]
    problems = []
    if not isinstance(record, dict):
        return ['photo-apply record must be a JSON object, got %r' % type(record).__name__]
    extra = sorted(set(record) - RECORD_KEYS)
    missing = sorted(RECORD_KEYS - OPTIONAL_RECORD_KEYS - set(record))
    if extra:
        problems.append('photo-apply record has unknown keys %s' % extra)
    if missing:
        problems.append('photo-apply record is missing keys %s' % missing)
    if record.get('kind') != kind:
        problems.append('photo-apply record kind %r != requested kind %r '
                        '(wrong render-kind exposure)' % (record.get('kind'), kind))
    applied = record.get('applied_material')
    if not (isinstance(applied, str) and (applied == spec['material'] or
            (applied.startswith(spec['material'] + '.')
             and applied[len(spec['material']) + 1:].isdigit()))):
        problems.append('photo-apply record applied_material %r is not %r or its local copy'
                        % (applied, spec['material']))
    if record.get('material') != spec['material'] or record.get('surfaces') != spec['surfaces']:
        problems.append('photo-apply record material/surfaces %r/%r != spec %r/%r'
                        % (record.get('material'), record.get('surfaces'),
                           spec['material'], spec['surfaces']))
    if record.get('capture_frame') != spec['capture_frame']:
        problems.append('photo-apply record capture_frame %r != spec %d'
                        % (record.get('capture_frame'), spec['capture_frame']))
    if os.path.isfile(spec_path) and record.get('spec_sha256') != sha256_file(spec_path):
        problems.append('photo spec changed since apply (record spec_sha256 stale)')
    if not os.path.isfile(blend_path):
        problems.append('blend missing: %s' % blend_path)
    elif record.get('blend_sha256_after') != sha256_file(blend_path):
        problems.append('blend changed since photo apply (record blend_sha256_after stale): '
                        're-apply or the picture is unproven')
    manifest_path, image_paths = exposure_paths(spec, exposure_dir)
    if record.get('exposure_manifest') != os.path.relpath(manifest_path, ROOT):
        problems.append('photo-apply record exposure_manifest %r != spec %r'
                        % (record.get('exposure_manifest'), os.path.relpath(manifest_path, ROOT)))
    elif os.path.isfile(manifest_path) and \
            record.get('exposure_manifest_sha256') != sha256_file(manifest_path):
        problems.append('exposure manifest changed since apply (re-expose + re-apply)')
    image_path = image_paths[kind]
    if record.get('image') != os.path.relpath(image_path, ROOT):
        problems.append('photo-apply record image %r != spec %s image %r'
                        % (record.get('image'), kind, os.path.relpath(image_path, ROOT)))
    elif os.path.isfile(image_path) and record.get('image_sha256') != sha256_file(image_path):
        problems.append('exposure image changed since apply (re-apply)')
    old = record.get('old_image')
    if not isinstance(old, dict) or old.get('name') == spec['images'][kind]:
        problems.append('photo-apply record old_image %r does not name the replaced picture' % (old,))
    return problems


# ------------------------------------------------------------------ Blender side
def _tex_image_nodes(material):
    if not getattr(material, 'use_nodes', False) or material.node_tree is None:
        raise PhotoApplyError('material %r has no node tree: cannot point its image node'
                              % material.name)
    return [n for n in material.node_tree.nodes if n.bl_idname == 'ShaderNodeTexImage']


def source_binding(spec, manifest, allow_stale=False):
    """Cross-unit print: the sha the manifest must carry, judged on the SOURCE blend named by the spec.
    Accepted: the source blend's current bytes, or (the source itself had this print applied, Unit 3 C5) the
    `blend_sha256_before` of the source's own photo-apply record whose `after` is the current bytes.
    Returns (sha_to_accept, source_sha, stale). A rebuilt source refuses by name unless allow_stale (as-is
    builds only: Hadi's 16:32 order shows the exact current state, the staleness goes on the skip list)."""
    src = os.path.join(ROOT, spec['source_blend'])
    if not os.path.isfile(src):
        raise PhotoApplyError('source blend missing: %s' % src)
    cur = sha256_file(src)
    ok = {cur}
    rec = src + '.photo-apply.json'
    if os.path.isfile(rec):
        try:
            r = json.load(open(rec))
        except ValueError:
            r = {}
        b, a = r.get('blend_sha256_before'), r.get('blend_sha256_after')
        if isinstance(b, str) and len(b) == 64 and a == cur:
            ok.add(b)
    m = manifest.get('blend_sha256') if isinstance(manifest, dict) else None
    if isinstance(m, str) and len(m) == 64 and m in ok:
        return m, cur, False
    if allow_stale and isinstance(m, str) and len(m) == 64:
        return m, cur, True
    raise PhotoApplyError('exposure was rendered from source blend %s, source %s is now %s '
                          '(source rebuilt since exposure: re-expose)' % (str(m)[:12], spec['source_blend'], cur[:12]))


def apply_in_blender(bpy, spec, spec_path, kind, exposure_dir=None, allow_stale=False):
    """Swap the print material's image for the exposure, pack, save, record.

    Runs inside Blender with the GEN blend open. Refuses by name on every
    shape it cannot prove: missing/duplicate surface, material mismatch,
    zero or several distinct image nodes, linked mesh data it cannot edit.
    Returns the record dict (also written beside the blend).
    """
    validate_kind(kind)
    blend_path = bpy.data.filepath
    if not blend_path:
        raise PhotoApplyError('no blend open: apply runs on the built GEN blend file')
    if os.path.basename(blend_path).startswith(('Atelier-Ravi-FINAL', 'Atelier-Ravi-FIX1')):
        raise PhotoApplyError('refusing to modify a reference file: %s' % blend_path)
    blend_before = sha256_file(blend_path)
    manifest_path, image_paths = exposure_paths(spec, exposure_dir)
    manifest = load_manifest(manifest_path)
    src_info = None
    if 'source_blend' in spec:
        bind, src_sha, stale = source_binding(spec, manifest, allow_stale)
        src_info = {'source_blend': spec['source_blend'], 'source_blend_sha256': src_sha, 'stale_binding': stale}
        entry = validate_manifest(spec, manifest, kind, bind, image_paths[kind])
    else:
        entry = validate_manifest(spec, manifest, kind, blend_before, image_paths[kind])

    surfaces = []
    for name in spec['surfaces']:
        hits = [o for o in bpy.data.objects if o.name == name and o.library is None]
        if len(hits) != 1:
            raise PhotoApplyError('surface %r: %d editable objects in the shot, need exactly 1'
                                  % (name, len(hits)))
        surfaces.append(hits[0])

    # Every slot on every declared surface that carries the declared material,
    # and no surface may carry a different material in its place.
    # Real bpy MaterialSlot has link/material/name only, no index attribute:
    # the slot index comes from enumerating material_slots (REV-U3-PHOTO-APPLY).
    slots = []
    for ob in surfaces:
        named = [(i, s) for i, s in enumerate(ob.material_slots)
                 if s.material is not None and s.material.name == spec['material']]
        if not named:
            raise PhotoApplyError('surface %r carries no material %r (slots: %s)'
                                  % (ob.name, spec['material'],
                                     [s.material.name if s.material else None
                                      for s in ob.material_slots]))
        slots.extend((ob, i, s) for i, s in named)
    materials = {s.material.name: s.material for _, _, s in slots}
    if len(materials) != 1:
        raise PhotoApplyError('surfaces carry %d distinct %r materials, need 1'
                              % (len(materials), spec['material']))
    material = next(iter(materials.values()))

    nodes = _tex_image_nodes(material)
    if not nodes:
        raise PhotoApplyError('material %r has no image node: the picture is not an image swap'
                              % material.name)
    old_images = {(n.image.name if n.image else None) for n in nodes}
    if len(old_images) != 1 or None in old_images:
        raise PhotoApplyError('material %r image nodes show %s: need exactly one picture to replace'
                              % (material.name, sorted(str(x) for x in old_images)))
    old = nodes[0].image
    already = (old.name == spec['images'][kind]
               and getattr(old, 'packed_file', None) is not None)
    old_record = {'name': old.name, 'filepath': getattr(old, 'filepath', ''),
                  'packed': getattr(old, 'packed_file', None) is not None}

    if not already:
        # A linked material cannot be edited in the shot; the shot gets a local
        # copy (library untouched, earlier chunks unaffected).
        if material.library is not None:
            local = material.copy()
            local.name = spec['material']
            for ob, index, slot in slots:
                if slot.link == 'OBJECT':
                    slot.material = local
                elif ob.data is not None and ob.data.library is None:
                    ob.data.materials[index] = local
                elif ob.library is None:
                    # Real C5 shape (U3-GEN-C5): the surface is a library-
                    # override object in the shot, its mesh stays linked and
                    # the slot is DATA-linked. Relink the slot to the object
                    # (Blender manual, Material Slots: link DATA/OBJECT) and
                    # assign the local copy there; mesh and library untouched.
                    slot.link = 'OBJECT'
                    slot.material = local
                    if slot.link != 'OBJECT' or slot.material is not local:
                        raise PhotoApplyError(
                            'surface %r slot %d: OBJECT relink did not take '
                            '(link %r, material %r)' % (ob.name, index, slot.link,
                                slot.material.name if slot.material else None))
                else:
                    raise PhotoApplyError(
                        'surface %r slot %d is DATA-linked to linked mesh %r on a '
                        'non-editable object: cannot assign the local photo material'
                        % (ob.name, index, getattr(ob.data, 'name', None)))
            material = local
            nodes = _tex_image_nodes(material)
        image = bpy.data.images.load(image_paths[kind], check_existing=False)
        image.name = spec['images'][kind]
        image.pack()
        for node in nodes:
            node.image = image
        # Assert the swap in the evaluated material, not just the assignment.
        shown = {(n.image.name if n.image else None) for n in _tex_image_nodes(material)}
        if shown != {spec['images'][kind]}:
            raise PhotoApplyError('after apply, material %r still shows %s' % (material.name, shown))
        bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=True, relative_remap=True)

    record = {
        'job': 'U3-PHOTO-APPLY', 'kind': kind,
        'spec': os.path.relpath(os.path.abspath(spec_path), ROOT),
        'spec_sha256': sha256_file(spec_path),
        'material': spec['material'], 'surfaces': list(spec['surfaces']),
        'capture_frame': spec['capture_frame'],
        'exposure_manifest': os.path.relpath(manifest_path, ROOT),
        'exposure_manifest_sha256': sha256_file(manifest_path),
        'image': os.path.relpath(image_paths[kind], ROOT),
        'image_sha256': entry['sha256'],
        'old_image': old_record, 'applied_material': material.name,
        'blend': os.path.relpath(blend_path, ROOT),
        'blend_sha256_before': blend_before,
        'blend_sha256_after': sha256_file(blend_path),
        'already_applied': bool(already),
    }
    record_path = blend_path + '.photo-apply.json'
    if src_info is not None:      # several prints per shot: one record per print
        record.update(src_info)
        record_path = blend_path + '.photo-apply.%s.json' % os.path.splitext(spec['images'][kind])[0]
    with open(record_path, 'w') as f:
        json.dump(record, f, indent=1, sort_keys=True)
    print('PHOTO-APPLY OK kind=%s frame=%d image=%s already=%s record=%s'
          % (kind, spec['capture_frame'], spec['images'][kind], already, record_path))
    return record


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if '--' in argv:                      # Blender passes its own args before --
        argv = argv[argv.index('--') + 1:]
    if not argv or argv[0] not in ('apply', 'check'):
        print(__doc__)
        return 2
    cmd, rest = argv[0], argv[1:]
    opts = {}
    i = 0
    while i < len(rest):
        if rest[i] in ('--spec', '--kind', '--blend', '--record', '--exposure-dir') \
                and i + 1 < len(rest):
            opts[rest[i][2:].replace('-', '_')] = rest[i + 1]
            i += 2
        else:
            print('PHOTO-APPLY REFUSE: unknown argument %r' % rest[i])
            return 2
    try:
        spec_path = os.path.join(ROOT, opts.get('spec', ''))
        spec = load_spec(spec_path)
        kind = validate_kind(opts.get('kind'))
        if cmd == 'apply':
            import bpy
            apply_in_blender(bpy, spec, spec_path, kind, opts.get('exposure_dir'))
            return 0
        blend_path = os.path.join(ROOT, opts.get('blend', ''))
        record_path = os.path.join(ROOT, opts['record']) if opts.get('record') \
            else blend_path + '.photo-apply.json'
        record = None
        if os.path.isfile(record_path):
            try:
                with open(record_path) as f:
                    record = json.load(f)
            except ValueError as e:
                print('PHOTO-APPLY CHECK FAIL: record unreadable: %s (%s)' % (record_path, e))
                return 1
        problems = check_record(spec, spec_path, kind, blend_path, record)
    except PhotoApplyError as e:
        print('PHOTO-APPLY REFUSE: %s' % e)
        return 1
    if problems:
        for p in problems:
            print('PHOTO-APPLY CHECK FAIL:', p)
        return 1
    print('PHOTO-APPLY CHECK PASS kind=%s blend=%s' % (kind, opts.get('blend')))
    return 0


if __name__ == '__main__':
    sys.exit(main())
