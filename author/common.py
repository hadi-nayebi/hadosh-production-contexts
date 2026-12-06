"""Authoring helpers: write film.json decisions from word cues (film seconds). Output is pure data."""
import json
W = json.load(open('words_est.json'))
def at(line, word, nth=1, off=0.0):
    """film time of the nth occurrence of word (prefix match, case-insensitive) in a voice line"""
    k = 0
    for w, t in W[line]:
        if w.lower().strip('.,:;?!').startswith(word.lower()):
            k += 1
            if k == nth: return round(t + off, 3)
    raise KeyError(f'{line}:{word}')
def end(line, off=0.0): return round(W[line + '_end'] + off, 3)
def k(t, v, e='inOut'): return [round(t, 3), v, e]
TILE = {"face": "#ffe2b3", "ink": "#1c1007", "font": "600 84px Inter Display", "glow": "#ff8a1e", "edge": "#ffb04d", "tint": "#ffffff", "depth": 0.24, "bevel": 0.07, "roughness": 0.42}
