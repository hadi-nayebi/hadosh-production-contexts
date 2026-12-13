#!/bin/bash
cd "$(dirname "$0")"
while ! grep -q ALLDONE slot_batch.log; do sleep 20; done
./run_slot.sh 13,14,3 "$PWD/slot_redo.log"
