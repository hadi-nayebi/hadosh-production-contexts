#!/usr/bin/env python3
"""stopwatch: sw.py <log.jsonl> start|end <step> [kind=active|wait] [note]"""
import sys,json,datetime as D
log,ev,step=sys.argv[1:4]; kind=sys.argv[4] if len(sys.argv)>4 else 'active'; note=' '.join(sys.argv[5:])
t=D.datetime.now().astimezone().isoformat(timespec='seconds')
open(log,'a').write(json.dumps({'ev':ev,'step':step,'kind':kind,'t':t,'note':note})+'\n'); print(ev,step,t)
