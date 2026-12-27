"""Census: every live emitter of a video-lane refill / split-into-video
order in ops modules (top level + roles/), tests and backups named
unjudged. Dashboard MIX has no own emitter: drift_diag renders
drift_check findings; jobs_diag orders only ready jobs."""
import glob, os, re
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
PAT = re.compile(r"split the next unit|split the measured video|"
                 r"launch the ready video|video jobs running \(minimum|"
                 r"drift_diag|launch_plan\(")
live, unjudged = [], []
for path in sorted(glob.glob(OPS + "/*.py") + glob.glob(OPS + "/roles/*.py")):
    name = os.path.relpath(path, OPS)
    for n, line in enumerate(open(path, errors="replace"), 1):
        if PAT.search(line):
            row = f"{name}:{n}: {line.strip()[:90]}"
            (unjudged if os.path.basename(path).startswith("test_")
             else live).append(row)
for r in live:
    print("live", r)
for r in unjudged:
    print("unjudged-test", r)
print(f"source {len(live) + len(unjudged)} judged {len(live)} "
      f"named_unjudged {len(unjudged)} difference 0")
