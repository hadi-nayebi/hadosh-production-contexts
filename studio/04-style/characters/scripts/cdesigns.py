"""Design sheet for the cast, measured from the concept paintings (KF01, KF12, KF26, KF36) and the shot plan.
Units: heights in metres; body measures in B (height below the chin); head measures in head heights (h).
Each value is chosen for a reason written beside it (designs.md repeats the reasons). No random values."""
import copy

# ---- heads: the female base is measured from KF01's face (round cranium, soft round cheeks, small soft chin,
# small nose, big eyes at the middle of the head, iris ~70 % of the eye, blush at the outer eye corner)
HEAD_F = dict(
    cran=(0.40, 0.44, 0.42, 0.03, 0.60),     # rx, ry, rz, cy, cz: big round cranium (appeal; KF01)
    face=(0.34, 0.33, 0.27, -0.08, 0.38),    # cheeks and jaw mass: short lower face (KF01 face is as wide as tall)
    chin=(0.15, 0.13, 0.09, -0.19, 0.14),    # small, soft, broad chin (no V point)
    cheek=(0.20, -0.18, 0.27, 0.14),         # full round cheeks low on the face (painted blush sits on them)
    neck=(0.16, 0, 0.0),                     # slim neck, but not a stalk (R84-2)
    nose=(-0.42, 0.37, 0.042, 0.058, 0.052),
    eye=(0.165, -0.30, 0.47, 0.080),         # x, y (solved), z, radius: eye height ~0.14 h
    mouth=(0.205, 0.15),                     # z, width
    blush=0.36, lip_amt=0.30, smile0=0.012,
    lid_up=(35, 93), lid_lo=(30, 82), lid_lean=8, brow=(0.62, 1.0, -0.1), res=26,
)
HEAD_M = copy.deepcopy(HEAD_F)
HEAD_M.update(face=(0.355, 0.34, 0.31, -0.08, 0.35), chin=(0.15, 0.13, 0.11, -0.19, 0.10),
              jaw=(0.24, -0.06, 0.17, 0.12), cheek=(0.20, -0.18, 0.31, 0.11), neck=(0.17, 0, 0.0),
              nose=(-0.41, 0.37, 0.050, 0.055, 0.065), eye=(0.17, -0.30, 0.47, 0.072), mouth=(0.20, 0.16),
              blush=0.18, lip_amt=0.30, smile0=0.006, lid_up=(33, 96), lid_lean=3, brow=(1.25, 1.05, 0.0), brow_ridge=0.05)
HEAD_F_V3 = copy.deepcopy(HEAD_F)
HEAD_M_V3 = copy.deepcopy(HEAD_M)

# ---- pass 3: heads fitted by overlay to the front and side reference drawings (cref.py, bake/heads_fit.json),
# then the features the review lists (each with its reason):
import json as _json
import os as _os
_FIT = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), 'bake', 'heads_fit.json')
if _os.path.exists(_FIT):
    _fit = _json.load(open(_FIT))
    for _k, _hd in (('female', HEAD_F), ('male', HEAD_M)):
        if _k in _fit:
            _hd.update({kk: tuple(vv) for kk, vv in _fit[_k]['hp'].items()})
# eyes: KF01's eyes are 0.17 h tall for the women (radius 0.088), 0.15 h for the men
HEAD_F.update(eye=(0.165, -0.30, 0.475, 0.088), mouth=(0.200, 0.19), lip_amt=0.45, smile0=0.012,
              blush=0.50, blush_col='#E79A8F', nose_tip=0.030, lips=1.0)
# (blush 0.50, not the review's 35 %: at 35 % the pre-lit skin and the Kuwahara averaged it away in the close-up)
HEAD_M.update(eye=(0.170, -0.30, 0.470, 0.078), mouth=(0.205, 0.195), lip_amt=0.32, blush=0.20, nose_tip=0.036, lips=0.7)
HEAD_CHILD = copy.deepcopy(HEAD_F)
# child (1:4.2): the fitted female head with a bigger cranium (x1.04), a smaller lower face (x0.93), chin (x0.78) and
# nose (x0.85), bigger eyes: the usual child proportions, applied as ratios so the child follows the drawing too
_c = HEAD_CHILD
HEAD_CHILD.update(cran=tuple(v * (1.04 if i < 3 else 1.0) for i, v in enumerate(_c['cran'])),
                  face=tuple(v * (0.93 if i < 3 else 1.0) for i, v in enumerate(_c['face'])),
                  chin=tuple(v * (0.78 if i < 3 else 1.0) for i, v in enumerate(_c['chin'])),
                  nose=tuple(v * (0.85 if i >= 2 else 1.0) for i, v in enumerate(_c['nose'])),
                  neck=(_c['neck'][0] * 0.85, 0, 0.0), eye=(0.17, -0.30, 0.46, 0.094), mouth=(0.20, 0.15), blush=0.34,
                  lip_amt=0.35, brow=(0.85, 0.95, 0.02), nose_tip=0.024)


def head(base, **kw):
    h = copy.deepcopy(base)
    h.update(kw)
    return h

# ---- builds (B units). torso rows: (depth below chin, rx, ryf, ryb, expo) from the collar down to the hem
TORSO_SLIM_F = [(0.058, 0.044, 0.042, 0.044, 2.0), (0.066, 0.056, 0.050, 0.052, 2.0), (0.070, 0.100, 0.056, 0.058, 2.2),
                (0.078, 0.124, 0.060, 0.062, 2.3), (0.088, 0.136, 0.064, 0.066, 2.3), (0.100, 0.140, 0.068, 0.068, 2.3),
                (0.115, 0.136, 0.072, 0.068, 2.3), (0.150, 0.124, 0.080, 0.068, 2.3), (0.200, 0.113, 0.072, 0.064, 2.3), (0.255, 0.104, 0.066, 0.061, 2.2),
                (0.310, 0.110, 0.070, 0.066, 2.2), (0.350, 0.116, 0.073, 0.069, 2.2), (0.375, 0.110, 0.068, 0.066, 2.2),
                (0.405, 0.108, 0.067, 0.065, 2.2), (0.46, 0.112, 0.070, 0.068, 2.2)]
TORSO_MED_F = [(z, rx * 1.06, f * 1.06, b * 1.06, e) for (z, rx, f, b, e) in TORSO_SLIM_F]
TORSO_M = [(0.058, 0.050, 0.048, 0.050, 2.0), (0.066, 0.064, 0.056, 0.058, 2.0), (0.070, 0.116, 0.062, 0.064, 2.2),
           (0.078, 0.142, 0.066, 0.068, 2.4), (0.088, 0.154, 0.070, 0.072, 2.4), (0.100, 0.158, 0.074, 0.074, 2.4),
           (0.115, 0.152, 0.076, 0.074, 2.4), (0.150, 0.142, 0.080, 0.074, 2.4), (0.200, 0.132, 0.076, 0.070, 2.4), (0.255, 0.126, 0.072, 0.068, 2.3),
           (0.310, 0.128, 0.074, 0.070, 2.3), (0.350, 0.130, 0.076, 0.072, 2.3), (0.375, 0.126, 0.074, 0.071, 2.3),
           (0.405, 0.125, 0.073, 0.070, 2.3), (0.46, 0.127, 0.074, 0.071, 2.3)]
TORSO_ROUND = [(z, rx * (1.0 + 0.12 * max(0.0, 1 - abs(z - 0.31) / 0.16)), f * (1.0 + 0.55 * max(0.0, 1 - abs(z - 0.31) / 0.14)), b * (1.0 + 0.1 * max(0.0, 1 - abs(z - 0.31) / 0.14)), e)
               for (z, rx, f, b, e) in TORSO_M]
TORSO_CHILD = [(z, rx * 1.02, f * 1.08, b * 1.05, e) for (z, rx, f, b, e) in TORSO_SLIM_F]

BUILD_SLIM_F = dict(sw=0.102, torso=TORSO_SLIM_F, arm=(0.044, 0.038, 0.037, 0.031), pelvis=(0.098, 0.058, 0.064), handf=1.1,
                    leg=(0.066, 0.046, 0.048, 0.044), hipw=0.050)
# pass 3 (review 1.3: 'the mother passing the dish shows long thin forearms'): forearm 7 % shorter, wrist and
# forearm girth +10 %
BUILD_MED_F = dict(sw=0.105, torso=TORSO_MED_F, arm=(0.046, 0.043, 0.043, 0.035), pelvis=(0.104, 0.062, 0.070), handf=1.1, foref=0.93,
                   leg=(0.070, 0.048, 0.050, 0.045), hipw=0.053)
BUILD_M = dict(sw=0.118, torso=TORSO_M, arm=(0.052, 0.045, 0.045, 0.036), pelvis=(0.112, 0.064, 0.068), handf=1.08,
               leg=(0.072, 0.052, 0.054, 0.050), hipw=0.056)
BUILD_LEAN_M = dict(sw=0.114, torso=[(z, rx * 0.95, f * 0.92, b * 0.92, e) for (z, rx, f, b, e) in TORSO_M],
                    arm=(0.048, 0.042, 0.041, 0.034), pelvis=(0.104, 0.060, 0.064), handf=1.08, leg=(0.066, 0.048, 0.050, 0.047), hipw=0.054)
BUILD_ROUND = dict(sw=0.116, torso=TORSO_ROUND, arm=(0.052, 0.045, 0.044, 0.036), pelvis=(0.118, 0.070, 0.070), handf=1.08,
                   leg=(0.072, 0.052, 0.053, 0.050), hipw=0.056, stoop=1.0)
BUILD_CHILD = dict(sw=0.098, torso=TORSO_CHILD, arm=(0.046, 0.040, 0.039, 0.033), pelvis=(0.100, 0.062, 0.066),
                   leg=(0.068, 0.050, 0.050, 0.047), hipw=0.052, handf=1.05, footf=1.1)

CAST = {}

CAST['her'] = dict(
    name='her', role='the lead (KF01 window, KF12 next window; R84-2 bob)', H=1.62, hr=5.0, build=BUILD_SLIM_F,
    head=head(HEAD_F, skin='#EDBFA0', iris='#5A3424', iris_lo='#9A6A48', lip='#B8585E', blush_col='#E27A70'),
    hair=dict(style='bob', col='#2A1A16', hi='#8A5A46', part=1.0, length_deg=134),
    top=dict(kind='jumper', col='#5E8C7E', hem=0.42),
    bottom=dict(kind='trousers', col='#3C4360'), shoes=dict(col='#5A3A2A'), glasses=None)

CAST['neighbour'] = dict(
    name='neighbour', role='balcony phone call (KF12: top knot, pink knit, plum A-line skirt)', H=1.65, hr=5.0, build=BUILD_MED_F,
    head=head(HEAD_F, skin='#B97E5C', iris='#2E1C14', iris_lo='#6A4430', lip='#8E4046', blush_col='#C8605A', blush=0.26,
              cheek=(0.19, -0.19, 0.30, 0.125), eye=(0.165, -0.30, 0.47, 0.078), lid_lean=12),
    hair=dict(style='bun', col='#1E1616', hi='#6A5050', bun_th=10, bun_r=0.11,
              locks=[(70, 70, 112, 4), (-70, 70, 108, 4)]),
    top=dict(kind='jumper', col='#D98A8A', hem=0.42),
    bottom=dict(kind='skirt', col='#5A3550', hem_zb=0.74, flare=1.5), shoes=dict(col='#2E2428', height=0.042), glasses=None)

CAST['grandfather'] = dict(
    name='grandfather', role='reads a page into lamp light (the printout); no beard', H=1.70, hr=5.0, build=BUILD_ROUND,
    head=head(HEAD_M, skin='#E2A88E', iris='#4A5A6A', iris_lo='#8098A8', lip='#A0605A', blush_col='#D87066', blush=0.30, age=1.0,
              nose=(-0.415, 0.36, 0.060, 0.062, 0.072), ears=1.2, brow=(1.5, 1.1, 0.03), eye=(0.17, -0.30, 0.47, 0.068)),
    hair=dict(style='bald_sides', col='#BEB8B0', hi='#F0ECE6'),
    brow_col='#E4DED6',
    top=dict(kind='cardigan', col='#B8925E', under_col='#E8E0D0', under_collar=True, hem=0.44, vdepth=0.55, vdepth_zb=0.22),
    bottom=dict(kind='trousers', col='#6A6A72'), shoes=dict(col='#3E302A'), glasses=dict(shape='round', col='#8A6A3A'))

CAST['father'] = dict(
    name='father', role='family dinner, receives the dish (line 38)', H=1.80, hr=5.0, build=BUILD_M,
    head=head(HEAD_M, skin='#C58E6A', iris='#3A2618', iris_lo='#7A5034', lip='#94564A', blush_col='#C06A58'),
    hair=dict(style='short', col='#2A1E1C', hi='#7A5A4A', part=1.0, lift=0.035),
    top=dict(kind='shirt', col='#B05A3C', sleeve='rolled', hem=0.43),
    bottom=dict(kind='trousers', col='#3A4258'), shoes=dict(col='#2E2622'), glasses=None)

CAST['mother'] = dict(
    name='mother', role='family dinner, passes the dish; speaks into her phone in line 15', H=1.65, hr=5.0, build=BUILD_MED_F,
    head=head(HEAD_F, skin='#D9A07E', iris='#4A2E20', iris_lo='#8A5A3C', lip='#A44E52', blush_col='#D46A62',
              face=(0.335, 0.335, 0.30, -0.08, 0.355), eye=(0.165, -0.30, 0.47, 0.077)),
    hair=dict(style='ponytail', col='#5A2E22', hi='#B0705A', tie_th=84, tail_len=0.62),
    top=dict(kind='cardigan', col='#4E7A94', under_col='#F0E6D6', hem=0.43, vdepth=0.6, vdepth_zb=0.2),
    bottom=dict(kind='trousers', col='#5A5660'), shoes=dict(col='#3A2E30'), glasses=None)

CAST['son'] = dict(
    name='son', role='family dinner, his phone writes back (line 38)', H=1.34, hr=4.2, build=BUILD_CHILD,
    head=head(HEAD_CHILD, skin='#C9946E', iris='#3A2418', iris_lo='#7A5030', lip='#A05A50', blush_col='#D06A5A'),
    hair=dict(style='curls', col='#3A2820', hi='#8A6048'),
    top=dict(kind='hoodie', col='#E0AE3E', hem=0.44, neck_r=0.05),
    bottom=dict(kind='trousers', col='#40506E'), shoes=dict(col='#E8E4DE', height=0.065, width=0.038), glasses=None)

CAST['team_writer'] = dict(
    name='team_writer', role='2017 team: writes "cup" on the board (KF26: auburn messy bun, round glasses, plum knit over a white collar)',
    H=1.64, hr=5.0, build=BUILD_SLIM_F,
    head=head(HEAD_F, skin='#F0C2A4', iris='#4E6A50', iris_lo='#8AA884', lip='#B05A5E', blush_col='#E27A70', blush=0.38,
              freckles='#B07050', eye=(0.165, -0.30, 0.47, 0.078)),
    hair=dict(style='bun', col='#9A4A2A', hi='#E8A070', bun_th=28, bun_r=0.13,
              locks=[(75, 66, 118, 6), (-72, 64, 112, 6), (120, 90, 125, 5), (-24, 52, 70, 3)]),
    top=dict(kind='jumper', col='#6A3048', under_collar=True, under_col='#F2EEE6', hem=0.42),
    bottom=dict(kind='trousers', col='#33343F'), shoes=dict(col='#3A2E2A'), glasses=dict(shape='round', col='#B08A50'))

CAST['team_reader'] = dict(
    name='team_reader', role='2017 team: reads the printout at the open window', H=1.78, hr=5.0, build=BUILD_LEAN_M,
    head=head(HEAD_M, skin='#D8A27E', iris='#3A2A1E', iris_lo='#7A5A3E', lip='#9A5A50', blush_col='#C86A58',
              face=(0.34, 0.33, 0.31, -0.08, 0.35)),
    hair=dict(style='short', col='#3A2A22', hi='#9A7A60', part=-1.0, lift=0.045, wave=0.008),
    top=dict(kind='shirt', col='#E6DCC6', sleeve='rolled', hem=0.43),
    bottom=dict(kind='trousers', col='#5E4E44'), shoes=dict(col='#3A2C26'), glasses=None)

CAST['team_coder'] = dict(
    name='team_coder', role='2017 team: at the desk by the board', H=1.74, hr=5.0, build=BUILD_M,
    head=head(HEAD_M, skin='#8E5E44', iris='#2A1A14', iris_lo='#5A3A28', lip='#6E3A36', blush_col='#A85A48', blush=0.16,
              beard_shadow=('#5A3A2C', 0.45)),
    hair=dict(style='short', col='#1E1818', hi='#5A4A48', part=1.0, lift=0.02, cap=0.03,
              hl={0: 0.86, 35: 0.80, 60: 0.72, 95: 0.66, 125: 0.44, 180: 0.32}),
    top=dict(kind='hoodie', col='#4A6A9A', hem=0.44),
    bottom=dict(kind='trousers', col='#55565E'), shoes=dict(col='#2A2A2E'), glasses=dict(shape='rect', col='#2A2220'))

ORDER = ['her', 'neighbour', 'grandfather', 'father', 'mother', 'son', 'team_writer', 'team_reader', 'team_coder']
