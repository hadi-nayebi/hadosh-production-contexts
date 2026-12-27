"""Census every TODO_DUMP marker in unit3-build/spec and its named owner.

Source universe: every string value in every spec/*.json (catalogue-allow.json
excluded by name: it is the known-bad catalogue, its TODO mentions are prose
about markers, not markers). A marker is a string starting TODO_DUMP.
Owner sources judged: marker text 'owner <ID>', TODO-FILL.tsv third column.
Register status read from jobs.json. Prints counts a README may quote.
"""
import hashlib, json, os, re, sys

PROJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SPEC = os.path.join(PROJ, 'unit3-build', 'spec')
OPS = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
OWNER_RE = re.compile(r'\bowner\s+([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*)\b')

def markers(o, path, fname):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from markers(v, path + '.' + k, fname)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from markers(v, '%s[%d]' % (path, i), fname)
    elif isinstance(o, str) and o.startswith('TODO_DUMP'):
        yield fname + path, o

def main():
    reg = {j['id']: j for j in json.load(open(os.path.join(OPS, 'jobs.json')))['jobs']}
    manifest = {}
    for line in open(os.path.join(SPEC, 'TODO-FILL.tsv')):
        if not line.strip():
            continue
        parts = line.rstrip('\n').split('\t')
        manifest[parts[0]] = parts[2] if len(parts) > 2 else None
    rows, judged, unjudged = [], 0, []
    for fn in sorted(os.listdir(SPEC)):
        if not fn.endswith('.json') or fn == 'catalogue-allow.json':
            continue
        for path, val in markers(json.load(open(os.path.join(SPEC, fn))), '', fn):
            m = OWNER_RE.search(val)
            owner = (m.group(1) if m else None) or manifest.get(path)
            if owner:
                judged += 1
                st = reg.get(owner, {}).get('status', 'ABSENT')
                rows.append((path, owner, st))
            else:
                unjudged.append((path, val[10:]))
                rows.append((path, 'none', 'no owner declared'))
    for path, owner, st in rows:
        print('marker %s owner %s status %s' % (path, owner, st))
    dead = [r for r in rows if r[2] in ('done', 'superseded', 'ABSENT')]
    print('source_count %d' % len(rows))
    print('judged_count %d' % judged)
    print('named_unjudged_count %d' % len(unjudged))
    print('difference %d' % (len(rows) - judged - len(unjudged)))
    print('dead_owner_count %d' % len(dead))
    print('hardcoded_refusal_owner U3-SPEC-FILL status %s' % reg.get('U3-SPEC-FILL', {}).get('status'))
    print('live_owner LOCK-U3 status %s' % reg.get('LOCK-U3', {}).get('status'))
    arrows = json.load(open(os.path.join(SPEC, 'arrows.json')))
    eps = arrows.get('overlap_episodes')
    print('overlap_episodes_is_todo %s' % (isinstance(eps, str) and eps.startswith('TODO_DUMP')))
    static = [e['id'] for e in arrows['map_arrows']['items']
              if isinstance(e.get('overlap'), dict) and e['overlap'].get('timing') == 'static']
    print('static_overlap_arrows %d %s' % (len(static), ','.join(static)))
    print('arrows_json_sha256 %s' % hashlib.sha256(open(os.path.join(SPEC, 'arrows.json'), 'rb').read()).hexdigest())
    return 0

if __name__ == '__main__':
    sys.exit(main())
