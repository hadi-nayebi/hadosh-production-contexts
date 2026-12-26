start 1798020308 read BRIEF+inventory rows U4-05/14/18
inspect: B035[6,2]->B036 identical-geometry swap F9; widen ink/] F17-37, comma F27-36, 0 F31-40; 3 pop+1.15, 4 pop+1.17, pulse 435-456
design: widen shift -8f to F9-29; comma+0 dot-grow F20-29; 3 F234-239; 4 F361-368; outgoing 1f exits retained
apply.py written; first run hit keyframe-remove bug, fixed (remove by index desc)
apply ok + idempotent rerun ok (t+143s)
verify: diff 21 channels only; evaluated scans 19/19 pass (t+187s)
