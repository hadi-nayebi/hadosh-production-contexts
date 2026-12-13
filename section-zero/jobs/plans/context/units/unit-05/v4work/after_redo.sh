#!/bin/bash
cd "$(dirname "$0")"
while ! grep -q ALLDONE slot_redo.log 2>/dev/null; do sleep 20; done
./run_slot.sh 16 "$PWD/slot_redo2.log"
