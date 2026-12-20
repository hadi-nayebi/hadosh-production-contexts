#!/usr/bin/env python3
"""citegate.py - blocking cite check run by jobcommit.py before a commit is queued.

Why (Hadi 2026-12-12 14:06, "improve your checks so you become more effective, not less"):
the same cite defects regrew after 6+ written rules (L-176, L-182, L-199, L-232, L-265,
L-272, L-278). A written rule did not hold; this check refuses the commit instead.

Refuses a file when it contains:
  1. a real invented-prefix cite `src: src/<path>` (not inside backticks), incl.
     numbered variants `src2/<path>` and bare `src: src` (FIXR-SRCSRC-0800 row 6477:
     src2/ cites in B092.1.md slipped the src/ regex);
  2. a '✅ CLOSED by <id> (<src>)' stamp whose cited files do not exist anywhere
     we keep sources (basename lookup) - L-249;
  3. a CLOSED stamp whose only cited files are beat files (sibling-only / own file) - L-256/L-266;
  4. a pointer cite jobs/ctx/<row>.md:<line> whose cited line is blank/'---', or a
     status claim (pending/running/done/owed) citing a line without 'status:' - L-449/L-450
     (CTXREV-0313: 7 gap pointers cited owner/beat/blank lines, existence gate passed);
  5. a beat verdict file (U<n>-B<beat>[-R<k>].md) whose PASS frame citations are not
     counter-readable (vb_status.citation_gate_errors; M-VERDICT-CITATION 2026-12-20, U3 then U4
     PASSes did not count for citation format alone; legacy sections baselined there).
Hadi's dated chat words, ARC cites, CLOCK.md and timecodes are valid outside sources.

Usage: citegate.py <file>...        exit 0 clean, 5 refused (NEW defects only; legacy lines in citegate_baseline.txt)
       citegate.py --write-baseline   snapshot legacy defects (sweep them, then shrink the baseline)
       citegate.py --scan            report every context/*.md (no refusal)
"""
import os, re, sys, glob

HOME = os.path.expanduser('~')
ROOTS = [HOME + '/workspace/section-zero', HOME + '/workspace/goals/section-zero-polish-through-language-space']
SRCSRC = re.compile(r'(?<![\w/`.\-])src\d*/[A-Za-z0-9_]|(?<![\w/`.\-])src:[ \t]*src\d*(?=[ \t]+(?:cite\b|[A-Za-z0-9_.\-/]+\.md\b))')  # REV-2143: any bare src/<file> cite, incl. ', src/CLOCK.md' 2nd cites; row 6477: numbered src2/ + bare 'src: src cite …' (meta 'src:src class' exempt)
STAMP = re.compile(r'✅\s*CLOSED by\s+\S+\s*\((.*)\)')
FILETOK = re.compile(r'([A-Za-z0-9_][A-Za-z0-9_.\-/]*\.(?:md|py|json|mp4|txt|csv|js|blend|wav|mp3|png|jpg|yaml|yml|html))')
BEAT = re.compile(r'^B\d{3}(?:\.\d+)?[a-z]?\.md$')  # BEAT-IDS-2308: B094.10.md point ids
OUTSIDE_WORDS = re.compile(r'hadi-chat|ARC-|timecode|\b\d{1,3}\.\d{1,2}\s*s\b|cut\s+\d|doc[-_ ]comment', re.I)
_names = None

CACHE = HOME + '/workspace/goals/section-zero-polish-through-language-space/hidden_files/citegate/names.txt'

def names():
    global _names
    if _names is None and os.path.exists(CACHE) and os.path.getmtime(CACHE) > __import__('time').time() - 600:
        _names = set(open(CACHE).read().splitlines())
    if _names is None:
        _names = set()
        for r in ROOTS:
            for dp, dn, fn in os.walk(r):
                dn[:] = [d for d in dn if d not in ('.git', 'node_modules')]
                _names.update(fn)
        os.makedirs(os.path.dirname(CACHE), exist_ok=True)
        open(CACHE, 'w').write('\n'.join(sorted(_names)))
    return _names

_rebuilt = False
ROWCITE = re.compile(r'jobs/ctx/(\d+)\.md:(\d+)')
STATUSCLAIM = re.compile(r'\b(pending|running|done|owed|status)\b', re.I)
PLANS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def rowcite_defects(n, line):
    out = []
    for row, ln in ROWCITE.findall(line):
        p = os.path.join(PLANS, 'jobs', 'ctx', row + '.md')
        if not os.path.exists(p):
            continue
        lines = open(p, errors='replace').read().splitlines()
        cited = lines[int(ln) - 1] if 1 <= int(ln) <= len(lines) else ''
        if not cited.strip() or cited.strip() == '---':
            out.append((n, f'pointer cite {row}.md:{ln} is blank/separator', line))
        elif STATUSCLAIM.search(line) and 'status:' not in cited:
            out.append((n, f'status claim cites {row}.md:{ln} without status: ({cited.strip()[:60]})', line))
    return out

def check_text(text):
    bad = []
    for n, line in enumerate(text.splitlines(), 1):
        if SRCSRC.search(line) and 'defect' not in line.lower():
            bad.append((n, 'invented src: src/ prefix', line))
        bad.extend(rowcite_defects(n, line))
        m = STAMP.search(line)
        if not m:
            continue
        src = m.group(1)
        toks = [os.path.basename(t) for t in FILETOK.findall(src)]
        missing = [t for t in toks if t not in names()]
        global _names, _rebuilt
        if missing and not _rebuilt:  # a source written after the cache: rebuild ONCE per process (UNIT7-LOCK 2026-12-13: per-line rebuild = one full os.walk per missing cite, >10 min under load)
            _rebuilt = True
            if os.path.exists(CACHE): os.remove(CACHE)
            _names = None
            missing = [t for t in toks if t not in names()]
        if missing:
            bad.append((n, 'cited file does not exist: ' + ', '.join(missing), line))
        elif toks and all(BEAT.match(t) for t in toks) and not OUTSIDE_WORDS.search(src) \
                and all(BEAT.match(os.path.basename(t)) for t in FILETOK.findall(line)):
            bad.append((n, 'sibling/own beat file only, no outside source', line))
    return bad

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'citegate_baseline.txt')

def key(f, line):
    b = os.path.basename(f)
    try:  # BEAT-IDS-2308: renamed letter files (B094j.md -> B094.10.md) keep their legacy baseline entries
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import beatids
        if b.endswith('.md') and beatids.is_old_alias(b[:-3]): b = beatids.canon(b[:-3]) + '.md'
    except ImportError:
        pass
    return b + '\t' + line.strip()

def baseline():
    return set(open(BASE).read().splitlines()) if os.path.exists(BASE) else set()

def main(argv):
    if argv[:1] == ['--write-baseline']:
        ks = []
        for f in sorted(glob.glob(os.path.dirname(os.path.abspath(__file__)) + '/*.md')):
            for n, why, line in check_text(open(f, errors='replace').read()): ks.append(key(f, line))
        open(BASE, 'w').write('\n'.join(sorted(set(ks))) + '\n'); print('baseline', len(set(ks))); return 0
    if argv[:1] == ['--scan']:
        tot = 0
        for f in sorted(glob.glob(os.path.dirname(os.path.abspath(__file__)) + '/*.md')):
            b = check_text(open(f, errors='replace').read()); tot += len(b)
            for n, why, _ in b: print(f'{os.path.basename(f)}:{n}: {why}')
        print('total', tot); return 0
    refused, base = 0, baseline()
    for f in argv:
        if not f.endswith('.md') or not os.path.exists(f):
            continue
        if re.search(r'video_build/verdicts/U\d+-B[\d.]+(?:-R\d+)?\.md$', f.replace(os.sep, '/')):
            try:
                sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'video_build', 'tools'))
                import vb_status
                for e in vb_status.citation_gate_errors(f):
                    refused += 1
                    print(f'citegate: {e}')
            except Exception as e:  # fail closed: a gate that cannot run must not pass silently
                refused += 1
                print(f'citegate: verdict-citation gate could not run on {f}: {e!r}')
        for n, why, line in check_text(open(f, errors='replace').read()):
            # LESSONS-SPLIT 13222: sections moved verbatim LESSONS.md -> LESSONS_ARCHIVE.md
            # keep their legacy baseline entries (keyed by old basename).
            if key(f, line) in base or (os.path.basename(f) == 'LESSONS_ARCHIVE.md'
                                        and 'LESSONS.md\t' + line.strip() in base):
                continue  # legacy defect, listed for the sweep row; only NEW defects refuse
            refused += 1
            print(f'citegate: {f}:{n}: {why}\n    {line.strip()[:200]}')
    return 5 if refused else 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
