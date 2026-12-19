# Authoring aid (not part of the film): the 2017 building's street face in the soft city's palette (round 14).
# r14 stills (74 s): among the Blender-rendered plaster blocks of the old-town street, the 2017 facade plate (the night-blue stone of
# rounds 4-13) read as a cold box, and it is the building the camera goes into. Its wall pixels are regraded per channel by the ratio
# between its neighbours' rendered wall and the plate as the film showed it (neighbour 86, 67, 74 against plate 51, 51, 72, both measured
# on the 74 s still after the grade), so it reads as one more plaster block of the same street; its grain, joints and window cut-out stay.
from PIL import Image
A = '/home/claude/q4/wt/assets/world/'
K = (86/51, 67/51, 74/72)
im = Image.open(A + 'facade_2017_soft.png').convert('RGBA'); px = im.load()
for y in range(im.size[1]):
    for x in range(im.size[0]):
        r, g, b, a = px[x, y]
        if a: px[x, y] = (min(255, round(r*K[0])), min(255, round(g*K[1])), min(255, round(b*K[2])), a)
im.save(A + 'facade_2017_warm.png'); print('facade_2017_warm.png', im.size)
