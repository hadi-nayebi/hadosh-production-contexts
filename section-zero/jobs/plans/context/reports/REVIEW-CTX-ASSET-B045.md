# REVIEW-CTX-ASSET-B045 23:09-23:10 EST effective=yes ok=4 wrong=1 new=10 dup=6 gaps_closed=1
1 moves.wav 302924B 24kHz mono 6.310s md5 19ac50f7… OK. 2 Ravi two versions 908824B/6.310s a364f3c1… vs 654522B/4.545s 41ff1e19… OK. 3 window-plate 1280x720 908059B 75b5a7dd… + caption 29167B c3964835… OK. 4 hull 420x280 128589B 1ed7d018… bbox(45,51)-(376,188) OK. 5 staging-missing WRONG on hull: identical houseboat18.png already in alt-wt cut-parity/b036-040/; moves/window/bracket absent confirmed; corrected in B045.md.
playbook fix: staging-absence claims must find the whole assets tree (incl. cut-parity/), not a B045-named subpath.
STATS new_items=10 sourced_items=10 verified_ok=4 verified_wrong=1 duplicates=6 gaps_closed=1 json_writes=0 github_calls=0 plan_ready=yes(fm)/no(report)
