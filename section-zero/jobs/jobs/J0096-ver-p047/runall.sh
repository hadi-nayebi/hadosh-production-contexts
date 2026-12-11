#!/bin/bash
# all P047 scenarios in one heavy-lane hold each
cd "$(dirname "$0")"
for sc in "$@"; do set -- $sc; ~/workspace/tools/venv-capture/bin/python shoot_fail.py out $1 $2; done
