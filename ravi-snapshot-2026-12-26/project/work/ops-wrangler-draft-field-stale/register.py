#!/usr/bin/env python3
"""Register fresh review + mark OPS-WRANGLER-DRAFT-FIELD-STALE code-done
in one jobsdb batch. Run from OPS."""
import os, sys
sys.path.insert(0, os.getcwd())
import jobsdb  # noqa: E402
from datetime import datetime, timezone, timedelta

now = datetime.now(timezone(timedelta(hours=-5))).strftime(
    "%Y-%m-%dT%H:%M:%S-05:00")
W = "work/ops-wrangler-draft-field-stale"


def f(d):
    b = {j["id"]: j for j in d["jobs"]}
    j = b["OPS-WRANGLER-DRAFT-FIELD-STALE"]
    j["status"] = "code-done"
    j["code_done_at"] = now
    j["evidence"] = f"{W}/README.md"
    j["code_done"] = {
        "derived": [
            {"claim": "live latest draft u3/c06 finished 209/209 beside "
                      "activity subject u3/c05",
             "source": "draft/u3/c01..c06 manifest folders + grid frames "
                       "+ film-checks.json via draft_activity()",
             "basis": "live draft tree at run time, all manifest folders",
             "cwd": "PROJ",
             "command": f"python3 {W}/probe.py",
             "log": f"{W}/probe.log"},
            {"claim": "manifest folder census source_count 6 "
                      "judged_count 6 named_unjudged_count 0 difference 0",
             "source": "draft/<unit>/<chunk>/manifest.json folders",
             "basis": "whole draft tree, every manifest folder",
             "cwd": "PROJ",
             "command": f"python3 {W}/census.py",
             "log": f"{W}/census.log"},
        ],
        "hostile": [
            {"shape": "newer chunk folder with older manifest beside "
                      "re-prepped older chunk",
             "result": "refused by name: known-bad check names latest "
                       "c06, activity c05 (probe.log PASS)"},
            {"shape": "unreadable manifest on newest chunk",
             "result": "refused by name: latest state unreadable, "
                       "chunk named (probe.log PASS)"},
            {"shape": "lexical order trap c10 vs c09, unit order u4/c01 "
                      "vs u3/c06",
             "result": "refused by name: numeric story order wins "
                       "(probe.log PASS)"},
            {"shape": "empty draft tree and missing draft root",
             "result": "refused by name: state none, latest none, "
                       "no invented chunk (probe.log PASS)"},
            {"shape": "old chunk checks-FAIL beside later complete chunk",
             "result": "refused by name: no standing wake for old c04 "
                       "(probe.log PASS)"},
        ],
    }
    j["prose_count_evidence"] = {"files": [{
        "path": f"{W}/README.md", "cwd": "PROJ",
        "logs": [f"{W}/probe.log", f"{W}/census.log", f"{W}/test.log"],
        "exempt": [{"token": "26", "reason": "date Dec 26"},
                   {"token": "2026", "reason": "date year"}]}]}
    j["census_evidence"] = {"censuses": [{
        "source": "every chunk manifest folder under draft/<unit>/<chunk>/",
        "source_count": 6, "judged_count": 6, "named_unjudged_count": 0,
        "command": f"python3 {W}/census.py",
        "log": f"{W}/census.log", "cwd": "PROJ"}]}
    if "REV-OPS-WRANGLER-DRAFT-FIELD-STALE" not in b:
        d["jobs"].append({
            "id": "REV-OPS-WRANGLER-DRAFT-FIELD-STALE",
            "kind": "system", "type": "review", "unit": ["all"],
            "request": "H199",
            "title": "Review wrangler latest-draft field fix",
            "status": "scheduled", "est_min": 6, "created": now,
            "depends_on": [],
            "reviews": ["OPS-WRANGLER-DRAFT-FIELD-STALE"],
            "skills": ["~/workspace/custom-skills/worker_review/SKILL.md",
                       "~/workspace/custom-skills/worker_ops/SKILL.md"],
            "task": "Review evidence work/ops-wrangler-draft-field-stale/ "
                    "against roles/render_wrangler.py and the live draft "
                    "tree: latest chunk by story order, wake conditions "
                    "on latest activity, old checks-FAIL no standing "
                    "wake. Own plants beyond the builder probe. Verdict "
                    "right way/shortcut, MUST-FIX/ARCHIVE; write "
                    "work/rev-ops-wrangler-draft-field-stale/README.md. "
                    "Read-only; no cron/hook body edits.",
            "claim_proof": {
                "scope": "single",
                "boundary": "read-only review of wrangler draft field; "
                            "out of scope: render target, Blender, film, "
                            "pins, delivery, cron bodies",
                "reference": "live draft/u3 c01..c06, latest c06 "
                             "finished 209/209, activity c05",
                "known_bad": "newer chunk folder planted in temp copy "
                             "not named by payload latest",
                "live_shape": "manifest folders 6, payload draft.latest "
                              "beside activity subject"}})


jobsdb.update(f)
d = jobsdb.read()
b = {j["id"]: j for j in d["jobs"]}
print(now, b["OPS-WRANGLER-DRAFT-FIELD-STALE"]["status"],
      b["REV-OPS-WRANGLER-DRAFT-FIELD-STALE"]["status"],
      b["REV-OPS-WRANGLER-DRAFT-FIELD-STALE"]["kind"],
      b["REV-OPS-WRANGLER-DRAFT-FIELD-STALE"]["unit"])
