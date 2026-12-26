import sys, json, os, tempfile
sys.path.insert(0, os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops'))
import constraint_panel as cp
H=10**5000
cases=[]
def reg(nx): return {'deliverables':{'locked_units':[{'unit':1}],'next_watchable':nx}}
def run(name, fn):
    try: print(name, '->', repr(fn())[:160])
    except Exception as e: print(name, 'RAISED', type(e).__name__, str(e)[:100])
run('at huge5000', lambda: cp.headline(reg({'what':'x','at':H})))
run('at huge400', lambda: cp.headline(reg({'what':'x','at':10**400})))
run('at neg huge5000', lambda: cp.headline(reg({'what':'x','at':-H})))
run('nx list', lambda: cp.headline(reg(['x'])))
run('nx 0', lambda: cp.headline(reg(0)))
run('nx False', lambda: cp.headline(reg(False)))
run('nx what int', lambda: cp.headline(reg({'what':5,'at':1798227000})))
run('nx at numeric str', lambda: cp.headline(reg({'what':'x','at':'1798227000'})))
run('nx at ISO', lambda: cp.headline(reg({'what':'x','at':'2026-12-25T16:15:00-05:00'})))
run('locked str', lambda: cp.headline({'deliverables':{'locked_units':'Unit 1','next_watchable':'x'}}))
run('locked dict', lambda: cp.headline({'deliverables':{'locked_units':{'unit':1},'next_watchable':'x'}}))
run('reg list', lambda: cp.headline([1,2]))
run('reg None', lambda: cp.headline(None, promises_path='/nonexistent.json'))
# promises fallback shapes
def prom(items):
    fd,p=tempfile.mkstemp(suffix='.json'); os.write(fd, json.dumps({'items':items}).encode()); os.close(fd)
    return lambda: cp.headline({'deliverables':{}}, promises_path=p)
run('promise id huge5000 bad what', prom([{'kind':'promise','watchable':True,'status':'open','id':H,'what':5,'watch_at':1798227000}]))
run('promise kind Promise', prom([{'kind':'Promise','watchable':True,'status':'open','id':'P1','what':'prev','watch_at':1798227000}]))
run('promise kind estimate watchable', prom([{'kind':'estimate','watchable':True,'status':'open','id':'P2','what':'prev','watch_at':1798227000}]))
run('promise status Open', prom([{'kind':'promise','watchable':True,'status':'Open','id':'P3','what':'prev','watch_at':1798227000}]))
run('promise watch_at 0 due ok', prom([{'kind':'promise','watchable':True,'status':'open','id':'P4','what':'prev','watch_at':0,'due':1798227000}]))
run('promise items dict', lambda: cp.headline({'deliverables':{}}, promises_path='/dev/null'))
# lines() shapes
base=dict(constraint='Blender slot',live=True,busy_pct=100,render={'done':10,'total':100},wip=1,wip_cap=6,stages=None,ready=0,daily=None,daily_age_min=None)
def lines_with(h):
    m=dict(base); m['headline']=h; return cp.lines(m)[0]
run('lines live str nx', lambda: lines_with({'locked':1,'of':14,'next':'Unit 2 preview ~4:15 PM (ESTIMATE)','problem':None}))
run('lines of huge5000', lambda: lines_with({'locked':1,'of':H,'next':None,'problem':None}))
run('lines locked -5', lambda: lines_with({'locked':-5,'of':14,'next':None,'problem':None}))
run('lines locked 99', lambda: lines_with({'locked':99,'of':14,'next':None,'problem':None}))
run('lines problem list', lambda: lines_with({'locked':1,'of':14,'next':None,'problem':['a','b']}))
run('lines nx at huge5000', lambda: lines_with({'locked':1,'of':14,'next':{'what':'x','at':H},'problem':None}))
run('lines headline str', lambda: lines_with('oops'))
run('lines nx newline what', lambda: lines_with({'locked':1,'of':14,'next':'a\nb','problem':None}))
# live register
live=json.load(open(os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops/jobs.json')))
run('live headline', lambda: cp.headline(live))
