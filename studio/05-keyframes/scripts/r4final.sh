#!/bin/bash
# round 4 finals: every frame at 1920x1080, the proof's sample counts (exteriors 24, rooms/office 32, region 16)
cd "$(dirname "$0")"
run() { MESA_SHADER_CACHE_DISABLE=true KF=$2 timeout 2400 python3.13 $1 $3 > ../frames/r4log_$2.txt 2>&1; echo "KF$2 $1 exit $? tb $(grep -c Traceback ../frames/r4log_$2.txt) $(date +%H:%M)" >> ../frames/r4final.log; }
for i in "$@"; do
  case $i in
    1|11|12|13|14|34|35) run r4room.py $i "100 32";;
    24|25|26|27|28|29) run r4office.py $i "100 32";;
    19|20|21) run r4region.py $i "still 100 16";;
    *) run r4ext.py $i "100 24";;
  esac
done
