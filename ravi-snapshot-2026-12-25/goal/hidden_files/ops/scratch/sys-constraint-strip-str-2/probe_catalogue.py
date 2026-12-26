import json, os, sys, tempfile
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import constraint_panel as c, drift_check
from known_bad_shapes import assert_all_fail
T = drift_check.parse_t("2026-12-25T16:15:00-05:00")
BASE = {"items": [{"what": "Unit 2 preview", "watch_at": "2026-12-25T16:15:00-05:00",
                   "status": "open", "watchable": True}]}
WANT = {"locked": 0, "of": 14, "next": {"what": "Unit 2 preview", "at": T}, "problem": None}
path = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False).name
def chk(container):
    with open(path, "w") as f: json.dump(container, f)
    return c.headline({}, promises_path=path) == WANT
try:
    rep = assert_all_fail(chk, BASE)
    print("ALL KILLED", sum(v["mutants"] for v in rep.values()))
except AssertionError as e:
    print(e)
