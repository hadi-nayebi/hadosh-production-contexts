"""Census: every drift rule, lane (report-time re-judged) or snapshot."""
import os, sys
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import drift_check as D

lane = [r.__name__ for r in D.LANE_RULES]
all_rules = [r.__name__ for r in D.RULES]
snap = [n for n in all_rules if n not in lane]
print(f"source {len(all_rules)} judged {len(lane)} named_unjudged {len(snap)} "
      f"difference {len(all_rules) - len(lane) - len(snap)}")
print("lane_rules", " ".join(lane))
print("snapshot_rules", " ".join(snap))
print("recheck_bound 3")
