# planted bad case: v97 deadline panel stale=true (bool) must not crash v87 cross-panel
tj={'stale': True}
age=(tj.get('stale') if isinstance(tj.get('stale'), dict) else {}).get('context_age_min')
assert age is None
tj2={'stale': {'context_age_min': 7}}
assert (tj2.get('stale') if isinstance(tj2.get('stale'), dict) else {}).get('context_age_min')==7
import json,pathlib
D=pathlib.Path(__file__).parent; s=json.loads((D/"snapshot.json").read_text())
assert s["collector_version"]>=99, s["collector_version"]
assert not any('v87 cross-panel' in e for e in s["errors"]), s["errors"]
print("test_v99 ok", s["generated_hm"], "errors", s["errors"])
