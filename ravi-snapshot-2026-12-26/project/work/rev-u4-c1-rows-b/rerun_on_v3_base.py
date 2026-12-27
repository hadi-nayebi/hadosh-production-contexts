"""Rerun the builder's check_rows_b.main on the pre-merge spec copy (spec-v3 = work/u4-spec-merge/spec-before, sha-verified).
Run from PROJ under cpulock. Args passed through (e.g. --fill X)."""
import os, sys
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'work/u4-c1-rows-b'))
import check_rows_b as C
C.U4 = os.path.join(ROOT, 'work/rev-u4-c1-rows-b/u4')
argv = sys.argv[1:]
if '--fill' not in argv:
    argv += ['--fill', os.path.join(ROOT, 'unit4-build/spec-rows-B-fill.json')]
argv += ['--dump', os.path.join(ROOT, 'unit4-build/dump')]
sys.exit(C.main(argv))
