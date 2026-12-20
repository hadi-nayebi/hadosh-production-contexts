#!/bin/bash
# Planted test for refresh_loop_ensure.sh watchdog logic.
# Stub loop mimics refresh_loop.sh contract: writes pidfile + heartbeat,
# flock singleton, runs until killed. No systemd (SZ_NO_SYSTEMD=1).
set -u
SRC="$(cd "$(dirname "$0")" && pwd)"
TMP="$(mktemp -d ~/workspace/scratch/ensure-test.XXXXXX)"
trap 'kill $(cat "$TMP/assets_line/refresh_loop.pid" 2>/dev/null) 2>/dev/null; rm -rf "$TMP"' EXIT
mkdir -p "$TMP/assets_line"
cat > "$TMP/stub_loop.sh" <<'STUB'
#!/bin/bash
cd "$SZ_HIDDEN" || exit 1
exec 9>assets_line/.refresh_loop.lock
flock -n 9 || exit 0
echo $$ > assets_line/refresh_loop.pid
while true; do date -Is > assets_line/refresh_loop.heartbeat; sleep 2; done
STUB
export SZ_HIDDEN="$TMP" SZ_NO_SYSTEMD=1 SZ_HEARTBEAT_MAX=10
export SZ_LOOP_CMD="bash $TMP/stub_loop.sh"
ENSURE="bash $SRC/refresh_loop_ensure.sh"
FAIL=0
check() { if [ "$2" = "$3" ]; then echo "PASS $1"; else echo "FAIL $1: got [$2] want [$3]"; FAIL=1; fi; }

# 1. Loop dead, no heartbeat -> ensure starts it.
OUT="$($ENSURE)"; RC=$?
check "dead-loop recovered rc" "$RC" "0"
PID1="$(cat "$TMP/assets_line/refresh_loop.pid")"
kill -0 "$PID1" 2>/dev/null; check "stub alive" "$?" "0"

# 2. Healthy -> ensure is a no-op, same pid.
OUT="$($ENSURE)"
check "healthy no-op" "$(cat "$TMP/assets_line/refresh_loop.pid")" "$PID1"

# 3. Duplicate direct start -> flock singleton, original survives.
bash "$TMP/stub_loop.sh"; check "duplicate exits" "$?" "0"
check "singleton kept" "$(cat "$TMP/assets_line/refresh_loop.pid")" "$PID1"

# 4. Hung: pid alive, heartbeat stale -> ensure kills and restarts.
kill -STOP "$PID1"
touch -d '1 hour ago' "$TMP/assets_line/refresh_loop.heartbeat"
OUT="$($ENSURE)"; RC=$?
check "hung-loop recovered rc" "$RC" "0"
PID2="$(cat "$TMP/assets_line/refresh_loop.pid")"
[ "$PID2" != "$PID1" ]; check "new pid after hang" "$?" "0"
kill -0 "$PID1" 2>/dev/null; check "hung pid gone" "$?" "1"

# 5. Killed outright -> ensure restarts (the VM-restart case).
kill -9 "$PID2" 2>/dev/null; sleep 1
OUT="$($ENSURE)"; RC=$?
check "killed-loop recovered rc" "$RC" "0"
PID3="$(cat "$TMP/assets_line/refresh_loop.pid")"
kill -0 "$PID3" 2>/dev/null; check "restarted stub alive" "$?" "0"

[ "$FAIL" = "0" ] && echo "ALL PASS" || echo "FAILURES"
exit "$FAIL"
