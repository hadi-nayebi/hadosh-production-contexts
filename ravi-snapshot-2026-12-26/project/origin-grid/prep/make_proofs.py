"""400px versions, before/after pairs and 3x line-end crops from the peak proof frames."""
import json, glob
from pathlib import Path
from PIL import Image, ImageDraw
P = Path(__file__).parent / 'proofs'
logs = {}
for f in glob.glob(str(Path(__file__).parent / '*/*-bake-log.json')):
    logs[Path(f).parent.name] = json.load(open(f))
def crop_centre(unit, tag):
    l = logs.get(unit, {})
    if unit == 'u5': return l.get('events', {}).get('U5 ' + tag, {}).get('crop_centre')
    return l.get('event', {}).get('crop_centre')
for after in sorted(P.glob('*-after-*.png')):
    stem = after.name.replace('-after-', '-')
    before = P / after.name.replace('-after-', '-before-')
    a = Image.open(after); a.resize((400, 225), Image.LANCZOS).save(P / (stem[:-4] + '-400.png'))
    if before.exists():
        b = Image.open(before)
        pair = Image.new('RGB', (1280, 720 * 2 + 34), (10, 18, 24))
        d = ImageDraw.Draw(pair)
        pair.paste(b, (0, 17)); pair.paste(a, (0, 720 + 34))
        d.text((10, 3), 'BEFORE  ' + stem, fill=(255, 255, 255))
        d.text((10, 720 + 20), 'AFTER (grid baked in)  ' + stem, fill=(255, 255, 255))
        pair.save(P / (stem[:-4] + '-pair.png'))
        pair.resize((640, (720 * 2 + 34) // 2), Image.LANCZOS).save(P / (stem[:-4] + '-pair-640.png'))
    unit, tag = stem.split('-')[0], stem.split('-')[1]
    c = crop_centre(unit, tag)
    if c:
        x, y = int(c[0]), int(c[1]); w, h = 220, 140
        box = (max(0, min(x - w // 2, 1280 - w)), max(0, min(y - h // 2, 720 - h)))
        cr = a.crop((box[0], box[1], box[0] + w, box[1] + h)).resize((w * 3, h * 3), Image.NEAREST)
        out = Image.new('RGB', (w * 3, h * 3 + 22), (10, 18, 24)); out.paste(cr, (0, 22))
        ImageDraw.Draw(out).text((8, 5), '3x zoom - line end dissolving  ' + stem, fill=(255, 255, 255))
        out.save(P / (stem[:-4] + '-lineend-3x.png'))
print(sorted(p.name for p in P.glob('*.png')))
