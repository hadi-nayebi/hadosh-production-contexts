import sys,os; sys.path.insert(0,os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops'))
import jobsdb,datetime
now=datetime.datetime.now().astimezone().isoformat(timespec='seconds')
V=("right way: 0 MUST-FIX, 1 ARCHIVE. Selftest 48/48 rerun; real v3 c01 z_axis false ZAX PASS (first drawn f58); story Z f41 FAIL; GridZ f1 FAIL. "
   "Unseen plants 11/11: GridZ only f600 FAIL, kit z+ ruler f300-320 FAIL, story Z hidden f58-88 FAIL (f58-87 PASS, grace boundary), "
   "GEN kit-arrow names 'Rod/Arrowhead | B036 | Speed axis' judged as story Z (rod or head early FAIL, right timing PASS). "
   "Archive: plain v3 'Arrowhead' head unmatched (no live input). work/rev-u4-gate-zax-fix/README.md")
SSE={"claim":"gate ZAX Z sets: KIT_Z_PAT (GridZ | spindle, <grid> | z spindle, <grid> | z+/z- ruler; kit/grid_asset.py l.57/696/713) and story Z_PAT (?i)spindle|speed axis incl. arrow_layer 'Rod/Arrowhead | B036 | Speed axis'","census":{"command":"python3 work/rev-u4-gate-zax-fix/census_z.py","cwd":"PROJ","count_outside":1,"log":"work/rev-u4-gate-zax-fix/census_z.log"},"unseen_plant":{"spelling":"kit GridZ | spindle drawn only f600; story Z hidden f58-88; GEN-renamed 'Arrowhead | B036 | Speed axis' drawn alone f41","outcome":"refused_by_name","result":"refused by name: ZAX FAIL 'kit grid Z drawn while spec z_axis false on f600 (GridZ | spindle)'; 'not drawn in f58-88'; 'story Z drawn before the intro f58 on f41-57 (Arrowhead | B036 | Speed axis)' (probe_unseen.log 11/11); count_outside 1 = plain v3 'Arrowhead' head, ARCHIVE (dropped, no live input)"}}
def f(d):
    for j in d['jobs']:
        if j['id']=='REV-U4-GATE-ZAX-FIX':
            j.update(status='done',finished_at=now,method_verdict=V,spelling_shape_evidence=SSE,evidence='work/rev-u4-gate-zax-fix/README.md')
        if j['id']=='U4-GATE-ZAX-FIX':
            j.update(method_verdict=V,reviewed_by='REV-U4-GATE-ZAX-FIX')
jobsdb.update(f)
