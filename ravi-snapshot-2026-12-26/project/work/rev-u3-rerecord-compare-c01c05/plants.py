import copy, json, sys
sys.path.insert(0, 'draft')
import film_gate as fg

fails = []
def check(name, cond, detail=''):
    print(('PASS' if cond else 'FAIL'), name, detail)
    if not cond:
        fails.append(name)

# honest c05 record copy: at review start pin script+inputs matched live exactly; during the
# review the concurrent bead fix edited spec/arrows.json (10:16:48Z) and compare_gen_u3.py
# (10:18:24Z), so the validator must now refuse by name naming a post-pin edit (fail-closed),
# never accept the now-stale record. Delivered C5 bytes unchanged (SHAs in review README).
rec = json.load(open('draft/u3/c05/film-checks.json'))['checks']['every-frame-compare']
why = fg.required_problem('every-frame-compare', copy.deepcopy(rec), 'u3', 'c05')
check('honest c05 record refuses by name on post-pin live edit',
      why is not None and 'edited after it was pinned' in why, repr(why))

for name, mutate in [
    ('old pin sha refused', lambda r: r.update(pin_sha256='e60ccf72' + '0' * 56)),
    ('tampered script sha refused', lambda r: r.update(script_sha256='0' * 64)),
    ('tampered inputs refused', lambda r: r['inputs_sha256'].update({'unit3-build/spec/arrows.json': '0' * 64})),
    ('wrong blend judged refused', lambda r: r.update(gen_source_sha256='0' * 64)),
    ('missing pin sha refused', lambda r: r.pop('pin_sha256')),
]:
    r = copy.deepcopy(rec); mutate(r)
    why = fg.required_problem('every-frame-compare', r, 'u3', 'c05')
    check(name, why is not None, repr(why))

# c04 classification record plants (pure validator, bind from live manifest/record)
cl = json.load(open('draft/u3/c04/gate-classification.json'))
bind = (cl['blend_sha256'], cl['manifest_sha256'])
check('honest classification accepted', fg.classification_record_problems(copy.deepcopy(cl), 'u3', 'c04', bind) == [])
for name, mutate in [
    ('class A pair refused', lambda r: r['pairs'][0].update(**{'class': 'A'})),
    ('judgment decided refused', lambda r: r.update(judgment='accepted')),
    ('duplicate pair refused', lambda r: r['pairs'].append(dict(r['pairs'][0]))),
    ('empty pairs refused', lambda r: r.update(pairs=[])),
    ('other chunk refused', lambda r: r.update(chunk='c05')),
    ('stale blend binding refused', lambda r: r.update(blend_sha256='0' * 64)),
]:
    r = copy.deepcopy(cl); mutate(r)
    bad = fg.classification_record_problems(r, 'u3', 'c04', bind)
    check(name, len(bad) > 0, repr(bad[:1]))

print('ALL PASS' if not fails else 'FAILURES %r' % fails)
sys.exit(1 if fails else 0)
