import json, collections, os
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
d = json.load(open(OPS + "/jobs.json"))
types = collections.Counter(repr(j.get("type")) for j in d["jobs"])
print("types", dict(types))
claimed = {"build", "research", "review", "ops", "publish", "research+build"}
outside = [j["id"] for j in d["jobs"] if j.get("type") not in claimed]
print("count_outside", len(outside), outside[:5])
recs = [j["id"] for j in d["jobs"] if "prose_count_evidence" in j]
print("jobs with prose_count_evidence", len(recs), recs)
