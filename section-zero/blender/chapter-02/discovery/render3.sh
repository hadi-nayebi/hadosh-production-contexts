set -eu
. ./env
file=$1
shift
for first in "$@";do
 last=$((first+239))
 if [ ! -s "windows/$first.json" ];then
   blender -b -t 1 --factory-startup --disable-autoexec "$file" --python-exit-code 1 -P r2/project.py -- --range "$first" "$last" --film "windows/$first.mp4" --receipt "windows/$first.json" >"windows/$first.log" 2>&1 || { tail -12 "windows/$first.log"; exit 1; }
   tail -4 "windows/$first.log"
 fi
done
