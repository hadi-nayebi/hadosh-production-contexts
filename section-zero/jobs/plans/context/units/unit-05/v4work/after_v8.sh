#!/bin/bash
cd "$(dirname "$0")"
while ! grep -q ALLDONE slot_v8.log; do sleep 20; done
./run_slot.sh 17 "$PWD/slot_v8b.log"
