"""A05 Unit 5: world-fixed arrow sizes. Run AFTER A04 (head directions) on the Unit 5 v7 working file:
  A_SAVE=<new>.blend blender -b <v7 after A04>.blend -t 2 --python a05_u5_arrow_world.py
See arrow_world_core.py for the rule."""
import sys, os
sys.argv += [] if '--' in sys.argv else ['--']
sys.argv += ['--unit', 'u5']
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arrow_world_baked
arrow_world_baked.main()
