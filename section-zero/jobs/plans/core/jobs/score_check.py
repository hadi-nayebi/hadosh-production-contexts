#!/usr/bin/env python3
"""score_check — strict, video-agnostic proof of a unit score file (UNIT-SCORE). Written for Noema's
UNIT-SCORE r1 review (2026-12-15): the old grep accepted 999, 080 and two score lines; the citation check
accepted [S:banana] with fixing type NOT-A-TYPE and refused a clean 100 with no gaps.

Usage:
  score_check.py FILE --sha SHA --unit UNIT_JSON --standards STD_JSON --catalog TYPES_DIR
                 --reference REF --stage STAGE --runtime-s N --player-origin ORIGIN
                 --pdf PDF --unit-dir DIR --unit-id UNIT_ID
                 (pdf/unit-dir/unit-id required: existing dir, existing PDF with pages, unit file
                  bound to --unit-id; unit/standards JSON parsed with duplicate-key refusal)
  score_check.py selftest
Exit 0 ok · 1 finding · 2 usage/unreadable.

Score file format (every key exactly once, `key: value`; nothing else except blank lines and gap lines):
  sha: <the live sha scored; must equal --sha>
  stage: stamp80 | final100   (enumerated; must equal --stage)
  reference: <name>@<sha>     (must equal --reference; bare names refuse)
  player: <player_origin>/.../<sha> or ...?sha=<sha> (watch proof: link on the pinned player
                              origin, carrying the sha as an exact path segment or exact query
                              value; a substring of a longer token or a #fragment refuses)
  watched_s: N                (seconds watched straight through; runtime_s <= watched_s <= 180)
  previous_scores: none | <path>,...  (blind declaration: must exactly name, by unit-dir-relative
                              path, every other json_score_*.md under --unit-dir recursively and
                              case-insensitively; undeclared previous scores refuse)
  transcript: N   audio: N   visual: N   structure: N      (integers 0..100, no leading zeros)
  weights: transcript=25,audio=25,visual=25,structure=25   (stated, equal; anything else refuses)
  below_reference: none | <id>,<id>                         (stretches below the reference)
  score: N        == round(mean of the four); capped at 79 when below_reference is not none OR any
                  group is under the per-group floor 70 (a collapsed group cannot hide in the mean)
  gaps: none      (only when score >= 80) | gaps: <count> followed by exactly <count> gap lines:
  - <beat or scene id> | <what is wrong> | [<cite>] | <FIXING-TYPE>
     cite = S/T/A/V standard id present in its own group in STD_JSON (each group carries only
            ids of its T/A/V/S prefix, as {id: ...} objects), H:<non-empty feedback file in
            --unit-dir>, or P:<page of --pdf>
     FIXING-TYPE = a producing catalog type by identity: TYPES_DIR/*/<ID>.md whose front matter
            parses strictly (no duplicate keys), type_id equals <ID>, kind atomic, builder lane,
            content group, and not a reporting/routing/lead type (TLDR-*, UNIT-STAMP80,
            UNIT-FINAL100, VIDEO-CREATE, UNIT-SCORE, ops/review/system/tldr groups, review/A-B/
            JSON->live/conversation->standards flows refuse)
Rules: score >= 80 with gaps refuses; score < 80 with no gaps refuses; gaps: none therefore also
requires every group >= 70; every below_reference id also has a gap line; duplicate (id, fixing type)
pairs refuse (one fixing child per beat/scene and type, whatever the citation); numbered, prose or
malformed gap lines refuse. --runtime-s and --player-origin come from resolve (pinned at mint by
VIDEO-CREATE), never from the score file itself.
"""
import glob, json, os, re, subprocess, sys, tempfile, shutil
from urllib.parse import urlparse, parse_qs, parse_qsl, unquote

KEYS = ['sha', 'stage', 'reference', 'player', 'watched_s', 'previous_scores', 'transcript', 'audio', 'visual', 'structure', 'weights', 'below_reference', 'score', 'gaps']
STAGES = {'stamp80', 'final100'}
GROUPS = ['transcript', 'audio', 'visual', 'structure']
NUM = re.compile(r'^(0|[1-9][0-9]?|100)$')
GAP = re.compile(r'^- ([^|]+?) \| ([^|]+?) \| \[([^\]]+)\] \| ([A-Z0-9-]+)\s*$')


def pages(pdf):
    out = subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout
    m = re.search(r'^Pages:\s+(\d+)', out, re.M)
    return int(m.group(1)) if m else 0


FLOOR = 70
PREFIX = {'transcript': 'T', 'audio': 'A', 'visual': 'V', 'structure': 'S'}
NONPRODUCING = {'UNIT-SCORE', 'UNIT-STAMP80', 'UNIT-FINAL100', 'VIDEO-CREATE'}
NONPRODUCING_GROUPS = {'ops', 'review', 'system', 'tldr', 'delivery', 'ab'}
NONPRODUCING_FLOWS = {'review', 'ops', 'A/B', 'JSON->live', 'conversation->standards'}


def strict_json(path):
    """json.load that refuses duplicate object keys at any depth (last-wins hides a plant)."""
    def hook(pairs):
        out = {}
        for k, v in pairs:
            if k in out: raise ValueError(f'duplicate JSON key {k!r}')
            out[k] = v
        return out
    with open(path, encoding='utf-8') as fh:
        return json.load(fh, object_pairs_hook=hook)


def front_matter(text):
    """Strict type front matter: --- fences, one `key: value` per line, duplicate keys refuse."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != '---': return None, 'no front matter fence'
    fm, seen = {}, set()
    for line in lines[1:]:
        if line.strip() == '---': return fm, None
        if not line.strip() or line.lstrip().startswith('#'): continue
        m = re.match(r'^([A-Za-z_][A-Za-z0-9_]*):\s*(.*?)\s*$', line)
        if not m: continue  # nested/list lines carry no identity fields
        if m.group(1) in seen: return None, f'duplicate front-matter key {m.group(1)}'
        seen.add(m.group(1)); fm[m.group(1)] = m.group(2).strip(' \'"')
    return None, 'unterminated front matter'


def check(f, sha, unit, std, catalog, reference, stage, pdf=None, unit_dir=None, runtime_s=None, player_origin=None, unit_id=None):
    errs, vals, gaps = [], {}, []
    for n, line in enumerate(open(f, encoding='utf-8'), 1):
        s = line.rstrip('\n')
        if not s.strip(): continue
        if s.startswith('- '): gaps.append((n, s)); continue
        m = re.match(r'^([a-z_]+):\s*(.*?)\s*$', s)
        if not m or m.group(1) not in KEYS: errs.append(f'line {n}: not a key line or gap line: {s[:60]!r}'); continue
        if m.group(1) in vals: errs.append(f'line {n}: duplicate {m.group(1)} line'); continue
        vals[m.group(1)] = m.group(2)
    for k in KEYS:
        if k not in vals: errs.append(f'missing {k} line')
    if errs: return errs
    for k, want in (('sha', sha), ('stage', stage), ('reference', reference)):
        if vals[k] != want: errs.append(f'{k} {vals[k]!r} != {want!r}')
    if vals['stage'] not in STAGES: errs.append(f"stage {vals['stage']!r} not in {sorted(STAGES)}")
    if not re.fullmatch(r'[^@\s]+@[^@\s]+', vals['reference']): errs.append(f"reference {vals['reference']!r} is not <name>@<sha>")
    pu, ou = urlparse(vals['player']), urlparse(player_origin or '')
    if not player_origin or ou.scheme != 'https' or not ou.netloc or ou.path not in ('', '/'):
        errs.append(f'player origin {player_origin!r} is not a pinned https origin (scheme://host)')
    elif len([k for k, _ in parse_qsl(pu.query, keep_blank_values=True)]) != len(
            {k for k, _ in parse_qsl(pu.query, keep_blank_values=True)}) or any(
            unquote(seg) in ('.', '..') for seg in pu.path.split('/')):
        errs.append(f"player {vals['player']!r} has duplicated query keys or dot-segment path (watch proof ambiguous)")
    elif (pu.scheme, pu.netloc) != (ou.scheme, ou.netloc) or not (
            sha in [unquote(s) for s in pu.path.split('/') if s]
            or sha in [v for vs in parse_qs(pu.query).values() for v in vs]):
        # Noema UNIT-SCORE r4: sha=abc1234evil and a bare #abc123 fragment passed
        # the old substring test; the link need not address the scored sha.
        errs.append(f"player {vals['player']!r} is not on the pinned player origin {player_origin} carrying the scored sha as an exact path segment or query value (watch proof)")
    if runtime_s is None or not str(runtime_s).isdigit() or not (1 <= int(runtime_s) <= 180):
        errs.append(f'runtime_s {runtime_s!r} is not 1..180 (resolve must pin it)')
    if not re.fullmatch(r'[1-9][0-9]*', vals['watched_s']) or not (1 <= int(vals['watched_s']) <= 180):
        errs.append(f"watched_s {vals['watched_s']!r} is not 1..180")
    elif str(runtime_s).isdigit() and int(vals['watched_s']) < int(runtime_s):
        errs.append(f"watched_s {vals['watched_s']} < runtime_s {runtime_s}: the watch is shorter than the unit")
    if not unit_dir or not os.path.isdir(unit_dir):
        errs.append(f'--unit-dir {unit_dir!r} omitted or not an existing directory (blind declaration unprovable)')
    else:
        others = sorted(os.path.relpath(os.path.join(root, x), unit_dir)
                        for root, _dirs, files in os.walk(unit_dir) for x in files
                        if x.lower().startswith('json_score_') and x.lower().endswith('.md')
                        and os.path.abspath(os.path.join(root, x)) != os.path.abspath(f))
        declared = [] if vals['previous_scores'] == 'none' else sorted(x.strip() for x in vals['previous_scores'].split(',') if x.strip())
        if declared != others: errs.append(f'previous_scores {declared} != other score files in unit dir {others} (blind declaration)')
    if not pdf or not os.path.isfile(pdf) or pages(pdf) < 1:
        errs.append(f'--pdf {pdf!r} omitted, missing or pageless (final PDF must exist even without a P citation)')
    nums = {}
    for k in GROUPS + ['score']:
        if not NUM.match(vals[k]): errs.append(f'{k} {vals[k]!r} is not an integer 0..100 without leading zeros')
        else: nums[k] = int(vals[k])
    if vals['weights'].replace(' ', '') != 'transcript=25,audio=25,visual=25,structure=25':
        errs.append(f'weights {vals["weights"]!r} != the stated equal weights')
    below = [] if vals['below_reference'] == 'none' else [x.strip() for x in vals['below_reference'].split(',') if x.strip()]
    if len(below) != len(set(below)): errs.append(f'below_reference {below} has duplicate ids')
    if len(nums) == 5:
        mean = int(sum(nums[g] for g in GROUPS) / 4 + 0.5)
        low = [g for g in GROUPS if nums[g] < FLOOR]
        want = min(mean, 79) if below or low else mean
        if nums['score'] != want: errs.append(f'score {nums["score"]} != {want} (mean {mean}{", capped 79: below reference" if below else ""}{f", capped 79: {low} under per-group floor {FLOOR}" if low else ""})')
    try:
        doc = strict_json(unit)
        u = doc.get('unit') if isinstance(doc, dict) else None
        if not isinstance(u, dict): raise ValueError('no unit object')
    except (OSError, ValueError) as e:
        return errs + [f'unit file unreadable or duplicate keys: {e}']
    uid = u.get('id') or u.get('unit_id')
    if not isinstance(uid, str) or not uid.strip():
        errs.append('unit file has no non-empty string unit id (unbound unit cannot score)')
    elif not unit_id:
        errs.append('--unit-id omitted (unit file unbound to this unit)')
    elif uid != unit_id:
        errs.append(f'unit file id {uid!r} != --unit-id {unit_id!r} (scoring a different unit)')
    ids = set()
    for coll in ('beats', 'scenes'):
        entries = u.get(coll)
        if entries is None: continue
        if not isinstance(entries, list):
            errs.append(f'unit {coll} is not a list'); continue
        for b in entries:
            bid = b.get('id') if isinstance(b, dict) else None
            if not isinstance(bid, str) or not bid.strip():
                errs.append(f'unit {coll} entry id {bid!r} is not a non-empty string')
            elif bid in ids:
                errs.append(f'unit beat/scene id {bid!r} duplicated')
            else: ids.add(bid)
    if not ids: errs.append('unit file has no beat/scene ids (empty unit cannot score)')
    try:
        stds = strict_json(std)
    except (OSError, ValueError) as e:
        return errs + [f'standards file unreadable or duplicate keys: {e}']
    if isinstance(stds, dict) and isinstance(stds.get('standards'), dict): stds = stds['standards']
    if not isinstance(stds, dict): stds = {}
    sids = {}
    for g in GROUPS:
        grp = stds.get(g)
        if not isinstance(grp, list) or not grp:
            errs.append(f'standards missing/empty group {g} (all four groups must be injected)'); sids[g] = set(); continue
        sids[g] = set()
        for x in grp:
            xid = x.get('id') if isinstance(x, dict) else None
            if not isinstance(xid, str) or not re.fullmatch(PREFIX[g] + r'\d+', xid):
                errs.append(f'standards group {g} entry {x!r} is not an object with a {PREFIX[g]}<n> id')
            elif xid in sids[g] or any(xid in sids[o] for o in sids if o != g):
                errs.append(f'standard id {xid} duplicated across groups')
            else: sids[g].add(xid)
    npages = pages(pdf) if pdf else 0
    gap_floor = 99 if stage == 'final100' else 80
    if vals['gaps'] == 'none':
        if gaps: errs.append('gaps: none but gap lines present')
        if nums.get('score', 0) < gap_floor: errs.append(f'score {nums.get("score")} < {gap_floor} with no gaps at stage {stage} (final100 under 99 must mint gap children)')
        low = [g for g in GROUPS if nums.get(g, 0) < FLOOR]
        if low: errs.append(f'gaps: none but {low} under per-group floor {FLOOR}')
    elif not NUM.match(vals['gaps']) or int(vals['gaps']) < 1:
        errs.append(f'gaps {vals["gaps"]!r} is neither none nor a positive count')
    else:
        if int(vals['gaps']) != len(gaps): errs.append(f'gaps: {vals["gaps"]} but {len(gaps)} gap lines')
        if nums.get('score', 0) >= gap_floor: errs.append(f'score {nums.get("score")} >= {gap_floor} with gaps open at stage {stage}')
    gap_ids, triples, pairs = set(), set(), set()
    for n, s in gaps:
        m = GAP.match(s)
        if not m: errs.append(f'line {n}: gap line malformed (want "- id | defect | [cite] | TYPE"): {s[:60]!r}'); continue
        gid, defect, cite, typ = (x.strip() for x in m.groups()); gap_ids.add(gid)
        if len(set(re.findall(r'[a-z0-9]+', defect.lower()))) < 4:
            errs.append(f'line {n}: defect {defect!r} has fewer than 4 distinct words')
        triple, pair = (gid, cite, typ), (gid, typ)
        if triple in triples: errs.append(f'line {n}: duplicate gap (id, citation, fixing type) {triple}')
        elif pair in pairs: errs.append(f'line {n}: duplicate gap (id, fixing type) {pair} under a different citation: one fixing child per id and type')
        triples.add(triple); pairs.add(pair)
        if gid not in ids: errs.append(f'line {n}: {gid!r} is no beat or scene id in the unit file')
        if re.fullmatch(r'[TAVS]\d+', cite):
            grp = next(g for g in GROUPS if PREFIX[g] == cite[0])
            if cite not in sids.get(grp, set()):
                errs.append(f'line {n}: standard {cite} not in the injected {grp} standards group')
        elif cite.startswith('H:'):
            hp = os.path.join(unit_dir, cite[2:]) if unit_dir and cite[2:] else ''
            if (not unit_dir or not cite[2:] or '/' in cite[2:] or cite[2:] in ('.', '..')
                    or not os.path.isfile(hp) or not open(hp, encoding='utf-8', errors='replace').read().strip()):
                errs.append(f'line {n}: Hadi citation {cite} is no non-empty feedback file in the unit dir')
        elif cite.startswith('P:'):
            if not cite[2:].isdigit() or not (1 <= int(cite[2:]) <= npages): errs.append(f'line {n}: page {cite} not in the final PDF ({npages} pages)')
        else: errs.append(f'line {n}: citation [{cite}] is not a standard id, H:<file> or P:<page>')
        tp = glob.glob(os.path.join(catalog, '*', typ + '.md'))
        if len(tp) != 1: errs.append(f'line {n}: fixing type {typ} not in the catalog')
        else:
            group = os.path.basename(os.path.dirname(tp[0]))
            fm, fm_err = front_matter(open(tp[0], encoding='utf-8').read())
            if fm_err:
                errs.append(f'line {n}: fixing type {typ} front matter refuses: {fm_err}')
            elif fm.get('type_id') != typ:
                errs.append(f"line {n}: fixing type file {typ}.md declares type_id {fm.get('type_id')!r} (identity, not filename)")
            elif fm.get('group') not in (None, group):
                errs.append(f"line {n}: fixing type {typ} declares group {fm.get('group')!r} but sits in {group}")
            elif typ in NONPRODUCING or typ.startswith('TLDR-') or group in NONPRODUCING_GROUPS:
                errs.append(f'line {n}: fixing type {typ} ({group}) is reporting/routing, not producing')
            elif fm.get('kind') != 'atomic':
                errs.append(f'line {n}: fixing type {typ} is not atomic')
            elif fm.get('default_lane') != 'builder':
                errs.append(f"line {n}: fixing type {typ} is {fm.get('default_lane')!r}-lane, not a producing builder type")
            elif fm.get('info_flow') in NONPRODUCING_FLOWS and not (group == 'json' and fm.get('info_flow') == 'ops'):
                # json-group ops-flow types (UNIT-APPLY, UNIT-AUDIO-POLISH) do change the unit;
                # ops-group/reporting types already refused above.
                errs.append(f"line {n}: fixing type {typ} flow {fm.get('info_flow')!r} is not producing")
    for b in below:
        if b not in gap_ids: errs.append(f'below_reference {b} has no gap line')
    return errs


def selftest():
    d = tempfile.mkdtemp(); ok = 0
    os.makedirs(os.path.join(d, 'types', 'json'))
    def _type(group, tid, kind='atomic', lane='builder', flow='assets->JSON', extra=''):
        os.makedirs(os.path.join(d, 'types', group), exist_ok=True)
        open(os.path.join(d, 'types', group, tid + '.md'), 'w').write(
            f'---\ntype_id: {tid}\ngroup: {group}\nkind: {kind}\ndefault_lane: {lane}\ninfo_flow: "{flow}"\ncompartment: beat\n{extra}---\n')
    _type('json', 'FIX-A')
    _type('json', 'COMP-B', kind='composite')
    _type('ops', 'OPS-COMMS', lane='lead', flow='ops')
    _type('json', 'UNIT-SCORE', lane='reviewer', flow='review')
    _type('tldr', 'TLDR-NOEMA', lane='lead', flow='ops')
    _type('json', 'UNIT-STAMP80', lane='lead', flow='review')
    _type('json', 'UNIT-FINAL100', lane='lead', flow='review')
    _type('json', 'VIDEO-CREATE', flow='conversation->standards')
    open(os.path.join(d, 'types', 'json', 'FIX-BADID.md'), 'w').write(
        '---\ntype_id: UNIT-SCORE\ngroup: json\nkind: atomic\ndefault_lane: builder\ninfo_flow: "assets->JSON"\n---\n')
    open(os.path.join(d, 'types', 'json', 'FIX-DUP.md'), 'w').write(
        '---\ntype_id: FIX-DUP\ngroup: json\nkind: composite\nkind: atomic\ndefault_lane: builder\ninfo_flow: "assets->JSON"\n---\n')
    pdfp = os.path.join(d, 'final.pdf')
    _objs = [b'<< /Type /Catalog /Pages 2 0 R >>', b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
             b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 100 100] >>']
    _out, _offs = b'%PDF-1.4\n', []
    for _i, _o in enumerate(_objs, 1): _offs.append(len(_out)); _out += b'%d 0 obj\n' % _i + _o + b'\nendobj\n'
    _x = len(_out); _out += b'xref\n0 4\n0000000000 65535 f \n' + b''.join(b'%010d 00000 n \n' % _o for _o in _offs)
    open(pdfp, 'wb').write(_out + b'trailer\n<< /Size 4 /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n' % _x)
    unit = os.path.join(d, 'u.json'); json.dump({'unit': {'id': 'unit-01', 'beats': [{'id': 'b1'}, {'id': 'b2'}], 'scenes': [{'id': 's1'}]}}, open(unit, 'w'))
    std = os.path.join(d, 'std.json'); json.dump({g: [{'id': g[0].upper() + '1'}] for g in GROUPS}, open(std, 'w'))
    open(os.path.join(d, 'HADI_FEEDBACK_1.md'), 'w').write('x')
    A = dict(sha='abc', unit=unit, std=std, catalog=os.path.join(d, 'types'), reference='ref@r1', stage='stamp80', unit_dir=d, runtime_s=90, player_origin='https://player.example', pdf=pdfp, unit_id='unit-01')
    def run(text):
        p = os.path.join(d, 's.md'); open(p, 'w').write(text); return check(p, **A)
    head = 'sha: abc\nstage: stamp80\nreference: ref@r1\nplayer: https://player.example/watch?sha=abc\nwatched_s: 90\nprevious_scores: none\ntranscript: {}\naudio: {}\nvisual: {}\nstructure: {}\nweights: transcript=25,audio=25,visual=25,structure=25\nbelow_reference: {}\nscore: {}\n'
    clean = head.format(100, 100, 100, 100, 'none', 100) + 'gaps: none\n'
    assert run(clean) == [], run(clean); ok += 1                                                           # clean 100 passes
    gapped = head.format(70, 70, 70, 70, 'none', 70) + 'gaps: 2\n- b1 | caption arrives after the word | [S1] | FIX-A\n- s1 | void held far too long | [H:HADI_FEEDBACK_1.md] | FIX-A\n'
    assert run(gapped) == [], run(gapped); ok += 1
    plants = [
        clean.replace('score: 100', 'score: 999'),                                                         # 999
        clean.replace('score: 100', 'score: 080'),                                                         # leading zero
        clean + 'score: 0\n',                                                                              # two score lines
        head.format(100, 100, 100, 100, 'none', 100) + 'gaps: 1\n- b1 | x | [S:banana] | NOT-A-TYPE\n',    # banana + fake type, >=80 with gaps
        head.format(79, 79, 79, 79, 'none', 79) + 'gaps: 1\n- [H:never-said]\n',                         # no beat, no type
        head.format(70, 70, 70, 70, 'none', 70) + 'gaps: 1\n- b1 | x | [S1] | FIX-A\n1. b2 uncited gap\n2. b3 uncited gap\n',  # hidden numbered gaps
        head.format(70, 70, 70, 70, 'none', 70) + 'gaps: none\n',                                         # below 80 with no gaps
        head.format(90, 90, 90, 90, 'b2', 90) + 'gaps: none\n',                                           # cap ignored
        head.format(70, 70, 70, 70, 'none', 70) + 'gaps: 1\n- b9 | x | [S1] | FIX-A\n',                   # unknown beat
        head.format(70, 70, 70, 70, 'none', 70) + 'gaps: 1\n- b1 | x | [S1] | COMP-B\n',                  # composite fixing type
        head.format(70, 70, 70, 70, 'none', 70) + 'gaps: 1\n- b1 | x | [P:3] | FIX-A\n',                  # page with no PDF
        clean.replace('sha: abc', 'sha: other'),                                                           # wrong sha
        clean.replace('weights: transcript=25,audio=25,visual=25,structure=25', 'weights: visual=100'),    # weights changed
        head.format(100, 100, 100, 60, 'none', 100) + 'gaps: none\n',                                     # score != mean
        head.format(70, 70, 70, 70, 'none', 70) + 'gaps: 2\n- b1 | caption arrives after word | [S1] | FIX-A\n- b1 | caption arrives after word | [S1] | FIX-A\n',  # duplicate triple (Noema r2)
        head.format(70, 70, 70, 70, 'none', 70) + 'gaps: 1\n- b1 | banana | [S1] | FIX-A\n',              # one-word defect (Noema r2)
        clean.replace('player: https://player.example/watch?sha=abc\n', ''),                              # no watch proof
        clean.replace('sha=abc', 'sha=other'),                                                             # watched a different sha
        clean.replace('watched_s: 90', 'watched_s: 999'),                                                  # runtime bound
        clean.replace('stage: stamp80', 'stage: banana'),                                                  # stage not enumerated
        clean.replace('reference: ref@r1', 'reference: ref'),                                              # reference without sha
        clean.replace('watched_s: 90', 'watched_s: 1'),                                                    # Noema r3: 1s watch of a 90s unit
        clean.replace('player: https://player.example/watch?sha=abc', 'player: https://evil.example/?x=abc'),  # Noema r3: any https link carrying sha
        head.format(100, 100, 100, 20, 'none', 80) + 'gaps: none\n',                                      # Noema r3: collapsed group hides in mean 80
        head.format(70, 70, 70, 70, 'none', 70) + 'gaps: 2\n- b1 | caption arrives after word | [S1] | FIX-A\n- b1 | caption still late here | [T1] | FIX-A\n',  # Noema r3: same (id, fixing type), different citation
        clean.replace('sha=abc', 'sha=abcevil'),                                                            # Noema r4: sha as substring of a longer query token
        clean.replace('player: https://player.example/watch?sha=abc', 'player: https://player.example/watch#abc'),  # Noema r4: sha only in fragment
        clean.replace('player: https://player.example/watch?sha=abc', 'player: https://player.example/watch/abcXYZ'),  # Noema r4: sha as substring of a path segment
    ]
    for i, p in enumerate(plants):
        assert run(p), f'plant {i} passed'; ok += 1
    floored = head.format(100, 100, 100, 20, 'none', 79) + 'gaps: 1\n- s1 | structure collapses after opening stretch | [S1] | FIX-A\n'
    assert run(floored) == [], run(floored); ok += 1                                                       # honest cap at 79 with a gap passes
    seg = clean.replace('player: https://player.example/watch?sha=abc', 'player: https://player.example/watch/abc')
    assert run(seg) == [], run(seg); ok += 1                                                               # Noema r4: sha as exact path segment passes
    open(os.path.join(d, 'json_score_old.md'), 'w').write('old')
    assert run(clean), 'undeclared previous score passed'; ok += 1
    assert run(clean.replace('previous_scores: none', 'previous_scores: json_score_old.md')) == []; ok += 1
    # Noema r6: relative --unit-dir must not count the score file itself
    cwd = os.getcwd(); os.chdir(os.path.dirname(d))
    try:
        rel = os.path.relpath(d)
        p = os.path.join(d, 'json_score_abc.md'); open(p, 'w').write(clean.replace('previous_scores: none', 'previous_scores: json_score_old.md'))
        assert check(p, **dict(A, unit_dir=rel)) == [], check(p, **dict(A, unit_dir=rel)); ok += 1
    finally: os.chdir(cwd)
    os.remove(os.path.join(d, 'json_score_abc.md'))
    # Noema r6: final100 score 80 gaps none refuses; with gaps passes; 99 gaps none passes
    fin = head.format(80, 80, 80, 80, 'none', 80).replace('stage: stamp80', 'stage: final100').replace('previous_scores: none', 'previous_scores: json_score_old.md')
    p = os.path.join(d, 's.md'); open(p, 'w').write(fin + 'gaps: none\n')
    assert check(p, **dict(A, stage='final100')), 'final100 80 gaps none passed'; ok += 1
    open(p, 'w').write(fin + 'gaps: 1\n- b1 | caption arrives after word | [S1] | FIX-A\n')
    assert check(p, **dict(A, stage='final100')) == [], check(p, **dict(A, stage='final100')); ok += 1
    # Noema r6: note contradicting score refuses, matching note passes
    open(p, 'w').write(clean.replace('previous_scores: none', 'previous_scores: json_score_old.md'))
    np_ = os.path.join(d, 'note.md')
    open(np_, 'w').write('instance: I1\nplayer: https://evil.example/?x=abc\nsha: zzz\nwatched_s: 1\nresult: banana purple elephant\n')
    assert check_note(p, np_, 'I1'), 'contradicting note passed'; ok += 1
    open(np_, 'w').write('instance: I1\nplayer: https://player.example/watch?sha=abc\nsha: abc\nwatched_s: 90\nresult: scored eighty clean pass\n')
    assert check_note(p, np_, 'I1') == [], check_note(p, np_, 'I1'); ok += 1
    # Noema r8 plants
    p = os.path.join(d, 's.md'); open(p, 'w').write(clean.replace('previous_scores: none', 'previous_scores: json_score_old.md'))
    for label, over in [('unit-dir omitted', dict(unit_dir=None)),
                        ('unit-dir nonexistent', dict(unit_dir=os.path.join(d, 'nope'))),
                        ('unit-dir is a file', dict(unit_dir=unit)),
                        ('pdf nonexistent', dict(pdf=os.path.join(d, 'nope.pdf'))),
                        ('pdf omitted', dict(pdf=None))]:
        assert check(p, **dict(A, **over)), label; ok += 1
    empty_u = os.path.join(d, 'empty.json'); json.dump({'unit': {'id': 'unit-01'}}, open(empty_u, 'w'))
    assert check(p, **dict(A, unit=empty_u)), 'empty unit passed'; ok += 1
    empty_s = os.path.join(d, 'empty-std.json'); json.dump({}, open(empty_s, 'w'))
    assert check(p, **dict(A, std=empty_s)), 'empty standards passed'; ok += 1
    for label, text in [
            ('self fix', head.format(70, 70, 70, 70, 'none', 70) + 'gaps: 1\n- b1 | caption arrives after word | [S1] | UNIT-SCORE\n'),
            ('ops fix', head.format(70, 70, 70, 70, 'none', 70) + 'gaps: 1\n- b1 | caption arrives after word | [S1] | OPS-COMMS\n'),
            ('dup below', head.format(70, 70, 70, 70, 'b1,b1', 70) + 'gaps: 1\n- b1 | caption arrives after word | [S1] | FIX-A\n'),
            ('dup sha query', clean.replace('sha=abc', 'sha=abc&sha=evil')),
            ('dot segment', clean.replace('watch?sha=abc', 'watch/abc/../evil'))]:
        assert run(text.replace('previous_scores: none', 'previous_scores: json_score_old.md')), label; ok += 1
    open(np_, 'w').write('instance: I1\nplayer: https://player.example/watch?sha=abc\nsha: abc\nwatched_s: 90\nscore: 1\nstage: final100\ngaps: 99\nresult: banana potato zebra\n')
    assert check_note(p, np_, 'I1'), 'note contradicting score/stage/gaps passed'; ok += 1
    # Noema r9 (1): reporting/routing/lead fixing types + identity/duplicate front matter
    for typ in ('TLDR-NOEMA', 'UNIT-STAMP80', 'UNIT-FINAL100', 'VIDEO-CREATE', 'FIX-BADID', 'FIX-DUP'):
        t = head.format(70, 70, 70, 70, 'none', 70) + f'gaps: 1\n- b1 | caption arrives after word | [S1] | {typ}\n'
        assert run(t.replace('previous_scores: none', 'previous_scores: json_score_old.md')), f'r9 fixing type {typ} passed'; ok += 1
    # Noema r9 (2): strict JSON, unit binding, string ids, standards group/prefix binding
    dup_u = os.path.join(d, 'dup-unit.json')
    open(dup_u, 'w').write('{"unit": {"id": "unit-99", "beats": []}, "unit": {"id": "unit-01", "beats": [{"id": "b1"}]}}')
    assert check(p, **dict(A, unit=dup_u)), 'r9 duplicate unit JSON keys passed'; ok += 1
    dup_s = os.path.join(d, 'dup-std.json')
    open(dup_s, 'w').write('{"transcript": [], "transcript": [{"id": "T1"}], "audio": [{"id": "A1"}], "visual": [{"id": "V1"}], "structure": [{"id": "S1"}]}')
    assert check(p, **dict(A, std=dup_s)), 'r9 duplicate standards JSON keys passed'; ok += 1
    wrong_u = os.path.join(d, 'wrong-unit.json')
    json.dump({'unit': {'id': 'unit-99', 'beats': [{'id': 123}, {'id': True}]}}, open(wrong_u, 'w'))
    assert check(p, **dict(A, unit=wrong_u)), 'r9 unit-99 numeric/bool ids passed'; ok += 1
    json.dump({'unit': {'id': 'unit-01', 'beats': [{'id': 123}, {'id': True}]}}, open(wrong_u, 'w'))
    assert check(p, **dict(A, unit=wrong_u)), 'r9 numeric/bool beat ids passed'; ok += 1
    for label, stdobj in [
            ('S1 in every group', {g: [{'id': 'S1'}] for g in GROUPS}),
            ('S1 only in transcript', {'transcript': [{'id': 'S1'}, {'id': 'T1'}], 'audio': [{'id': 'A1'}], 'visual': [{'id': 'V1'}], 'structure': [{'id': 'S2'}]}),
            ('bare-string standards', {g: [g[0].upper() + '1'] for g in GROUPS})]:
        sp = os.path.join(d, 'bad-std.json'); json.dump(stdobj, open(sp, 'w'))
        assert check(p, **dict(A, std=sp)), f'r9 standards {label} passed'; ok += 1
    gap_s1 = head.format(70, 70, 70, 70, 'none', 70) + 'gaps: 1\n- b1 | caption arrives after word | [S1] | FIX-A\n'
    sp = os.path.join(d, 'bad-std.json')
    json.dump({'transcript': [{'id': 'T1'}], 'audio': [{'id': 'A1'}], 'visual': [{'id': 'V1'}], 'structure': [{'id': 'S2'}]}, open(sp, 'w'))
    open(p, 'w').write(gap_s1.replace('previous_scores: none', 'previous_scores: json_score_old.md'))
    assert check(p, **dict(A, std=sp)), 'r9 S1 cited but absent from structure group passed'; ok += 1
    open(p, 'w').write(clean.replace('previous_scores: none', 'previous_scores: json_score_old.md'))
    # Noema r9 (3): decorated/unknown/FAILED note lines beside the honest note
    honest_note = 'instance: I1\nplayer: https://player.example/watch?sha=abc\nsha: abc\nwatched_s: 90\nresult: scored eighty clean pass\n'
    for extra in ('**score:** 1\n', '_score_: 1\n', '## stage: final100\n', '> gaps: 99\n', 'Score: 1\n',
                  'score=1\n', '[score](x): 1\n', 'verdict: REJECTED\n', 'winner: banana\n', 'approved_by: maker\n'):
        open(np_, 'w').write(honest_note + extra)
        assert check_note(p, np_, 'I1'), f'r9 note extra {extra.strip()!r} passed'; ok += 1
    open(np_, 'w').write(honest_note.replace('result: scored eighty clean pass', 'result: FAILED not landed today'))
    assert check_note(p, np_, 'I1'), 'r9 FAILED result passed'; ok += 1
    open(np_, 'w').write(honest_note)
    assert check_note(p, np_, 'I1') == [], check_note(p, np_, 'I1'); ok += 1
    # Noema r9 (4): duplicated query under any key, case/subdir previous scores, empty H file
    for label, text in [
            ('dup non-sha query', clean.replace('watch?sha=abc', 'watch?x=abc&x=evil')),
            ('dup query beside sha', clean.replace('watch?sha=abc', 'watch?sha=abc&x=1&x=2'))]:
        assert run(text.replace('previous_scores: none', 'previous_scores: json_score_old.md')), f'r9 {label} passed'; ok += 1
    open(os.path.join(d, 'JSON_SCORE_old.md'), 'w').write('old')
    assert run(clean.replace('previous_scores: none', 'previous_scores: json_score_old.md')), 'r9 case-variant previous score passed'; ok += 1
    os.remove(os.path.join(d, 'JSON_SCORE_old.md'))
    os.makedirs(os.path.join(d, 'sub'), exist_ok=True)
    open(os.path.join(d, 'sub', 'json_score_old.md'), 'w').write('old')
    assert run(clean.replace('previous_scores: none', 'previous_scores: json_score_old.md')), 'r9 subdir previous score passed'; ok += 1
    assert run(clean.replace('previous_scores: none', 'previous_scores: json_score_old.md,sub/json_score_old.md')) == []; ok += 1
    os.remove(os.path.join(d, 'sub', 'json_score_old.md'))
    open(os.path.join(d, 'HADI_FEEDBACK_2.md'), 'w').write('')
    t = head.format(70, 70, 70, 70, 'none', 70) + 'gaps: 1\n- b1 | caption arrives after word | [H:HADI_FEEDBACK_2.md] | FIX-A\n'
    assert run(t.replace('previous_scores: none', 'previous_scores: json_score_old.md')), 'r9 empty H citation passed'; ok += 1
    shutil.rmtree(d); print(f'score_check selftest PASS {ok}/{ok}')


NOTE_KEYS = {'instance', 'player', 'sha', 'watched_s', 'result', 'score', 'stage', 'gaps'}
NOTE_REQUIRED = ('instance', 'player', 'sha', 'watched_s', 'result')
RESULT_REFUSE = {'failed', 'failure', 'failing', 'rejected', 'blocked', 'error', 'not', 'never',
                 'no', 'unlanded', 'didnt', 'cannot', 'cant'}


def _note_kv(path, strict):
    """Key/value lines with markdown decoration stripped before matching, so a decorated
    contradictory line (**score:** 1, ## stage: x, > gaps: 99, Score: 1, score=1,
    [score](x): 1) cannot hide beside the honest line. Strict mode (the note) also
    enforces the exact key set: unknown keys and non-key lines refuse."""
    out, errs = {}, []
    for n, line in enumerate(open(path, encoding='utf-8'), 1):
        t = line.strip()
        if not t: continue
        t = re.sub(r'^(>+\s*)+', '', t)                 # blockquote
        t = re.sub(r'^#{1,6}\s+', '', t)                # heading
        t = re.sub(r'^[-*+]\s+', '', t)                 # list marker
        m = re.match(r'^(?:\*\*|__|_|`|\[)?([A-Za-z][A-Za-z0-9_]*)(?:\]\([^)]*\))?(?:\*\*|__|_|`)?\s*[:=]\s*(.*?)\s*$', t)
        if not m:
            if strict: errs.append(f'note line {n}: not a key line: {t[:60]!r}')
            continue
        key, val = m.group(1).lower(), m.group(2).strip().strip('*_`').strip()
        if strict and key not in NOTE_KEYS:
            errs.append(f'note line {n}: unknown key {key!r} (exact key set {sorted(NOTE_KEYS)})'); continue
        if key in out:
            errs.append(f'note duplicate {key} line (line {n})'); out[key] = None
        else: out[key] = val
    return out, errs


def check_note(score_file, note_file, instance):
    # Noema UNIT-SCORE r6/r9: note values were presence-only, then exact-lowercase-only, so
    # decorated contradictions and result: FAILED sealed beside the honest lines.
    s, _ = _note_kv(score_file, strict=False)
    n, errs = _note_kv(note_file, strict=True)
    for k in NOTE_REQUIRED:
        if k not in n: errs.append(f'note missing {k} line')
    if n.get('instance') != instance: errs.append(f"note instance {n.get('instance')!r} != {instance!r}")
    for k in ('player', 'sha', 'watched_s'):
        if n.get(k) != s.get(k): errs.append(f'note {k} {n.get(k)!r} != score file {s.get(k)!r}')
    for k in ('score', 'stage', 'gaps'):
        if k in n and n.get(k) != s.get(k):
            errs.append(f'note {k} {n.get(k)!r} contradicts score file {s.get(k)!r}')
    words = re.findall(r'[a-z0-9]+', (n.get('result') or '').lower().replace("'", ''))
    if len(set(words)) < 3:
        errs.append('note result has fewer than 3 distinct words')
    bad = sorted(set(words) & RESULT_REFUSE)
    if bad: errs.append(f'note result {n.get("result")!r} carries failure/negation {bad} (not a landed result)')
    return errs

def arg(a, n, dflt=None): return a[a.index(n) + 1] if n in a else dflt


def main(a):
    if not a or a[0] in ('-h', '--help'): print(__doc__); return 2
    if a[0] == 'selftest': selftest(); return 0
    if a[0] == 'note':
        if len(a) < 3 or '--instance' not in a: print(__doc__); return 2
        try: e = check_note(a[1], a[2], arg(a, '--instance'))
        except (OSError, ValueError) as ex: print(f'score_check: {type(ex).__name__}: {ex}'); return 2
        for x in e: print('FINDING', x)
        print('score_check note:', 'PASS' if not e else f'{len(e)} finding(s)')
        return 1 if e else 0
    need = ['--sha', '--unit', '--standards', '--catalog', '--reference', '--stage', '--runtime-s', '--player-origin', '--pdf', '--unit-dir', '--unit-id']
    if any(n not in a for n in need): print(__doc__); return 2
    try:
        e = check(a[0], arg(a, '--sha'), arg(a, '--unit'), arg(a, '--standards'), arg(a, '--catalog'), arg(a, '--reference'),
                  arg(a, '--stage'), arg(a, '--pdf'), arg(a, '--unit-dir'), arg(a, '--runtime-s'), arg(a, '--player-origin'), arg(a, '--unit-id'))
    except (OSError, ValueError) as ex:
        print(f'score_check: {type(ex).__name__}: {ex}'); return 2
    for x in e: print('FINDING', x)
    print('score_check:', 'PASS' if not e else f'{len(e)} finding(s)')
    return 1 if e else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
