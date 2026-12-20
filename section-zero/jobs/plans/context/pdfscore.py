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

Usage: pdfscore.py all | <unit number> [--sha <sha256>]   print JSON per unit
       pdfscore.py --gate <textfile|->        refuse any 'U<n> … 99/real-99/100' claim that the
                                               files don't support (exit 1 = refused)
       pdfscore.py --test                     planted bad/good cases

Direct line (2026-12-19): Hadi-stamped direct PDFs (unit-NN-ravi-v<N>.pdf,
newer than the newest storyboard) have no consolidation/segments/panel_map,
so this tool scored the old storyboard and the stamp chain could never pass
ready-pdf. A direct PDF is scored ONLY from sha-bound scorer evidence beside
it, direct_score_<sha>.json {chain_makers:[...], nonmaker:{score,scorer,source,gates_pass},
blind:{...}} transcribed from the scorer files: raw = min(non-maker, blind),
fresh PASS only when both are present, sha-bound and gates_pass, and neither
scorer is in chain_makers (A-560 blind gate; missing chain/scorer = not counted). No evidence
= raw None, never the storyboard's score. STAMPS.md rows bind stamp state:
FINAL on this exact sha = approved 100 (raw stays the scorer raw); a STAMP
row lifts the 79 cap for later cleanup versions. --sha scores that exact
PDF (e.g. the stamped v31) instead of the newest.
"""
import os, sys, re, json, glob, hashlib, unicodedata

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

def _stamps(d):
    rows = []
    p = os.path.join(d, 'STAMPS.md')
    if os.path.isfile(p):
        for ln in open(p):
            m = re.match(r'\|\s*([0-9a-f]{64})\s*\|\s*(80|100)\s*\|\s*(\d{1,3})\s*\|\s*(STAMP|FINAL|REJECT)\s*\|', ln)
            if m: rows.append({'sha256': m.group(1), 'stage': int(m.group(2)),
                               'score': int(m.group(3)), 'verdict': m.group(4)})
    return rows

def _scorer_ok(s, sha):
    return (isinstance(s, dict) and isinstance(s.get('score'), (int, float))
            and not isinstance(s.get('score'), bool) and 0 <= s['score'] <= 100
            and s.get('sha256') == sha and bool(s.get('source')))

def _norm_id(x):
    # mirror pdf_fresh_check.norm_id essentials: NFKC, drop format/combining,
    # dash variants + underscore to hyphen, casefold
    x = unicodedata.normalize('NFKC', str(x))
    x = ''.join(c for c in x if unicodedata.category(c) not in ('Cf', 'Mn', 'Me'))
    return re.sub(r'[\u2010-\u2015_]', '-', x).strip().casefold()

def _blind_gate(ev, who, sha, why):
    """A-560/C178: a direct score counts only if chain_makers is recorded
    (non-empty) and the scorer's recorded identity is not in it, and the
    two scorers are different people. Returns the scorer dict or None."""
    sc = ev.get(who) if isinstance(ev, dict) else None
    if not _scorer_ok(sc, sha):
        return None
    chain = ev.get('chain_makers')
    if not isinstance(chain, list) or not chain or \
            not all(isinstance(c, str) and c.strip() for c in chain):
        why.append(f'direct {who}: chain_makers missing/empty in evidence; score not counted')
        return None
    sid = sc.get('scorer')
    if not isinstance(sid, str) or not sid.strip():
        why.append(f'direct {who}: scorer identity not recorded; score not counted')
        return None
    if _norm_id(sid) in [_norm_id(c) for c in chain]:
        why.append(f'direct {who}: scorer {sid!r} is in chain_makers; score refused')
        return None
    other = ev.get('blind' if who == 'nonmaker' else 'nonmaker')
    if isinstance(other, dict) and isinstance(other.get('scorer'), str) and \
            _norm_id(other['scorer']) == _norm_id(sid):
        msg = 'direct: nonmaker and blind are the same scorer; scores not counted'
        if msg not in why: why.append(msg)
        return None
    return sc

def _score_direct(u, d, pdf, r):
    sha = _sha(pdf); r['pdf_sha256'] = sha; r['source'] = 'direct'
    r['ver'] = 'v%d%s' % _vk(pdf)
    rows = _stamps(d)
    r['stamped'] = any(x['verdict'] in ('STAMP', 'FINAL') for x in rows)
    final = any(x['verdict'] == 'FINAL' and x['sha256'] == sha for x in rows)
    ev_path = os.path.join(d, f'direct_score_{sha}.json')
    ev = None
    if os.path.isfile(ev_path):
        try: ev = json.load(open(ev_path))
        except Exception as e: r['why'].append(f'direct evidence unreadable: {e}')
    if ev is not None and ev.get('sha256') != sha:
        r['why'].append('direct evidence sha != PDF sha; ignored'); ev = None
    nm = _blind_gate(ev, 'nonmaker', sha, r['why']) if isinstance(ev, dict) else None
    bl = _blind_gate(ev, 'blind', sha, r['why']) if isinstance(ev, dict) else None
    if nm is not None: r['nonmaker'] = nm['score']
    if bl is not None: r['blind'] = bl['score']
    if r['nonmaker'] is not None and r['blind'] is not None:
        r['raw'] = float(min(r['nonmaker'], r['blind']))
        if nm.get('gates_pass') is True and bl.get('gates_pass') is True:
            r['fresh'] = 'PASS'; r['fresh_same_pdf'] = True
        elif nm.get('gates_pass') is False or bl.get('gates_pass') is False:
            r['fresh'] = 'FAIL (scorer gate fail)'; r['fresh_same_pdf'] = True
        else:
            r['fresh'] = 'unverified (scorer gates not recorded)'; r['fresh_same_pdf'] = False
        r['evidence'] = os.path.basename(ev_path)
    elif r['nonmaker'] is not None or r['blind'] is not None:
        r['raw'] = float(r['nonmaker'] if r['blind'] is None else r['blind'])
        r['fresh'] = 'unverified (need non-maker + blind, both sha-bound)'
        r['fresh_same_pdf'] = False; r['evidence'] = os.path.basename(ev_path)
        r['why'].append('direct PDF: only one sha-bound scorer; fresh not PASS')
    else:
        r['label'] = 'direct PDF, no counted scorer evidence'
        r['fresh'] = 'none'; r['fresh_same_pdf'] = False
        r['why'].append(f'no counted sha-bound non-maker + blind scores in direct_score_{sha}.json '
                        f'(missing, unbound, or blind-gate refused)')
    if final:
        r['score'] = 100.0; r['label'] = 'approved'; r['stamped'] = True
        r['fresh'] = 'PASS'; r['fresh_same_pdf'] = True
        r['why'].append('STAMPS.md FINAL row on this sha (Hadi accepted final); raw = scorer raw')
        return r
    if r['raw'] is None: return r
    if r['stamped']:
        r['score'] = r['raw']
        r['label'] = 'real-99' if (r['raw'] >= 99 - 1e-6 and r['fresh'] == 'PASS') else 'stamped'
        if r['raw'] >= 99 and r['fresh'] != 'PASS':
            r['why'].append(f'raw ≥99 but fresh {r["fresh"]} → not real-99')
    else:
        r['score'] = min(r['raw'], 79.0); r['label'] = 'held≤79'
        r['why'].append('direct PDF not stamped → cap 79')
    return r

def score_unit(u, units=UNITS, sha=None):
    d = f'{units}/unit-{u:02d}'
    r = {'unit': u, 'ver': None, 'raw': None, 'score': None, 'label': 'no PDF', 'fresh': None,
         'fresh_same_pdf': None, 'narration': False, 'stamped': False, 'pdf_sha256': None,
         'source': None, 'evidence': None, 'nonmaker': None, 'blind': None, 'why': []}
    direct = sorted(glob.glob(f'{d}/unit-{u:02d}-ravi-v*.pdf')
                    + glob.glob(f'{d}/unit-{u:02d}-noema-v*.pdf'), key=_vk)
    if sha:
        for p in direct:
            if _sha(p) == sha: return _score_direct(u, d, p, r)
        # storyboard/approved sha: fall through, bound below by pdf_sha256
    elif direct:
        sb = sorted(glob.glob(f'{d}/unit-{u:02d}-storyboard-v*.pdf'), key=_vk)
        newest = direct[-1]
        if not sb or _vk(newest) > _vk(sb[-1]) or \
                any(x['sha256'] == _sha(newest) for x in _stamps(d)):
            return _score_direct(u, d, newest, r)
    appr = glob.glob(f'{d}/unit-{u:02d}-APPROVED-v*.pdf') + glob.glob(f'{units}/unit-{u:02d}-APPROVED-v*.pdf')
    if appr:
        # APPROVED is Hadi's 100: stamped by definition (Noema UNIT-PDF r2: the
        # early return left stamped False, inverting the parent's final gate).
        newest = sorted(appr, key=_v)[-1]
        r.update(ver='v%d' % _v(newest), raw=100.0, score=100.0, label='approved', source='approved',
                 stamped=True, pdf_sha256=_sha(newest), fresh='PASS', fresh_same_pdf=True)
        return r
    r['source'] = 'storyboard'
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
    # DIRECT line planted (2026-12-19): direct PDF newer than storyboard is
    # scored from sha-bound evidence only; storyboard score never masquerades.
    def mkdirect(u, ver, nm, bl, stamps='', sb_ver=None, chain=('maker-1',), bl_scorer='scorer-b'):
        d = f'{t}/unit-{u:02d}'; os.makedirs(d, exist_ok=True)
        body = f'DIRECT-{u}-{ver}'.encode()
        open(f'{d}/unit-{u:02d}-ravi-v{ver}.pdf', 'wb').write(body)
        s = hashlib.sha256(body).hexdigest()
        if sb_ver:  # older storyboard with a tempting consolidation score
            open(f'{d}/unit-{u:02d}-storyboard-v{sb_ver}.pdf', 'wb').write(b'SB')
            json.dump({'cover_note': 'STAMPED', 'items': items},
                      open(f'{d}/consolidation_v{sb_ver}.json', 'w'))
        if nm is not None:
            ev = {'unit': u, 'sha256': s, 'chain_makers': list(chain),
                  'nonmaker': {'score': nm, 'sha256': s, 'source': 'score.md', 'gates_pass': True,
                               'scorer': 'scorer-a'},
                  'blind': ({'score': bl, 'sha256': s, 'source': 'blind.md', 'gates_pass': True,
                             'scorer': bl_scorer}
                            if bl is not None else None)}
            json.dump(ev, open(f'{d}/direct_score_{s}.json', 'w'))
        if stamps: open(f'{d}/STAMPS.md', 'w').write(stamps.replace('{S}', s))
        return s
    hdr = '| sha256 | stage | score | verdict | hadi_ref | feedback | at |\n|---|---|---|---|---|---|---|\n'
    s10 = mkdirect(10, 9, 81, 80, hdr + '| {S} | 80 | 80 | STAMP | r | f | t |\n', sb_ver=3)
    r10 = score_unit(10, t)   # v31 shape: stamped direct, raw=min=80, fresh PASS
    ok &= (r10['source'], r10['raw'], r10['fresh'], r10['label']) == ('direct', 80.0, 'PASS', 'stamped')
    ok &= score_unit(10, t, sha=s10)['raw'] == 80.0
    mkdirect(11, 9, None, None, '', sb_ver=2)   # no evidence: raw None, not storyboard 100
    r11 = score_unit(11, t)
    ok &= r11['raw'] is None and r11['label'] == 'direct PDF, no counted scorer evidence' and r11['fresh'] == 'none'
    mkdirect(12, 3, 99, 99, '', sb_ver=7)       # storyboard newer: legacy path unchanged
    ok &= score_unit(12, t)['source'] == 'storyboard'
    mkdirect(13, 5, 99, 99, hdr + '| {other} | 80 | 80 | STAMP | r | f | t |\n'.replace('{other}', 'a' * 64))
    r13 = score_unit(13, t)   # stage-100 shape: raw 99 + fresh PASS + stamped
    ok &= (r13['raw'], r13['fresh'], r13['label']) == (99.0, 'PASS', 'real-99')
    mkdirect(14, 16, 98, None, hdr + '| {S} | 100 | 100 | FINAL | r | f | t |\n')
    r14 = score_unit(14, t)   # FINAL exact sha: approved 100, raw stays scorer raw
    ok &= (r14['label'], r14['score'], r14['raw']) == ('approved', 100.0, 98.0)
    mkdirect(6, 36, 83, 82, hdr + '| {other} | 80 | 80 | STAMP | r | f | t |\n'.replace('{other}', 'b' * 64), sb_ver=2)
    r6 = score_unit(6, t)     # v36 shape: cleanup after stamp, raw 82 < 99 honest
    ok &= (r6['ver'], r6['raw'], r6['label']) == ('v36', 82.0, 'stamped')
    # A-560 blind gate plants: maker scoring own PDF refused (normalised
    # identity), missing chain_makers not counted; clean scorers above pass
    mkdirect(3, 5, 99, 99, bl_scorer='Maker_1')
    r3 = score_unit(3, t)
    ok &= r3['blind'] is None and r3['fresh'] != 'PASS' and any('chain_makers' in w for w in r3['why'])
    mkdirect(2, 5, 99, 99, chain=())
    r2 = score_unit(2, t)
    ok &= r2['raw'] is None and r2['fresh'] == 'none'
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
    sha = a[a.index('--sha') + 1] if '--sha' in a else None
    print(json.dumps(score_unit(int(a[0]), sha=sha), indent=1, ensure_ascii=False))
