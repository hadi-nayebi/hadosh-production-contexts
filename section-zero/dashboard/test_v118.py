# planted: age clamp formula
import datetime
NOW=datetime.datetime(2026,12,13,7,58,39); q=datetime.datetime(2026,12,13,7,59,30)
assert max(0, round((NOW-q).total_seconds()/60))==0
q2=datetime.datetime(2026,12,13,7,50,0)
assert max(0, round((NOW-q2).total_seconds()/60))==9
src=open('collect.py').read()
assert 'VERSION = 118' in src and 'age = max(0, round((NOW - q)' in src
print('test_v118 PASS')
