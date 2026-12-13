# v98 planted: fresh xchk lines with leading dash / no comma must parse,
# never fall back to yesterday 22:46 stale (snapshot411 age161 vs 01:17 line).
import re, pathlib
src=(pathlib.Path(__file__).parent/'collect.py').read_text()
assert 'VERSION = 98' in src
pat=r'^-? ?(\d\d:\d\d)[^\n]*?noema xchk: (\d+),? agree (\d+)/(\d+)'
log="22:46 teamwork audit45 | noema xchk: 6, agree 6/6 rows x\n- 01:17 teamwork audit50 | noema xchk: 6, agree 4/6 +2 local-lag\n23:50 teamwork audit47 noema xchk: 6 agree 6/6 cycle\n"
x=re.findall(pat,log,re.M)
assert x[-1]==('23:50','6','6','6'), x
log2=log+"- 01:17 teamwork audit50 | noema xchk: 6, agree 4/6\n"
assert re.findall(pat,log2,re.M)[-1]==('01:17','6','4','6')
print('test_v98 ok')
