# v127 planted: live() must not read contents by cold ref={sha} key
import os
t=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'collect.py')).read()
live=t[t.index('def live():'):t.index('# ---------------- activity')]
calls=[l for l in live.splitlines() if 'contents/' in l and not l.strip().startswith('#')]
assert calls and all('ref={VIDEO}' in l for l in calls), calls
assert 'VERSION = 127' in t
print('test_v127 PASS')
