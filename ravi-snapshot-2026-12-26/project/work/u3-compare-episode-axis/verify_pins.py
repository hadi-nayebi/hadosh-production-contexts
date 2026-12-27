import hashlib, json, os
live = hashlib.sha256(open('unit3-build/compare_gen_u3.py','rb').read()).hexdigest()
print('live script', live)
ok = True
for p in ['draft/u3/compare.json'] + [f'draft/u3/c0{i}/compare.json' for i in range(1,6)]:
    d = json.load(open(p))
    match = d['script_sha256'] == live
    inputs_ok = all(hashlib.sha256(open(k,'rb').read()).hexdigest() == v
                    for k, v in d['inputs_sha256'].items())
    print(p, 'script_match', match, 'inputs', len(d['inputs_sha256']), 'inputs_match', inputs_ok,
          'pinned_by', d.get('pinned_by'))
    ok = ok and match and inputs_ok
print('ALL PINS BIND LIVE' if ok else 'MISMATCH')
raise SystemExit(0 if ok else 1)
