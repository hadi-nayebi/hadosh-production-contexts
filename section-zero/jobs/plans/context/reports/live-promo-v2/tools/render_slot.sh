#!/bin/bash
# render_slot.sh CMD...  — the ONE canonical render queue for this VM (P031 + P044 FIFO, DISPATCH §3). Worktree copies of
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
#
# FIFO (P044): each call takes a numbered ticket in plans/render_queue/<lane>/ (counter guarded by flock). Only the
# lowest N tickets may try the lock (N = slots: 1, or RENDER_SLOTS for heavy), so callers are served strictly in arrival
# order — no more "whoever wakes first wins". Tickets of dead callers (pid gone or pid reused: start time differs) are
# removed by the next waiter. A ticket is dropped the moment its caller gets the lock (or exits/is killed: trap).
# A chunked heavy render that calls again goes to the BACK of the queue, so fast-lane and other jobs interleave.
# Every hold is logged to plans/render_slot.log:  EST-start | lane | pid | wait_s | hold_s | rc | frames | T<ticket> cmd
# The holder is written to <lock>.owner.  Heavy slots: RENDER_SLOTS=N, else 2 when MemAvailable >1.5 GB, else 1 (P100).
# Don't wait here at all if you can avoid it: tools/render_request.sh queues the render and frees your worker (P100).
# RENDER_SLOT_DIR overrides the plans dir (tests only).
# LOCK FD (J0081): the lock lives on fd 9 of THIS shell only. The command runs with fd 9 closed (9>&-), so nothing it
# starts (e.g. a warm review server, a setsid/nohup daemon) can inherit the lock and keep holding it after the job ends
# (02:31 EST 2026-12-11: a server restarted inside a hold kept fd 9 and blocked every heavy render ~8 min).
# Never start long-lived servers through render_slot anyway: restart the warm server with
# `bash plans/jobs/J0067-warm-activate/restart.sh` (outside the slot).
P=${RENDER_SLOT_DIR:-$HOME/workspace/section-zero/polish/plans}
LANE=${RENDER_LANE:-heavy}; LOG=$P/render_slot.log; FAST_MAX_FRAMES=${FAST_MAX_FRAMES:-40}; HOLD_MAX=${HOLD_MAX:-120}
est() { TZ=America/New_York date '+%Y-%m-%d %H:%M:%S'; }
[ $# -gt 0 ] || { echo "usage: [RENDER_LANE=fast|heavy] render_slot.sh CMD..." >&2; exit 2; }
# P133: bring the render runner + warm review server back if they are down (VM restart); before any ticket/lock, never
# inside a hold. Cheap when both run. RENDER_ENSURE=0 skips it.
SVC="$(dirname "$(readlink -f "$0")")/render_services.sh"; [ -f "$SVC" ] || SVC=$HOME/workspace/section-zero/polish/tools/render_services.sh
[ -f "$SVC" ] && bash "$SVC" ensure 7>&- 9>&-

frames="${RENDER_FRAMES:-}"
if [ -z "$frames" ]; then   # best-effort frame count from the command line
  frames=$(python3 - "$@" <<'PY'
import sys
a = sys.argv[1:]; n = ''
def val(k):
    return a[a.index(k) + 1] if k in a and a.index(k) + 1 < len(a) else None
try:
    if val('--only'): n = len([x for x in val('--only').split(',') if x])
    elif val('--frames'):
        v = val('--frames')
        if '-' in v: s, e = v.split('-')[:2]; n = int(e) - int(s) + 1
        elif v.isdigit(): n = int(v)
    elif '--time' in a:
        i = a.index('--time'); t0, t1 = float(a[i+1]), float(a[i+2])
        fps = float(val('--fps') or 15); n = max(1, int(round((t1 - t0) * fps)))
except Exception: n = ''
print(n)
PY
)
fi

# LIVE-PROMO-PREP-V2 (2026-12-13): warm-server renders get their own lane. A review.py job (not --cold) or a
# warm_png / pngt client does its drawing inside the long-lived heavy warm review server (its own process, already
# serialized there), so it does not need a heavy CPU slot. In the heavy queue it waited behind unchunked Blender holds
# (08:32-08:44 EST: two Blender holds of 5-12 min each, review/identity tickets 413/414 queued 9+ min). Lane "warm":
# lock plans/render.warm.lock, 1 slot, FIFO like the others, nice 5, no kill (OVER-HOLD logged past HOLD_MAX).
if [ "$LANE" = heavy ] && [ -z "${RENDER_NO_WARM_LANE:-}" ]; then
  case " $* " in *" --cold"*) ;; *review.py*|*warm_png.py*|*ident_client.py*) LANE=warm;; esac
fi
if [ "$LANE" = warm ]; then
  LOCK=$P/render.warm.lock; NICE=5; N=1
elif [ "$LANE" = fast ]; then
  LOCK=$P/render.fast.lock; NICE=0
  if [ -z "$frames" ]; then
    echo "render_slot[fast]: frame count unknown — set RENDER_FRAMES=N (≤$FAST_MAX_FRAMES) or use the heavy lane" >&2; exit 64
  fi
  if [ "$frames" -gt "$FAST_MAX_FRAMES" ]; then
    echo "render_slot[fast]: REFUSED $frames frames > $FAST_MAX_FRAMES — run it on the heavy lane (chunked)" >&2
    echo "$(est) | fast | $$ | 0 | 0 | 64 | $frames | REFUSED $*" >> "$LOG"; exit 64
  fi
  # LIVE-PROMO-PREP-V2: fast-lane review/warm_png commands use the fast lane's OWN warm server, so they never queue
  # behind heavy-lane renders on one page (that wait was counted in the 120 s cap and killed them).
  export MUSE_REVIEW_PORTFILE=${MUSE_REVIEW_FAST_PORTFILE:-/tmp/muse-review-fast.json}
  case " $* " in *review.py*)
    PF=$MUSE_REVIEW_PORTFILE
    if ! { [ -f "$PF" ] && kill -0 "$(python3 -c "import json;print(json.load(open('$PF'))['pid'])" 2>/dev/null)" 2>/dev/null; }; then
      echo "render_slot[fast]: warm review server not ready yet — this check renders cold (+~35 s); render_services.sh is starting it" >&2
    fi;;
  esac
  N=1
else
  LANE=heavy; LOCK=$P/render.lock; NICE=19; N=${RENDER_SLOTS:-}
  # LIVE-PROMO-PREP-V2: a browser render (Chromium: review.py / capture2.py / warm_png.py) at nice 19 got ~1/66 of a CPU
  # against the nice-0 PDF/panel/grep work on this 1.5-CPU cell: a cold Chromium never finished loading the scene in
  # 18 min (07:3x EST). Browser renders in the heavy lane run at nice ${BROWSER_NICE:-5}; Blender stays at 19.
  case " $* " in *review.py*|*capture2.py*|*capture.py*|*warm_png.py*) NICE=${BROWSER_NICE:-5};; esac
  if [ -z "$N" ]; then   # P100: a 2nd heavy slot only while free memory > 1.5 GB (re-read on each call)
    avail=$(awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo); N=1; [ "${avail:-0}" -gt 1536 ] && N=2
  fi
fi

# ---- FIFO ticket ----------------------------------------------------------------------------------------------------
Q=$P/render_queue/$LANE; mkdir -p "$Q"
pstart() { awk '{print $22}' "/proc/$1/stat" 2>/dev/null; }   # process start time (clock ticks) — detects pid reuse
ME_START=$(pstart $$)
{
  flock 8
  seq=$(( $(cat "$Q/.seq" 2>/dev/null || echo 0) + 1 )); echo $seq > "$Q/.seq"
  TICKET=$(printf '%08d.%d' "$seq" "$$")
  printf '%s %s %s\n%s\n' "$$" "$ME_START" "$(est)" "$*" | cut -c1-400 > "$Q/$TICKET.tmp" && mv "$Q/$TICKET.tmp" "$Q/$TICKET"
  echo "$TICKET" > "$Q/.mine.$$"
} 8>>"$Q/.guard"
TICKET=$(cat "$Q/.mine.$$"); rm -f "$Q/.mine.$$"
SEQ=$((10#${TICKET%%.*}))
trap 'rm -f "$Q/$TICKET"' EXIT
trap 'rm -f "$Q/$TICKET"; exit 143' TERM INT HUP

# prune tickets whose caller is gone; print how many live tickets are ahead of mine
ahead() {
  local n=0 t pid st
  for t in $(ls "$Q" 2>/dev/null | grep -E '^[0-9]{8}\.[0-9]+$' | sort); do
    [ "$t" = "$TICKET" ] && break
    pid=${t#*.}; read -r _ st _ < "$Q/$t" 2>/dev/null
    if [ ! -d /proc/$pid ] || [ "$(pstart "$pid")" != "$st" ]; then
      rm -f "$Q/$t"; echo "$(est) | $LANE | $pid | - | - | - | - | STALE-TICKET removed $t" >> "$LOG"; continue
    fi
    n=$((n + 1))
  done
  echo $n
}

t0=$(date +%s); told=-1
while :; do
  a=$(ahead)
  if [ "$a" -lt "$N" ]; then
    for i in $(seq 1 "$N"); do
      f=$LOCK; [ "$i" -gt 1 ] && f=$LOCK.$i
      exec 9>>"$f"
      if flock -n 9; then
        rm -f "$Q/$TICKET"                       # out of the queue: the next caller becomes head
        t1=$(date +%s); waited=$((t1 - t0))
        [ $waited -gt 0 ] && echo "render_slot[$LANE]: ticket $SEQ waited ${waited}s for $(basename "$f")" >&2
        echo "$$ $(est) [$LANE] T$SEQ $*" > "$f.owner"
        start=$(est)
        if [ "$LANE" = fast ]; then
          timeout -k 5 $HOLD_MAX nice -n $NICE "$@" 9>&-; rc=$?
          { [ $rc -eq 124 ] || [ $rc -eq 137 ]; } && echo "render_slot[fast]: KILLED after ${HOLD_MAX}s — too big for the fast lane; split it or use heavy" >&2
        else
          nice -n $NICE "$@" 9>&-; rc=$?
        fi
        held=$(( $(date +%s) - t1 )); : > "$f.owner"
        note=""; [ "$LANE" != fast ] && [ $held -gt $HOLD_MAX ] && note=" OVER-HOLD(chunk it)"
        echo "$start | $LANE | $$ | $waited | $held | $rc | ${frames:-?} |$note T$SEQ $*" | cut -c1-400 >> "$LOG"
        exit $rc
      fi
      exec 9>&-
    done
  elif [ "$a" != "$told" ]; then
    echo "render_slot[$LANE]: ticket $SEQ queued, $a ahead" >&2; told=$a
  fi
  sleep 0.5
done
