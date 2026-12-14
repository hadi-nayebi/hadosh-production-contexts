# v137 planted: stale panel ages re-aged on serve, not frozen at verify
import datetime, importlib.util, pathlib, sys
# extract helper without running collector main: exec only defs up to stale_panel
src=pathlib.Path(__file__).with_name('collect.py').read_text()
head=src.split("HOME =")[0]
# strip VERSION comment line ok; provide TZ/NOW after exec (helper uses globals at call)
g={'__file__':str(pathlib.Path(__file__).with_name('collect.py'))}
exec(head,g)
g['TZ']=datetime.timezone(datetime.timedelta(hours=-5))
g['NOW']=datetime.datetime(2026,12,13,19,38,tzinfo=g['TZ'])
p={'stale_since':'2026-12-13 17:34:55 EST','last_from_noema':{'at':'17:35','min_ago':0},'last_ask':{'at':'17:34','min_ago':1}}
out=g['_reage_stale'](dict(p,last_from_noema=dict(p['last_from_noema']),last_ask=dict(p['last_ask'])))
assert out['last_from_noema']['min_ago']==123, out
assert out['last_ask']['min_ago']==124, out
assert out['stale_age_min']==123, out
# future at rolls back a day, never negative
out2=g['_reage_stale']({'x':{'at':'19:50','min_ago':0}})
assert out2['x']['min_ago']==1428, out2
print("test_v137 PASS")
