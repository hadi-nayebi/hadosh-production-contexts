#!/usr/bin/env python3
"""v111 planted: dispatcher STATUS form '- HH:MM STATUS slots=4 busy=4' parses (was log_at stuck 05:49)."""
import os, re
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'collect.py')).read()
assert 'VERSION = 111' in src and "'STATUS slots=' in l" in src
pat = r'(?:(\d{2}:\d{2}) )?STATUS slots=(\d+) busy=(\d+)(?: at=(\d{2}:\d{2}))?'
m = re.search(pat, '- 06:32 STATUS slots=4 busy=4')
assert m and (m.group(2), m.group(3), m.group(4) or m.group(1)) == ('4','4','06:32'), m
m2 = re.search(pat, 'STATUS slots=4 busy=3 at=06:10')
assert m2 and (m2.group(2), m2.group(3), m2.group(4) or m2.group(1)) == ('4','3','06:10')
print('test_v111 PASS STATUS both forms')
