#!/bin/bash
cd "$(dirname "$0")"
exec nice -n 5 ~/workspace/tools/blender-4.2.23-linux-x64/blender -b --disable-autoexec --python scene_u05_v4.py -- "$PWD/shots_u05_v4.json" "$PWD/render" "$1" > "$2" 2>&1 < /dev/null
