cd ~/workspace/section-zero/polish/pipeline/jobs/J0177-p080/wt && cp /tmp/b086b-orig.json system/scenes/section-zero/b086b-087.json && cp /tmp/root-orig.json system/scenes/section-zero-b001-035.final.json && python3 ~/workspace/section-zero/polish/plans/jobs/J0177-p080/gen_b086b.py && cd ~/workspace/section-zero/polish/plans/jobs/J0177-p080 && python3 audit.py > audit_out.json; python3 -c "
import json;a=json.load(open('audit_out.json'))
print({k:(v[0] if isinstance(v,list) else v) for k,v in a.items()})
import collections
for k in ('overlap','offframe','cap_overlap'): pass
"
