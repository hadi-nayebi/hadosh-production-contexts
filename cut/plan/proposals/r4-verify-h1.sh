#!/bin/sh
# r4-verify H1: paint the photographed dial needle out of the rectified radio plate, so only the animated needle layer
# (U1-radio-front-needle.png) shows. Run from cut/. Deterministic: the result's SHA-256 starts 9cc95314c66efd9c.
set -e
P=units/01-scale/assets/img/U1-radio-front.png
python3 tools/paint_out.py $P $P --box 1296,425,1340,716 --thresh 36 --grow 2 --report   # the needle's shaft
python3 tools/paint_out.py $P $P --box 1312,440,1332,462 --thresh 8 --grow 2 --report    # its darker top cap
python3 tools/paint_out.py $P $P --box 1298,686,1318,700 --thresh 10 --grow 2 --report   # its foot on the lower scale
sha256sum $P
