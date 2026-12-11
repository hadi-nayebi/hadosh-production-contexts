#!/bin/bash
# render_slot.sh CMD...  — the ONE canonical render queue for this VM (P031, DISPATCH §3). Worktree copies of
# tools/render_slot.sh are 2-line wrappers that exec this file.
#
# Two lanes, two locks, so fast checks never wait behind long renders:
#   RENDER_LANE=fast   lock plans/render.fast.lock. For label/JSON-value checks: ≤40 frames, hard 120 s limit per hold
#                      (killed with a clear error past that), normal CPU priority (nice 0, heavy runs at 19 so the
#                      kernel favours the fast job). Uses the warm review server when review.py is the command.
#                      Frame count: RENDER_FRAMES=N if you know it; otherwise parsed from capture2 --only a,b,c /
#                      --frames / review.py --time A B --fps F. Over 40 frames → refused (exit 64): use heavy.
#   RENDER_LANE=heavy  (default) lock plans/render.lock, nice -n 19. Blender/sequence renders must be CHUNKED so one
#                      hold ≤120 s: call render_slot.sh once per chunk (e.g. blender -s A -e B), so the slot is
#                      re-queued between chunks. A hold over 120 s is logged as OVER-HOLD (not killed: work is kept).
# Every hold is logged to plans/render_slot.log:  EST-start | lane | pid | wait_s | hold_s | rc | frames | cmd
# The holder is written to <lock>.owner.  RENDER_SLOTS=2 (heavy only) when free mem >2 GB and load(1m) <3.
P=$HOME/workspace/section-zero/polish/plans
LANE=${RENDER_LANE:-heavy}; LOG=$P/render_slot.log; FAST_MAX_FRAMES=${FAST_MAX_FRAMES:-40}; HOLD_MAX=120
est() { TZ=America/New_York date '+%Y-%m-%d %H:%M:%S'; }
[ $# -gt 0 ] || { echo "usage: [RENDER_LANE=fast|heavy] render_slot.sh CMD..." >&2; exit 2; }

frames="${RENDER_FRAMES:-}"
if [ -z "$frames" ]; then   # best-effort frame count from the command line
  frames=$(python3 - "$@" <<'PY'
import sys
a = sys.argv[1:]; n = ''
def val(k):
    return a[a.index(k) + 1] if k in a and a.index(k) + 1 < len(a) else None
if val('--only'): n = len([x for x in val('--only').split(',') if x])
elif val('--frames'):
    v = val('--frames')
    if '-' in v: s, e = v.split('-')[:2]; n = int(e) - int(s) + 1
    elif v.isdigit(): n = int(v)
elif '--time' in a:
    i = a.index('--time'); t0, t1 = float(a[i+1]), float(a[i+2])
    fps = float(val('--fps') or 15); n = max(1, int(round((t1 - t0) * fps)))
print(n)
PY
)
fi

if [ "$LANE" = fast ]; then
  LOCK=$P/render.fast.lock; NICE=0
  if [ -z "$frames" ]; then
    echo "render_slot[fast]: frame count unknown — set RENDER_FRAMES=N (≤$FAST_MAX_FRAMES) or use the heavy lane" >&2; exit 64
  fi
  if [ "$frames" -gt "$FAST_MAX_FRAMES" ]; then
    echo "render_slot[fast]: REFUSED $frames frames > $FAST_MAX_FRAMES — run it on the heavy lane (chunked)" >&2
    echo "$(est) | fast | $$ | 0 | 0 | 64 | $frames | REFUSED $*" >> "$LOG"; exit 64
  fi
  case " $* " in *review.py*)
    PF=${MUSE_REVIEW_PORTFILE:-/tmp/muse-review-server.json}
    if ! { [ -f "$PF" ] && kill -0 "$(python3 -c "import json;print(json.load(open('$PF'))['pid'])" 2>/dev/null)" 2>/dev/null; }; then
      echo "render_slot[fast]: WARNING warm review server not running — this check renders cold (+~35 s); Ravi restarts it (DISPATCH §9.0)" >&2
    fi;;
  esac
  N=1
else
  LOCK=$P/render.lock; NICE=19; N=${RENDER_SLOTS:-1}
fi

t0=$(date +%s)
while :; do
  for i in $(seq 1 "$N"); do
    f=$LOCK; [ "$i" -gt 1 ] && f=$LOCK.$i
    exec 9>>"$f"
    if flock -n 9; then
      t1=$(date +%s); waited=$((t1 - t0))
      [ $waited -gt 0 ] && echo "render_slot[$LANE]: waited ${waited}s for $(basename "$f")" >&2
      echo "$$ $(est) [$LANE] $*" > "$f.owner"
      start=$(est)
      if [ "$LANE" = fast ]; then
        timeout -k 5 $HOLD_MAX nice -n $NICE "$@"; rc=$?
        [ $rc -eq 124 ] || [ $rc -eq 137 ] && echo "render_slot[fast]: KILLED after ${HOLD_MAX}s — too big for the fast lane; split it or use heavy" >&2
      else
        nice -n $NICE "$@"; rc=$?
      fi
      held=$(( $(date +%s) - t1 )); : > "$f.owner"
      note=""; [ "$LANE" != fast ] && [ $held -gt $HOLD_MAX ] && note=" OVER-HOLD(chunk it)"
      echo "$start | $LANE | $$ | $waited | $held | $rc | ${frames:-?} |$note $*" | cut -c1-400 >> "$LOG"
      exit $rc
    fi
    exec 9>&-
  done
  sleep 1
done
