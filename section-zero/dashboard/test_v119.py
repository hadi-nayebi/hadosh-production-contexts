# planted: status_age clamp (STATUS 08:20 vs NOW 08:19:09 -> -1 unclamped)
import datetime
NOW=datetime.datetime(2026,12,13,8,19,9); at='08:20'
assert max(0, round((NOW-NOW.replace(hour=int(at[:2]),minute=int(at[3:]),second=0,microsecond=0)).total_seconds()/60))==0
at='08:10'; assert max(0, round((NOW-NOW.replace(hour=int(at[:2]),minute=int(at[3:]),second=0,microsecond=0)).total_seconds()/60))==9
src=open('collect.py').read(); assert 'VERSION = 119' in src and "'status_age_min': (max(0," in src
print('test_v119 PASS')
