#!/usr/bin/env python3
"""beatids.py — one place for Section Zero beat ids (Hadi 2026-12-12 23:08 EST, plans/context/BEAT_IDS.md).

  B035      original beat (numbers never change)
  B035.1    NEW beat inserted after B035 (point numbers; .10 sorts after .9)
  B019a     a VERSION (A/B alternate) of B019 — letters are versions, not beats
  B009s1    sentence part of a beat (not a beat, not a version)
Old letter ids of inserted beats (B094j …) are ALIASES: canon('B094j') == 'B094.10'.

API: ID_RX, ID_FULL_RX, aliases(), canon(id), sort_key(id), parse(id), is_old_alias(id)
Self-test: python3 plans/context/beatids.py --test
"""
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
BEAT_IDS_MD = os.path.join(HERE, 'BEAT_IDS.md')

# B094.10 / B094.10a / B019a / B035 ; never matches inside B0941 etc.
ID_RX = re.compile(r'(?<![A-Za-z0-9])B\d{3}(?:\.\d+)?[a-z]?(?![0-9])')
ID_FULL_RX = re.compile(r'^B(\d{3})(?:\.(\d+))?([a-z]?)$')
_PARSE_RX = re.compile(r'^B(\d{3})(?:\.(\d+))?([a-z]?)(?:\(?s(\d)\)?)?$')

_AL = None


def aliases():
    """old letter id -> new point id, read from BEAT_IDS.md table."""
    global _AL
    if _AL is None:
        _AL = {}
        try:
            for ln in open(BEAT_IDS_MD, encoding='utf-8'):
                m = re.match(r'^\|\s*(B\d{3}(?:\.\d+)?[a-z])\s*\|\s*(B\d{3}\.\d+)\s*\|', ln)   # B094j and draft B101.0a / B103.0a (UNIT12-14-LOCK)
                if m:
                    _AL[m.group(1)] = m.group(2)
        except FileNotFoundError:
            pass
    return _AL


def is_old_alias(bid):
    return bid in aliases()


def canon(bid):
    """Resolve an old alias (B094j) to its new id (B094.10); other ids unchanged. Keeps a trailing s1/s2."""
    if not bid:
        return bid
    m = re.match(r'^(B\d{3}(?:\.\d+)?[a-z]?)(\(?s\d\)?)?$', bid)
    if not m:
        return bid
    core, part = m.group(1), m.group(2) or ''
    return aliases().get(core, core) + part


def parse(bid):
    """-> (number, point, letter, part) after alias resolution; None if not a beat id."""
    m = _PARSE_RX.match(canon(bid) or '')
    if not m:
        return None
    return int(m.group(1)), int(m.group(2) or 0), m.group(3) or '', int(m.group(4) or 0)


def sort_key(bid):
    """Numeric order: B094 < B094.1 < … < B094.9 < B094.10 < B095; versions after their beat."""
    b = os.path.basename(bid)
    if b.endswith('.md') or b.endswith('.json'):
        b = b.rsplit('.', 1)[0]
    p = parse(b)
    if p is None:
        return (10 ** 6, 0, '', 0, b)
    return p + (b,)


def _test():
    fails = []
    def eq(a, b, what):
        if a != b:
            fails.append(f'{what}: {a!r} != {b!r}')
    eq(canon('B101.0a'), 'B101.1', 'draft point-letter alias B101.0a (Unit 12 lock)')
    eq(canon('B103.0b'), 'B103.2', 'draft point-letter alias B103.0b (Unit 13 lock)')
    eq(canon('B101.2'), 'B101.2', 'real point id unchanged')
    names = ['B094.10.md', 'B094.9.md', 'B094.md', 'B095.md', 'B094.1.md', 'B093.md']
    eq(sorted(names, key=sort_key), ['B093.md', 'B094.md', 'B094.1.md', 'B094.9.md', 'B094.10.md', 'B095.md'], 'sort')
    eq(canon('B094j'), 'B094.10', 'alias B094j')            # planted old cite resolves
    eq(canon('B035a'), 'B035.1', 'alias B035a')
    eq(canon('B019a'), 'B019a', 'version letter kept')       # B019a is NOT an alias: a version
    eq(canon('B036s1'), 'B036s1', 'sentence part kept')
    eq(ID_RX.findall('see B094.10, B094j and B036s2 / B0941'), ['B094.10', 'B094j', 'B036'], 'ID_RX')
    eq(parse('B094j'), (94, 10, '', 0), 'parse alias')
    eq(len(aliases()), 31, 'alias rows (28 letter ids + B101.0a, B103.0a, B103.0b draft ids, UNIT12-14-LOCK)')
    print('FAIL ' + '; '.join(fails) if fails else 'PASS beatids (sort .10 after .9, B094j->B094.10, versions/parts kept, 28 aliases)')
    return 1 if fails else 0


if __name__ == '__main__':
    import sys
    raise SystemExit(_test() if '--test' in sys.argv else 0)
