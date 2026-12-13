#!/bin/bash
cd "$(dirname "$0")"
while ! grep -q "== done 3 " slot_v8.log; do sleep 10; done
for pat in "run_slot.sh 17,3,8" "after_v8.sh" "v4work/render 8$"; do
  for p in $(ps -eo pid,args | grep -E "$pat" | grep -v grep | grep -v switch_v8 | awk '{print $1}'); do kill $p; done
done
sleep 2
./run_slot_groups.sh "8,9,12,13" "16,19,24,17" "4,5,6,7" "14,15,18,20" "21,22,23,25" "26,27" "$PWD/slot_v8g.log"
