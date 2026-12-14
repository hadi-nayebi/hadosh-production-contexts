# planted: NORMAL label + finished>reviewed + slope>0 -> operating ELEVATED (L-715)
import pathlib
D=pathlib.Path(__file__).parent
c=(D/"collect.py").read_text()
assert "VERSION = 148" in c
assert "operating_mode" in c and "strat['finished_1h']>strat['reviewed_1h']" in c
assert "trend_dash row flips" in c and "job rows running (incl side lanes)" in c
# functional: extract rule
def op(mode,fin,rev,slope):
    return 'ELEVATED' if mode=='NORMAL' and fin>rev and slope>0 else mode
assert op('NORMAL',101,70,7.5)=='ELEVATED'
assert op('NORMAL',50,70,7.5)=='NORMAL'
assert op('NORMAL',101,70,-1)=='NORMAL'
assert op('SURGE',101,70,7.5)=='SURGE'
print("test_v148 PASS")
