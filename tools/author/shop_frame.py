# The act 2 shop-window frame (assets/world/window_frame_shop.png): the same 22 px dark frame as window_frame.png, with no transom.
# Round 6: in the four act 2 windows the words fill the whole glass (the person's words on two lines, the answer under them), and the
# transom bar of window_frame.png (at 21% of the height) ran between the two lines of every question (round 5 review, note 1: "how
# far away is the / moon?"). A shop window is one pane, so the bar is dropped rather than the words moved. The 2017 window (act 3)
# keeps its transom: there the arcs and words sit below it.
from PIL import Image, ImageDraw
A = __import__('os').path.join(__import__('os').path.dirname(__file__), '..', '..', 'assets') + '/'
fr = Image.new('RGBA', (1200, 720), (0, 0, 0, 0)); d = ImageDraw.Draw(fr); col = (38, 34, 32, 255); b = 22
for r in ([0, 0, 1199, b], [0, 719-b, 1199, 719], [0, 0, b, 719], [1199-b, 0, 1199, 719]): d.rectangle(r, fill=col)
fr.save(A + 'world/window_frame_shop.png')
