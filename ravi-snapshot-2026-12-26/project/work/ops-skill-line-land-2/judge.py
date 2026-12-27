"""Judge the one landed worker_ops line. Refuses by name if cited job/review not done right way."""
import hashlib, json, os, sys
OPS=os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
SK=os.path.expanduser('~/workspace/custom-skills')
sys.path.insert(0,os.path.join(OPS,'skills-audit'))
from items import items
norm=lambda s:' '.join(s.split()); sha=lambda t:hashlib.sha1(norm(t).encode()).hexdigest()[:12]
jobs={j['id']:j for j in json.load(open(os.path.join(OPS,'jobs.json')))['jobs']}
for jid in ('OPS-DASH-ADMIT-ORDER-REPEAT','REV-OPS-DASH-ADMIT-ORDER-REPEAT'):
    j=jobs.get(jid)
    if j is None or j.get('status')!='done' or j.get('method_verdict')!='right way':
        print('REFUSED: cited job',jid,'not done right way in register'); sys.exit(1)
hits=[it for it in items(os.path.join(SK,'worker_ops','SKILL.md')) if 'OPS-DASH-ADMIT-ORDER-REPEAT' in it['text']]
if len(hits)!=1:
    print('REFUSED: landed line count',len(hits),'expected exactly one'); sys.exit(1)
it=hits[0]
reason=("Line in worker_ops (Lessons) citing OPS-DASH-ADMIT-ORDER-REPEAT (done, right way; "
 "review REV-OPS-DASH-ADMIT-ORDER-REPEAT done, right way). Read against the cited job and "
 "current Hadi rules (binding dashboard orders, waiting-on-Hadi structured blocker, silence "
 "is blindness): states the landed focus.blender_admit_state behaviour verbatim from the "
 "builder README - held waiting-on-Hadi with no proven Blender session is a no-action note, "
 "while a proven session, prose wait or hostile register keeps the DO NOW order, so a real "
 "admission is never silenced; nothing newer contradicts it.")
row={'skill':'worker_ops','sha':sha(it['text']),'set':'live-new','line':it['line'],
 'class':'right way','reason':reason,'fix':'','by':'OPS-SKILL-LINE-LAND-2'}
dest=os.path.join(OPS,'skills-audit','round2','judgments','ops-skill-line-land-2.jsonl')
existing=[json.loads(l) for l in open(dest) if l.strip()] if os.path.exists(dest) else []
new=[row] if (row['skill'],row['sha']) not in {(o['skill'],o['sha']) for o in existing} else []
with open(dest,'a') as f:
    for o in new: f.write(json.dumps(o)+'\n')
print('judgments added',len(new),'judgments total',len(existing)+len(new))
print('line',it['line'],'sha',row['sha'],'class right way')
