import copy, json, sys
sys.path.insert(0,'kit')
import arrow_layer as AL
arrows=json.load(open('unit3-build/spec/arrows.json')); arrows['overlap_episodes']=[]
boats=json.load(open('unit3-build/spec/boats_map.json'))
hub=json.load(open('unit3-build/spec/sets.json'))['grid']['instance']['origin']
def bad(mut,why):
    a=copy.deepcopy(arrows); mut(a)
    try: AL.plan_arrows(a,boats,hub)
    except Exception as e: print('refused (%s): %s'%(why,str(e)[:120])); return
    raise AssertionError('accepted '+why)
bad(lambda a:a['arrow_children'][0]['mpi'][0].__setitem__(0,True),'bool mpi entry')
bad(lambda a:a['arrow_children'][0].update(mpi='identity'),'string mpi')
bad(lambda a:a['arrow_children'][0].update(mpi=[[1,0,0,0]]*3),'3-row mpi')
bad(lambda a:a['arrow_children'][0].update(mpi=[[1,0.5,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]]),'sheared mpi')
bad(lambda a:a['arrow_children'][0].update(object=123),'non-string object')
bad(lambda a:a['arrow_children'][0].update(arrow=['speedboat']),'list arrow')
print('accepted (short reason x): prose quality only')
bad(lambda a:a['arrow_children'][0].update(mpi=[[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,2]]),'bad last row')
bad(lambda a:a.update(arrow_children=[None]),'null entry')
bad(lambda a:a['arrow_children'][0].update(parent='Shaft | speedboat'),'shaft not root parent')
print('PLANTS ALL PASS')
