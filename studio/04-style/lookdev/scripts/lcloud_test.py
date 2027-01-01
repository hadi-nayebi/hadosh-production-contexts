import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lscene as S
import lcloud as LC
import lcloud_obj as CO
view = sys.argv[sys.argv.index('--view') + 1] if '--view' in sys.argv else 'eye'
pct = int(sys.argv[sys.argv.index('--pct') + 1]) if '--pct' in sys.argv else 50
spp = int(sys.argv[sys.argv.index('--spp') + 1]) if '--spp' in sys.argv else 16
out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
act = 'night' if view == 'night' else 'dusk'
sc = S.scene('ct', spp=spp, pct=pct, night=(act == 'night'))
T = (LC.CC[0], LC.CC[1], 880.0)
if view in ('eye', 'night'):
    S.cam_from(T, 315.0, 2700.0, 850.0, 32.0)
elif view == 'street':
    S.cam_from(T, 312.0, 2100.0, 1.7, 22.0, aim_z=760.0, off=(0, -60))
elif view == 'sea':
    S.cam_from(T, 312.0, 8000.0, 20.0, 70.0, aim_z=700.0, off=(0, -120))
elif view == 'above':
    S.cam_from(T, 312.0, 3400.0, 3900.0, 32.0, aim_z=700.0)
S.plane('ground', 0.0, 80000.0, S.prelit('g', '#2E2A40' if act == 'dusk' else '#14152A', haze_scale=1.0), centre=LC.CC)
CO.cloud_object(act)
S.render(out or os.path.join(S.RENDERS, 'test_%s.png' % view))
