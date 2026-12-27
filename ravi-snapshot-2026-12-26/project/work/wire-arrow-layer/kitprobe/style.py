"""Section Zero style: video-agnostic look constants (same in every unit).

Values come from the Cut 13 project (work/cut13/opening/motifs.py, workshop/choreography.py) so new units use
the exact palette and fonts Units 1-2 already use. Pure Python, no bpy needed.
"""
import os

# ---- palette (motifs.py, the tray/label palette used from Unit 2 on; Unit 1 title words use the same family)
INK, TEAL, HONEY, PAPER = '#132B39', '#00595B', '#E69F37', '#FFF0CA'
COPPER, GRAY, GUIDE, MINT, BLUE = '#B23E23', '#937D5C', '#BAA483', '#81E1BB', '#235079'
BOATS = dict(canoe='#00615D', kayak='#087975', runabout='#3958A0', hovercraft='#B84027', houseboat='#0B635D',
             speedboat='#BA3921', yacht='#254C7E', galleon='#9C3D23', cutter='#234679', longship='#7A4954',
             trireme='#724F83', coracle='#746123', carrack='#965E26')

# ---- fonts: ONE font per label kind, as actually used in Units 1-5 (consistency audit
# Dec 23, 2026: the old map said tag=DM Mono / number=Fraunces, but DM Mono is the readout
# font and Fraunces is a Unit 1 title face). Boat-name style (Oswald capitals vs Lora
# lowercase) is Hadi's open call, so both keys exist until he picks.
FONT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),  # from this file (SYS-CI-SNAPSHOT-2)
                        'work', 'cut13', 'opening', 'fonts')
FONTS = dict(axis='Oswald_700Bold', boat_tag='Oswald_700Bold', word='Lora_700Bold',
             readout='DMMono_400Regular', title='Fraunces_700Bold', title_caps='Oswald_700Bold')
LABEL_KINDS = dict(
    axis='axis titles in Oswald capitals (SIZE, EARLIER, RECENT)',
    boat_tag='boat-name tags in Oswald capitals (Unit 3 GALLEON, YACHT) - Hadi call vs word',
    word='word labels in Lora Bold lowercase (Unit 2 canoe/yacht/galleon plaques, smaller/larger)',
    readout='number readouts in DM Mono ([8], [6, 2], [8, -5])',
    title='Unit 1 title words (WORDS, 1, 2, 3... in Fraunces; NUMBERS, LANGUAGE MODELS in Oswald)',
    title_caps='Unit 1 capital title words (NUMBERS, LANGUAGE MODELS)')

def font_path(kind):
    if kind not in FONTS:
        raise KeyError('unknown label kind %r; use one of %s' % (kind, sorted(FONTS)))
    return os.path.join(FONT_DIR, FONTS[kind] + '.ttf')

# ---- phone legibility (QA thresholds, from the Unit 1 v5 QA flags)
MIN_TEXT_PX = 24          # cap height on the 720p frame; below this flag for phone viewing
MIN_CONTRAST_LARGE = 3.0  # WCAG large-text ratio
MIN_CONTRAST_SMALL = 4.5
FRAME = (1280, 720)
ACTION_SAFE = 0.93        # fraction of width/height
TITLE_SAFE = 0.90

def _lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def luminance(hexrgb):
    h = hexrgb.lstrip('#'); r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * _lin(r) + 0.7152 * _lin(g) + 0.0722 * _lin(b)

def contrast(fg, bg):
    a, b = sorted((luminance(fg), luminance(bg)), reverse=True)
    return (a + 0.05) / (b + 0.05)

def text_ok(cap_px, fg, bg):
    """(ok, detail) for one label: size and contrast against what is behind it."""
    cr = contrast(fg, bg); need = MIN_CONTRAST_LARGE if cap_px >= MIN_TEXT_PX else MIN_CONTRAST_SMALL
    return (cap_px >= MIN_TEXT_PX and cr >= need, 'cap %.0f px (min %d), contrast %.2f:1 (min %.1f)' % (cap_px, MIN_TEXT_PX, cr, need))

def safe_box(kind='title'):
    f = TITLE_SAFE if kind == 'title' else ACTION_SAFE
    W, H = FRAME; mx, my = W * (1 - f) / 2, H * (1 - f) / 2
    return (mx, my, W - mx, H - my)

def inside_safe(bbox_px, kind='title'):
    x0, y0, x1, y1 = bbox_px; a, b, c, d = safe_box(kind)
    return x0 >= a and y0 >= b and x1 <= c and y1 <= d

# ---- label ROLES (Hadi, Dec 23, 2026 14:35; standard in custom-skills/section_zero_standards 'Labels').
# Colour, font and capitals exist only to tell kinds of things apart. Two roles never share a colour.
#  axis         - axis names and anything about an axis (SIZE, EARLIER/RECENT, SMALLER, SPEED): Oswald
#                 CAPITALS, 16 px cap (B), PAPER text on a pill in the axis colour. Axis colours are reserved for axes
#                 (one colour per axis; never used for a boat, card border or boat arrow).
#  focus_boat   - the boats the narration is talking about now: Lora lowercase 20 px cap (B), dark ink text on
#                 a cream card; card border + its arrow/leader in the FOCUS colour (deep honey, the film's
#                 emphasis accent since the Unit 3 'both' arrowheads).
#  context_boat - every other boat on screen: same card and ink, one quiet shared neutral for border/arrow.
# Checked (kit/selftest_labels.py, simulated deuteranopia/protanopia/tritanopia, Machado 2009):
#  ink on card 14:1; focus 3.3:1 and context 3.2:1 on the tray; axis teal 6.5:1, axis navy 11.7:1;
#  every role pair dE >= 20 in all three simulations (closest: axis teal vs context under protanopia).
SPEED = '#5B2A86'              # reserved SPEED axis colour (deep violet), added Dec 23 2026: distinct from
                               # size teal / time navy / honey / grey, 7.9:1 on the tray, PAPER on it 8.8:1,
                               # min dE 23.9 to every other role colour under deut/prot/trit simulation
LABEL_INK = '#231A12'          # near-black warm ink (not the navy axis colour)
LABEL_CARD = '#F5E7C9'         # the Unit 3 tablet cream, unchanged
FOCUS = '#B16D19'              # deep honey
CONTEXT = '#857D70'            # quiet warm grey
LABEL_ROLES = dict(
    axis=dict(font='Oswald_700Bold', case='upper', cap_px=16, end_cap_px=16, text=PAPER,
              colours=dict(size=TEAL, time=INK, speed=SPEED)),
    focus_boat=dict(font='Lora_700Bold', case='lower', cap_px=20, crowded_cap_px=18, text=LABEL_INK, card=LABEL_CARD,
                    accent=FOCUS, border_px=3),
    context_boat=dict(font='Lora_700Bold', case='lower', cap_px=20, crowded_cap_px=18, text=LABEL_INK, card=LABEL_CARD,
                      accent=CONTEXT, border_px=2),
)
ROLE_MIN_TEXT_PX = dict(axis=16, focus_boat=18, context_boat=18)   # Hadi Dec 23 16:30 chose B: axis CAPS 16 px, boats lowercase 20 px (18 px floor in crowded frames)
ROLE_MIN_CONTRAST = dict(text_on_card=7.0, accent_on_tray=3.0)
RESERVED_FOR_AXES = (TEAL, INK, SPEED)
TRAY = '#F3E4C3'               # tray surface behind labels (measured on the Unit 3 frame)

def role_colour_clash():
    """Pairs of roles sharing a colour (must be empty)."""
    used = {'focus_boat': {LABEL_ROLES['focus_boat']['accent']},
            'context_boat': {LABEL_ROLES['context_boat']['accent']},
            'axis': set(LABEL_ROLES['axis']['colours'].values())}
    ks = list(used); out = []
    for i, a in enumerate(ks):
        for b in ks[i + 1:]:
            if used[a] & used[b]:
                out.append((a, b, sorted(used[a] & used[b])))
    return out
