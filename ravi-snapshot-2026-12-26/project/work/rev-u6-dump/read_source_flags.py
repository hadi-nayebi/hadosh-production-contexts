"""REV-U6-DUMP: read-only source flags the extract did not carry. Never saves.
Run: flock -w 600 render-slot/blender.lock ~/workspace/tools/blender-4.3.2/blender -b unit6-ravi-v2/v5-prep/Direction-06-Ravi-v5g-baked.blend --factory-startup -t 2 --python-exit-code 1 -P work/rev-u6-dump/read_source_flags.py"""
import bpy, json
sc = bpy.context.scene
out = {}
out['scene'] = sc.name
out['collections'] = [{'name': c.name, 'objects': len(c.objects),
                       'children': [ch.name for ch in c.children],
                       'hide_render': bool(c.hide_render),
                       'hide_viewport': bool(c.hide_viewport)}
                      for c in bpy.data.collections]
def walk(lc, path):
    rows = [{'path': path + '/' + lc.name, 'exclude': bool(lc.exclude),
             'hide_viewport': bool(lc.hide_viewport),
             'collection_hide_render': bool(lc.collection.hide_render)}]
    for ch in lc.children:
        rows += walk(ch, path + '/' + lc.name)
    return rows
out['view_layers'] = [{'name': vl.name, 'use': bool(vl.use),
                       'layer_collections': walk(vl.layer_collection, '')}
                      for vl in sc.view_layers]
vs = sc.view_settings
out['view_settings'] = {k: getattr(vs, k) for k in
                        ('view_transform', 'look', 'exposure', 'gamma')}
out['display'] = sc.display_settings.display_device
out['render'] = {'engine': sc.render.engine, 'fps': sc.render.fps,
                 'res': [sc.render.resolution_x, sc.render.resolution_y,
                         sc.render.resolution_percentage],
                 'film_transparent': bool(sc.render.film_transparent),
                 'use_compositing': bool(sc.render.use_compositing),
                 'use_sequencer': bool(sc.render.use_sequencer),
                 'motion_blur': bool(sc.render.use_motion_blur)}
out['markers'] = [[m.name, m.frame, m.camera.name if m.camera else None]
                  for m in sc.timeline_markers]
out['objects'] = len(bpy.data.objects)
out['camera'] = sc.camera.name if sc.camera else None
# animated collection/scene hide or look? any fcurve on those datablocks
def anim_paths(idblock):
    ad = getattr(idblock, 'animation_data', None)
    if not ad:
        return []
    rows = []
    if ad.action:
        rows += [fc.data_path for fc in ad.action.fcurves]
    for tr in ad.nla_tracks:
        rows.append('NLA:' + tr.name)
    rows += ['DRIVER:' + d.data_path for d in ad.drivers]
    return rows
out['scene_anim'] = anim_paths(sc)
out['collection_anim'] = {c.name: anim_paths(c) for c in bpy.data.collections
                          if anim_paths(c)}
print('REVFLAGS ' + json.dumps(out, ensure_ascii=False))
