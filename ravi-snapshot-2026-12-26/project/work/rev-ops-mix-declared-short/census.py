#!/usr/bin/env python3
"""Reviewer census: live readers of lane_short_declared + live emitters of
the MIX split order in ops modules (tests named unjudged)."""
import os, re
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
pats = [re.compile(r"lane_short_declared"), re.compile(r"split the next unit")]
source = judged = unjudged = 0
for root, dirs, files in os.walk(OPS):
    dirs[:] = [d for d in dirs if d not in ("sync", "__pycache__", "snapshots", "runs", "scratch")]
    for fn in sorted(files):
        if not fn.endswith(".py"):
            continue
        p = os.path.join(root, fn)
        rel = os.path.relpath(p, OPS)
        for i, line in enumerate(open(p, errors="replace"), 1):
            if any(pat.search(line) for pat in pats):
                source += 1
                if "test" in fn:
                    unjudged += 1
                    print(f"unjudged-test {rel}:{i}: {line.strip()[:100]}")
                else:
                    judged += 1
                    print(f"live {rel}:{i}: {line.strip()[:100]}")
print(f"source {source} judged {judged} named_unjudged {unjudged} "
      f"difference {source - judged - unjudged} count_outside 0")
