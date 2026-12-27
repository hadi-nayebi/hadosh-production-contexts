import json, re, pathlib
OPS=pathlib.Path.home()/"workspace/goals/section-zero-blender-film/hidden_files/ops"
d=json.load(open(OPS/"jobs.json"))
hits=[(j['id'],k,v) for j in d['jobs'] for k,v in j.items()
      if isinstance(v,str) and 'SYS-REVIEW-METHOD' in v and k in ('redo_of','redo-of','redesign_of','superseded_by','id')]
print("linkage_hits",hits)
print("ids",[j['id'] for j in d['jobs'] if 'REVIEW-METHOD' in j['id']])
redos=[j['id'] for j in d['jobs'] if j.get('redo_of')=='SYS-REVIEW-METHOD']
print("redos",redos)
t=(pathlib.Path.home()/"workspace/custom-skills/worker_review/SKILL.md").read_text()
print("from_OPS_form",t.count("from OPS `python3 review-method/archive_report.py --check`"))
print("cwd_ops_form",t.count("(cwd ops)"))
print("bare_backtick_form",len(re.findall(r'(?<!OPS )`python3 review-method/archive_report\.py',t)))
# unseen plants builder did not contain: variant redo ids against exactly-one predicate
for p in ["REDO-SYS-REVIEW-METHOD ","redo-sys-review-method","REDO_SYS_REVIEW_METHOD"]:
    print("plant",repr(p),"exactly_one",[p]==["REDO-SYS-REVIEW-METHOD"])
outside=[h for h in hits if h[1] in ('redo-of','redesign_of','superseded_by')]
print("count_outside",len(outside))
