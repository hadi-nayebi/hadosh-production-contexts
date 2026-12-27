"""Count NE-4 channels whose C2 fill changes frames outside 681-1298 (fill vs live pre-fill spec), from ne4_isolate.log.
cwd PROJ: python3 work/rev-u4-c2-rows/census_count.py | tee work/rev-u4-c2-rows/census_count.log"""
import re
n = 0; tot = 0
for l in open('work/rev-u4-c2-rows/ne4_isolate.log'):
    m = re.search(r'fill-live <681 (\S+) >1298 (\S+) ', l)
    if m:
        tot += 1; n += float(m.group(1)) > 1e-4 or float(m.group(2)) > 1e-4
print('channels', tot, 'changed outside window by the fill', n)
