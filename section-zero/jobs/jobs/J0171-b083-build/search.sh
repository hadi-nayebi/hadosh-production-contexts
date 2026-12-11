CAM='"dist5":2.3,"dist6":2.2,"dist7":2.6,"dist8":2.5,"u5":0.4,"v5":-0.7,"dn5":0.7,"u6":0.35,"v6":-0.8,"dn6":0.7,"u7":0.35,"v7":-0.7,"dn7":0.7,"u8":0.3,"v8":-0.7,"dn8":0.75'
for ta in 0.2 0.6; do for tb in 0.35 -0.2; do for obc in '[110,50]' '[-110,50]'; do for tr in '[-70,52]' '[0,-46]'; do
P="{$CAM,\"tag_a\":$ta,\"tag_b\":$tb,\"off_barco\":$obc,\"off_tr\":$tr,\"off_casa\":[100,-30]}"
P079PAR="$P" python3 gen_b083.py >/dev/null; n=$(python3 audit.py | grep "n issue" | awk '{print $4}'); echo "$n $ta $tb $obc $tr"
done; done; done; done
