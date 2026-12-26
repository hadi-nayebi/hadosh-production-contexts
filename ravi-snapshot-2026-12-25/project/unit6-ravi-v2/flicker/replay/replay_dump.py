# Rebuild the pre-arrow state of v2 (base + item 33 + item 32, the only steps before arrows that touch
# heads), apply the arrow standard WITHOUT separation, then dump. In memory only; never saved.
import sys, runpy
D = '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v2/flicker/'
out = sys.argv[sys.argv.index('--') + 1]
keep = sys.argv[:]
sys.argv = ['blender', '--', '1322']
runpy.run_path(D + 'replay/c33.py', run_name='__main__')
runpy.run_path(D + 'replay/c32.py', run_name='__main__')
sys.argv = ['blender', '--', out, 'nosep']
runpy.run_path(D + 'dump_heads.py', run_name='__main__')
