"""Keep-outs (panel fractions x0,y0,x1,y1) for the 10 panels REV-2113 found empty, measured from their own frames
(groundtruth/v1 at 1280x720). Moving subject first, then still content balloons must not cover."""
K = {3: [[0.31, 0.36, 0.85, 0.58], [0.72, 0.62, 0.80, 0.80]],   # boats row + fading 8
     4: [[0.31, 0.36, 0.85, 0.58], [0.48, 0.58, 0.55, 0.95]],   # boats + lifting arrow and '4' counter
     5: [[0.31, 0.36, 0.85, 0.58], [0.57, 0.53, 0.65, 0.66]],   # boats, yacht tag lit, counter 4 sliding
     6: [[0.24, 0.58, 0.86, 0.80]],                             # number line 2 4 8 (boats lifted off)
     7: [[0.24, 0.58, 0.86, 0.80]],
     8: [[0.24, 0.42, 0.80, 0.68], [0.24, 0.58, 0.86, 0.80]],   # rule pivots up at 4
     9: [[0.44, 0.27, 0.85, 0.58], [0.24, 0.58, 0.86, 0.80]],   # yacht + galleon land on the rule
     14: [[0.24, 0.55, 0.80, 0.80]],                            # rule + numerals (arithmetic slot)
     15: [[0.22, 0.32, 0.88, 0.94]],                            # empty tray: lower felt is where the vessels arrive (P16)
     16: [[0.28, 0.30, 0.85, 0.58], [0.66, 0.58, 0.80, 0.72]]}  # boats in size order + arrow moving right
def apply(P):
    for p in P:
        if not p['keepout'] and p['panel'] in K: p['keepout'] = K[p['panel']]
