import sys, types
sys.path.insert(0,'kit')
import dryrun_build as D
# build_unit imports bpy at module level? check via dryrun's fake injection route:
# use ensure logic copy-free: import through dryrun's loader if available
try:
    bu = D._import_builder(D.make_bpy())
except Exception as e:
    print('loader', type(e).__name__, e); raise
group={i:{'prop':'look|M|Body|0|%d'%i} for i in range(3)}
# honest prepared
m=D.FakeMaterial('M'); D._prepared_look_setup(m,{('Body',0):group})
out=bu.ensure_look_input(m,'Body',0,group)
assert sorted(out)==[0,1,2] and all(out[i][0].endswith('|%d'%i) for i in range(3)), out
print('honest prepared PASS', out)
# known-bad: bare fake socket (scalar Attribute) must FAIL by name
m2=D.FakeMaterial('M')
try:
    bu.ensure_look_input(m2,'Body',0,group); print('KNOWN-BAD SURVIVED'); sys.exit(1)
except AssertionError as e:
    assert 'one scalar' in str(e), e; print('known-bad scalar FAILs by name:', e)
# known-bad: wrong prop in prepared setup must FAIL
m3=D.FakeMaterial('M'); bad={i:{'prop':'look|M|Body|0|%d'%((i+1)%3)} for i in range(3)}
D._prepared_look_setup(m3,{('Body',0):bad})
try:
    bu.ensure_look_input(m3,'Body',0,group); print('KNOWN-BAD2 SURVIVED'); sys.exit(1)
except AssertionError as e:
    print('known-bad wrong-prop FAILs by name:', e)
print('ALL PASS')
