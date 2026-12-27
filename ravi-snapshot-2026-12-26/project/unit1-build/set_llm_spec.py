"""U1-LLM-TEXT spec patch (pure Python). Run only after set_remove_llm_compare.py PASS
(run_u1_llm_session.sh does this). Moves 'B001 | LLM' from the linked set into Unit 1's local beat props
and drops 'B001 | LLM | phosphor' from the set's view-layer material params: Unit 1 builds the word and its
material locally and keys Math/Math.001 itself (FIX1 action 'Shader NodetreeAction.011': type-on f61-76,
wipe-off f736-745), exactly like 'B007 | Google'. Atomic write."""
import json, os, tempfile
P = os.path.expanduser('~/workspace/projects/section-zero-blender/unit1-build/spec/sets.json')
d = json.load(open(P))
ul = d['groups']['unit_local']
if 'B001_llm' not in ul:
    ul['B001_llm'] = {'members': ['B001 | LLM'],
                      'how': 'Unit 1 beat 1 screen word: builder-built FONT (DM Mono Regular, body LLM) parented to the '
                             'linked CRT glass, local material B001 | LLM | phosphor with its FIX1 keys '
                             '(Math 61-76 type-on, Math.001 736-745 wipe-off). Removed from the set by U1-LLM-TEXT.'}
d['material_params'].pop('B001 | LLM | phosphor', None)
d.setdefault('decisions', {})['B001 | LLM'] = ('U1-LLM-TEXT: Unit 1 beat word, not environment; left the set '
                                               '(unit1-build/LLM-TEXT-DECISION.md)')
fd, tmp = tempfile.mkstemp(dir=os.path.dirname(P))
with os.fdopen(fd, 'w') as f:
    json.dump(d, f, indent=1)
os.replace(tmp, P)
print('SETS SPEC LLM OK: unit_local B001_llm, material_params', len(d['material_params']))
