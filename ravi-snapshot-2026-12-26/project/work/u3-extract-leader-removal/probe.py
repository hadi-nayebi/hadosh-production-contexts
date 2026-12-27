"""U3-EXTRACT-LEADER-REMOVAL probe. Run from PROJ:
python3 work/u3-extract-leader-removal/probe.py
Execs the two shipped pure functions out of extract_spec_u3.py by AST
(importing the module would re-run the whole extraction and rewrite spec/).
Known-bad: pre-fix source unconditionally wrote the galleon leader."""
import ast, json, os, sys

PROJ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SRC = open(os.path.join(PROJ, 'unit3-build/extract_spec_u3.py')).read()
PRE = open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        'extract_spec_u3.py.pre')).read()
tree = ast.parse(SRC)
ns = {}
for node in tree.body:
    if isinstance(node, ast.FunctionDef) and node.name in (
            'story_removed_names', 'partition_leader_candidates'):
        exec(compile(ast.Module([node], []), 'extract_spec_u3.py', 'exec'), ns)
assert {'story_removed_names', 'partition_leader_candidates'} <= set(ns), sorted(ns)
removed_of, partition = ns['story_removed_names'], ns['partition_leader_candidates']

CANDS = [('B035 | Copper line', 'B035 | Copper line', 'speedboat', 'items'),
         ('Leader thread | houseboat', 'Leader thread | houseboat', 'houseboat', 'items'),
         ('Leader thread | carrack', 'Leader thread | carrack', 'carrack', 'items'),
         ('Leader | galleon', 'Leader | galleon', 'galleon', 'more_items')]
fails = []
def check(name, cond):
    print(('PASS ' if cond else 'FAIL ') + name)
    if not cond: fails.append(name)

# known-bad reproduced in the pre-fix source: unconditional galleon write
check('pre-fix source unconditionally writes Leader | galleon',
      "leaders['more_items'] = [leader_record('Leader | galleon'" in PRE)
check('fixed source has no unconditional galleon write',
      "leader_record('Leader | galleon'" not in SRC)

# live declaration: galleon removed, kept leaders stay, more_items empty
live = json.load(open(os.path.join(PROJ, 'unit3-build/spec/intended-differences.json')))
removed = removed_of(live)
check('live removed_v6 carries Leader | galleon', 'Leader | galleon' in removed)
kept, skipped = partition(CANDS, removed)
check('live kept = 3 items leaders', [c[0] for c in kept] ==
      ['B035 | Copper line', 'Leader thread | houseboat', 'Leader thread | carrack'])
check('live more_items would be empty',
      [c for c in kept if c[3] == 'more_items'] == [])
check('live skipped names the galleon leader',
      [c[0] for c in skipped] == ['Leader | galleon'])
live_leaders = json.load(open(os.path.join(PROJ, 'unit3-build/spec/leaders.json')))
check('kept ids match live leaders.json items',
      [c[0] for c in kept] == [i['id'] for i in live_leaders['items']]
      and live_leaders['more_items'] == [])

# generic, not a galleon spelling: removing an items leader skips it too
kept2, skipped2 = partition(CANDS, removed_of(
    {'differences': [{'id': 'x', 'removed_v6': ['Leader thread | carrack']}]}))
check('items-bucket removal also skipped',
      [c[0] for c in skipped2] == ['Leader thread | carrack'] and len(kept2) == 3)
# must_not_draw_gen route, and line-name (not id) match
kept3, skipped3 = partition(CANDS, removed_of(
    {'differences': [{'id': 'y', 'must_not_draw_gen': ['Leader | galleon']}]}))
check('must_not_draw_gen removal skipped', [c[0] for c in skipped3] == ['Leader | galleon'])
# honest: nothing declared removed -> everything kept
kept4, skipped4 = partition(CANDS, removed_of({'differences': []}))
check('no declaration keeps all 4', len(kept4) == 4 and skipped4 == [])

# hostile declarations refuse by name, never read as nothing-removed
for name, doc in [('missing differences', {}),
                  ('differences not a list', {'differences': 'Leader | galleon'}),
                  ('entry not an object', {'differences': ['Leader | galleon']}),
                  ('removed_v6 a bare string',
                   {'differences': [{'id': 'z', 'removed_v6': 'Leader | galleon'}]}),
                  ('removed_v6 non-string member',
                   {'differences': [{'id': 'z', 'removed_v6': [None]}]}),
                  ('removed_v6 empty name',
                   {'differences': [{'id': 'z', 'removed_v6': ['']}]}),
                  ('doc not an object', ['differences'])]:
    try:
        removed_of(doc); check('hostile refused: ' + name, False)
    except SystemExit as e:
        check('hostile refused by name: ' + name, 'extract_spec_u3' in str(e))

print('FAILURES', fails if fails else 'none')
sys.exit(1 if fails else 0)
