"""REV-U2-STRIP probe: re-review flow in jobsdb copy logic. Pure in-memory, no register write.
R1 reviews B -> shortcut (copied). Redo, then R2 reviews B -> right way via review_verdicts.
Question: does B end right way, or does the check at least refuse the silent mismatch?"""
import sys, copy, importlib.util
spec = importlib.util.spec_from_file_location('jdb', sys.argv[1]); J = importlib.util.module_from_spec(spec); spec.loader.exec_module(J)
d = {"jobs": [
    {"id": "B", "type": "build"},
    {"id": "R1", "type": "review", "reviews": ["B"], "method_verdict": "shortcut"},
]}
J._copy_review_verdicts(d)
print("after R1:", d["jobs"][0].get("method_verdict"), d["jobs"][0].get("reviewed_by"))
d["jobs"].append({"id": "R2", "type": "review", "reviews": ["B"], "review_verdicts": {"B": "right way"}})
J._copy_review_verdicts(d)
print("after R2 (per-job):", d["jobs"][0].get("method_verdict"), d["jobs"][0].get("reviewed_by"))
print("problems reported:", J.review_verdict_problems(d))
d2 = copy.deepcopy(d); d2["jobs"][2] = {"id": "R2", "type": "review", "reviews": ["B"], "method_verdict": "right way"}
J._copy_review_verdicts(d2)
print("after R2 (single):", d2["jobs"][0].get("method_verdict"), "| problems:", J.review_verdict_problems(d2))
