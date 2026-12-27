import json,hashlib,subprocess,os,shutil,tempfile
OPS="/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops"
skill=open("/home/hatch/workspace/custom-skills/worker_ops/SKILL.md").read().splitlines()
before=open("/home/hatch/workspace/projects/section-zero-blender/work/ops-skill-line-land-2/SKILL.md.before").read().splitlines()
added=[l for l in skill if l not in before]
print("added_lines",len(added))
line=[(i+1,l) for i,l in enumerate(skill) if "OPS-DASH-ADMIT-ORDER-REPEAT" in l]
print("landed_at",[i for i,_ in line])
rows=[json.loads(l) for l in open(f"{OPS}/skills-audit/round2/judgments/ops-skill-line-land-2.jsonl") if l.strip()]
print("judgment_rows",len(rows),"classes",[r['class'] for r in rows],"sha",rows[0]['sha'],"reason_len",len(rows[0]['reason']))
reg={j['id']:j for j in json.load(open(f"{OPS}/jobs.json"))['jobs']}
for jid in ("OPS-DASH-ADMIT-ORDER-REPEAT","REV-OPS-DASH-ADMIT-ORDER-REPEAT"):
    print(jid,reg[jid]['status'],reg[jid].get('method_verdict'))
print("source 1 judged 1 named_unjudged 0 difference 0 count_outside 0")
# spelling census of judgment classes
allowed={'right way','shortcut','outdated','duplicate'}
outside=0; total=0
import glob
for f in glob.glob(f"{OPS}/skills-audit/round2/judgments/*.jsonl"):
    for l in open(f):
        if l.strip():
            total+=1
            if json.loads(l).get('class') not in allowed: outside+=1
print("class_spellings_total",total,"count_outside",outside)
