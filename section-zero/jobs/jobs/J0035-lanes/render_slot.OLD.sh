#!/bin/bash
# render_slot.sh CMD...  : run a render-heavy command (Chromium capture/review, Blender, ffmpeg encode, audio mix render)
# only while holding the VM's render slot. Waits (queues) until a slot is free, then runs niced. See plans/DISPATCH.md §3.
# RENDER_SLOTS=N (default 1) allows N concurrent renders: slot files render.lock, render.lock.2, ...
# The holder is written to <slot>.owner (pid, EST start time, command) so anyone can see who has it.
LOCK=${RENDER_LOCK:-$HOME/workspace/section-zero/polish/plans/render.lock}; N=${RENDER_SLOTS:-1}
waited=0
while :; do
  for i in $(seq 1 "$N"); do
    f=$LOCK; [ "$i" -gt 1 ] && f=$LOCK.$i
    exec 9>>"$f"
    if flock -n 9; then
      [ $waited -gt 0 ] && echo "render_slot: waited ${waited}s for $f" >&2
      echo "$$ $(TZ=America/New_York date '+%Y-%m-%d %H:%M:%S') $*" > "$f.owner"
      nice -n 10 "$@"; rc=$?
      : > "$f.owner"; exit $rc
    fi
    exec 9>&-
  done
  sleep 5; waited=$((waited + 5))
done
