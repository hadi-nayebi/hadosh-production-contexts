"""Print the u4 retime map film_gate uses (kit/retime_scene.py order_from_pauses): length, source frame of draft 1 and 671."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'draft'))
import film_gate as f
o = f.retime_order(1962, [[119, -9], [1290, -3]])
print('length', len(o), 'draft frame 1 source', o[0], 'draft frame 671 source', o[670])
