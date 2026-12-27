#!/bin/bash
# Unit 4 v4: smooth-fading speed-reference grid (Hadi, Dec 23 19:50 "it has to disappear and fade out not sharply end").
# Rehearsed by origin-grid/prep-u4 (see README there). Steps, each idempotent:
#   1 patch   back up PROJECT/opening/fast -> fast.bak-pre-fade, copy in patched raster.cpp + __init__.py
#             (raster.so rebuilds itself on first import because raster.cpp is newer). Faces with fade<1 draw as a
#             translucent overlay; every other pixel uses the unchanged formula.
#   2 apply   apply_fade.py on Picture-04-Ravi-v3.blend -> Picture-04-Ravi-v4.blend (v3 never written; asserts
#             1659 curves / 47668 keys, key times and values unchanged)
#   3 render  render.py 4 range GA..GB with --scene v4 (grid visible 77..1802; scale 0 at <=76 and >=1802)
#             -> OUT/grid-GA-GB.mp4. Exits 75 if the Blender slot is busy (no waiting loop; just rerun later).
#   4 splice  v3 frames 1..GA-1 + new GA..GB + v3 GB+1..1962 (decoded from render-v3/seg s1..s5), kit encode
#             (CRF 15), audio STREAM-COPIED from deliver/Unit-04-Ravi-v3.mp4 -> OUT/Unit-04-Ravi-v4.mp4
#   5 verify  1962 frames, audio packet hash identical to v3, frames outside GA..GB match v3 (seam diffs printed)
# Usage: u4_v4_fade.sh PROJECT OUTDIR [GA GB] [steps...]     e.g.  u4_v4_fade.sh <proj> <out> 77 1802 patch apply render splice verify
# Rehearsal used a throwaway COPY of the project and GA..GB = 77..84 (see README).
set -euo pipefail
PROJ=$(realpath "$1"); OUT=$(realpath -m "$2"); GA=${3:-77}; GB=${4:-1802}; shift 4 || shift $#
STEPS=${*:-patch apply render splice verify}
HERE=$(dirname "$(realpath "$0")")
U4=$(realpath "$PROJ/../..")                       # unit4-ravi-v2 (holds render-v3/seg and deliver)
SEGS=${SEGS:-$U4/render-v3/seg}; V3MP4=${V3MP4:-$U4/deliver/Unit-04-Ravi-v3.mp4}
LOCK=/home/hatch/workspace/projects/section-zero-blender/render-slot/blender.lock
BL=~/workspace/tools/blender-4.3.2/blender; export PATH=~/workspace/tools/blender-4.3.2:$PATH
V3=$PROJ/opening/Picture-04-Ravi-v3.blend; V4=$PROJ/opening/Picture-04-Ravi-v4.blend
mkdir -p "$OUT"; log(){ echo "[$(date +%H:%M:%S)] $*"; }
for s in $STEPS; do case $s in
patch)
  F=$PROJ/opening/fast
  if cmp -s "$HERE/fast-new/raster.cpp" "$F/raster.cpp"; then log "patch: already applied"; else
    [ -e "$PROJ/opening/fast.bak-pre-fade" ] || cp -a "$F" "$PROJ/opening/fast.bak-pre-fade"
    cp --remove-destination "$HERE/fast-new/raster.cpp" "$HERE/fast-new/__init__.py" "$F/"
    touch "$F/raster.cpp"; log "patch: applied (backup opening/fast.bak-pre-fade)"; fi ;;
apply)
  [ -e "$V4" ] && { log "apply: $V4 exists, leaving it"; continue; }
  h0=$(sha256sum "$V3" | cut -c1-16)
  flock -w 60 "$LOCK" "$BL" -b "$V3" -t 1 --python-exit-code 1 -P "$HERE/apply_fade.py" -- "$V4" "$OUT/apply-v4.json" \
     > "$OUT/apply-v4.log" 2>&1 || { rc=$?; grep -q "FADE OK" "$OUT/apply-v4.log" || { log "apply failed or slot busy rc=$rc"; exit 75; }; }
  grep "FADE OK" "$OUT/apply-v4.log"; [ "$(sha256sum "$V3" | cut -c1-16)" = "$h0" ] && log "apply: v3 untouched ($h0)" ;;
render)
  R=$OUT/grid-$GA-$GB.mp4; [ -s "$R" ] && { log "render: $R exists"; continue; }
  cd "$PROJ"; log "render: $GA..$GB start"
  flock -w 60 "$LOCK" python3 render.py 4 "$R" --start "$GA" --end "$GB" --scene "$V4" > "$OUT/render-$GA-$GB.log" 2>&1 \
     || { [ -s "$R" ] || { grep -qE "Traceback|Error" "$OUT/render-$GA-$GB.log" && { log "render FAILED"; tail -5 "$OUT/render-$GA-$GB.log"; exit 1; }; log "slot busy: rerun later"; exit 75; }; }
  log "render: done $R" ;;
splice)
  python3 - "$SEGS" "$OUT/grid-$GA-$GB.mp4" "$V3MP4" "$OUT/Unit-04-Ravi-v4.mp4" "$GA" "$GB" <<'EOF'
import sys, subprocess as sp, os
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/kit')); import encode as ENC
segdir, grid, v3, out, ga, gb = sys.argv[1:5] + list(map(int, sys.argv[5:7]))
segs = [('s1',1,400),('s2',401,900),('s3',901,1400),('s4',1401,1841),('s5',1842,1962)]
FS = 1280*720*3//2
def dec(f): return sp.run(['ffmpeg','-v','error','-threads','2','-i',f,'-f','rawvideo','-pix_fmt','yuv420p','-'], stdout=sp.PIPE, check=True).stdout
enc = ['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s','1280x720','-r','30','-i','-',
       '-i', v3, '-map','0:v','-map','1:a', *ENC.VIDEO, '-threads','2', '-c:a','copy', *ENC.MUX, out]
pe = sp.Popen(enc, stdin=sp.PIPE); tot = 0
def put(raw, a, b, src):   # raw holds frames a..b
    global tot; pe.stdin.write(raw); tot += b-a+1; print('frames', a, b, src, flush=True)
for name, a, b in segs:                      # v3 before the grid range
    lo, hi = a, min(b, ga-1)
    if lo > hi: continue
    raw = dec(f'{segdir}/{name}.mp4'); assert len(raw) == (b-a+1)*FS; put(raw[(lo-a)*FS:(hi-a+1)*FS], lo, hi, 'v3 '+name)
raw = dec(grid); assert len(raw) == (gb-ga+1)*FS, (len(raw)/FS, gb-ga+1); put(raw, ga, gb, 'v4 grid')
for name, a, b in segs:                      # v3 after the grid range
    lo, hi = max(a, gb+1), b
    if lo > hi: continue
    raw = dec(f'{segdir}/{name}.mp4'); assert len(raw) == (b-a+1)*FS; put(raw[(lo-a)*FS:(hi-a+1)*FS], lo, hi, 'v3 '+name)
pe.stdin.close(); assert pe.wait() == 0; assert tot == 1962, tot
print('SPLICE OK', tot, out)
EOF
  ;;
verify)
  python3 - "$V3MP4" "$OUT/Unit-04-Ravi-v4.mp4" "$GA" "$GB" <<'EOF'
import sys, subprocess as sp, json, hashlib, numpy as np
v3, v4, ga, gb = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
def probe(f, s): return json.loads(sp.check_output(['ffprobe','-v','error','-select_streams',s,'-count_packets','-show_entries','stream=nb_read_packets,codec_name,sample_rate,channels,duration_ts','-of','json',f]))['streams'][0]
def ahash(f): return hashlib.sha256(sp.run(['ffmpeg','-v','error','-i',f,'-map','0:a','-c','copy','-f','data','-'],stdout=sp.PIPE,check=True).stdout).hexdigest()
p3, p4 = probe(v3,'v:0'), probe(v4,'v:0'); a3, a4 = ahash(v3), ahash(v4)
assert p4['nb_read_packets'] == '1962', p4; print('video frames', p4['nb_read_packets'], '(v3', p3['nb_read_packets'], ')')
print('audio stream-copied identical:', a3 == a4, a4[:16]); assert a3 == a4
def frame(f, n): return np.frombuffer(sp.run(['ffmpeg','-v','error','-i',f,'-vf',f'select=eq(n\\,{n-1})','-frames:v','1','-f','rawvideo','-pix_fmt','gray','-'],stdout=sp.PIPE,check=True).stdout,np.uint8).astype(float)
for n in sorted({1, ga-1, ga, gb, min(gb+1,1962), 1962}):
    d = np.abs(frame(v3, n) - frame(v4, n)); print(f'frame {n}: mean |v4-v3| {d.mean():.2f}  max {d.max():.0f}', '(grid range)' if ga <= n <= gb else '(outside: expect encode noise only)')
print('VERIFY OK')
EOF
  ;;
*) echo "unknown step $s"; exit 2;; esac; done
