"""The 'billions of searches' wall (review 4, blocker 4: one card repeated 700 times reads as a copy, not as billions of
different questions): 36 distinct search cards, each a real everyday query typed in the search bar over a results page with
its own layout (a picture result, a map, a number answer or plain links) and its own accent. At wall size the text is
texture; what reads is that no two neighbouring cards are the same search.
Out: assets/sprites/search_NN.png (512x320, alpha), same frame and palette as card_search.png."""
import os, random
from PIL import Image, ImageDraw, ImageFont
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../')
Q = ["weather tomorrow", "how far is the moon", "easy pasta recipe", "flights to lisbon", "translate thank you",
     "pharmacy open now", "how to tie a tie", "train times today", "world cup score", "why is the sky blue",
     "5 km in miles", "best hiking boots", "flu symptoms", "bus 42 schedule", "what is a token", "sort a list in python",
     "hotels in rome", "how old is the earth", "dog friendly parks", "time in tokyo", "fix a leaky tap",
     "hello in japanese", "calories in an apple", "movies tonight", "guitar chords", "mortgage calculator",
     "how tall is everest", "coffee near me", "election results", "what is photosynthesis", "design jobs",
     "car insurance quote", "how vaccines work", "sunset time today", "birthday gift ideas", "news today"]
NAVY = (15, 22, 44, 255); CREAM = (240, 228, 205, 255); AMBER = (240, 160, 70, 255)
ACC = [(240,160,70), (120,170,255), (120,205,150), (235,110,95), (190,140,230), (90,200,210)]
f = ImageFont.truetype(R + 'assets/fonts/IBMPlexSans-SemiBold.ttf', 34)
os.makedirs(R + 'assets/sprites', exist_ok=True)
for n, q in enumerate(Q):
    rd = random.Random(n*31+5); acc = ACC[n % len(ACC)]; lay = n % 4
    im = Image.new('RGBA', (512, 320), (0,0,0,0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 6, 505, 313], 26, fill=NAVY, outline=AMBER, width=5)
    d.rounded_rectangle([30, 26, 482, 82], 28, outline=CREAM, width=4)
    d.ellipse([46, 38, 70, 62], outline=AMBER, width=4); d.line([66, 58, 76, 68], fill=AMBER, width=5)
    d.text((88, 34), q if d.textlength(q, font=f) < 380 else q[:22] + '...', font=f, fill=CREAM)
    y = 104
    if lay == 0:   # picture results
        for k in range(3):
            x = 34 + k*150; c = tuple(min(255, int(v*(0.55 + 0.25*k))) for v in acc)
            d.rounded_rectangle([x, y, x+136, y+92], 10, fill=c+(255,))
            d.polygon([(x+12, y+82), (x+60, y+36+rd.randint(-8, 8)), (x+124, y+82)], fill=tuple(int(v*0.6) for v in c)+(255,))
        y += 112
    elif lay == 1:   # map with a pin
        d.rounded_rectangle([34, y, 250, y+150], 12, fill=(40, 52, 78, 255))
        for k in range(5): d.line([34+rd.randint(10, 200), y, 34+rd.randint(10, 200), y+150], fill=(70, 86, 120, 255), width=6)
        d.ellipse([130, y+40, 160, y+70], fill=acc+(255,)); d.polygon([(132, y+62), (158, y+62), (145, y+88)], fill=acc+(255,))
        for k in range(4): d.rounded_rectangle([270, y+8+k*36, 270+rd.randint(120, 200), y+26+k*36], 9, fill=CREAM)
        y = 400
    elif lay == 2:   # one number answer
        d.rounded_rectangle([34, y, 478, y+80], 14, fill=(28, 40, 70, 255))
        d.rounded_rectangle([54, y+20, 54+rd.randint(140, 260), y+60], 12, fill=acc+(255,))
        y += 100
    for k in range(4):
        if y > 280: break
        d.rounded_rectangle([34, y, 34+rd.randint(180, 430), y+20], 10, fill=CREAM if k % 2 == 0 else (175, 168, 155, 255)); y += 36
    im.save(R + f'assets/sprites/search_{n:02d}.png')
print(len(Q), 'cards')
