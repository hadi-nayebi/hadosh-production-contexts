#!/usr/bin/env python3
"""Beat-file front matter (HQ order hq-20261211-1524 rule 4, Hadi 15:19).
Adds/refreshes a YAML block at the top of every plans/context/B*.md:
  beat, collection, plan_ready, passes_done, gaps_open, sources_read, updated
so scripts can show how each beat grows. Values are COMPUTED from the beat file body:
  plan_ready   = yes only if the body's own `plan_ready:` line says yes
  passes_done  = distinct pass ids cited (`pass: X` / `pass X`) in the body
  gaps_open    = ⚠ rows + GAPS bullets not marked closed/resolved
  sources_read = rows of the SOURCES READ table
Never touches the body. Skips files modified in the last 60 s (a worker may be writing).
--json prints per-beat values instead of writing."""
import glob, os, re, sys, json, time, datetime
from zoneinfo import ZoneInfo
D = os.path.expanduser('~/workspace/section-zero/polish/plans/context/')

def body_of(t):
    m = re.match(r'^---\n.*?\n---\n', t, re.S)
    return t[m.end():] if m else t

def section(b, name):
    m = re.search(rf'^## {name}[^\n]*\n(.*?)(?=^## |\Z)', b, re.S | re.M)
    return m.group(1) if m else ''

def compute(path):
    t = open(path).read(); b = body_of(t)
    beat = os.path.basename(path)[:-3]
    n = int(re.match(r'B(\d+)', beat).group(1)); lo = (n - 1) // 5 * 5 + 1
    pr = re.search(r'^plan_ready:\s*(\S+)', b, re.M)
    passes = set(re.findall(r'pass(?:es)?:?\s+((?:CTX|CPT|CLK|STYLE|HAND|REVIEW|CLOSE|G\d?|FIX|N-|SRCMAP)[A-Za-z0-9>_-]*)', b))
    gaps = section(b, 'GAPS')
    gap_b = [l for l in gaps.splitlines() if l.strip().startswith(('-', '*')) and not re.search(r'closed|resolved|✅', l, re.I)]
    warn = len(re.findall(r'⚠', section(b, 'EVENTS')))
    src = section(b, 'SOURCES READ')
    src_rows = [l for l in src.splitlines() if l.startswith('|') and not re.match(r'^\|\s*-', l) and not re.search(r'^\|\s*(source|kind)\b', l, re.I)]
    return {'beat': beat, 'collection': f'b{lo:03d}-{lo + 4:03d}',
            'plan_ready': 'yes' if pr and pr.group(1).lower().startswith('yes') else 'no',
            'passes_done': len(passes), 'gaps_open': len(gap_b) + warn, 'sources_read': len(src_rows)}, t, b

def main():
    out = []
    now = datetime.datetime.now(ZoneInfo('America/New_York')).strftime('%Y-%m-%d %H:%M')
    for p in sorted(glob.glob(D + 'B[0-9]*.md')):
        if '-ALT-' in p: continue  # alternate beats keep their own fork front matter
        v, t, b = compute(p); out.append(v)
        if '--json' in sys.argv: continue
        if time.time() - os.path.getmtime(p) < 60: continue
        fm = '---\n' + '\n'.join(f'{k}: {x}' for k, x in v.items()) + f'\nupdated: "{now}"\n---\n'
        tmp = p + '.fmtmp'; open(tmp, 'w').write(fm + b); os.replace(tmp, p)
    if '--json' in sys.argv: print(json.dumps(out, indent=0))
    else:
        print(f'{len(out)} beat files · plan_ready yes {sum(v["plan_ready"] == "yes" for v in out)} · '
              f'median passes {sorted(v["passes_done"] for v in out)[len(out) // 2]} · gaps_open total {sum(v["gaps_open"] for v in out)}')

if __name__ == '__main__':
    main()
