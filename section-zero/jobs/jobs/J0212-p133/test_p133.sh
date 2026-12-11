#!/bin/bash
# P133 tests: render_services.sh ensure / render_request.sh / render_runner.py pid-reuse. Fakes only; scratch dirs.
# usage: test_p133.sh TOOLS_DIR    (the tools/ dir under test)
T=$(readlink -f "$1"); S=$(mktemp -d /tmp/t133.XXXX); pass=0; fail=0
ok() { if eval "$2"; then echo "PASS $1"; pass=$((pass+1)); else echo "FAIL $1"; fail=$((fail+1)); fi; }
mkdir -p "$S/pol/plans/render_requests" "$S/pol/tools"
export SZ_POLISH=$S/pol RENDER_REQ_DIR=$S/pol/plans/render_requests MUSE_REVIEW_PORTFILE=$S/warm.json WARM_PATTERN=review-t133-$$
Q=$RENDER_REQ_DIR
export RENDER_RUNNER_START="bash -c 'exec -a fake-render_runner.py-t133 sleep 120' >/dev/null 2>&1 & echo \$! > $Q/runner.pid; echo started \$!"
export WARM_START="echo '{\"pid\": '\$\$', \"port\": 4$$}' > $S/warm.json; exec -a 'python review-t133-$$ serve' sleep 120"
cleanup() { pkill -f "fake-render_runner.py-t133" ; pkill -f "review-t133-$$"; [ -n "$RP" ] && kill $RP 2>/dev/null; rm -rf "$S"; }
trap cleanup EXIT

# S1: stale pid file pointing at a REUSED pid (a live non-runner process) -> runner started
sleep 120 & REUSED=$!; echo $REUSED > "$Q/runner.pid"
bash "$T/render_services.sh" ensure 2>"$S/e1"
NEW=$(cat "$Q/runner.pid"); sleep 0.3
ok "S1 reused pid detected, runner started" '[ "$NEW" != "$REUSED" ] && tr "\0" " " < /proc/$NEW/cmdline | grep -q render_runner.py'
ok "S1 message says runner was not running" 'grep -q "render runner was not running" "$S/e1"'
kill $REUSED
# S2: warm server port file missing -> started detached, port file written by the server
for i in $(seq 1 20); do [ -f "$S/warm.json" ] && break; sleep 0.2; done
WP=$(python3 -c "import json;print(json.load(open('$S/warm.json'))['pid'])" 2>/dev/null)
ok "S2 warm server started, port file written" '[ -n "$WP" ] && tr "\0" " " < /proc/$WP/cmdline | grep -q review-t133'
ok "S2 restarts logged" '[ $(grep -c "was down" "$S/pol/plans/render_services.log") -eq 2 ]'
# S3: both up -> no start, fast
t0=$(date +%s%N); bash "$T/render_services.sh" ensure 2>"$S/e3"; dt=$(( ($(date +%s%N)-t0)/1000000 ))
ok "S3 no restart when both up" '[ ! -s "$S/e3" ] && [ $(grep -c "was down" "$S/pol/plans/render_services.log") -eq 2 ]'
ok "S3 fast path ${dt} ms < 400 ms" '[ $dt -lt 400 ]'
ok "S3 status exit 0" 'bash "$T/render_services.sh" status >/dev/null'
# S4: two callers at once with both down -> exactly one start each
pkill -f "fake-render_runner.py-t133"; pkill -f "review-t133-$$"; rm -f "$S/warm.json"; sleep 0.3
: > "$S/pol/plans/render_services.log"
bash "$T/render_services.sh" ensure 2>/dev/null & bash "$T/render_services.sh" ensure 2>/dev/null & wait; sleep 0.5
ok "S4 concurrent ensure: one runner start" '[ $(grep -c "runner was down" "$S/pol/plans/render_services.log") -eq 1 ] && [ $(pgrep -fc "fake-render_runner.py-t133") -eq 1 ]'
ok "S4 concurrent ensure: one warm start" '[ $(grep -c "warm server was down" "$S/pol/plans/render_services.log") -eq 1 ] && [ $(pgrep -fc "review-t133-$$") -eq 1 ]'
# S5: RENDER_ENSURE=0 starts nothing
pkill -f "fake-render_runner.py-t133"; sleep 0.3; : > "$S/pol/plans/render_services.log"
RENDER_ENSURE=0 bash "$T/render_services.sh" ensure
ok "S5 RENDER_ENSURE=0 is a no-op" '[ ! -s "$S/pol/plans/render_services.log" ]'
# S6: render_request.sh with a dead runner -> runner started AND the request queued
echo 999999 > "$Q/runner.pid"
ID=$(bash "$T/render_request.sh" J9999 --lane fast -- echo hi 2>"$S/e6")
ok "S6 request queued" '[ -f "$Q/pending/$ID.json" ]'
ok "S6 runner started by render_request" 'grep -q "render runner was not running" "$S/e6" && tr "\0" " " < /proc/$(cat $Q/runner.pid)/cmdline | grep -q render_runner.py'
# S7: real render_runner.py start with a reused pid in runner.pid -> starts (old code said "already running")
pkill -f "fake-render_runner.py-t133"; rm -f "$Q/pending/"*.json; sleep 120 & REUSED=$!; echo $REUSED > "$Q/runner.pid"
out=$(RENDER_SLOT_SH=/bin/true SZ_JOB_PY=/bin/true python3 "$T/render_runner.py" start 2>&1); RP=$(cat "$Q/runner.pid")
ok "S7 runner.py start ignores reused pid ($out)" '[ "$RP" != "$REUSED" ] && tr "\0" " " < /proc/$RP/cmdline | grep -q "render_runner.py serve"'
out2=$(python3 "$T/render_runner.py" start 2>&1)
ok "S7 second start sees the live runner" 'echo "$out2" | grep -q "already running"'
kill $REUSED; python3 "$T/render_runner.py" stop >/dev/null; RP=
# S8: render_slot.sh calls ensure before the ticket (runner down -> started), command still runs
pkill -f "fake-render_runner.py-t133"; sleep 0.2; echo 999999 > "$Q/runner.pid"; mkdir -p "$S/slot"
r=$(RENDER_SLOT_DIR=$S/slot RENDER_LANE=heavy RENDER_SLOTS=1 bash "$T/render_slot.sh" echo slot-ran 2>"$S/e8")
ok "S8 render_slot ran the command" '[ "$r" = slot-ran ]'
ok "S8 render_slot started the runner first" 'grep -q "render runner was not running" "$S/e8"'
ok "S8 started services do not hold the slot lock" 'flock -n "$S/slot/render.lock" true'
echo "RESULT $pass passed, $fail failed"; [ $fail -eq 0 ]
