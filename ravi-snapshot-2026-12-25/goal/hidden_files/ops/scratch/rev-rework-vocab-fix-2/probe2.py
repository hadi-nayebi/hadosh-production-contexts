import sys, copy
sys.path.insert(0,'.')
import focus, jobsdb
reg=jobsdb.read()
cp={'scope':'single','boundary':'b','reference':'r','known_bad':'k','live_shape':'l','enumeration':'test enumeration'}
j={'id':'PROBE-X','kind':'video','status':'scheduled','type':'Build','claim_proof':cp}
print('Build before',bool(focus.gated_ready([copy.deepcopy(j)],0,reg)))
old=jobsdb.TYPES
try:
    jobsdb.TYPES=old+('Build',); print('Build widened',bool(focus.gated_ready([copy.deepcopy(j)],0,reg)))
    jobsdb.TYPES=tuple(x for x in old if x!='review')
    print('review narrowed',bool(focus.gated_ready([dict(copy.deepcopy(j),type='review')],0,reg)))
    print('review normal would launch check after restore')
finally: jobsdb.TYPES=old
print('review restored',bool(focus.gated_ready([dict(copy.deepcopy(j),type='review')],0,reg)))
# mutants of the predicate itself, applied in-memory, must change behaviour (sanity the gate is the cause)
orig=focus._type_outside_vocabulary
focus._type_outside_vocabulary=lambda j: False
print('mutant no-gate Build launches',bool(focus.gated_ready([copy.deepcopy(j)],0,reg)))
focus._type_outside_vocabulary=lambda j: isinstance(j,dict) and 'type' in j and str(j['type']).strip().lower() not in jobsdb.TYPES
print('mutant casefold Build launches',bool(focus.gated_ready([copy.deepcopy(j)],0,reg)))
focus._type_outside_vocabulary=orig
