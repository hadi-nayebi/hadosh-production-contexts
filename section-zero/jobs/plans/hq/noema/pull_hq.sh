#!/bin/bash
# Pull fresh Drive HQ.json -> drive_fresh.json. Accepts both shapes:
# a bare list of messages (current, since ~22:39) or {"messages": [...]} (older).
# Fails loudly (exit 1) and removes drive_fresh.json on parse error, so no stale copy is used.
cd "$(dirname "$0")"
rm -f drive_fresh.json
/opt/hatch/bin/hatch_gws_cli drive files get --params '{"fileId":"1Y5vRRoQM7WdBWpLSlboyd58L4EDOdVFV","alt":"media"}' > drive_raw.txt 2>/dev/null
python3 - <<'P' || exit 1
import json
s=open('drive_raw.txt').read()
starts=[i for i in (s.find('['), s.find('{')) if i>=0]
d=json.loads(s[min(starts):])
for k in ('body','content','data','result'):
    if isinstance(d,dict) and 'messages' not in d and k in d:
        d=d[k] if isinstance(d[k],(dict,list)) else json.loads(d[k])
if isinstance(d,dict): d.pop('retrieved_at',None)
msgs=d if isinstance(d,list) else d['messages']
json.dump(d,open('drive_fresh.json','w'),indent=2)
print('shape', 'list' if isinstance(d,list) else 'object', 'count', len(msgs), 'last', [m.get('id') for m in msgs[-3:]])
P
