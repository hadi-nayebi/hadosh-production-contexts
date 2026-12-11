#!/bin/bash
export B082PAR="$1"
python3 gen_b082.py >/dev/null && python3 audit.py | tail -n +2 && python3 speed.py | awk '$4>40'
