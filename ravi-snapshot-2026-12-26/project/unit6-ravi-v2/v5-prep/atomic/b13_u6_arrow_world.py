"""B13 Unit 6: world-fixed arrow sizes. Run AFTER B6 (head directions) on Direction-06-Ravi-v5 working copy:
  A_SAVE=<new>.blend blender -b <v5 after B6>.blend -t 2 --python b13_u6_arrow_world.py
Shared code: origin-grid/stability/atomic/arrow_world_core.py + arrow_world_baked.py."""
import sys, os
sys.argv += [] if '--' in sys.argv else ['--']
sys.argv += ['--unit', 'u6']
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/origin-grid/stability/atomic'))
import arrow_world_baked
arrow_world_baked.main()
