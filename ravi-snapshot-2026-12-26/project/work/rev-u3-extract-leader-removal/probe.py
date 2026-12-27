import ast, json, sys
src = open('unit3-build/extract_spec_u3.py').read()
tree = ast.parse(src)
ns = {}
for node in tree.body:
    if isinstance(node, ast.FunctionDef) and node.name in (
            'story_removed_names', 'partition_leader_candidates'):
        exec(compile(ast.Module([node], []), 'x', 'exec'), ns)
srn, plc = ns['story_removed_names'], ns['partition_leader_candidates']
CANDS = [('B035 | Copper line','B035 | Copper line','speedboat','items'),
         ('Leader thread | houseboat','Leader thread | houseboat','houseboat','items'),
         ('Leader thread | carrack','Leader thread | carrack','carrack','items'),
         ('Leader | galleon','Leader | galleon','galleon','more_items')]
fails = []
def check(name, cond):
    print(('PASS ' if cond else 'FAIL ') + name)
    if not cond: fails.append(name)
def refuses(name, doc):
    try:
        srn(doc); check(name, False)
    except SystemExit as e:
        check(name + ' [' + str(e)[:60] + ']', 'extract_spec_u3' in str(e))
    except Exception as e:
        check(name + ' wrong exc ' + type(e).__name__, False)

# unhashable / wrong-type shapes must refuse by name, never crash or pass silently
refuses('removed_v6 unhashable list member', {'differences':[{'id':'x','removed_v6':[['Leader | galleon']]}]})
refuses('removed_v6 unhashable dict member', {'differences':[{'id':'x','removed_v6':[{'a':1}]}]})
refuses('removed_v6 is a dict', {'differences':[{'id':'x','removed_v6':{'Leader | galleon':1}}]})
refuses('removed_v6 None', {'differences':[{'id':'x','removed_v6':None}]})
refuses('removed_v6 bool member', {'differences':[{'id':'x','removed_v6':[True]}]})
refuses('must_not_draw_gen bare string', {'differences':[{'id':'x','must_not_draw_gen':'GridZ | spindle'}]})
refuses('differences is a dict', {'differences':{'a':1}})
refuses('entry is a list', {'differences':[['removed_v6']]})
refuses('doc is a list', [{'differences':[]}])
refuses('doc None', None)
# honest shapes
check('empty differences -> nothing removed, all 4 kept',
      plc(CANDS, srn({'differences':[]}))[0] == CANDS)
check('entry without removal keys -> nothing removed',
      srn({'differences':[{'id':'x'}]}) == set())
# removal by v6 line name only (id differs)
c = [('my id','Leader | galleon','galleon','more_items')]
k,s = plc(c, {'Leader | galleon'})
check('line-name-only match skipped', k == [] and s == c)
# removal of an items-bucket leader + all four
k,s = plc(CANDS, {'Leader thread | carrack'})
check('items carrack removed, 3 kept', [x[0] for x in k] == [CANDS[0][0],CANDS[1][0],CANDS[3][0]])
k,s = plc(CANDS, {x[0] for x in CANDS})
check('all four removed -> none kept', k == [] and len(s) == 4)
# live declaration end-to-end
live = json.load(open('unit3-build/spec/intended-differences.json'))
k,s = plc(CANDS, srn(live))
check('live: kept 3 items, skipped galleon',
      [x[0] for x in k] == ['B035 | Copper line','Leader thread | houseboat','Leader thread | carrack']
      and [x[0] for x in s] == ['Leader | galleon'])
check('live: GridZ spindle in removed set (must_not_draw_gen read)',
      'GridZ | spindle' in srn(live))
print('FAILURES', fails if fails else 'none')
sys.exit(1 if fails else 0)
