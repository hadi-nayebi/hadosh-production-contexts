"""Plain-Python proof for U1-LLM-TEXT: compare evaluated set dumps before/after set_remove_llm.py.
PASS = exactly 'B001 | LLM' gone; every other object (matrix, visibility, geometry, colour, material slots)
identical; every material still used by a remaining object identical; materials that disappear must be
'B001 | LLM | phosphor' or zero-user orphans in the BEFORE dump (purged on save).
Usage: python3 set_remove_llm_compare.py BEFORE.json AFTER.json
Self-test: python3 set_remove_llm_compare.py --selftest BEFORE.json
"""
import json, sys, copy

NAME, MAT = 'B001 | LLM', 'B001 | LLM | phosphor'


def compare(B, A):
    fb, fa = list(B['per_frame'])[0], list(A['per_frame'])[0]
    ob, oa = B['per_frame'][fb]['objects'], A['per_frame'][fa]['objects']
    fails = []
    if set(ob) - set(oa) != {NAME}:
        fails.append(('removed set', sorted(set(ob) - set(oa))))
    if set(oa) - set(ob):
        fails.append(('added', sorted(set(oa) - set(ob))))
    for n in set(ob) & set(oa):
        for k in ('mw', 'hide', 'geo', 'color'):
            if ob[n].get(k) != oa[n].get(k):
                fails.append((n, k))
        if B['objects'][n].get('mats') != A['objects'][n].get('mats'):
            fails.append((n, 'mats'))
    mb, ma = B['per_frame'][fb]['materials'], A['per_frame'][fa]['materials']
    used_after = {m[0] for n in oa for m in (A['objects'][n].get('mats') or [])}
    for m in mb:
        if m in ma:
            if mb[m] != ma[m]:
                fails.append(('material changed', m))
        elif m == MAT:
            continue
        elif m in used_after:
            fails.append(('material gone but used', m))
        elif B['materials'].get(m, {}).get('users', 0) not in (0, None):
            fails.append(('material gone, had users', m, B['materials'][m].get('users')))
    return fails


def main():
    if sys.argv[1] == '--selftest':
        B = json.load(open(sys.argv[2]))
        fb = list(B['per_frame'])[0]
        good = copy.deepcopy(B)
        del good['per_frame'][fb]['objects'][NAME]
        good['per_frame'][fb]['materials'].pop(MAT, None)
        bad = copy.deepcopy(good)
        other = sorted(n for n in bad['per_frame'][fb]['objects'] if bad['per_frame'][fb]['objects'][n].get('mw'))[0]
        bad['per_frame'][fb]['objects'][other]['mw'][0][3] += 0.01
        g, b = compare(B, good), compare(B, bad)
        print('selftest good fails', len(g), '| bad (moved %s) fails' % other, len(b))
        ok = not g and b
        print('SELFTEST', 'PASS' if ok else 'FAIL')
        sys.exit(0 if ok else 1)
    B, A = (json.load(open(p)) for p in sys.argv[1:3])
    fails = compare(B, A)
    print(json.dumps(dict(n_fails=len(fails), fails=fails[:50]), indent=1))
    print('SET REMOVE LLM COMPARE', 'PASS' if not fails else 'FAIL')
    sys.exit(0 if not fails else 1)


main()
