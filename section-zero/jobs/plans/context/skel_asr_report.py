#!/usr/bin/env python3
"""Write SKEL-ASR.md/.json from skel_asr.py output. Usage: skel_asr_report.py <asr_out.json>"""
import json, sys, os
R = json.load(open(sys.argv[1]))
out = os.path.expanduser('~/workspace/section-zero/polish/plans/context/reports/SKEL-ASR')
fails = [r for r in R if r['fail']]
worst = sorted(R, key=lambda r: (-r['wer'], -len(r['missing_content'])))[:5]
json.dump(dict(run='2026-12-11 EST', source='muse/sz-next@fa19b6f skeleton voice wavs (local skel-wt)',
               model='faster-whisper small.en int8, 1 cpu thread, beam 5', n=len(R), passed=len(R) - len(fails),
               failed=len(fails), rule='fail if WER>10% or any missing/substituted content word', beats=R),
          open(out + '.json', 'w'), indent=1)
L = ['# SKEL-ASR: skeleton voice words vs. transcript (speech-to-text check)', '',
     f'Run 2026-12-11 EST, read-only. Audio: skeleton Ravi placeholder wavs at muse/sz-next@fa19b6f (local worktree skel-wt). '
     'Model: faster-whisper small.en (CTranslate2 int8, one CPU thread, beam 5), sequential. Tool: plans/context/skel_asr.py.',
     'Compare: normalised words (lower case, punctuation removed, digits→words, hyphens split, apostrophes dropped) vs. beat `written.narration`. '
     'WER = word edit distance ÷ transcript words.', '',
     f'**Result: {len(R)} beats checked, {len(R)-len(fails)} pass, {len(fails)} fail** (fail = WER >10% or any missing/substituted content word).', '',
     'Caveat: ASR can mishear an inflection (e.g. travel/traveled). A single-word substitution is a candidate, so confirm by ear before a re-take. B040 was re-taken after this audio snapshot (SKEL-FIX-B040, sz-next dacffb7); this check covers the fa19b6f take.', '',
     '## Worst five', '', '| Beat | WER | Missing / substituted | Extra |', '|---|---|---|---|']
for r in worst:
    ms = ', '.join(r['missing'] + [f"{a}→{b}" for a, b in r['substitutions']]) or '-'
    L.append(f"| {r['beat']} | {r['wer']*100:.1f}% | {ms} | {', '.join(r['extra']) or '-'} |")
L += ['', '## Failures', '']
for r in fails:
    L.append(f"- **{r['beat']}** ({r['batch']}) WER {r['wer']*100:.1f}% — content words: {', '.join(r['missing_content'])}")
    L.append(f"  - script: {r['ref']}")
    L.append(f"  - heard: {r['asr']}")
if not fails: L.append('- none')
L += ['', '## All beats', '', '| Beat | Batch | Words | WER | Result |', '|---|---|---|---|---|']
for r in R:
    L.append(f"| {r['beat']} | {r['batch']} | {r['ref_words']} | {r['wer']*100:.1f}% | {'FAIL' if r['fail'] else 'pass'} |")
open(out + '.md', 'w').write('\n'.join(L) + '\n')
print(len(R), len(fails), [r['beat'] for r in fails])
