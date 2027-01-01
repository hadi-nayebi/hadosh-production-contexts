"""Compose the character sheets (JPG) from the rendered panels in ../bake/.
Usage: ccompose.py lineup|faces|hands|poses|sizetest|designs|all"""
import os, sys, json, glob
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.abspath(os.path.join(HERE, '..'))
SH = os.path.join(ROOT, 'bake', 'sheets')
CON = os.path.abspath(os.path.join(ROOT, '..', 'concepts'))
BG = (30, 27, 38)
FG = (236, 230, 240)
DIM = (170, 160, 185)
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


def font(sz, bold=False):
    return ImageFont.truetype(FB if bold else F, sz)


def times(tag):
    p = os.path.join(SH, f'times_{tag}.json')
    return json.load(open(p)) if os.path.exists(p) else {}


def panel(p, size=None):
    im = Image.open(p).convert('RGB')
    if size:
        im = im.resize(size, Image.LANCZOS)
    return im


def header(W, title, sub, h=110):
    im = Image.new('RGB', (W, h), BG)
    d = ImageDraw.Draw(im)
    d.text((24, 16), title, font=font(34, True), fill=FG)
    d.text((24, 64), sub, font=font(19), fill=DIM)
    return im


def caption(W, text, h=40, sz=18):
    im = Image.new('RGB', (W, h), BG)
    ImageDraw.Draw(im).text((10, 8), text, font=font(sz), fill=DIM)
    return im


def stack(ims, W=None):
    W = W or max(i.width for i in ims)
    H = sum(i.height for i in ims)
    out = Image.new('RGB', (W, H), BG)
    y = 0
    for i in ims:
        out.paste(i, (0, y)); y += i.height
    return out


def row(ims, gap=10):
    W = sum(i.width for i in ims) + gap * (len(ims) - 1)
    H = max(i.height for i in ims)
    out = Image.new('RGB', (W, H), BG)
    x = 0
    for i in ims:
        out.paste(i, (x, 0)); x += i.width + gap
    return out


def labelled(im, text, sz=17):
    return stack([im, caption(im.width, text, h=sz + 16, sz=sz)])


def save(im, name, q=90):
    p = os.path.join(ROOT, name)
    im.save(p, quality=q, optimize=True)
    print('SAVED', p, im.size)


def lineup():
    t = times('lineup'); tt = times('turn')
    L = panel(os.path.join(SH, 'lineup.png'))
    names = 'her, neighbour, grandfather, father, mother, son, team writer, team reader, team coder'
    top = labelled(L, f'Cast in a relaxed idle pose set by the armature (weight on one leg, soft elbows, head tilt).  Left to right: {names}.  '
                      f'{t.get("lineup", {}).get("s", "?")} s at 1920x760, Cycles {t.get("lineup", {}).get("spp", "?")} spp + OIDN')
    turns = [labelled(panel(os.path.join(SH, f'turn_{k}.png'), (450, 675)), k.replace('_', ' ')) for k in ('front', 'three_quarter', 'side', 'back')]
    kf = labelled(panel(os.path.join(CON, 'concept-KF01.png')).crop((1120, 420, 1620, 900)).resize((450, 432 + 243)), 'concept KF01 (target)')
    tr = row(turns + [kf])
    out = stack([header(max(L.width, tr.width), 'Characters v3: the cast (rigged quad meshes)',
                        '2027-01-01. Nine characters, five builds and a child, each its own .blend with one armature. Turnaround of her.'),
                 top, caption(max(L.width, tr.width), 'Her: turnaround (the same idle pose, the character rotated)', h=36), tr])
    save(out, 'lineup.jpg')


def faces():
    tiles = []
    her = ['neutral', 'smile', 'talking', 'surprised', 'reading', 'blink']
    for e in her:
        tiles.append(labelled(panel(os.path.join(SH, f'face_her_{e}.png')), f'her: {e}'))
    others = ['neighbour', 'grandfather', 'father', 'mother', 'son', 'team_writer', 'team_reader', 'team_coder']
    EX = dict(neighbour='talking', grandfather='gentle, reading', father='smile', mother='smile', son='laugh', team_writer='smile',
              team_reader='focused', team_coder='talking')
    o = [labelled(panel(os.path.join(SH, f'face_{n}.png')), f'{n.replace("_", " ")}: {EX[n]}') for n in others]
    r1 = row(tiles[:6]); r2 = row(o[:4] + [tiles[0].crop((0, 0, 1, 1)).resize((1, 1))][:0]); r2 = row(o[:6]); r3 = row(o[6:])
    # phone-size strip: every face at 120 px head height (tiles scaled to 0.63)
    small = [panel(os.path.join(SH, f'face_her_{e}.png')) for e in her[:3]] + [panel(os.path.join(SH, f'face_{n}.png')) for n in others]
    small = [s.resize((int(s.width * 0.63), int(s.height * 0.63)), Image.LANCZOS) for s in small]
    rs = row(small, gap=4)
    W = max(r1.width, r2.width, rs.width)
    out = stack([header(W, 'Faces: expressions by shape keys and face bones',
                        'Head about 190 px tall in each tile (the film range is 120-200 px). Smile/open are shape keys on the head and the mouth mesh; brows, lids and eyes are bones.'),
                 r1, r2, r3, caption(W, 'Same faces at about 120 px head height (no upscaling):', h=36), rs], W)
    save(out, 'faces.jpg')


def hands():
    hs = [('hand_typing', 'typing (her)'), ('hand_phone', 'phone grip (neighbour)'), ('hand_page', 'holding a page (grandfather)'),
          ('hand_marker', 'marker grip (writer)'), ('hand_dish', 'passing the dish (mother)')]
    tiles = [labelled(panel(os.path.join(SH, n + '.png'), (640, 534)), t) for n, t in hs]
    r1 = row(tiles[:3]); r2 = row(tiles[3:])
    W = max(r1.width, r2.width)
    out = stack([header(W, 'Hands: five jointed fingers posed by bones',
                        'Each finger has three bones (thumb: three, opposed); grips are finger curls and spreads on the same rig, the hand placed by its IK control.'), r1, r2], W)
    save(out, 'hands.jpg')


def poses():
    t = times('poses')
    ps = [('pose_typing', 'typing at the laptop (her)'), ('pose_phone', 'phone call at the ear, hand on the railing (neighbour, KF12)'),
          ('pose_reading', 'reading a page held up into the lamp light (grandfather)'), ('pose_board', 'writing on the board (team writer, KF26)'),
          ('pose_dish', 'passing a dish: mother gives, father receives, son with his phone (line 38)')]
    tiles = []
    for n, txt in ps:
        s = t.get(n, {}).get('s', '?')
        tiles.append(labelled(panel(os.path.join(SH, n + '.png'), (960, 540)), f'{txt}  ({s} s at 1280x720)'))
    r1 = row(tiles[:2]); r2 = row(tiles[2:4]); r3 = row([tiles[4], labelled(panel(os.path.join(CON, 'concept-KF26.png'), (960, 540)), 'concept KF26 (target)')])
    W = max(r1.width, r2.width, r3.width)
    out = stack([header(W, 'Poses by armature only', 'Every pose is bone rotations and IK controls on the saved rig (scripts/cposes.py); no remeshing. Props are placeholders.'),
                 r1, r2, r3], W)
    save(out, 'poses.jpg')


def sizetest():
    files = sorted(glob.glob(os.path.join(ROOT, 'bake', 'size', 'size_*.json')))
    infos = [json.load(open(f)) for f in files]
    main = [i for i in infos if i['tag'] == 'final'] or infos[-1:]
    info = main[0]
    im = panel(os.path.join(ROOT, 'bake', 'size', f'size_{info["tag"]}.png'))
    crop = im.crop((700, 250, 1400, 730)).resize((700, 480))
    kf = panel(os.path.join(CON, 'concept-KF01.png'), (700, 394))
    chars = panel(os.path.join(ROOT, 'bake', 'size', f'size_{info["tag"]}_chars.png'))
    chars_bg = Image.new('RGB', chars.size, (60, 56, 70)); chars_bg.paste(chars, (0, 0), Image.open(os.path.join(ROOT, 'bake', 'size', f'size_{info["tag"]}_chars.png')).convert('RGBA'))
    small = im.resize((480, 270), Image.LANCZOS)
    right = stack([labelled(crop, '1:1 crop of the render'), labelled(kf, 'concept KF01 (target)'),
                   labelled(chars_bg.resize((480, 270)), 'characters-only layer (environment held out)')])
    left = stack([labelled(im, f'SIZE TEST 1920x1080: her typing in the warm window; {info["lens"]} mm from {info["dist_m"]} m; head top to sill '
                           f'{info["head_top_to_sill_frac"] * 100:.1f} % of frame height; head {info["head_px"]} px'),
                  labelled(small, 'phone size (480 px wide)')])
    rows = [f'{i["tag"]}: beauty {i["beauty_s"]} s, characters layer {i["chars_layer_s"]} s (load {i["load"]:.1f})' for i in infos]
    W = left.width + right.width + 10
    body = row([left, right])
    txt = Image.new('RGB', (W, 30 * len(rows) + 20), BG)
    d = ImageDraw.Draw(txt)
    for k, r in enumerate(rows):
        d.text((24, 10 + 30 * k), r, font=font(19), fill=DIM)
    out = stack([header(W, 'Size test: her at film scale in the KF01 window',
                        'Cycles CPU, 4 threads; lights: desk lamp (warm key), room fill, rim, dusk sky; the set is a placeholder.'), body, txt], W)
    save(out, 'sizetest.jpg')


def designs():
    from cdesigns import CAST, ORDER
    L = panel(os.path.join(SH, 'lineup.png'))
    d = ImageDraw.Draw(L)
    W = L.width
    sw = Image.new('RGB', (W, 250), BG)
    ds = ImageDraw.Draw(sw)
    cw = W // 9
    for i, n in enumerate(ORDER):
        c = CAST[n]
        x = i * cw + 14
        ds.text((x, 8), n.replace('_', ' '), font=font(20, True), fill=FG)
        ds.text((x, 36), f'{c["H"]:.2f} m, 1:{c["hr"]}', font=font(16), fill=DIM)
        ds.text((x, 58), c['top']['kind'] + (' + ' + c['bottom']['kind']), font=font(15), fill=DIM)
        ds.text((x, 78), c['hair']['style'].replace('_', ' '), font=font(15), fill=DIM)
        cols = [c['head']['skin'], c['top']['col'], c['top'].get('under_col') or c['top']['col'], c['bottom']['col'], c['hair']['col'],
                c['head']['iris']]
        for k, h in enumerate(cols):
            rgb = tuple(int(h.lstrip('#')[j:j + 2], 16) for j in (0, 2, 4))
            ds.rectangle([x + k * 30, 108, x + k * 30 + 26, 150], fill=rgb)
        ds.text((x, 156), 'skin top under', font=font(12), fill=DIM)
        ds.text((x, 172), 'bottom hair iris', font=font(12), fill=DIM)
    out = stack([header(W, 'Design reference sheet', 'Heights and head ratios, garment silhouettes, hair styles and palettes (designs.md gives every reason).'), L, sw])
    save(out, 'designs.jpg')


if __name__ == '__main__':
    what = sys.argv[1]
    fns = dict(lineup=lineup, faces=faces, hands=hands, poses=poses, sizetest=sizetest, designs=designs)
    for k in (fns if what == 'all' else [what]):
        fns[k]()
