"""Proposed grid timings (rule in TIMING-TABLE.md). Same keys as analyze.EVENTS."""
PROPOSED = {
    'U5 A1': dict(unit=5, name='A1', appear=303, word=482, leave=537, allow_long=True, z=False, serves=''),   # unchanged (bounded by photo 02)
    'U5 A2': dict(unit=5, name='A2', appear=694, word=713, leave=880, allow_long=True, z=False, quiet=[(772, 833)], serves=''),  # unchanged
    'U5 B': dict(unit=5, name='B', appear=1634, word=1674, leave=1804, allow_long=True, serves=''),
    'U5 C': dict(unit=5, name='C', appear=2875, word=2913, leave=3001, allow_long=True, serves=''),
    'U6 D2': dict(unit=6, name='D2', appear=515, word=555, leave=653, allow_long=True, z=False, quiet=[(358, 428)], serves=''),
}
