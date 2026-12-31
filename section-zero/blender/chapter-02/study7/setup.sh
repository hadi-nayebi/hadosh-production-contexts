set -euo pipefail
. ./env
blender -b -t 2 --factory-startup --disable-autoexec final6/Chapter-2.blend --python-exit-code 1 -P study7/lesson.py >study7/initial.log 2>&1 || { tail -20 study7/initial.log; exit 1; }
blender -b -t 1 --factory-startup --disable-autoexec study7/Study.blend --python-exit-code 1 -P r3/project.py -- --output study7/frame --frames 5911 6028 6151 6241 6400 6470 6520 6645 6703 6880 7012 7142 7220 --receipt study7/check.json >study7/sample.log 2>&1 || { tail -20 study7/sample.log; exit 1; }
tail -8 study7/sample.log
