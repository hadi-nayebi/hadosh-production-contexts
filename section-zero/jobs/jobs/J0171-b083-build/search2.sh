CAM='"dist5":2.3,"dist6":2.2,"dist7":2.6,"dist8":2.5,"u5":0.4,"v5":-0.7,"dn5":0.7,"u6":0.35,"v6":-0.8,"dn6":0.7,"u7":0.35,"v7":-0.7,"dn7":0.7,"u8":0.3,"v8":-0.7,"dn8":0.75'
for tab in "1.1 0.7" "1.1 -0.2" "-0.1 0.7" "-0.1 -0.2" "0.5 0.75" "0.5 -0.25" "1.15 0.25" "-0.12 0.3"; do set -- $tab; for obc in '[110,50]' '[110,-40]'; do
P="{$CAM,\"tag_a\":$1,\"tag_b\":$2,\"off_barco\":$obc,\"off_tr\":[0,-46],\"off_casa\":[100,-30]}"
P079PAR="$P" python3 gen_b083.py >/dev/null; r=$(python3 audit.py | sed -n 2,6p | grep -v "^(" | tr '\n' ' '); echo "$1 $2 $obc :: $r"
done; done
