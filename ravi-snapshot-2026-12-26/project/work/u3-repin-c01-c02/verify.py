import json,hashlib,glob,sys
ok=True
live=hashlib.sha256(open('unit3-build/spec/intended-differences.json','rb').read()).hexdigest()
for c,want in [('c01',281),('c02',154),('c03',296)]:
    n=len(glob.glob(f'draft/u3/{c}/f_*.png'))
    fc=json.load(open(f'draft/u3/{c}/film-checks.json'))
    msha=hashlib.sha256(open(f'draft/u3/{c}/manifest.json','rb').read()).hexdigest()
    req={k:fc['checks'][k] for k in ('draft-frames','every-frame-compare','unit-gate')}
    fresh=all(r['verdict']=='PASS' and r.get('manifest_sha256')==msha for r in req.values())
    pin=json.load(open(f'draft/u3/{c}/compare.json'))
    pinok=pin['inputs_sha256'].get('unit3-build/spec/intended-differences.json')==live
    print(c,'frames',n,'want',want,'checks_fresh_pass',fresh,'pin_intended_live',pinok)
    ok &= (n==want and fresh and pinok)
print('ALL OK' if ok else 'FAIL'); sys.exit(0 if ok else 1)
