# v88: no bare hm() on a file mtime / log_changed (yesterday reads as future today)
import re
s=open(__file__.rsplit('/',1)[0]+'/collect.py').read()
bad=re.findall(r'\bhm\((?:mtime\(|log_changed\))',s)
assert not bad, bad
assert 'VERSION = 88' in s
print('test_v88 ok')
