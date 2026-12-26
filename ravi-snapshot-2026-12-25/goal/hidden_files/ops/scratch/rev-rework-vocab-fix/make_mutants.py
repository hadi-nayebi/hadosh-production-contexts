import os
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
src = open(os.path.join(OPS, "jobsdb.py")).read()
L = '        if "type" in j and j["type"] not in TYPES:\n            raise ValueError(f"job {j[\'id\']}: type {j[\'type\']!r} not in {TYPES}")\n'
assert L in src, "anchor"
M = {
 "M0_identity": src,
 "M1_no_vocab": src.replace(L, ""),
 "M2_casefold": src.replace(L, L.replace('j["type"] not in TYPES', '(j["type"].strip().lower() if isinstance(j["type"],str) else j["type"]) not in TYPES')),
 "M3_scheduled_exempt": src.replace(L, L.replace('if "type" in j and', 'if j.get("status") not in ("scheduled","held") and "type" in j and')),
 "M4_lists_exempt": src.replace(L, L.replace('if "type" in j and', 'if "type" in j and not isinstance(j["type"], list) and')),
 "M5_widen": src.replace('TYPES = ("build", "ops", "research", "publish", "review", "research+build")', 'TYPES = ("build", "ops", "research", "publish", "review", "research+build", "test")'),
 "M6_no_id_in_msg": src.replace(L, L.replace("job {j['id']}: type", "job: type")),
 "M7_none_ok": src.replace(L, L.replace('if "type" in j and', 'if j.get("type") is not None and')),
 "M8_hist_exempt": src.replace(L, L.replace('if "type" in j and', 'if j.get("status") not in ("done","superseded") and "type" in j and')),
 "M9_any_token": src.replace(L, L.replace('j["type"] not in TYPES', 'not (isinstance(j["type"],str) and any(t in TYPES for t in j["type"].replace(" ","").lower().split("+")))')),
 "M10_running_only": src.replace(L, L.replace('if "type" in j and', 'if j.get("status") in ("running","code-done") and "type" in j and')),
 "M11_bool_ok": src.replace(L, L.replace('if "type" in j and', 'if "type" in j and not isinstance(j["type"], bool) and')),
 "M12_msg_no_repr": src.replace(L, L.replace("{j['type']!r}", "{j['type']}")),
 "M13_narrow_drop_rb": src.replace('TYPES = ("build", "ops", "research", "publish", "review", "research+build")', 'TYPES = ("build", "ops", "research", "publish", "review")'),
}
for k, v in M.items():
    if k != "M0_identity": assert v != src, k
    open(f"{k}.py", "w").write(v)
print(len(M))
