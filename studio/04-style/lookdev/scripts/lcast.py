"""The cast (designs from the style bible's cast list, redrawn for film scale): heads, builds, clothes, colours.
Skin, hair and cloth values are chosen so each figure has one mid-light garment that separates from a darker room
(bible section 6) and faces read warm under lamp light."""
HER = dict(name='her', arm=0.88, hand=0.94, scale=1.0, bw=1.0, top='jumper', top_col='#4F8C70', bottom='trousers', bottom_col='#3C4360',
           shoe_col='#5A3A2A',
           head=dict(skin='#E9B497', nose=0.85, hair='bob', hair_col='#4A3024', eye='#5A3A26', lip='#A8545A', blush=0.35))
NEIGHBOUR = dict(name='neighbour', arm=0.88, hand=0.94, scale=1.03, bw=1.0, top='blouse', top_col='#E07A64', bottom='skirt', bottom_col='#5A3550',
                 shoe_col='#2E2428',
                 head=dict(skin='#9A6448', nose=0.95, hair='bun', hair_col='#221A1A', eye='#2E1E18', lip='#7E3A3E',
                           blush=0.22, blush_col='#B0584E', face_w=1.02))
GRANDFATHER = dict(name='grandfather', scale=1.02, bw=1.05, bd=1.08, belly=1.12, top='jumper', top_col='#B8925E',
                   bottom='trousers', bottom_col='#6A6A72', shoe_col='#3E302A',
                   head=dict(skin='#E2A88E', nose=1.15, chin=0.95, face_w=1.04, hair='bald_sides', hair_col='#DCD6CE',
                             brow_col='#E8E2DA', brow_w=1.45, glasses=True, eye='#4A5A6A', lip='#A0605A', blush=0.30,
                             ears=True))
FATHER = dict(name='father', scale=1.11, bw=1.12, top='shirt', top_col='#B05A3C', bottom='trousers', bottom_col='#3A4258',
              shoe_col='#2E2622',
              head=dict(skin='#C58E6A', nose=1.05, jaw=1.08, chin=1.05, hair='short', hair_col='#2E2220', eye='#3A2618',
                        lip='#94564A', blush=0.18, brow_w=1.2))
MOTHER = dict(name='mother', arm=0.88, hand=0.94, scale=1.04, bw=1.0, top='jumper', top_col='#3E7E84', bottom='trousers', bottom_col='#5A5660',
              shoe_col='#3A2E30',
              head=dict(skin='#D9A07E', nose=0.92, hair='ponytail', hair_col='#5A2E22', eye='#4A2E20', lip='#A44E52', blush=0.30))
SON = dict(name='son', scale=0.80, bw=1.0, head_scale=1.10, top='hoodie', top_col='#E8B640', bottom='trousers',
           bottom_col='#40506E', shoe_col='#C8C4BE',
           head=dict(skin='#C9946E', nose=0.8, chin=0.9, cheek=1.12, hair='curls', hair_col='#3A2820', eye='#3A2418',
                     lip='#A05A50', blush=0.32))
TEAM_W = dict(name='team_woman', arm=0.88, hand=0.94, scale=1.05, bw=1.0, top='jumper', top_col='#7A68A8', bottom='trousers', bottom_col='#33343F',
              shoe_col='#3A2E2A',
              head=dict(skin='#F0C2A4', nose=0.9, hair='ponytail', hair_col='#7A4E30', glasses=True, eye='#4E6A50',
                        lip='#B05A5E', blush=0.32))
TEAM_M1 = dict(name='team_man_cream', scale=1.12, bw=1.10, top='shirt', top_col='#E6DCC6', bottom='trousers',
               bottom_col='#5E4E44', shoe_col='#3A2C26',
               head=dict(skin='#D8A27E', nose=1.05, jaw=1.05, hair='short', hair_col='#3A2A22', eye='#3A2A1E', lip='#9A5A50',
                         blush=0.18, brow_w=1.15))
TEAM_M2 = dict(name='team_man_hoodie', scale=1.10, bw=1.12, top='hoodie', top_col='#4A6A9A', bottom='trousers',
               bottom_col='#55565E', shoe_col='#2A2A2E',
               head=dict(skin='#8E5E44', nose=1.0, jaw=1.06, hair='short', hair_col='#1E1818', glasses=True, beard=True,
                         beard_col='#30241E', eye='#2A1A14', lip='#6E3A36', blush=0.15, blush_col='#A85A48', brow_w=1.2))
CAST = [HER, NEIGHBOUR, GRANDFATHER, FATHER, MOTHER, SON, TEAM_W, TEAM_M1, TEAM_M2]
