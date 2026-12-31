set -eu
. ./env
blender -b -t 1 --factory-startup --disable-autoexec final5/Chapter-2.blend --python-exit-code 1 -P chapter6.py >final6/build.log 2>&1 || { tail -18 final6/build.log;exit 1; }
blender -b -t 1 --factory-startup --disable-autoexec final6/Chapter-2.blend --python-exit-code 1 -P r3/project.py -- --frames 5183 5294 5437 5500 5771 5986 6107 6226 6317 6517 6733 6921 7161 7255 7338 7467 7564 7672 7744 7878 7921 7977 8007 8071 8133 --output final6/preview --receipt final6/qa/study.json >final6/preview.log 2>&1 || { tail -18 final6/preview.log;exit 1; }
