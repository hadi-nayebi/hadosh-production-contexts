# Builds the four window interiors of act 2 (assets/world/room_*.webp) and the window frame (window_frame.png)
# from the round-2 Blender renders: the lamp-lit desk (u3/top.webp) and the four devices (u2/*.webp).
# The camera focuses on the window glass, 2.5 m in front of the room, so the room is drawn out of focus (11 px blur at 1600 px):
# the job's words on the glass read first, and the room reads as a warm, lived-in place behind them.
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
A = __import__('os').path.join(__import__('os').path.dirname(__file__), '..', '..', 'assets') + '/'
base = Image.open(A+'u3/top.webp').convert('RGBA'); W, H = base.size; cw = int(H*1.6667); x0 = (W-cw)//2
base = base.crop((x0, 0, x0+cw, H)).resize((1600, 960), Image.LANCZOS)
def dev(name, width, center):
    im = Image.open(A+name).convert('RGBA'); k = width/im.width; im = im.resize((int(im.width*k), int(im.height*k)), Image.LANCZOS)
    return im, (int(center[0]-im.width/2), int(center[1]-im.height))
def shadow(cv, im, pos):
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(im.split()[3].point(lambda v: int(v*0.55)))
    cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)), (pos[0]+10, pos[1]+14))
jobs = {'search': ('u2/laptop.webp', 640, (800, 760)), 'voice': ('u2/tablet.webp', 400, (820, 740)),
        'document': ('u2/paper.webp', 330, (800, 770)), 'language': ('u2/board.webp', 860, (800, 520))}
for k, (f, w, c) in jobs.items():
    cv = ImageEnhance.Brightness(base).enhance(0.8).copy(); im, pos = dev(f, w, c); shadow(cv, im, pos); cv.alpha_composite(im, pos)
    ImageEnhance.Brightness(cv.convert('RGB')).enhance(0.72).filter(ImageFilter.GaussianBlur(11)).save(A+'world/room_%s.webp' % k, quality=88)
fr = Image.new('RGBA', (1200, 720), (0, 0, 0, 0)); d = ImageDraw.Draw(fr); col = (38, 34, 32, 255); b = 22
for r in ([0, 0, 1199, b], [0, 719-b, 1199, 719], [0, 0, b, 719], [1199-b, 0, 1199, 719], [0, 150, 1199, 162]): d.rectangle(r, fill=col)
fr.save(A+'world/window_frame.png')
