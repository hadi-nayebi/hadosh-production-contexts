#!/usr/bin/env bash
set -euo pipefail
. ./env
p=final6/Chapter-2.blend
blender -b -t 1 --factory-startup --disable-autoexec "$p" --python-exit-code 1 -P geometry6.py >final6/geometry.log 2>&1 || { tail -12 final6/geometry.log;exit 1; }
blender -b -t 1 --factory-startup --disable-autoexec "$p" --python-exit-code 1 -P inspect6.py -- final6/qa/scene.json >final6/inspect.log 2>&1 || { tail -10 final6/inspect.log;exit 1; }
