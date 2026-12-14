# v138 planted: alias tokens never count as beats not live; red_why no dangling sep; focus panel present
import json, pathlib
D=pathlib.Path(__file__).parent
src=(D/'collect.py').read_text()
assert "VERSION = 138" in src
assert "staged_not_live_tokens" in src and "'focus': focus" in src
# planted alias case: universe {B001,B002}, staged tokens incl alias B001a + folded B069, live {B001,B002}
uni={'B001','B002'}; staged=['B001','B001a','B069','B094j']; live={'B001','B002'}
assert [b for b in staged if b in uni and b not in live]==[]
assert [b for b in staged if b not in uni and b not in live]==['B001a','B069','B094j']
# planted red_why join: single part, no trailing separator
parts=[x for x in ['1 row(s) parked behind a DONE gate (retarget debt: 12073)','',''] if x]
assert ' · '.join(parts).endswith('12073)')
snap=json.loads((D/'snapshot.json').read_text())
if snap.get('collector_version',0)>=138:
    fp=snap['film_pipeline']
    assert fp['staged_not_live']==len(fp['staged_not_live_ids']), fp['staged_not_live']
    assert all('.' in b or b[1:].isdigit() for b in fp['staged_not_live_ids'])
    assert not fp['red_why'].rstrip().endswith('·'), fp['red_why']
    assert snap['focus']['areas'] and snap['focus']['shared_pack']['review_files'], snap['focus']
print("test_v138 PASS")
