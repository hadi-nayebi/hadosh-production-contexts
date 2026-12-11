#!/usr/bin/env python3
"""J0069 / PLN-P054a §3: the “twice” token — thick die-cut cream sticker, same family as chip-yacht / sticker-yacht.

Muse's own script (PIL + numpy). Deterministic (seeded grain). Image is drawn at 2x display size,
supersampled SS x for clean edges, then downsampled with LANCZOS.
Outputs (same canvas, same origin -> shadow aligned 0 px at rest, like sticker/yacht + yacht-shadow):
  twice-token.webp         sticker face + die-cut edge band, NO cast shadow (RGBA, lossless)
  twice-token-shadow.webp  contact shadow only (RGBA, lossless)
  preview.png              both composited on a beige tray (#d9c9a6) at 2x and at display size
  info.json                sizes, sha256, contrast, cap height
Units below are image px at 2x (display px = image px / 2).
"""
import hashlib, json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = '/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf'
TEXT = '\u201ctwice\u201d'          # “twice”
SS = 4                              # supersample factor

# --- palette (spec) ---
BODY = (0xF1, 0xE6, 0xCF)           # cream face
INK = (0x18, 0x4B, 0x36)            # number-green ink
RIM = (108, 88, 56)                # 2 px darker die-cut rim (edge vs tray >= 3:1)
EDGE_TOP = (196, 180, 142)          # side band just under the face lip
EDGE_BOT = (138, 118, 80)           # side band at the base (matches chip-yacht edge 133,114,75)
SHADOW = (45, 29, 0)                # same shadow colour as chip-yacht
TRAY = (0xD9, 0xC9, 0xA6)

# --- geometry (2x px) ---
FONT_PX = 96                        # cap height 714/1000 em -> 68.5 px at 2x = 34.3 px displayed
PAD_X, PAD_Y = 22, 16               # ink -> face edge
RADIUS = 10                         # die-cut corner radius
THICK = 10                          # visible side band (~2 poker chips at the tray's 25° view, = sticker T 12 BU * sin25 * 2x)
RIM_W = 2
M_L, M_T, M_R, M_B = 14, 12, 26, 26 # canvas margin (room for edge + shadow, more down-right: sun upper-left)


def srgb_lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def lum(rgb):
    r, g, b = (srgb_lin(v) for v in rgb[:3])
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def main():
    font = ImageFont.truetype(FONT, FONT_PX * SS)
    bx0, by0, bx1, by1 = font.getbbox(TEXT)
    tw, th = (bx1 - bx0) / SS, (by1 - by0) / SS
    FW = int(round(tw + 2 * PAD_X))          # face width
    FH = int(round(th + 2 * PAD_Y))          # face height
    CW = M_L + FW + M_R
    CH = M_T + FH + THICK + M_B
    fx, fy = M_L, M_T                        # face top-left

    S = lambda v: int(round(v * SS))
    W, H = CW * SS, CH * SS

    # ---- edge band (side of the slab): face shape shifted down by 1..THICK px, vertical gradient ----
    side_mask = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(side_mask)
    for k in range(1, THICK + 1):
        d.rounded_rectangle([S(fx), S(fy + k), S(fx + FW) - 1, S(fy + FH + k) - 1], radius=S(RADIUS), fill=255)
    grad = np.zeros((H, W, 3), np.float32)
    ys = np.arange(H) / SS
    t = np.clip((ys - (fy + FH - RADIUS * 0.3)) / (THICK + RADIUS * 0.3), 0, 1)[:, None]
    for i in range(3):
        grad[..., i] = (EDGE_TOP[i] * (1 - t) + EDGE_BOT[i] * t)
    side = Image.fromarray(grad.astype(np.uint8), 'RGB').convert('RGBA')
    side.putalpha(side_mask)

    # ---- face: rim (2 px) + cream body + slight top-left lip highlight ----
    face_mask = Image.new('L', (W, H), 0)
    ImageDraw.Draw(face_mask).rounded_rectangle([S(fx), S(fy), S(fx + FW) - 1, S(fy + FH) - 1], radius=S(RADIUS), fill=255)
    inner_mask = Image.new('L', (W, H), 0)
    ImageDraw.Draw(inner_mask).rounded_rectangle([S(fx + RIM_W), S(fy + RIM_W), S(fx + FW - RIM_W) - 1, S(fy + FH - RIM_W) - 1],
                                                 radius=S(RADIUS - RIM_W), fill=255)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    img.alpha_composite(side)
    rim_l = Image.new('RGBA', (W, H), RIM + (255,)); rim_l.putalpha(face_mask)
    img.alpha_composite(rim_l)
    # body with seeded paper grain (+-3, like chip-yacht) and a soft light falloff (lit from upper-left)
    rng = np.random.default_rng(20261211)
    body = np.empty((H, W, 3), np.float32)
    body[:] = BODY
    xx = np.linspace(0, 1, W)[None, :]; yy = np.linspace(0, 1, H)[:, None]
    body += (1.5 - 3.0 * (0.5 * xx + 0.5 * yy))[..., None]          # +-1.5 light falloff
    grain = rng.normal(0, 1.4, (H // SS + 1, W // SS + 1)).repeat(SS, 0).repeat(SS, 1)[:H, :W]
    body += grain[..., None]
    body_l = Image.fromarray(np.clip(body, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')
    body_l.putalpha(inner_mask)
    img.alpha_composite(body_l)
    # lip highlight: 1 px lighter line just inside the rim on the top edge
    hl_mask = Image.new('L', (W, H), 0)
    ImageDraw.Draw(hl_mask).rounded_rectangle([S(fx + RIM_W), S(fy + RIM_W), S(fx + FW - RIM_W) - 1, S(fy + FH - RIM_W) - 1],
                                              radius=S(RADIUS - RIM_W), outline=255, width=S(1))
    hl_cut = Image.new('L', (W, H), 0)
    ImageDraw.Draw(hl_cut).rectangle([0, 0, W, S(fy + FH * 0.5)], fill=110)
    hl_mask = Image.fromarray((np.array(hl_mask, np.float32) * np.array(hl_cut, np.float32) / 255).astype(np.uint8))
    hl = Image.new('RGBA', (W, H), (255, 250, 238, 255)); hl.putalpha(hl_mask)
    img.alpha_composite(hl)

    # ---- ink: printed text, centred on the face ----
    ink = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    tx = S(fx + FW / 2) - (bx1 - bx0) / 2 - bx0
    ty = S(fy + FH / 2) - (by1 - by0) / 2 - by0
    ImageDraw.Draw(ink).text((tx, ty), TEXT, font=font, fill=INK + (255,))
    img.alpha_composite(ink)

    # ---- shadow-only pass: tight contact shadow + faint ambient, from the full slab footprint ----
    foot = Image.new('L', (W, H), 0)
    ImageDraw.Draw(foot).rounded_rectangle([S(fx), S(fy + THICK), S(fx + FW) - 1, S(fy + FH + THICK) - 1], radius=S(RADIUS), fill=255)
    def shifted_blur(dx, dy, blur, alpha):
        m = Image.new('L', (W, H), 0); m.paste(foot, (S(dx), S(dy)))
        m = m.filter(ImageFilter.GaussianBlur(S(blur)))
        return np.array(m, np.float32) / 255 * alpha
    a = 1 - (1 - shifted_blur(1.5, 2.5, 1.6, 0.62)) * (1 - shifted_blur(4, 7, 6, 0.30))
    sh = Image.new('RGBA', (W, H), SHADOW + (0,))
    sh.putalpha(Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8)))

    tok = img.resize((CW, CH), Image.LANCZOS)
    shd = sh.resize((CW, CH), Image.LANCZOS)
    p_tok = os.path.join(HERE, 'twice-token.webp'); p_sh = os.path.join(HERE, 'twice-token-shadow.webp')
    tok.save(p_tok, 'WEBP', lossless=True, quality=100, method=6, exact=True)
    shd.save(p_sh, 'WEBP', lossless=True, quality=100, method=6, exact=True)

    # ---- measurements on the saved files ----
    T = np.array(Image.open(p_tok).convert('RGBA')).astype(int)
    opaque = T[..., 3] == 255
    rgb = T[..., :3]
    dist_ink = np.abs(rgb - np.array(INK)).max(-1)
    ink_px = opaque & (dist_ink <= 6)
    ys_i, xs_i = np.nonzero(ink_px)
    body_px = opaque & (np.abs(rgb - np.array(BODY)).max(-1) <= 8)
    ink_med = tuple(int(v) for v in np.median(rgb[ink_px], 0))
    body_med = tuple(int(v) for v in np.median(rgb[body_px], 0))
    # ink core = pixels inside the glyphs (render ink exactly): count and the darkest body for worst case
    body_min = tuple(int(v) for v in np.percentile(rgb[body_px], 2, axis=0))
    # rim sample: the leftmost opaque column at face mid-height
    ymid = fy + FH // 2
    row = T[ymid]; xs = np.nonzero(row[:, 3] == 255)[0]
    rim_sample = tuple(int(v) for v in row[xs[0], :3])
    edge_band = tuple(int(v) for v in T[fy + FH + THICK // 2, fx + FW // 2, :3])
    cap_px = 714 / 1000 * FONT_PX
    S_ = np.array(Image.open(p_sh).convert('RGBA'))
    sh_bbox = Image.open(p_sh).getchannel('A').getbbox()
    def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
    info = dict(
        text=TEXT, font=FONT, font_px_2x=FONT_PX,
        files={'twice-token.webp': dict(w=CW, h=CH, sha256=sha(p_tok), bytes=os.path.getsize(p_tok)),
               'twice-token-shadow.webp': dict(w=CW, h=CH, sha256=sha(p_sh), bytes=os.path.getsize(p_sh))},
        scale='2x (display = half: %dx%d canvas, face %dx%d, slab incl. edge %dx%d)' % (CW / 2, CH / 2, FW / 2, FH / 2, FW / 2, (FH + THICK) / 2),
        face_box_2x=[fx, fy, FW, FH], edge_thickness_2x=THICK, rim_px_2x=RIM_W,
        cap_height_px_image=round(cap_px, 1), cap_height_px_display=round(cap_px / 2, 1),
        ink_bbox_image=[int(xs_i.min()), int(ys_i.min()), int(xs_i.max()), int(ys_i.max())],
        ink_median_rgb=ink_med, body_median_rgb=body_med, body_p2_rgb=body_min,
        contrast_ink_vs_body_spec=round(contrast(INK, BODY), 2),
        contrast_ink_vs_body_measured=round(contrast(ink_med, body_med), 2),
        contrast_ink_vs_body_worst=round(contrast(ink_med, body_min), 2),
        rim_rgb_measured=rim_sample, contrast_rim_vs_tray=round(contrast(rim_sample, TRAY), 2),
        contrast_body_vs_tray=round(contrast(body_med, TRAY), 2),
        edge_band_mid_rgb=edge_band, contrast_edgeband_vs_tray=round(contrast(edge_band, TRAY), 2),
        shadow_alpha_bbox=sh_bbox, shadow_offset_at_rest_px=0,
        convention='same canvas + origin for token and shadow (like sticker/yacht.webp + yacht-shadow.webp); place both at the same box',
    )
    # measured glyph heights on the saved image: ink rows inside the 't' column band, and the whole ink box (quotes top -> baseline)
    tb = font.getbbox(TEXT[:2]); qb = font.getbbox(TEXT[:1])
    t_x0 = int(round((tx + qb[2]) / SS)) + 1; t_x1 = int(round((tx + tb[2]) / SS)) - 1
    rows = np.nonzero(ink_px[:, t_x0:t_x1].any(1))[0]
    info['measured_t_height_px_image'] = int(rows.max() - rows.min() + 1)
    info['measured_ink_box_height_px_image'] = int(ys_i.max() - ys_i.min() + 1)
    info['note_cap'] = 'text has no capitals; cap height = font metric 714/1000 em x font px. t stem is shorter than cap by design of the font; quotes top is above cap.'
    json.dump(info, open(os.path.join(HERE, 'info.json'), 'w'), indent=1, ensure_ascii=False)

    # ---- preview on beige tray ----
    pad = 30
    big = Image.new('RGBA', (CW + 2 * pad, CH + 2 * pad), TRAY + (255,))
    big.alpha_composite(Image.open(p_sh).convert('RGBA'), (pad, pad)); big.alpha_composite(Image.open(p_tok).convert('RGBA'), (pad, pad))
    disp = big.resize((big.width // 2, big.height // 2), Image.LANCZOS)
    ref = Image.open(os.environ.get('REF_CHIP', '/dev/null')).convert('RGBA') if os.environ.get('REF_CHIP') else None
    W2 = big.width + disp.width + (ref.width // 2 + 40 if ref else 0) + 40
    pv = Image.new('RGBA', (W2, big.height), TRAY + (255,))
    pv.alpha_composite(big, (0, 0)); pv.alpha_composite(disp, (big.width + 20, 20))
    if ref:
        r2 = ref.resize((ref.width // 2, ref.height // 2), Image.LANCZOS)
        pv.alpha_composite(r2, (big.width + disp.width + 40, 20))
    pv.convert('RGB').save(os.path.join(HERE, 'preview.png'))
    print(json.dumps(info, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    main()
