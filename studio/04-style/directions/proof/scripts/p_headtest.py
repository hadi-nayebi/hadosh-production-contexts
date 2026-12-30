"""proof v3 head test rig: her (typing, KF01 lamps) and the neighbour (phone, talk) from the KF01 camera angle,
front and profile, close up; 960x540 each, 16 spp. usage: python3.13 p_headtest.py [tag]"""
import sys, math, numpy as np, bpy
import pkit as K
D, A = K.D, K.A
tag = sys.argv[1] if len(sys.argv) > 1 else 't'
sc = K.scene('HT', spp=16, pct=50)
D.world_color('#3A3040', 1.0)
HER = np.array([0.0, 0.0, 0.0]); YAW = -4.0
fw = np.array([math.sin(math.radians(YAW)), -math.cos(math.radians(YAW)), 0.0])
SCREEN = HER + fw * 0.70 + np.array([0, 0, 1.00])
DLAMP = HER + np.array([-1.0, 1.8, 1.25])
lamps = [(SCREEN, '#DCE6FA', 2.9, 0.45, 0.15), (DLAMP, '#FFC27A', 1.1, 0.9, 0.35)]
objs = K.person_lit('her', 'typing', 'curious', tuple(HER), YAW, lamps, amb=('#5E4E60', 0.24),
                    rim=((-0.48, 0.86, 0.3), '#FFC79A', 0.34), tag='her', haze=20.0, screen_col='#E6F0FA')
NB = np.array([3.0, 0.0, 0.0])
lamps2 = [(NB + np.array([0.3, -0.6, 1.5]), '#C8D2F0', 1.2, 1.5, 0.3), (NB + np.array([0.12, -0.12, 1.42]), '#BCD4FF', 1.0, 0.25, 0.2)]
objs2 = K.person_lit('phone', 'phone', 'talk', tuple(NB), 14.0, lamps2, amb=('#6A5A70', 0.35), tag='nb', haze=20.0)
bpy.context.view_layer.update()
head = np.array([o.matrix_world @ v.co for o in objs if o.type == 'MESH' and o.name.endswith('_eye') for v in o.data.vertices]).mean(0)
head2 = np.array([o.matrix_world @ v.co for o in objs2 if o.type == 'MESH' and o.name.endswith('_eye') for v in o.data.vertices]).mean(0)
out = []
# KF01: camera 11.5 m in front, 7.1 m to +x, 1.6 m up (bearing -31.7 from her facing axis), seen close (600 mm equiv)
views = [('kf01', head, (7.1, -11.5, 1.65), 600), ('front', head, (0.0, -6.0, 0.2), 400), ('profile', head, (6.0, -0.6, 0.2), 400),
         ('nb', head2, (-2.2, -9.0, 0.6), 520)]
for nm, h, off, lens in views:
    pos = h + np.array(off)
    d = h - pos
    c = D.Cam(pos, math.degrees(math.atan2(d[0], d[1])), math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), lens)
    D.camera(c, clip=(0.05, 100))
    p = f'/tmp/ht/{tag}_{nm}.png'
    D.render(p); out.append(p)
from PIL import Image
ims = [Image.open(p) for p in out]
W_, H_ = ims[0].size
sheet = Image.new('RGB', (W_ * 2, H_ * 2))
for i, im in enumerate(ims):
    sheet.paste(im, ((i % 2) * W_, (i // 2) * H_))
sheet.save(f'/tmp/ht/{tag}_sheet.png')
print('SHEET', f'/tmp/ht/{tag}_sheet.png')
