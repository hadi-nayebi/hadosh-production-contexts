#!/bin/bash
# GG7 Unit 4 v4c pipeline. Steps: apply proof expose render splice. Exit 75 = slot busy, rerun.
set -euo pipefail
R=/home/hatch/workspace/projects/section-zero-blender; HERE=$R/origin-grid/grammar/gg7
PROJ=$R/unit4-ravi-v2/work/project; OUT=$R/unit4-ravi-v2/render-v4c; mkdir -p "$OUT"
V4=$PROJ/opening/Picture-04-Ravi-v4.blend; V4C=$PROJ/opening/Picture-04-Ravi-v4c.blend
LOCK=$R/render-slot/blender.lock; BL=~/workspace/tools/blender-4.3.2/blender; export PATH=~/workspace/tools/blender-4.3.2:$PATH
export CACHE=$R/unit4-ravi-v2/render-v2/seg/direction_55t36ap5/direction_6psdgvpr GRID_EDGE_FADE=1
log(){ echo "[$(date +%H:%M:%S)] $*"; }
FL(){ if [ -n "${SLOT_HELD:-}" ]; then "$@"; else flock -E 75 -w 3600 "$LOCK" "$@"; fi; }
for s in ${*:-apply proof expose render splice}; do case $s in
apply)
  h0=$(sha256sum "$V4"|cut -c1-16)
  FL "$BL" -b "$V4" -t 2 --python-exit-code 1 -P "$HERE/apply_u4c.py" -- "$V4C" "$HERE/gain.json" > "$OUT/apply.log" 2>&1 \
   || { grep -q "U4C OK" "$OUT/apply.log" || { grep -qE "Traceback|Error:" "$OUT/apply.log" && { log apply FAILED; tail -8 "$OUT/apply.log"; exit 1; }; log "slot busy"; exit 75; }; }
  grep "U4C OK" "$OUT/apply.log"; [ "$(sha256sum "$V4"|cut -c1-16)" = "$h0" ] && log "v4 untouched ($h0)" ;;
proof)
  FR=$(python3 -c "print(','.join(str(f) for f in list(range(150,221,2))+[455,470,491,504,510,520,530,540,545,550,600,697,1095]))")
  FL "$BL" -b "$V4C" -t 2 --python-exit-code 1 -P "$HERE/proof_frames.py" -- "$FR" "$HERE/proof" > "$OUT/proof.log" 2>&1 \
   || { grep -q "PROOF OK" "$OUT/proof.log" || { grep -qE "Traceback|Error:" "$OUT/proof.log" && { log proof FAILED; tail -8 "$OUT/proof.log"; exit 1; }; log "slot busy"; exit 75; }; }
  log "proof frames done" ;;
expose)
  DEST=$OUT/B040-exposure-v4c.png OUTBLEND=$V4C FL "$BL" -b "$V4C" -t 2 --python-exit-code 1 \
     -P $R/unit5-ravi-v2/photos/expose4.py > "$OUT/expose.log" 2>&1 \
   || { grep -q SAVED "$OUT/expose.log" || { grep -qE "Traceback|Error:" "$OUT/expose.log" && { log expose FAILED; tail -8 "$OUT/expose.log"; exit 1; }; log "slot busy"; exit 75; }; }
  grep -E "EXPOSED|SAVED" "$OUT/expose.log" ;;
render)
  G=$OUT/grid-77-1962.mp4; [ -s "$G" ] && { log "render exists"; continue; }
  cd "$PROJ"; log "render 77..1962 start"
  FL python3 render.py 4 "$G" --start 77 --end 1962 --scene "$V4C" > "$OUT/render.log" 2>&1 \
   || { [ -s "$G" ] || { grep -qE "Traceback|Error" "$OUT/render.log" && { log render FAILED; tail -5 "$OUT/render.log"; exit 1; }; log "slot busy"; exit 75; }; }
  log "render done" ;;
splice)
  python3 - "$R" <<'PYEOF'
import sys, subprocess as sp, os
R=sys.argv[1]; sys.path.insert(0,os.path.join(R,'kit')); import encode as ENC
seg=f'{R}/unit4-ravi-v2/render-v3/seg/s1.mp4'; grid=f'{R}/unit4-ravi-v2/render-v4c/grid-77-1962.mp4'
v3=f'{R}/unit4-ravi-v2/deliver/Unit-04-Ravi-v3.mp4'; out=f'{R}/unit4-ravi-v2/render-v4c/Unit-04-Ravi-v4c.mp4'
FS=1280*720*3//2
def dec(f): return sp.Popen(['ffmpeg','-v','error','-threads','2','-i',f,'-f','rawvideo','-pix_fmt','yuv420p','-'],stdout=sp.PIPE)
def pump(f,n,out):
    p=dec(f); got=0
    while got<n:
        b=p.stdout.read(FS)
        if len(b)<FS: break
        out.write(b); got+=1
    p.stdout.close(); p.wait(); assert got==n,(f,got,n)
enc=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s','1280x720','-r','30','-i','-',
     '-i',v3,'-map','0:v','-map','1:a',*ENC.VIDEO,'-threads','2','-c:a','copy',*ENC.MUX,out]
pe=sp.Popen(enc,stdin=sp.PIPE)
pump(seg,76,pe.stdin); print('head 1-76 v3')
pump(grid,1962-77+1,pe.stdin); print('grid 77-1962 v4c')
pe.stdin.close(); assert pe.wait()==0; print('SPLICE OK',out)
PYEOF
  cp -n "$OUT/Unit-04-Ravi-v4c.mp4" $R/unit4-ravi-v2/deliver/ 2>/dev/null || cp "$OUT/Unit-04-Ravi-v4c.mp4" $R/unit4-ravi-v2/deliver/
  log "delivered unit4-ravi-v2/deliver/Unit-04-Ravi-v4c.mp4" ;;
*) echo "unknown step $s"; exit 2;; esac; done
