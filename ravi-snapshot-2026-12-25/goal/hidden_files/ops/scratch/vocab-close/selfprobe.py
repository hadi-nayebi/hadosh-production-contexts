import os,sys
sys.path.insert(0,os.getcwd())
import jobsdb
# self-probe beyond reviewer: shapes validate must refuse / accept
def reg(**j):
    d={"id":"P1","status":"scheduled"}; d.update(j); return {"requests":[],"jobs":[d]}
refuse=[dict(type=b"build"),dict(type="build\x00"),dict(type="build\n"),
        dict(admission_role=b"render"),dict(admission_role="render\x00"),
        dict(type="research+build+ops"),dict(type="ops+research")]
accept=[dict(type="research+build"),dict(),dict(admission_role="film_gate",type="ops")]
for j in refuse:
    try: jobsdb.validate(reg(**j)); print("MISS accepted",j)
    except ValueError as e: print("refused",j,"->",e)
for j in accept:
    jobsdb.validate(reg(**j)); print("accepted",j)
# catalogue over the vocabulary predicate alone (register-shaped input)
import known_bad_shapes as K
base={"requests":[],"jobs":[{"id":"P1","status":"scheduled","type":"build","admission_role":"render"}]}
def check(d):
    try: jobsdb.validate(d); return True
    except Exception: return False
try:
    rep=K.assert_all_fail(check,base)
    print("catalogue: all fail",rep)
except AssertionError as e:
    print("catalogue survivors/holes:\n",str(e)[:3000])
