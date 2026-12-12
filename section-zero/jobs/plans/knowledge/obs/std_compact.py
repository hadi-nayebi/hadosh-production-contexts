#!/usr/bin/env python3
"""STD v2 compaction (Learning, 2026-12-12 01:15 EST; Hadi 01:11 "are you wasting usage?").

Problem: STD v1 wrote one full bullet per rule (~75/beat, ~17 KB), about 2/3 of them OK or n/a.
Every worker that loads plans/context/<BEAT>.md pays for those lines, and the BREACH lines
(the only ones that can change the film) are buried.

What this does, per plans/context/B*.md that has a `## STANDARDS` section:
  1. archives the full section verbatim to plans/knowledge/std_full/<BEAT>.md (nothing lost);
  2. rewrites the section: BREACH bullets kept verbatim, WATCH (above target but inside cap /
     informational) folded to one line, OK and n/a folded to id lists, pointer to the archive;
  3. writes plans/knowledge/BREACHES.md: one row per real BREACH (beat, rule, measured, band, src),
     the feed HQ/PLAN read to turn breaches into atomic rows.
Idempotent: a section already carrying the STD-v2 marker is only re-read for the ledger.
Usage: std_compact.py [--dry]
"""
import glob, os, re, sys, datetime
from zoneinfo import ZoneInfo

P = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # plans/
CTX = os.path.join(P, 'context')
ARCH = os.path.join(P, 'knowledge', 'std_full')
LEDGER = os.path.join(P, 'knowledge', 'BREACHES.md')
MARK = '<!-- STD-v2 compact'
DRY = '--dry' in sys.argv
SEC = re.compile(r'^## STANDARDS[ \t]*\n.*?(?=^## (?!#)|\Z)', re.M | re.S)
BUL = re.compile(r'^- \*\*(std\.[\w.]+)\*\*:\s*(.*)$')
WATCH_HINT = re.compile(r'below cap|above target|informational', re.I)


def verdict(body):
    m = re.search(r'(?:→|->)\s*\**\s*(OK|BREACH|WATCH|n/a)\b', body, re.I)
    if not m: return '?'
    v = m.group(1)
    return 'n/a' if v.lower() == 'n/a' else v.upper()


def classify(rid, body):
    v = verdict(body)
    if v == 'BREACH' and WATCH_HINT.search(body):
        return 'WATCH'
    if v == 'BREACH' and (rid.endswith('running_wpm') or rid.endswith('running_rate')):
        return 'WATCH'  # NARRATION: single-beat running wpm is informational (≥30 s window rule)
    return v


def main():
    now = datetime.datetime.now(ZoneInfo('America/New_York')).strftime('%Y-%m-%d %H:%M EST')
    os.makedirs(ARCH, exist_ok=True)
    rows, stats = [], {'files': 0, 'before': 0, 'after': 0, 'BREACH': 0, 'WATCH': 0, 'OK': 0, 'n/a': 0, '?': 0}
    for f in sorted(glob.glob(os.path.join(CTX, 'B*.md'))):
        beat = os.path.basename(f)[:-3]
        st = os.stat(f).st_mtime
        t = open(f).read()
        m = SEC.search(t)
        apath = os.path.join(ARCH, beat + '.md')
        if not m and not os.path.exists(apath):
            continue
        sec = m.group(0) if m else ''
        # source of truth: the archive once it exists (STD v2 workers write there first), else the v1 section
        compact = os.path.exists(apath) and (MARK in sec or not m or os.stat(apath).st_mtime >= os.stat(f).st_mtime)
        src_sec = ('## STANDARDS\n' + open(apath).read()) if compact else sec
        groups = {'BREACH': [], 'WATCH': [], 'OK': [], 'n/a': [], '?': []}
        other = []
        for line in src_sec.splitlines()[1:]:
            b = BUL.match(line.strip())
            if b:
                c = classify(b.group(1), b.group(2))
                groups[c].append((b.group(1), line.strip(), b.group(2)))
            elif line.strip() and not line.lstrip().startswith('#') and not line.startswith(MARK) and not line.startswith('- WATCH:') and not line.startswith('- OK:') and not line.startswith('- n/a:'):
                other.append(line)
        for c in groups:
            stats[c] += len(groups[c])
        seen = set()
        ALIAS = {'std.voice.pace': 'std.pacing.voice_pace', 'std.narration.density': 'std.pacing.density', 'std.narration.voice_pace': 'std.pacing.voice_pace', 'std.story.one_idea': 'std.attention.one_idea', 'std.legibility.cps': 'std.legibility.caption_cps', 'std.pacing.7': 'std.pacing.density', 'std.pacing.8': 'std.narration.speech_wpm'}  # L-142/L-150: one quantity, one canonical id
        for rid, _, body in groups['BREACH']:
            key = re.sub(r'\W+', '', (re.search(r'measured (.*?) vs band', body) or re.search('(.*)', body)).group(1))[:40]
            canon = ALIAS.get(rid, rid)
            if key in seen or canon in seen:
                continue  # same measurement reported under two docs (e.g. pacing.density = narration.density)
            seen.add(key); seen.add(canon)
            meas = re.search(r'measured (.*?) vs band', body)
            band = re.search(r'vs band (.*?) (?:→|->)', body)
            src = re.search(r'src: (.*?)(?: — |$)', body)
            rows.append((beat, canon, (meas.group(1) if meas else body[:80]).replace('|', '/')[:110],
                         (band.group(1) if band else '').replace('|', '/')[:60], (src.group(1) if src else '').replace('|', '/')[:70]))
        def ids(c):
            return ', '.join(r for r, _, _ in groups[c])
        out = ['## STANDARDS', '',
               f'{MARK} {now}: only BREACH lines in full; OK/n/a folded; full measurements: plans/knowledge/std_full/{beat}.md; open breaches feed plans/knowledge/BREACHES.md -->']
        out += [l for _, l, _ in groups['BREACH']]
        if groups['WATCH']:
            out.append('- WATCH (above target, inside cap / informational): ' + '; '.join(
                r + ' ' + (re.search(r'measured (.*?) vs band', b).group(1)[:40] if re.search(r'measured (.*?) vs band', b) else '')
                for r, _, b in groups['WATCH']))
        if groups['OK']:
            out.append('- OK: ' + ids('OK'))
        if groups['n/a']:
            out.append('- n/a: ' + ids('n/a'))
        if groups['?']:
            out += [l for _, l, _ in groups['?']]
        out += other
        new_sec = '\n'.join(out) + '\n\n'
        stats['files'] += 1
        stats['before'] += len(sec)
        stats['after'] += len(new_sec)
        if DRY:
            continue
        if not compact:
          with open(os.path.join(ARCH, beat + '.md'), 'w') as a:
            a.write(f'# {beat} — STD v1 full measurements (archived {now} by std_compact.py)\n\n' + sec)
        if os.stat(f).st_mtime != st:
            print('SKIP (changed during run):', beat)
            continue
        t2 = (t[:m.start()] + new_sec + t[m.end():]) if m else (t.rstrip('\n') + '\n\n' + new_sec)
        with open(f, 'w') as w:
            w.write(t2)
    if not DRY:
        with open(LEDGER, 'w') as L:
            L.write(f'# BREACHES — open standards breaches in the live film (generated {now} by plans/knowledge/obs/std_compact.py)\n\n'
                    'One row per BREACH an STD job measured. Learning turns top breaches into ATOM rows itself (Stage 1b, next free numeric row, never waits for HQ ack); a fixed breach disappears on the STD re-run. WATCH lines stay in the beat files only.\n\n'
                    '| beat | rule | measured | band | src |\n|---|---|---|---|---|\n')
            for r in rows:
                L.write('| ' + ' | '.join(r) + ' |\n')
    print(stats, 'breach rows', len(rows))


if __name__ == '__main__':
    if '-h' in sys.argv or '--help' in sys.argv:  # L-200: help must not rewrite beat files/BREACHES.md
        print(__doc__); sys.exit(0)
    main()
