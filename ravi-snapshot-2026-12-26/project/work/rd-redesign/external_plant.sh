#!/bin/bash
# Run the live suite while a FOREIGN blender-named process runs and a temp blender.lock is held
# (outside the suite's own plant), then the round-2 known-bad (old suite + old ci.py on a temp kit copy).
set -u
P=$HOME/workspace/projects/section-zero-blender; W=$P/work/rd-redesign; cd "$P" || exit 9
F=$(mktemp -d -p "$W" ext-XXXX); cp /bin/sleep "$F/blender"
"$F/blender" 900 & BP=$!
python3 -c "import fcntl,os,time;fd=os.open('$F/blender.lock',os.O_RDWR|os.O_CREAT);fcntl.flock(fd,fcntl.LOCK_EX);print('HELD',flush=True);time.sleep(900)" > "$F/held" & LP=$!
for i in $(seq 50); do grep -q HELD "$F/held" && break; sleep 0.1; done
echo "plant: $(cat /proc/$BP/cmdline | tr '\0' ' ') exe=$(readlink /proc/$BP/exe); lock $(cat $F/held)"
for i in 1 2; do nice -n 15 timeout 300 python3 kit/test_ci_render_detect.py > "$W/ext$i.log" 2>&1; echo "ext$i rc=$? $(tail -1 $W/ext$i.log)"; done
K=$(mktemp -d -p "$W" kb-XXXX); cp -r kit "$K/kit"; rm -rf "$K/kit/__pycache__"
cp "$W/ci.py.before" "$K/kit/ci.py"; cp "$W/test_ci_render_detect.py.before" "$K/kit/test_ci_render_detect.py"
nice -n 15 timeout 300 python3 "$K/kit/test_ci_render_detect.py" > "$W/knownbad-round2.log" 2>&1
echo "knownbad(round-2 suite under plant) rc=$? $(tail -1 $W/knownbad-round2.log)"; grep ^FAIL "$W/knownbad-round2.log"
rm -rf "$K"; kill $BP $LP; wait $BP $LP 2>/dev/null; rm -rf "$F"; echo cleaned
