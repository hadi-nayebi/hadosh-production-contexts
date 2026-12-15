#!/usr/bin/env python3
"""pdfscore.py — the ONLY source of a unit PDF score (RAVI_MISTAKES M-01, Hadi 2026-12-13 22:57:
"a mistake you repeat must be made deterministically impossible").

M-01 tonight: U04 v7 called "real-99" (TLDR 22:24) while consolidation said 85 and the fresh
check had FAILED; U5 v6 shown "100%" unstamped; U2 v4 "real 99" earlier. Root cause: the score
was copied from a worker's text. This tool computes it from files only:

  score = Σ weight × done over consolidation_v<N>.json items (N = newest), where the
          fresh_check item's done comes from the NEWEST fresh_status*.json, and counts only if
          its sha256_checked equals the sha256 of the newest storyboard PDF (stale check = 0).
  cap   = 79 unless cover_note says STAMPED (Hadi stamped the visuals) AND a
          VISUAL_NARRATION_v<N>.md exists (Hadi 21:48: every panel narrated).
  label = 'approved' (APPROVED pdf exists, 100) · 'real-99' ONLY if raw ≥ 99, stamped,
          narration present, fresh PASS (done 1.0, off empty) on the same PDF sha ·
          'stamped' · 'held≤79'.

Usage: pdfscore.py all | <unit number>        print JSON per unit
       pdfscore.py --gate <textfile|->        refuse any 'U<n> … 99/real-99/100' claim that the
                                               files don't support (exit 1 = refused)
       pdfscore.py --test                     planted bad/good cases
"""
import os, sys, re, json, glob, hashlib

UNITS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'units')

def _v(p):
    m = re.search(r'[_-]v(\d+)', os.path.basename(p)); return int(m.group(1)) if m else -1

def _vk(p):   # sort key: v6 < v6b < ... < v6f < v7 (U05 2026-12-14: letter builds tied on _v, newest picked by listdir luck)
    m = re.search(r'[_-]v(\d+)([a-z]?)(?![a-z])', os.path.basename(p)); return (int(m.group(1)), m.group(2)) if m else (-1, '')

def _sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()

def score_unit(u, units=UNITS):
    d = f'{units}/unit-{u:02d}'
    r = {'unit': u, 'ver': None, 'raw': None, 'score': None, 'label': 'no PDF', 'fresh': None,
         'fresh_same_pdf': None, 'narration': False, 'stamped': False, 'pdf_sha256': None, 'why': []}
    appr = glob.glob(f'{d}/unit-{u:02d}-APPROVED-v*.pdf') + glob.glob(f'{units}/unit-{u:02d}-APPROVED-v*.pdf')
    if appr:
        # APPROVED is Hadi's 100: stamped by definition (Noema UNIT-PDF r2: the
        # early return left stamped False, inverting the parent's final gate).
        newest = sorted(appr, key=_v)[-1]
        r.update(ver='v%d' % _v(newest), raw=100.0, score=100.0, label='approved',
                 stamped=True, pdf_sha256=_sha(newest))
        return r
    pdfs = sorted(glob.glob(f'{d}/unit-{u:02d}-storyboard-v*.pdf'), key=_vk)
    cs = sorted(glob.glob(f'{d}/consolidation*.json'), key=_vk)
    if pdfs: r['ver'] = 'v%d%s' % _vk(pdfs[-1])
    if not cs:
        if pdfs: r['label'] = 'PDF, no score file'
        return r
    try: c = json.load(open(cs[-1]))
    except Exception as e:
        r['label'] = f'score file unreadable'; r['why'].append(str(e)); return r
    fs = sorted(glob.glob(f'{d}/fresh_status*.json'), key=lambda p: (os.path.getmtime(p), _vk(p)))
    fresh = None
    if fs:
        try: fresh = json.load(open(fs[-1]))
        except Exception: fresh = None
    pdf_sha = _sha(pdfs[-1]) if pdfs else None
    r['pdf_sha256'] = pdf_sha
    same = bool(fresh and pdf_sha and fresh.get('sha256_checked') == pdf_sha)
    fresh_done = float(fresh.get('done', 0)) if (fresh and same) else 0.0
    fresh_pass = bool(fresh and same and fresh_done >= 1.0 and not fresh.get('off'))
    r['fresh'] = 'PASS' if fresh_pass else ('stale (other PDF)' if fresh and not same else ('FAIL' if fresh else 'none'))
    r['fresh_same_pdf'] = same
    raw = 0.0
    for it in c.get('items', []):
        dn = it.get('done', 0)
        if it.get('id') == 'fresh_check':
            if fresh is not None: dn = fresh_done
            else:  # no sha-bearing fresh_status json: keep the consolidation's own value, flagged
                if isinstance(dn, str):
                    try: dn = json.load(open(os.path.join(d, dn))).get('done', 0)
                    except Exception: dn = 0
                r['fresh'] = 'unverified (no fresh_status json with sha)'
        if isinstance(dn, str):
            try: dn = json.load(open(os.path.join(d, dn))).get('done', 0)
            except Exception: dn = 0
        try: raw += float(it.get('weight', 0)) * float(dn)
        except (TypeError, ValueError): pass
    raw = round(raw, 1); r['raw'] = raw
    note = str(c.get('cover_note', ''))
    up = note.upper()
    r['stamped'] = 'STAMPED' in up and not re.search(r'NOT\s+(YET\s+)?STAMPED', up)
    vn = _v(cs[-1])
    r['narration'] = bool(glob.glob(f'{d}/VISUAL_NARRATION_v{vn}.md') or (pdfs and glob.glob(f'{d}/VISUAL_NARRATION_v{_v(pdfs[-1])}.md')))
    if not r['stamped']: r['why'].append('visuals not stamped → cap 79')
    if not r['narration']: r['why'].append('no VISUAL_NARRATION for this version → cap 79')
    if r['stamped'] and r['narration']:
        r['score'] = raw
        r['label'] = 'real-99' if (raw >= 99 - 1e-6 and fresh_pass) else 'stamped'
        if raw >= 99 and not fresh_pass: r['why'].append(f'raw ≥99 but fresh {r["fresh"]} → not real-99')
    else:
        r['score'] = min(raw, 79.0); r['label'] = 'held≤79'
    # HADI-SCORE-1426 (Hadi 2026-12-14 14:26 set Unit 6 v4 to 75): a score Hadi gives is a ceiling for the PDF
    # it was given on (hadi_score + hadi_score_sha in the consolidation json); a newer PDF sha drops the ceiling.
    hs = c.get('hadi_score')
    if hs is not None and (not c.get('hadi_score_sha') or c.get('hadi_score_sha') == pdf_sha):
        if r['score'] is None or float(hs) < r['score']:
            r['score'] = float(hs); r['why'].append(f'Hadi scored {hs} ({c.get("hadi_score_at", "")})')
    return r

def all_units(units=UNITS):
    return [score_unit(u, units) for u in range(1, 15)]

CLAIM = re.compile(r'\b(?:U|Unit\s*)0?(\d{1,2})\b[^\n]{0,30}?\b(real[- ]?99|99|100)\b(?!\s*(?:min|s\b|%\s*of|px|/h|lines))', re.I)

def gate(text, units=UNITS):
    sc = {r['unit']: r for r in all_units(units)}
    bad = []
    for m in CLAIM.finditer(text):
        u, n = int(m.group(1)), m.group(2).lower().replace(' ', '-')
        if u not in sc: continue
        r = sc[u]
        ok = (r['label'] == 'approved') if n == '100' else (r['label'] in ('approved', 'real-99'))
        if not ok:
            bad.append(f'U{u:02d} claimed "{m.group(2)}" but pdfscore says {r["label"]} score {r["score"]} fresh {r["fresh"]} ({"; ".join(r["why"])})')
    return bad

def test():
    import tempfile, shutil
    t = tempfile.mkdtemp(); ok = True
    def mk(u, raw_items, note, fresh, narr, pdf=b'PDF-A', approved=False):
        d = f'{t}/unit-{u:02d}'; os.makedirs(d, exist_ok=True)
        open(f'{d}/unit-{u:02d}-storyboard-v7.pdf', 'wb').write(pdf)
        json.dump({'cover_note': note, 'items': raw_items}, open(f'{d}/consolidation_v7.json', 'w'))
        if fresh is not None: json.dump(fresh, open(f'{d}/fresh_status_v7.json', 'w'))
        if narr: open(f'{d}/VISUAL_NARRATION_v7.md', 'w').write('x')
        if approved: open(f'{d}/unit-{u:02d}-APPROVED-v7.pdf', 'wb').write(pdf)
    items = [{'id': 'frames', 'weight': 86, 'done': 1.0}, {'id': 'fresh_check', 'weight': 14, 'done': 1.0}]
    sha = hashlib.sha256(b'PDF-A').hexdigest()
    # BAD 1: U04-like — consolidation claims fresh done, fresh FAILED → 86, not 99
    mk(4, items, 'STAMPED v7', {'done': 0.0, 'off': ['P7'], 'sha256_checked': sha}, True)
    # BAD 2: fresh PASS but on an older PDF (sha differs) → stale, not 99
    mk(5, items, 'STAMPED', {'done': 1.0, 'off': [], 'sha256_checked': 'old'}, True)
    # BAD 3: unstamped but everything else perfect → cap 79
    mk(6, items, 'visuals not stamped', {'done': 1.0, 'off': [], 'sha256_checked': sha}, True)
    # BAD 4: stamped + fresh pass but no narration → cap 79
    mk(7, items, 'STAMPED', {'done': 1.0, 'off': [], 'sha256_checked': sha}, False)
    # GOOD: stamped, narrated, fresh PASS on same PDF → real-99
    mk(8, items, 'STAMPED', {'done': 1.0, 'off': [], 'sha256_checked': sha}, True)
    mk(9, items, '', None, False, approved=True)
    s = {r['unit']: r for r in all_units(t)}
    ok &= s[4]['raw'] == 86.0 and s[4]['label'] == 'stamped'
    ok &= s[5]['label'] == 'stamped' and s[5]['fresh'].startswith('stale')
    ok &= s[6]['score'] == 79.0 and s[6]['label'] == 'held≤79'
    ok &= s[7]['score'] == 79.0
    ok &= s[8]['label'] == 'real-99' and s[8]['score'] == 100.0
    ok &= s[9]['label'] == 'approved'
    # planted (Noema UNIT-PDF r2): genuine APPROVED must read stamped + bound sha,
    # so the parent final gate accepts it instead of inverting
    ok &= s[9]['stamped'] is True and s[9]['score'] == 100.0 and s[9]['pdf_sha256'] == sha
    ok &= s[5]['pdf_sha256'] == sha and s[5]['fresh'].startswith('stale')
    ok &= len(gate('U04 v7 real-99 awaiting Hadi', t)) == 1      # planted bad claim refused
    ok &= len(gate('Unit 6 is at 99', t)) == 1
    ok &= len(gate('U5 v6 100%', t)) == 1
    ok &= gate('U08 real-99 awaiting Hadi · U09 100 approved', t) == []   # good claims pass
    ok &= gate('U04 v7 86, fresh FAIL', t) == []
    shutil.rmtree(t)
    print('PDFSCORE-TEST', 'PASS' if ok else 'FAIL'); return 0 if ok else 1

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] == 'all':
        print(json.dumps(all_units(), indent=1, ensure_ascii=False)); sys.exit(0)
    if a[0] == '--test': sys.exit(test())
    if a[0] == '--gate':
        txt = sys.stdin.read() if len(a) < 2 or a[1] == '-' else open(a[1]).read()
        b = gate(txt)
        for x in b: print('PDFSCORE-GATE REFUSED:', x)
        if not b: print('PDFSCORE-GATE PASS')
        sys.exit(1 if b else 0)
    print(json.dumps(score_unit(int(a[0])), indent=1, ensure_ascii=False))
