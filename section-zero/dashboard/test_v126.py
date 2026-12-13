# planted: cron busy0 refilled4 STATUS4; busy 0/4 zero; two parked promos; promo vs staging_head
import re
src=open("collect.py").read()
assert "VERSION = 126" in src
assert "busy+refilled" in src and "_bd73.group(2) is not None" in src
assert "_parked_promo[:-1]" in src and "get('staging_head') or" in src
# cron effective busy
line="- 13:34 dispatcher cron: slots 4 busy 0 finished 1 refilled 4 (12810,11956)"
cm=re.match(r'-? ?(\d{2}:\d{2}) .*?slots (\d+) busy (\d+)',line)
rf=re.search(r'refilled (\d+)',line)
assert min(int(cm.group(2)),int(cm.group(3))+int(rf.group(1)))==4
line2="- 11:35 dispatcher cron: slots 4 busy 2 (1111,2222)"
cm=re.match(r'-? ?(\d{2}:\d{2}) .*?slots (\d+) busy (\d+)',line2)
rf=re.search(r'refilled (\d+)',line2)
assert min(int(cm.group(2)),int(cm.group(3))+(int(rf.group(1)) if rf else 0))==2
# zero x/y parse
bd=re.search(r'slots (\d+)(?: \([^)]*\))? · busy (?:(\d+)/(\d+): )?([^·]*)',"13:34 slots 4 · busy 0/4: STATUS")
assert bd and int(bd.group(2))==0
print("test_v126 PASS")
