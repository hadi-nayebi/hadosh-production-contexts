#!/bin/bash
# GITQ-1837 fallback supervisor: start the pusher loop if it is not running (heartbeat < 3 min = alive).
# systemd is NOT used: the service manager cannot reach GitHub without copying the egress proxy
# credentials into a unit/env file, which is forbidden. Run this from any agent turn (cron/hook/chat).
HID=${SZ_GITQ_HID:-~/workspace/goals/section-zero-polish-through-language-space/hidden_files/gitq}
P=~/workspace/section-zero/polish/plans/context/pusher.py
mkdir -p "$HID" "$HID/tmp"
# A-446 (2026-12-17): pusher ENOSPC 15:59+16:00 EST, 0 API calls, workspace disk
# 94G free; TTS hit ENOSPC ~16:02 too. Shared small fs = /tmp tmpfs (512M,
# double-mounted over an 800M one): pusher temp writes (merge3 TemporaryDirectory,
# gittransport mkstemp index, git subprocess) defaulted there. TMPDIR now points
# at $HID/tmp on the workspace disk, and a watchdog (below) restarts a dead
# pusher within 60s instead of waiting for the next agent wake (16:00->16:03 gap).
PUSHER_CMD=${SZ_PUSHER_CMD:-"python3 ~/workspace/section-zero/polish/plans/context/pusher_git.py --transport hybrid --loop adaptive"}
WATCH_POLL=${SZ_WATCH_POLL:-15}   # dead-pid detection bound: poll + start < 60s
# A-628 (2026-12-17 23:33): a just-started pusher whose first cycle blocks in
# fetch (180s timeout in gittransport) still showed the OLD heartbeat, so the
# watchdog killed+restarted it every 15s poll; each restart spawned another
# fetch contending for shallow.lock. Grace bounds restarts to one per window:
# 300s = fetch timeout 180s + first-cycle overhead. Heartbeat is now also
# touched at pusher startup (pusher.py), grace is the structural backstop.
WATCH_GRACE=${SZ_WATCH_GRACE:-300}
SELF=$(readlink -f "$0")
wlog() { echo "$(date '+%F %T') $*" >> "$HID/watch.log"; }
LAST_HELD=""
# RENDER-LOOPS 2026-12-20 (~11:30 EST): after the ~09:15 EST reboot the arrow-factory beat-fix runner stayed dead
# with 6 specs pending until an owner restarted it by hand, and the queue ager ran pre-fix code forever because only
# the pusher/stage writer had a stale-code restart. One keep-alive for both render loops, called on every wake AND
# every 4th watchdog tick (~60 s), so a reboot heals within a minute of the watchdog coming back.
#   - ager: start if absent; restart if blender_lock.py is newer than the ager process (a pure poll loop holding no
#     render slot, so a restart can never interrupt a render);
#   - factory runners: `factory.py ensure` starts a runner per priority with pending specs and no live runner
#     (runner.lock free); a live runner is never touched; a runner STOPPED after 3 crashes is reported, not looped.
AL=${SZ_AL:-~/workspace/goals/section-zero-polish-through-language-space/hidden_files/assets_line}
AGER_PAT=${SZ_AGER_PAT:-"blender_lock.py ager"}
keep_render_loops() {
  local _a _st _mt
  _a=$(pgrep -of "$AGER_PAT")
  if [ -n "$_a" ]; then
    _st=$(date -d "$(ps -o lstart= -p "$_a" 2>/dev/null)" +%s 2>/dev/null || echo 0)
    _mt=$(stat -c %Y "$AL/blender_lock.py" 2>/dev/null || echo 0)
    # +2 s margin: ps lstart is derived from boot time + jiffies and can read a second early vs file mtime
    if [ "$_mt" -gt $(( _st + 2 )) ] && [ "$_st" -gt 0 ]; then
      echo "queue ager: stale code (blender_lock.py newer than pid $_a), restarting"
      kill "$_a" 2>/dev/null; sleep 1; kill -0 "$_a" 2>/dev/null && kill -9 "$_a" 2>/dev/null; _a=""
    fi
  fi
  if [ -z "$_a" ]; then
    # MACH-STAGEREFRESH 2026-12-20 11:47: `8>&- 9>&-` on the backgrounded command made bash SAVE fd 9 (watch.lock)
    # to fd 12 in the forked parent of the ager; that bash lived as long as the ager and held the watcher lock, so
    # after a stale-code watcher restart every new watcher exited ("another watcher holds the lock"). Close the
    # lock fds with a bare `exec` (no save) before anything forks.
    ( exec 8>&- 9>&-; cd "$AL" && exec setsid nohup python3 "$AL/blender_lock.py" ager >/dev/null 2>&1 < /dev/null ) &
    sleep 0.5
  fi
  echo "queue ager: $(pgrep -f "$AGER_PAT" >/dev/null && echo "alive pid $(pgrep -of "$AGER_PAT")" || echo FAILED)"
  ( cd "$AL/arrow_factory" && timeout 30 python3 factory.py ensure 8>&- 9>&- ) 2>&1 || echo "factory ensure: ERROR $?"
}
# SPRINT-2041: pidfile lost while the loop lives (restart_if_stale rm after a
# kill the loop survived) made every reader call the pusher dead: the
# pre-race-fix watchdog spawned a refused duplicate every 15s poll (162 in
# pusher.out by 20:46), liveness FAILed "no pid", and restart_if_stale
# no-opped on the missing file so stale code never restarted. The loop-lock
# holder + fresh heartbeat IS the running loop: heal the pidfile from it
# wherever identity is read (watchdog tick, start lock, wake path).
heal_pidfile() {
  local _p _l _age
  _p=$(cat "$HID/pusher.pid" 2>/dev/null)
  [ -n "$_p" ] && kill -0 "$_p" 2>/dev/null && return 0
  _l=$(cat "$HID/pusher-loop.lock" 2>/dev/null)
  [ -n "$_l" ] && kill -0 "$_l" 2>/dev/null || return 1
  _age=$(( $(date +%s) - $(stat -c %Y "$HID/heartbeat" 2>/dev/null || echo 0) ))
  [ "$_age" -lt 1200 ] || return 1
  echo "$_l" > "$HID/pusher.pid"
  wlog "healed pusher.pid from loop lock: $_l (heartbeat ${_age}s)"
  return 0
}
start_pusher() { # respects STOP only; held logged once per state, not per poll
  # ENG-PUSHER-RACE-1955: supervisor wake + watchdog both saw a dead
  # pidfile at 19:39 and each started a loop 1s apart; the duplicates
  # raced every cycle (base.json.tmp, ENG-1926a lost). Starting is now
  # serialized on start.lock with the alive-recheck INSIDE the lock, and
  # the spawned pusher must not inherit the lock fd (8>&- below).
  exec 8>"$HID/start.lock"; flock 8
  local _pid; _pid=$(cat "$HID/pusher.pid" 2>/dev/null)
  # ENG-PUSHER-RACE-1955: pidfile can be lost (concurrent restart rm);
  # the loop-lock holder + fresh heartbeat is the running loop.
  local _lpid; _lpid=$(cat "$HID/pusher-loop.lock" 2>/dev/null)
  if [ -n "$_lpid" ] && kill -0 "$_lpid" 2>/dev/null; then
    local _lage=$(( $(date +%s) - $(stat -c %Y "$HID/heartbeat" 2>/dev/null || echo 0) ))
    if [ "$_lage" -lt 1200 ]; then heal_pidfile; flock -u 8; exec 8>&-; return 0; fi
  fi
  if [ -n "$_pid" ] && kill -0 "$_pid" 2>/dev/null && [ "$_pid" != "$$" ]; then
    local _age=$(( $(date +%s) - $(stat -c %Y "$HID/heartbeat" 2>/dev/null || echo 0) ))
    if [ "$_age" -lt 1200 ]; then flock -u 8; exec 8>&-; return 0; fi
  fi
  _SPAWNED=0; _start_pusher_locked
  # Hold the lock until the new loop writes its pidfile (or 10s): releasing
  # at spawn would let a second starter recheck the still-dead old pidfile
  # and duplicate the start this lock exists to prevent.
  if [ "$_SPAWNED" = 1 ]; then
    for _i in $(seq 1 20); do
      _np=$(cat "$HID/pusher.pid" 2>/dev/null)
      if [ -n "$_np" ] && [ "$_np" != "$_pid" ] && kill -0 "$_np" 2>/dev/null; then break; fi
      sleep 0.5
    done
  fi
  flock -u 8; exec 8>&-
}
_start_pusher_locked() {
  if [ -f "$HID/STOP" ]; then [ "$LAST_HELD" = STOP ] || wlog "held: STOP file"; LAST_HELD=STOP; return 0; fi
  # A-986 (2026-12-18 14:16-14:21: dead pusher, watchdog restart held by
  # REST_BLOCK_UNTIL, queue peaked 13): local restart bypasses the REST block.
  # Starting the process makes no GitHub call; pusher.py cycle() refuses every
  # REST call until the block passes, so the restart cannot re-hit GitHub.
  if [ -f "$HID/REST_BLOCK_UNTIL" ] && [ "$(date +%s)" -lt "$(cat "$HID/REST_BLOCK_UNTIL" 2>/dev/null || echo 0)" ]; then
    wlog "starting under REST_BLOCK_UNTIL $(cat "$HID/REST_BLOCK_UNTIL") (local restart bypass; REST waits in cycle)"; fi
  LAST_HELD=""
  # 2026-12-19 19:08: watchdog-spawned pusher inherited fd 9 (watch.lock flock);
  # ensure_watcher's stale-heartbeat restart killed the old watchdog but the
  # pusher kept the lock, so the new watcher exited and none remained. Close it.
  GH_CALLER=pusher TMPDIR="$HID/tmp" setsid nohup bash -c "$PUSHER_CMD" >> "$HID/pusher.out" 2>&1 < /dev/null 9>&- 8>&- &
  _SPAWNED=1
  echo "$(date +%s) $!" > "$HID/watch_started"   # A-628: grace anchor
  wlog "pusher started (launcher pid $!)"
}
check_once() { # one watchdog tick: restart iff pid dead, or alive with heartbeat >1200s
  local pid age started since
  heal_pidfile   # SPRINT-2041: lost pidfile != dead loop (see heal_pidfile)
  pid=$(cat "$HID/pusher.pid" 2>/dev/null)
  started=$(awk '{print $1}' "$HID/watch_started" 2>/dev/null); since=$(( $(date +%s) - ${started:-0} ))
  if [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null; then
    age=$(( $(date +%s) - $(stat -c %Y "$HID/heartbeat" 2>/dev/null || echo 0) ))
    [ "$age" -lt 1200 ] && return 0
    # A-628: never restart-loop a just-started pusher (first cycle may block in
    # fetch up to its 180s timeout before the heartbeat moves).
    if [ "$since" -lt "$WATCH_GRACE" ]; then
      [ "$LAST_HELD" = GRACE ] || wlog "pusher pid $pid heartbeat ${age}s but started ${since}s ago (< grace ${WATCH_GRACE}s): waiting"
      LAST_HELD=GRACE; return 0
    fi
    wlog "pusher pid $pid heartbeat ${age}s > 1200s: killing and restarting"
    # A-628: kill the process GROUP (setsid launcher = group leader) so a hung
    # git fetch child dies too and releases shallow.lock; killing only the
    # pusher left the fetch holding the lock for the next incarnation.
    kill -- "-$pid" 2>/dev/null || kill "$pid" 2>/dev/null; sleep 1
  elif [ -n "$(cat "$HID/pusher-loop.lock" 2>/dev/null)" ] && kill -0 "$(cat "$HID/pusher-loop.lock" 2>/dev/null)" 2>/dev/null && [ "$(( $(date +%s) - $(stat -c %Y "$HID/heartbeat" 2>/dev/null || echo 0) ))" -lt 1200 ]; then
    return 0   # ENG-PUSHER-RACE-1955: loop alive, pidfile lost; it self-heals next iteration
  else
    # A-628: pidfile not yet written by a just-started pusher whose launcher is
    # still alive: wait, don't spawn a second one. Launcher dead = real crash,
    # restart at once (A-446 bound).
    local lpid; lpid=$(awk '{print $2}' "$HID/watch_started" 2>/dev/null)
    if [ "$since" -lt "$WATCH_GRACE" ] && [ -n "$lpid" ] && kill -0 "$lpid" 2>/dev/null; then return 0; fi
    wlog "pusher dead (pidfile '${pid:-none}'): restarting"
  fi
  start_pusher
}
# SPRINT-2041: the 20:46 duplicate-spawn storm ran on a watchdog started
# 19:22 EST, before the 20:23 race fix landed; ensure_watcher only restarted
# it on a stale watch.heartbeat, which the old code stamped fine, so the fix
# sat in the file while the old loop kept spawning. Same REV-1513 rule as
# restart_if_stale, applied to the watcher itself: script newer than the
# watcher process = restart it. Pure decision fn so the selftest can plant it.
watcher_needs_restart() { # wage pid_age self_mtime watcher_start_epoch -> reason or empty
  if [ "$3" -gt "$4" ] && [ "$4" -gt 0 ]; then echo "stale-code (script newer than watcher)"; return; fi
  if [ "$1" -gt 120 ] && [ "$2" -ge 120 ]; then echo "watch.heartbeat ${1}s stale"; return; fi
  echo ""
}
ensure_watcher() { # single detached --watch loop; flock inside it is the real guard
  local wpid wage wstart reason; wpid=$(cat "$HID/watch.pid" 2>/dev/null)
  if [ -n "$wpid" ] && kill -0 "$wpid" 2>/dev/null; then
    # A-1131: a watcher started before watch.heartbeat existed never stamps;
    # missing/stale stamp (>120s, pidfile itself older than that) = stale-code
    # watcher: restart it so the liveness stamp starts. A just-started watcher
    # stamps on its first loop iteration, well inside 120s.
    wage=$(( $(date +%s) - $(stat -c %Y "$HID/watch.heartbeat" 2>/dev/null || echo 0) ))
    wstart=$(date -d "$(ps -o lstart= -p "$wpid" 2>/dev/null)" +%s 2>/dev/null || echo 0)
    reason=$(watcher_needs_restart "$wage" "$(( $(date +%s) - $(stat -c %Y "$HID/watch.pid" 2>/dev/null || echo 0) ))" \
             "$(stat -c %Y "$SELF" 2>/dev/null || echo 0)" "$wstart")
    [ -z "$reason" ] && return 0
    echo "watchdog pid $wpid $reason: restarting watcher (A-1131/SPRINT-2041)"
    kill "$wpid" 2>/dev/null; sleep 1
  fi
  # SPRINT-2041: spawn-and-hope left no watcher when the old watcher's
  # lock-holding child outlived the kill by seconds. Wait for the new
  # watcher to prove itself (watch.pid changed + alive), retrying the spawn
  # while the lock drains; bounded 20s.
  local _old="$wpid" _i _np
  for _i in $(seq 1 40); do
    _np=$(cat "$HID/watch.pid" 2>/dev/null)
    if [ -n "$_np" ] && [ "$_np" != "$_old" ] && kill -0 "$_np" 2>/dev/null; then
      echo "pusher watchdog up pid $_np (poll ${WATCH_POLL}s)"; return 0; fi
    if [ $(( _i % 10 )) = 1 ]; then
      SZ_GITQ_HID="$HID" SZ_WATCH_POLL="$WATCH_POLL" setsid nohup bash "$SELF" --watch >> "$HID/watch.log" 2>&1 < /dev/null &
      echo "pusher watchdog started (launcher pid $!, poll ${WATCH_POLL}s)"
    fi
    sleep 0.5
  done
  echo "pusher watchdog FAILED to start within 20s (watch.pid '${_np:-none}')"
}
# A-1131: external liveness proof on every wake (independent of the watchdog):
# pusher pid+heartbeat and watchdog pid+watch.heartbeat, stamp HID/liveness.json.
liveness_check() {
  python3 ~/workspace/section-zero/polish/plans/context/pusher_liveness.py --check --hid "$HID" \
    || echo "LIVENESS FAIL: pusher/watchdog not both proven alive (see $HID/liveness.json)"
}
if [ "$1" = "--watch" ]; then
  exec 9>"$HID/watch.lock"; flock -n 9 || { wlog "watch: another watcher holds the lock; exiting"; exit 0; }
  echo $$ > "$HID/watch.pid"; wlog "watch: up pid $$ poll ${WATCH_POLL}s"
  # A-1131 joint-death root cause: pusher + watchdog are both detached
  # setsid/nohup processes, no external supervisor (systemd cannot reach
  # GitHub without forbidden credential copies), so when both died together
  # (A-954; again 2026-12-19 00:54-01:04) nothing noticed until a human-paced
  # wake restarted them. The watchdog now stamps watch.heartbeat every poll;
  # context/pusher_liveness.py (independent path, run on every wake below)
  # proves pusher pid+heartbeat AND watchdog pid+stamp alive and writes
  # HID/liveness.json for any cron/wake to read. Full note in that file.
  # SPRINT-2041: stamp liveness.json every poll from the watchdog, not only
  # on wakes. The stamp froze at 20:05 while wakes died before liveness_check
  # (comm-audit/flock ahead of it), so "stale FAIL" repeated for 40 min with
  # no fresh evidence either way. A fresh stamp each 15s poll makes stale
  # mean the watchdog itself is dead -- the joint-death alarm A-1131 wanted.
  _rl=0
  while true; do echo "$(date +%s) $$" > "$HID/watch.heartbeat"; check_once
    _rl=$(( (_rl + 1) % 4 )); [ "$_rl" = 1 ] && keep_render_loops >> "$HID/render_loops.log" 2>&1 9>&- 8>&-   # children never hold watch.lock
    python3 "$(dirname "$SELF")/pusher_liveness.py" --check --hid "$HID" >/dev/null 2>&1 || true
    # SPRINT-2041: sleep must not inherit watch.lock (fd 9): killing the
    # watcher left its sleep child holding the lock up to a full poll, so
    # the replacement watcher exited "another watcher holds the lock" and
    # none remained (02:00 live).
    sleep "$WATCH_POLL" 9>&-; done
fi
if [ "$1" = "--selftest-render-loops" ]; then
  # Planted test (RENDER-LOOPS): private fake assets_line (fake ager + fake factory honouring the same ensure
  # contract as factory.py, whose own selftest-ensure tests the real one). AGER_PAT is the private path, so the
  # real ager is never matched or touched.
  T=$(mktemp -d ~/workspace/scratch/render-loops-test.XXXXXX); fail=0; mkdir -p "$T/arrow_factory"
  printf 'import sys,time\nif sys.argv[1:]==["ager"]:\n    while True: time.sleep(1)\n' > "$T/blender_lock.py"
  printf '%s\n' 'import sys, os, glob' 'd = os.path.dirname(os.path.abspath(__file__))' \
    'if sys.argv[1:] == ["ensure"]:' \
    '    if glob.glob(os.path.join(d, "spec-*.json")) and not os.path.exists(os.path.join(d, "runner.alive")):' \
    '        open(os.path.join(d, "runner.alive"), "w").write("1"); open(os.path.join(d, "starts"), "a").write("x")' \
    '        print("factory runner beat-fix: started")' \
    '    else: print("factory runner beat-fix: no-op")' > "$T/arrow_factory/factory.py"
  AL="$T"; AGER_PAT="$T/blender_lock.py ager"
  keep_render_loops > "$T/out1" 2>&1
  [ ! -f "$T/arrow_factory/starts" ] || { echo "FAIL 1 runner started with no specs"; fail=1; }
  grep -q "queue ager: alive" "$T/out1" || { echo "FAIL 2 absent ager not started"; cat "$T/out1"; fail=1; }
  a1=$(pgrep -of "$AGER_PAT")
  touch "$T/arrow_factory/spec-a.json"            # planted reboot state: spec pending, no runner alive
  keep_render_loops > "$T/out2" 2>&1
  [ "$(cat "$T/arrow_factory/starts" 2>/dev/null)" = "x" ] || { echo "FAIL 3 dead runner with pending spec not started"; fail=1; }
  [ "$(pgrep -of "$AGER_PAT")" = "$a1" ] || { echo "FAIL 4 fresh ager restarted needlessly"; fail=1; }
  keep_render_loops > "$T/out3" 2>&1                # runner alive now: no second start
  [ "$(cat "$T/arrow_factory/starts" 2>/dev/null)" = "x" ] || { echo "FAIL 5 second runner started while one is alive"; fail=1; }
  touch -d '+1 min' "$T/blender_lock.py"          # planted stale code: script newer than the ager process
  keep_render_loops > "$T/out4" 2>&1
  a2=$(pgrep -of "$AGER_PAT")
  [ -n "$a2" ] && [ "$a2" != "$a1" ] || { echo "FAIL 6 stale-code ager not restarted ($a1 -> ${a2:-none})"; cat "$T/out4"; fail=1; }
  pkill -f "$AGER_PAT" 2>/dev/null; sleep 0.5
  # 7 (MACH-STAGEREFRESH): the watcher holds watch.lock on fd 9; a started ager (or any bash parent of it) must not
  # inherit it, or a restarted watcher can never take the lock again.
  ( exec 9>"$T/watch.lock"; flock -n 9; keep_render_loops > "$T/out5" 2>&1 )
  sleep 0.5
  flock -n "$T/watch.lock" true || { echo "FAIL 7 watch.lock still held after the watcher-side shell exited (fd leaked into ager tree)"; fail=1; }
  pkill -f "$AGER_PAT" 2>/dev/null
  [ "$fail" = 0 ] && echo "render loops selftest PASS 7/7 (absent ager started, no-spec idle, planted reboot -> runner started, fresh ager kept, no double start, stale-code ager restarted, watch.lock never leaked)" \
    || echo "render loops selftest FAIL"
  rm -rf "$T"; exit $fail
fi
if [ "$1" = "--selftest-watch" ]; then
  # Planted test (A-446): fake pusher in a scratch HID; kill it; the watchdog
  # must restart it inside the bound; alive must not double-start; STOP must hold.
  T=$(mktemp -d ~/workspace/scratch/a446-watch-test.XXXXXX); fail=0
  # SPRINT-2041 plants: stale-code watcher decision, both ways.
  [ -n "$(watcher_needs_restart 5 9999 2000 1000)" ] || { echo "FAIL 9 stale-code watcher not flagged"; fail=1; }
  [ -z "$(watcher_needs_restart 5 9999 1000 2000)" ] || { echo "FAIL 9 fresh-code watcher flagged"; fail=1; }
  [ -n "$(watcher_needs_restart 999 9999 1000 2000)" ] || { echo "FAIL 9 stale-heartbeat watcher not flagged"; fail=1; }
  [ -z "$(watcher_needs_restart 999 10 1000 2000)" ] || { echo "FAIL 9 just-started watcher flagged"; fail=1; }
  [ "$fail" = 0 ] && echo "watcher stale-code decision: planted both ways"
  cat > "$T/fake_pusher.sh" <<'EOF'
#!/bin/bash
echo $$ > "$SZ_GITQ_HID/pusher.pid"
echo $$ > "$SZ_GITQ_HID/pusher-loop.lock"
n=$(cat "$SZ_GITQ_HID/starts" 2>/dev/null || echo 0); echo $((n+1)) > "$SZ_GITQ_HID/starts"
# A-628 plant mode: alive, pid written, heartbeat never touched (first cycle in fetch)
if [ -f "$SZ_GITQ_HID/no_heartbeat" ]; then while true; do sleep 1; done; fi
touch "$SZ_GITQ_HID/heartbeat"
while true; do touch "$SZ_GITQ_HID/heartbeat"; sleep 1; done
EOF
  chmod +x "$T/fake_pusher.sh"
  mkdir -p "$T/al/arrow_factory"   # RENDER-LOOPS: the test watcher must never touch the real ager/runners
  SZ_GITQ_HID="$T" SZ_PUSHER_CMD="bash $T/fake_pusher.sh" SZ_WATCH_POLL=1 SZ_WATCH_GRACE=4 \
    SZ_AL="$T/al" SZ_AGER_PAT="$T/al/blender_lock.py ager" \
    setsid nohup bash "$SELF" --watch >> "$T/watch.log" 2>&1 < /dev/null &
  for i in $(seq 1 20); do [ -f "$T/pusher.pid" ] && break; sleep 0.5; done
  pid1=$(cat "$T/pusher.pid" 2>/dev/null)
  [ -n "$pid1" ] && kill -0 "$pid1" 2>/dev/null || { echo "FAIL 1 fake pusher never started"; fail=1; }
  sleep 3; pid_same=$(cat "$T/pusher.pid")
  [ "$pid_same" = "$pid1" ] || { echo "FAIL 2 double-start while alive ($pid1 -> $pid_same)"; fail=1; }
  # SPRINT-2041 plant: pidfile deleted under a live loop (the 20:05-20:46
  # storm shape). Watchdog must heal it from the loop lock and NOT spawn.
  s_heal=$(cat "$T/starts"); rm -f "$T/pusher.pid"; sleep 3
  if [ "$(cat "$T/pusher.pid" 2>/dev/null)" = "$pid1" ] && [ "$(cat "$T/starts")" = "$s_heal" ]; then
    echo "pidfile heal: lost pidfile restored from loop lock, no duplicate spawn"
  else echo "FAIL 10 pidfile not healed / duplicate spawned (pidfile '$(cat "$T/pusher.pid" 2>/dev/null)', starts $s_heal -> $(cat "$T/starts"))"; fail=1; fi
  # SPRINT-2041 plant: watch loop stamps liveness.json itself, fresh.
  if [ -f "$T/liveness.json" ] && [ $(( $(date +%s) - $(stat -c %Y "$T/liveness.json") )) -lt 10 ]; then
    echo "liveness stamp: watch loop stamps fresh liveness.json"
  else echo "FAIL 11 no fresh liveness.json from watch loop"; fail=1; fi
  t0=$(date +%s); kill -9 "$pid1" 2>/dev/null; pid2=""
  for i in $(seq 1 40); do sleep 0.5; p=$(cat "$T/pusher.pid" 2>/dev/null)
    if [ -n "$p" ] && [ "$p" != "$pid1" ] && kill -0 "$p" 2>/dev/null; then pid2=$p; break; fi; done
  dt=$(( $(date +%s) - t0 ))
  if [ -n "$pid2" ] && [ "$dt" -le 10 ]; then echo "kill->restart: pid $pid1 -> $pid2 in ${dt}s (test poll 1s; production poll ${WATCH_POLL}s, bound 60s)"
  else echo "FAIL 3 no restart within 10s of kill (pid2='${pid2:-none}')"; fail=1; fi
  # A-986 plant: live REST_BLOCK must NOT hold the local restart (14:16-14:21
  # queue peaked 13 behind a dead pusher); STOP still holds (next check).
  echo $(( $(date +%s) + 600 )) > "$T/REST_BLOCK_UNTIL"; kill -9 "$pid2" 2>/dev/null; pid3=""
  for i in $(seq 1 40); do sleep 0.5; p=$(cat "$T/pusher.pid" 2>/dev/null)
    if [ -n "$p" ] && [ "$p" != "$pid2" ] && kill -0 "$p" 2>/dev/null; then pid3=$p; break; fi; done
  if [ -n "$pid3" ]; then echo "REST_BLOCK bypass: local restart under live block (pid $pid2 -> $pid3)"; pid2=$pid3
  else echo "FAIL 7 restart held by REST_BLOCK_UNTIL"; fail=1; fi
  rm -f "$T/REST_BLOCK_UNTIL"
  touch "$T/STOP"; kill -9 "$pid2" 2>/dev/null; sleep 4
  p=$(cat "$T/pusher.pid"); if [ "$p" != "$pid2" ] && kill -0 "$p" 2>/dev/null; then
    echo "FAIL 4 restarted despite STOP file"; fail=1; else echo "STOP respected: no restart"; fi
  # A-628 grace plant: alive pusher, heartbeat 1h stale, grace 4s: watchdog must
  # NOT restart-loop it inside grace, and must restart it after grace expires.
  touch "$T/no_heartbeat"; touch -d '1 hour ago' "$T/heartbeat"; rm -f "$T/STOP"
  s0=$(cat "$T/starts"); pkill -9 -f "$T/fake_pusher.sh" 2>/dev/null; sleep 0.2
  for i in $(seq 1 20); do [ "$(cat "$T/starts" 2>/dev/null)" = "$((s0+1))" ] && break; sleep 0.5; done
  sleep 2
  if [ "$(cat "$T/starts")" = "$((s0+1))" ]; then echo "grace: stale-heartbeat pusher not restart-looped inside grace"
  else echo "FAIL 5 restart-loop inside grace (starts $s0 -> $(cat "$T/starts"))"; fail=1; fi
  for i in $(seq 1 24); do [ "$(cat "$T/starts" 2>/dev/null)" = "$((s0+2))" ] && break; sleep 0.5; done
  if [ "$(cat "$T/starts")" = "$((s0+2))" ]; then echo "grace expiry: stale pusher restarted after grace"
  else echo "FAIL 6 no restart after grace expiry (starts $(cat "$T/starts"))"; fail=1; fi
  # 2026-12-19 plant: a watchdog-spawned pusher must not inherit watch.lock
  # (fd 9); killing the watcher must free the lock while the pusher lives,
  # else ensure_watcher's restart can never start a replacement watcher.
  kill "$(cat "$T/watch.pid" 2>/dev/null)" 2>/dev/null; sleep 2
  if flock -n "$T/watch.lock" -c true; then echo "watch.lock free after watcher death (pusher holds no lock fd)"
  else echo "FAIL 8 pusher inherited watch.lock; replacement watcher cannot start"; fail=1; fi
  # SPRINT-2041 plant: ensure_watcher actually leaves a live replacement
  # watcher (spawn-and-hope exited on the draining lock, 02:00 live).
  HID="$T"; WATCH_POLL=1; _oldw=$(cat "$T/watch.pid" 2>/dev/null)
  ensure_watcher >/dev/null
  _neww=$(cat "$T/watch.pid" 2>/dev/null)
  if [ -n "$_neww" ] && [ "$_neww" != "$_oldw" ] && kill -0 "$_neww" 2>/dev/null; then
    echo "ensure_watcher: replacement watcher live pid $_neww"
  else echo "FAIL 12 ensure_watcher left no live watcher (pid '${_neww:-none}')"; fail=1; fi
  kill "$_neww" 2>/dev/null
  pkill -f "$T/fake_pusher.sh" 2>/dev/null
  echo "--- watch.log ---"; cat "$T/watch.log"
  [ "$fail" = 0 ] && echo "pusher watchdog selftest PASS 12/12" || echo "pusher watchdog selftest FAIL"
  rm -rf "$T"; exit $fail
fi
# REV-1143 L-567: expired waiting dl scan on every wake (gate only fired on commit-set; restart orphaned dl11:30 rows x3)
python3 -c "import sys; sys.path.insert(0,'$HOME/workspace/section-zero/polish/plans/context'); import claim_gate; e=claim_gate.gate_expired_handoff(); print('expired-handoff wake scan:', 'PASS' if not e else e)" 2>/dev/null || echo "expired-handoff wake scan: ERROR"
# GATE-COMM-MINTACKS-CONSUMER-1917 (58786): scheduled consumer for comm_audit
# --mint-acks (gate had no consumer; faults sat unacked). Stamp+flock throttled
# to 25 min inside comm_audit, so every wake may call it; minted ack rows are
# enqueued via jobcommit by the consumer itself.
timeout 120 python3 ~/workspace/section-zero/polish/plans/context/comm_audit.py --consume-mint-acks || echo "comm mint-acks consumer: ERROR $?"
# REV-1513 L-605: fix-in-file-not-in-process gate. A loop started before its script's
# mtime runs old code forever (stage_writer pid30684 started 13:26, put_back fix landed
# 15:01, fault stayed live). Restart stale loops between cycles on every wake.
restart_if_stale() { # pidfile script
  [ -f "$1" ] || return 0; _pid=$(cat "$1" 2>/dev/null); kill -0 "$_pid" 2>/dev/null || return 0
  _start=$(date -d "$(ps -o lstart= -p "$_pid" 2>/dev/null)" +%s 2>/dev/null) || return 0
  _mtime=$(stat -c %Y "$2" 2>/dev/null) || return 0
  if [ "$_mtime" -gt "$_start" ]; then echo "stale-code restart: $2 newer than pid $_pid, restarting"; kill "$_pid" 2>/dev/null; sleep 2
    # SPRINT-2041: never rm the pidfile of a process that survived the kill --
    # that orphaned identity is what spawned the duplicate storm. Escalate,
    # and only remove the file once the pid is proven dead.
    if kill -0 "$_pid" 2>/dev/null; then kill -9 "$_pid" 2>/dev/null; sleep 1; fi
    if kill -0 "$_pid" 2>/dev/null; then echo "stale-code restart: pid $_pid survived SIGKILL, pidfile kept"; else [ "$(cat "$1" 2>/dev/null)" = "$_pid" ] && rm -f "$1"; fi
  fi
}
# FIX-2235: the ONE staging writer for muse/sz-next (lock-guarded: a second copy exits at once)
SW=~/workspace/goals/section-zero-polish-through-language-space/hidden_files/stage
mkdir -p "$SW"
restart_if_stale "$SW/writer.pid" ~/workspace/section-zero/polish/plans/context/stage_writer.py
if ! { [ -f "$SW/writer.pid" ] && kill -0 "$(cat "$SW/writer.pid")" 2>/dev/null; }; then
  GH_CALLER=stage-writer setsid nohup python3 ~/workspace/section-zero/polish/plans/context/stage_writer.py --loop 300 >> "$SW/writer.out" 2>&1 < /dev/null &
  echo $! > "$SW/writer.pid"; echo "stage writer started pid $!"
fi
heal_pidfile   # SPRINT-2041: identity first, or restart_if_stale no-ops on a lost pidfile
# MACH-STAGEREFRESH 2026-12-20: local staging tree vs sz-next head (state.json rem, no GitHub);
# missing/stale copies rewritten from the repo mirror, other workers' unlanded edits never touched.
timeout 180 python3 ~/workspace/section-zero/polish/plans/context/stage_writer.py --staging-drift --fix > "$SW/drift.json" 2>&1 \
  && echo "staging drift: clean" || echo "staging drift: LEFT (see $SW/drift.json)"
restart_if_stale "$HID/pusher.pid" "$P"
# PUSHER-INCOMPLETEREAD-0405 (row 38284): pusher imports branchsync once; a
# branchsync-only fix never reaches the running loop unless it also restarts.
# R-QUEUE-AGING 2026-12-20: Blender queue ager + arrow-factory runners kept alive (RENDER-LOOPS, keep_render_loops)
keep_render_loops
restart_if_stale "$HID/pusher.pid" ~/workspace/section-zero/polish/plans/context/branchsync.py
restart_if_stale "$HID/pusher.pid" ~/workspace/section-zero/polish/plans/context/pusher_git.py
restart_if_stale "$HID/pusher.pid" ~/workspace/section-zero/polish/plans/context/gittransport.py
if [ -f "$HID/pusher.pid" ] && kill -0 "$(cat "$HID/pusher.pid")" 2>/dev/null; then
  age=$(( $(date +%s) - $(stat -c %Y "$HID/heartbeat" 2>/dev/null || echo 0) ))
  # paused cycles sleep up to 15 min, so a live pid with an old heartbeat is only stale past 20 min
  if [ "$age" -lt 1200 ]; then echo "pusher alive pid $(cat "$HID/pusher.pid") heartbeat ${age}s"; ensure_watcher; sleep 1; liveness_check; exit 0; fi
  kill "$(cat "$HID/pusher.pid")" 2>/dev/null; sleep 1
fi
[ -f "$HID/STOP" ] && { echo "pusher stopped by STOP file; not starting"; exit 0; }
# RESTBLOCK-1345 + A-986: a GitHub 403/429 naming a rate limit writes REST_BLOCK_UNTIL
# (epoch). The wake path starts the loop locally anyway (A-986 bypass, same as the
# watchdog): cycle() in pusher.py refuses every GitHub call until it passes, so the
# restart never re-hits a refusing provider (13:38 restart re-hit the 13:19 block)
# and a dead pusher is never held down with the queue growing behind it.
if [ -f "$HID/REST_BLOCK_UNTIL" ] && [ "$(date +%s)" -lt "$(cat "$HID/REST_BLOCK_UNTIL" 2>/dev/null || echo 0)" ]; then
  echo "starting under GitHub rate-limit block until $(date -d @"$(cat "$HID/REST_BLOCK_UNTIL")" +%H:%M:%S) (local restart bypass; REST waits in cycle)"; fi
# HYBRID-1345: reads via anonymous git fetch (0 REST calls), writes = REST tree+commit+PATCH (3/batch, was ~22-30 REST calls/cycle).
# Full git push (0 REST) needs a github.com credential: Hadi decision. Fallback: --transport rest.
start_pusher
sleep 3
echo "pusher started pid $(cat "$HID/pusher.pid" 2>/dev/null)"
ensure_watcher
sleep 1; liveness_check   # A-1131 external proof + stamp
