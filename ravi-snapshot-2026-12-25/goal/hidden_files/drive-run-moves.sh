C=/opt/hatch/bin/hatch_gws_cli; L=/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/drive-moves.log
while IFS=$'\t' read -r id from to; do
  cur=$($C drive files get --params "{\"fileId\":\"$id\",\"fields\":\"parents,name\"}")
  echo "$cur" | grep -q "$from" || { echo "SKIP $id parent changed: $cur" >>$L; continue; }
  out=$($C drive files update --params "{\"fileId\":\"$id\",\"addParents\":\"$to\",\"removeParents\":\"$from\",\"fields\":\"id,name,parents\"}" 2>&1)
  echo "$(date +%T) $id -> $to :: $(echo $out | tr -d '\n' | head -c 400)" >>$L
  echo "$out" | grep -q "\"$to\"" || { echo "STOP: move not done" >>$L; break; }
done < /home/hatch/workspace/goals/section-zero-blender-film/hidden_files/drive-pending-moves.tsv
echo DONE >>$L
