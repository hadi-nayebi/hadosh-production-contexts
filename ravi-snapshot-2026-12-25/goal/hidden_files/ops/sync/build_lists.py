#!/usr/bin/env python3
"""Build the three daily-sync file lists at sync time from the protocol rules
(sync-protocol.md), so new daily notes, run records, skills and kit files are picked
up automatically. Writes sync/self.json, sync/harness.json, sync/goals.json as
[[local, repo_path], ...] for push_sync.py.

usage: build_lists.py [--plan]     (--plan prints counts/new files and writes nothing)

Never listed: USER.md (not decided), credentials, voice notes, snapshots, dashboard PDF /
archive / latest.png, blends, media, .pyc, staging copies.
"""
import glob, json, os, re, sys

H = os.path.expanduser('~')
W = f'{H}/workspace'
G = f'{W}/goals/section-zero-blender-film'
OPS = f'{G}/hidden_files/ops'
KIT = f'{W}/projects/section-zero-blender/kit'
HERE = os.path.dirname(os.path.abspath(__file__))
TEXT = ('.py', '.md', '.json', '.jsonl', '.csv', '.yaml', '.yml', '.sh', '.txt')
SECRETISH = re.compile(r'(^|/)(\.env|credentials|.*secret.*|.*\.pem|.*\.key|id_rsa.*)$', re.I)


def files(pattern, exts=TEXT):
    out = []
    for p in sorted(glob.glob(pattern, recursive=True)):
        if not os.path.isfile(p) or '__pycache__' in p or p.endswith('.pyc'):
            continue
        if exts and not p.endswith(exts) and os.path.basename(p) != '.gitignore':
            continue
        if SECRETISH.search(p):
            continue
        out.append(p)
    return out


def rel(p, root, prefix=''):
    return prefix + os.path.relpath(p, root)


def self_list():
    pairs = [(f'{H}/{n}', n) for n in ('SOUL.md', 'IDENTITY.md', 'AGENTS.md', 'MEMORY.md')]
    pairs += [(p, rel(p, H)) for p in files(f'{H}/memory/topics/**/*.md')]
    pairs += [(p, rel(p, H)) for p in sorted(glob.glob(f'{H}/memory/*.md'))
              if re.fullmatch(r'\d{4}-\d{2}-\d{2}\.md', os.path.basename(p))]
    pairs += [(p, rel(p, W)) for p in files(f'{W}/custom-skills/**/*', ('.md', '.yaml', '.yml', '.py'))]
    return pairs


def harness_list():
    pairs = [(p, rel(p, W)) for p in files(f'{W}/custom-connectors/**/*')]
    pairs += [(p, rel(p, KIT, 'kit/')) for p in files(f'{KIT}/*')]
    return pairs


def goals_list():
    pairs = []
    for p in files(f'{OPS}/*') + files(f'{OPS}/.gitignore'):
        pairs.append((p, rel(p, OPS, 'ops/')))
    pairs += [(p, rel(p, OPS, 'ops/')) for p in files(f'{OPS}/runs/*.json')]
    pairs += [(p, rel(p, OPS, 'ops/')) for p in files(f'{OPS}/perf/*.csv')]
    pairs += [(p, rel(p, OPS, 'ops/')) for p in files(f'{OPS}/sync/*.py')]
    pairs += [(f'{G}/GOAL.md', 'GOAL.md')]
    pairs += [(p, rel(p, G)) for p in files(f'{G}/crons/**/*.md')]
    pairs += [(p, rel(p, G)) for p in files(f'{G}/hidden_files/*.md')]
    pairs += [(p, rel(p, f'{G}/files')) for p in
              sorted(glob.glob(f'{G}/files/dashboard/daily-*.png') + glob.glob(f'{G}/files/dashboard/performance-*.png'))]
    return pairs


def main():
    plan = '--plan' in sys.argv
    for name, fn in (('self', self_list), ('harness', harness_list), ('goals', goals_list)):
        pairs, seen = [], set()
        for l, r in fn():
            if os.path.exists(l) and r not in seen:
                seen.add(r); pairs.append([l, r])
        assert not any(os.path.basename(l) == 'USER.md' for l, _ in pairs)
        out = os.path.join(HERE, f'{name}.json')
        old = set()
        if os.path.exists(out):
            old = {r for _, r in json.load(open(out))}
        new = [r for _, r in pairs if r not in old]
        size = sum(os.path.getsize(l) for l, _ in pairs)
        print(f'{name}: {len(pairs)} files, {size/1e6:.2f} MB; not in current list: {len(new)}')
        for r in new[:12]:
            print('   +', r)
        if len(new) > 12:
            print(f'   … {len(new)-12} more')
        if not plan:
            json.dump(pairs, open(out, 'w'), indent=0)
    print('PLAN ONLY — nothing written' if plan else 'lists written')


main()
