"""Phone-size (400px tiles) contact strip of changed moments from delivered mp4."""
import subprocess as sp, os
W = os.path.expanduser('~/workspace/projects/section-zero-blender/unit4-ravi-v2/')
src = W + 'deliver/Unit-04-Ravi-v3.mp4'
# frame numbers are 1-based local; ffmpeg select n is 0-based
frames = [(5,'axis pills'),(300,'SPEED pill'),(735,'inset photo'),(1139,'item 12 speed glow'),
          (1272,'item 14 underline'),(1514,'item 13 lift'),(1700,'question pause'),(1962,'end')]
os.makedirs(W+'deliver/strip-tiles', exist_ok=True)
tiles = []
for f, label in frames:
    t = W + f'deliver/strip-tiles/f{f:04d}.png'
    sp.run(['ffmpeg','-v','error','-y','-i',src,'-vf',f'select=eq(n\\,{f-1}),scale=400:225',
            '-frames:v','1',t], check=True)
    tiles.append((f,label,t))
# label + tile 3x3 with PIL
from PIL import Image, ImageDraw
cols, rows, tw, th, lh = 2, 4, 400, 225, 22
sheet = Image.new('RGB',(cols*tw, rows*(th+lh)),(20,20,20)); d = ImageDraw.Draw(sheet)
for i,(f,label,t) in enumerate(tiles):
    x,y = (i%cols)*tw, (i//cols)*(th+lh)
    sheet.paste(Image.open(t),(x,y+lh)); d.text((x+6,y+4),f'f{f}  {label}',fill=(255,255,255))
out = W + 'deliver/Unit-04-Ravi-v3-phone-strip.png'; sheet.save(out); print(out, sheet.size)
