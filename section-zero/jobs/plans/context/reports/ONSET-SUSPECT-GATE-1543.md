# ONSET-SUSPECT-GATE-1543 (row 54736)

check_all() now returns 1 when suspect scale<0.90 count >0, same as bounds violations; printed output unchanged. Planted --selftest in visual_audio_block.py: suspect 0.85/bounds clean -> exit 1, suspect=0/clean -> 0, fitted 0.95 -> 0, bounds violation -> 1 (selftest exit 0).

consumer-check: python3 plans/context/visual_audio_block.py --check-all
check-all: 187 voiced beats, fitted 135, suspect scale<0.90: 23 ['B040 scale=0.8028', 'B041 scale=0.8418', 'B042 scale=0.7808', 'B046 scale=0.8917', 'B053 scale=0.8965', 'B059.1 scale=0.7323', 'B078 scale=0.8781', 'B079.1 scale=0.8957', 'B082 scale=0.8341', 'B086.1 scale=0.6352', 'B088.1 scale=0.7831', 'B091.2 scale=0.8399', 'B091.4 scale=0.8387', 'B094 scale=0.8454', 'B096 scale=0.8701', 'B098.2 scale=0.8954', 'B103.1 scale=0.6494', 'B103.5 scale=0.4772', 'B103 scale=0.8981', 'B104.5 scale=0.8877', 'B107.2 scale=0.728', 'B107.4 scale=0.7707', 'B107 scale=0.8959']
bounds/monotonic violations: 0 []
check-all exit=1
