set -eu
. ./env
blender -b -t 1 --factory-startup --disable-autoexec r3base.blend --python-exit-code 1 -P prep.py -- "$@"
