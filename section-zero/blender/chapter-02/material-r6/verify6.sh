set -eu
. ./env
p=final6/Chapter-2.blend
blender -b -t 1 --factory-startup --disable-autoexec "$p" --python-exit-code 1 -P geometry6.py >final6/geometry.log 2>&1 &
t=$!
blender -b -t 1 --factory-startup --disable-autoexec "$p" --python-exit-code 1 -P inspect6.py -- final6/qa/scene.json >final6/inspect.log 2>&1 || tail -10 final6/inspect.log
wait $t || tail -12 final6/geometry.log
