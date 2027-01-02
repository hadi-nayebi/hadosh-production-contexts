"""Layout (06-layout) shared helpers: paths, the film clock, colours, mesh builders for Workbench greybox.

Workbench colours come from Object colour (color_type OBJECT), so linked assets (characters, cloud) can be tinted by
their local override / local object without touching the asset files.
"""
import os
import sys
import math
import json
import numpy as np

STUDIO = '/home/claude/q4/wt/studio'
LAY = STUDIO + '/06-layout'
FRAMES = LAY + '/frames'
BAKE = LAY + '/bake'
KFS = STUDIO + '/05-keyframes/scripts'
DIRS = STUDIO + '/04-style/directions/scripts'
CHARS = STUDIO + '/04-style/characters'
ENV = STUDIO + '/04-style/environment'
VOICE = STUDIO + '/01-script/voice/Quadrillion-v8-take01.flac'
WORDS = STUDIO + '/01-script/voice/Quadrillion-v8-take01-words.json'
for p in (KFS, DIRS, CHARS + '/scripts', os.path.dirname(os.path.abspath(__file__))):
    if p not in sys.path:
        sys.path.append(p)

FPS = 30
NFRAMES = 4362                   # voice WAV 141.170 s + 1.600 s lead, rounded up to whole frames + pad to 145.4 s
OFFSET = 1.600                   # film clock = WAV clock + 1.600 s
W, H = 960, 540                  # layout animatic size; every pixel measure below is quoted at 1080p (x2)


def words():
    d = json.load(open(WORDS))
    return [dict(w=x['word'], t0=x['start'] + OFFSET, t1=x['end'] + OFFSET) for x in d['words']]


def word_t(token, nth=0, after=0.0):
    """film time of the nth occurrence (after a time) of a word (punctuation stripped, case-insensitive)"""
    k = 0
    for x in words():
        if x['t0'] < after:
            continue
        if x['w'].strip('.,:;?!').lower() == token.lower():
            if k == nth:
                return x
            k += 1
    raise KeyError(token)


def hexc(h, a=1.0):
    h = h.lstrip('#')
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)


def lin(c):
    """sRGB 0..1 -> linear (Workbench object colours are display-referred; kept as given)"""
    return c


def f2t(f):
    return (f - 1) / FPS


def t2f(t):
    return t * FPS + 1
