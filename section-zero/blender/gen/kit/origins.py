"""Sensible physical origins (Hadi: things come OUT of something that makes sense, never from nowhere).

An origin is a named source object plus a local offset, so it follows the source if the source moves.
Unit 1/2 measured launch points are kept as reference precedent.
"""
# world-space launch points measured in Units 1 and 2 (apply_v5.py, apply_u2v1.py)
PRECEDENT = {
    ('unit1', 'word'):    dict(source='open dictionary (gutter, just above the pages)', world=(-2.33, 0.98, 0.40)),
    ('unit1', 'english'): dict(source='open dictionary (right-hand page)', world=(-1.70, 1.02, 0.40)),
    ('unit1', 'number'):  dict(source='CRT screen face, just in front of the glass', world=(3.50, 0.84, 1.21)),
    ('unit2', 'word'):    dict(source='closed dictionary, front page edge', world=(-2.36, 0.05, 0.45)),
    ('unit2', 'word_tall'): dict(source='closed dictionary, lower in the page block (tall cards)', world=(-2.30, 0.04, 0.22)),
}
# what kind of asset comes out of what kind of source (the common-sense rule)
SOURCE_FOR_KIND = dict(word='dictionary / book', english='dictionary / book', number='CRT screen or a printed number',
                       tag='the object it labels', card='dictionary / book', diagram='CRT screen')

def origin_point(source_obj, local_offset=(0.0, 0.0, 0.0), frame=None):
    """World point at a local offset from a source object (follows the source's animation)."""
    import bpy
    from mathutils import Vector
    if frame is not None:
        bpy.context.scene.frame_set(frame)
    return source_obj.matrix_world @ Vector(local_offset)

def require_origin(asset_kind, source_name):
    """Refuse 'from nowhere': every flight must name its source. Returns a one-line record for the changes log."""
    if not source_name:
        raise ValueError('asset kind %r has no physical origin; expected %s' % (asset_kind, SOURCE_FOR_KIND.get(asset_kind, 'a sensible source')))
    return '%s comes out of %s' % (asset_kind, source_name)
