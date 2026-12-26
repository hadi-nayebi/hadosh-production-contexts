#!/bin/bash
# J40: Unit 6 world-fixed grid re-bake (#14 + #17), J57c script. Queue behind J21.
cd /home/hatch/workspace/projects/section-zero-blender || exit 1
PREP=unit6-ravi-v2/v5-prep
echo "J40 queue start $(TZ=America/New_York date '+%Y-%m-%d %H:%M:%S %Z')"
flock -w 3600 render-slot/blender.lock bash -c '
  cd /home/hatch/workspace/projects/section-zero-blender || exit 1
  PREP=unit6-ravi-v2/v5-prep
  echo "J40 slot_acquired $(TZ=America/New_York date "+%Y-%m-%d %H:%M:%S %Z")"
  timeout 990 ~/workspace/tools/blender-4.3.2/blender -b $PREP/Direction-06-Ravi-v5.blend -t 2 \
      --python-exit-code 1 -P $PREP/rebake_u6_17.py -- $PREP/Direction-06-Ravi-v5-rebake17.blend $PREP
  rc=$?
  echo "J40 blender rc=$rc $(TZ=America/New_York date "+%Y-%m-%d %H:%M:%S %Z")"
  if [ $rc -eq 0 ] && grep -q "\"verdict\": \"REBAKE17 PASS\"" $PREP/rebake17-log.json; then
    cp $PREP/Direction-06-Ravi-v5-rebake17.blend $PREP/Direction-06-Ravi-v5.blend
    echo "J40 PROMOTED rebake17 over Direction-06-Ravi-v5.blend (backup .pre-rebake17 kept)"
    sha256sum $PREP/Direction-06-Ravi-v5.blend $PREP/Direction-06-Ravi-v5-rebake17.blend
  else
    echo "J40 NOT PROMOTED rc=$rc"
    exit $rc
  fi
'
echo "J40 done rc=$? $(TZ=America/New_York date '+%Y-%m-%d %H:%M:%S %Z')"
