import copy, os, sys
ROOT=os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, ROOT+'/kit'); sys.path.insert(0, ROOT+'/kit/test_look_census.py'.rsplit('/',1)[0])
import importlib.util
spec=importlib.util.spec_from_file_location('t', ROOT+'/kit/test_look_census.py')
# don't exec test (runs); copy helpers by reading judge signature instead
import look_census as LC
OWNER,NODE='Map | canoe | head honey W4b','Body'
PROP='look|%s|%s|0|%d'
def colour_tree():
    nodes={NODE:dict(idname='ShaderNodeBsdfDiffuse',custom1=0,attr_name=None,attr_type=None),
           'Look colour | Body|0':dict(idname='ShaderNodeCombineColor',custom1=0,attr_name=None,attr_type=None)}
    inputs={(NODE,0):dict(name='Color',idname='NodeSocketColor',default=[.2,.2,.16,1.],**{'from':('Look colour | Body|0',0)})}
    for idx in range(3):
        prop=PROP%(OWNER,NODE,idx)
        nodes['Look add | '+prop]=dict(idname='ShaderNodeMath',custom1=0,attr_name=None,attr_type=None)
        nodes['Look attr | '+prop]=dict(idname='ShaderNodeAttribute',custom1=0,attr_name=prop,attr_type=3)
        inputs[('Look colour | Body|0',idx)]=dict(name='RGB'[idx],idname='NodeSocketFloatFactor',default=0.,**{'from':('Look add | '+prop,0)})
        inputs[('Look add | '+prop,0)]=dict(name='Value',idname='NodeSocketFloat',default=0.,**{'from':('Look attr | '+prop,0)})
        inputs[('Look add | '+prop,1)]=dict(name='Value',idname='NodeSocketFloat',default=.2,**{'from':None})
    return dict(library=None,nodes=nodes,inputs=inputs)
def group(): return {i:dict(owner=OWNER,prop=PROP%(OWNER,NODE,i),index=i) for i in range(3)}
def judge(tree,grp=None):
    return LC.judge_group(OWNER,NODE,0,grp or group(),{'lib.blend':{OWNER:[tree]}})
fails=[]
def t(name,cond,extra=''):
    print(('PASS ' if cond else 'FAIL ')+name, extra if not cond else '')
    if not cond: fails.append(name)
t('honest passes', judge(colour_tree())==[], judge(colour_tree()))
# plants beyond builder set
tr=colour_tree(); tr['inputs'][('Look add | '+PROP%(OWNER,NODE,0),1)]['default']=float('inf')
t('inf rest named', any('finite' in p for p in judge(tr)), judge(tr))
tr=colour_tree(); tr['nodes']['Look attr | '+PROP%(OWNER,NODE,1)]['attr_name']=PROP%(OWNER,NODE,2)
t('component prop swap named', judge(tr)!=[], judge(tr))
tr=colour_tree(); del tr['inputs'][('Look colour | Body|0',2)]
t('missing combine input named, no crash', judge(tr)!=[], judge(tr))
for name,params in [('params dict',{}),('prop unhashable',[dict(owner=OWNER,node=NODE,input=0,prop=['x'],index=0)]),
                    ('index bool',[dict(owner=OWNER,node=NODE,input=0,prop=PROP%(OWNER,NODE,0),index=True)]),
                    ('owner list',[dict(owner=[OWNER],node=NODE,input=0,prop=PROP%(OWNER,NODE,0),index=0)]),
                    ('input str',[dict(owner=OWNER,node=NODE,input='0',prop=PROP%(OWNER,NODE,0),index=0)])]:
    try:
        r=LC.look_groups(params); t(name+' refused by name', False, repr(r)[:120])
    except Exception as e:
        t(name+' refused by name', 'look census' in str(e) or isinstance(e,(ValueError,TypeError)), type(e).__name__+': '+str(e)[:100])
print('FAILURES', fails or 'none')
