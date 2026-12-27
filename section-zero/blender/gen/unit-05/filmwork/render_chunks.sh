#!/bin/bash
set -eu
cd "$(dirname "$0")"
unit=$1
name=$(printf %02d "$unit")
source="unit$unit-build/Picture-$name-GEN.blend"
end=$(python3 -c "import json; print(json.load(open('unit$unit-build/spec/map.json'))['frames'])")
dest=frames/$name
mkdir -p "$dest" log
sha256sum "$source" > "log/$name-source"
if test -f "$dest/source"; then cmp "$dest/source" "log/$name-source"; else cp "log/$name-source" "$dest/source"; fi
for ((start=${2:-1};start<=${3:-$end};start+=350)); do
 stop=$((start+349))
 if ((stop>end));then stop=$end;fi
 if ((stop>${3:-$end}));then stop=$3;fi
 echo "Run $unit $start $stop" 
 bash blenderjob "$source" -P draft.py -- "$unit" "$start" "$stop" 5 > "log/$name-$start.log" 2>&1
 tail -4 "log/$name-$start.log"
done
