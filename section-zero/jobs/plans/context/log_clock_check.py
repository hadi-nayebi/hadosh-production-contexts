#!/usr/bin/env python3
"""Guard: flag log lines stamped >2 min in the future (real EST clock). Exit 1 if any in last 20 lines."""
import re,sys
from datetime import datetime,timezone,timedelta
path=sys.argv[1]
now=datetime.now(timezone(timedelta(hours=-5))).replace(tzinfo=None)
bad=[]
for line in open(path,errors='ignore').readlines()[-20:]:
    m=re.search(r'(\d{4}-\d{2}-\d{2}) (\d{2}):(\d{2})',line)
    m2=re.match(r'^- (\d{2}):(\d{2})\b',line)
    if m:
        ts=datetime.strptime(m.group(1)+' '+m.group(2)+':'+m.group(3),'%Y-%m-%d %H:%M')
    elif m2:
        ts=now.replace(hour=int(m2.group(1)),minute=int(m2.group(2)),second=0)
        if (now-ts).total_seconds()>43200: ts+=timedelta(days=1)
        elif (ts-now).total_seconds()>43200: ts-=timedelta(days=1)  # bare HH:MM just before midnight, read just after
    else:
        ts=None
    if ts:
        if (ts-now).total_seconds()>120: bad.append(line.strip()[:100])
print('now',now.strftime('%H:%M'),'future-stamped lines:',len(bad))
for b in bad: print('FUTURE:',b)
sys.exit(1 if bad else 0)
