import json, os, shutil, sys, tempfile
ROOT=os.path.abspath('.'); sys.path.insert(0,'kit')
import dryrun_build as DR
fails=[]
for label,mut,needle in [
 ('library true',lambda d:d.__setitem__('library',True),'sets.library must'),
 ('rigged string',lambda d:d['groups'].__setitem__('rigged_assets','x'),'rigged_assets missing'),
 ('rigged list',lambda d:d['groups'].__setitem__('rigged_assets',[]),'rigged_assets missing'),
 ('movers list',lambda d:d['groups'].__setitem__('rigid_movers',[]),'rigid_movers missing')]:
    tmp=tempfile.mkdtemp(dir='work/kit-sets-optional-2'); dst=os.path.join(tmp,'spec')
    shutil.copytree('unit2-build/spec',dst,ignore=shutil.ignore_patterns('*.lock'))
    p=os.path.join(dst,'sets.json'); d=json.load(open(p)); mut(d); json.dump(d,open(p,'w'))
    try:
        DR.run_spec(dst); print('FAIL',label,'no refusal'); fails.append(label)
    except ValueError as e:
        ok=needle in str(e); print(('PASS ' if ok else 'FAIL ')+label, str(e)[:120])
        if not ok: fails.append(label)
    except Exception as e:
        print('FAIL',label,type(e).__name__,e); fails.append(label)
    shutil.rmtree(tmp,ignore_errors=True)
print('FAILS',fails); sys.exit(1 if fails else 0)
