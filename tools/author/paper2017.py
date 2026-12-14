# Authoring aid: prints the 2017 paper's first page onto the sheet on the desk in the Blender room render (room_2017_sharp.webp),
# then makes the out-of-focus copy (room_2017.webp). The title is the only readable text (it is read in S21 when the camera pushes in);
# the author line and the abstract are texture (greyed bars and small type, not meant to be read).
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageEnhance
SRC, OUT_S, OUT_B = sys.argv[1], sys.argv[2], sys.argv[3]
im = Image.open(SRC).convert('RGB')
W, H = im.size
ink = Image.new('L', (W, H), 0)     # ink coverage
d = ImageDraw.Draw(ink)
SERIF_B = '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'
SERIF = '/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf'
CX = 840                              # the sheet's centre line (front face x 586-1100)
ft = ImageFont.truetype(SERIF_B, 58)
for i, line in enumerate(["Attention Is", "All You Need"]):
    w = d.textlength(line, font=ft); d.text((CX - w/2, 250 + i*68), line, font=ft, fill=235)
fa = ImageFont.truetype(SERIF, 17)
for i, line in enumerate(["Ashish Vaswani   Noam Shazeer   Niki Parmar   Jakob Uszkoreit", "Llion Jones   Aidan N. Gomez   Łukasz Kaiser   Illia Polosukhin"]):
    w = d.textlength(line, font=fa); d.text((CX - w/2, 410 + i*24), line, font=fa, fill=150)
fh = ImageFont.truetype(SERIF_B, 20)
w = d.textlength("Abstract", font=fh); d.text((CX - w/2, 500), "Abstract", font=fh, fill=190)
ABS = ("The dominant sequence transduction models are based on complex recurrent or convolutional neural networks that include "
       "an encoder and a decoder. The best performing models also connect the encoder and decoder through an attention mechanism. "
       "We propose a new simple network architecture, the Transformer, based solely on attention mechanisms, dispensing with "
       "recurrence and convolutions entirely. Experiments on two machine translation tasks show these models to be superior in "
       "quality while being more parallelizable and requiring significantly less time to train.")
fb = ImageFont.truetype(SERIF, 15); line, y = '', 536
for word in ABS.split():          # the abstract's real words, as small texture type (not meant to be read on screen)
    if d.textlength(line + ' ' + word, font=fb) > 380 and line:
        d.text((CX - 190, y), line, font=fb, fill=120); line, y = word, y + 20
    else: line = (line + ' ' + word).strip()
d.text((CX - 190, y), line, font=fb, fill=120)
ink = ink.filter(ImageFilter.GaussianBlur(0.6))
dark = Image.new('RGB', (W, H), (28, 24, 20))
out = Image.composite(dark, im, ink)
out.save(OUT_S, quality=92)
blur = ImageEnhance.Brightness(out.filter(ImageFilter.GaussianBlur(11))).enhance(0.62)
blur.save(OUT_B, quality=92)
print('ok', W, H)
