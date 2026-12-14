# v158 planted: adoption ack/shift, duplicate history, delivered-before-opened
import pathlib, re
D=pathlib.Path(__file__).parent; c=(D/"collect.py").read_text()
assert "VERSION = 158" in c
assert "('strategy-adoption','ack')" in c
assert "shift target wins" in c and "delivered_before_opened" in c
# planted parse: shift target, not source
clause="ADOPT shift ELEVATED->NORMAL + capacity"
mm=re.search(r'ADOPT[^;]*?\b(?:SURGE|ELEVATED|NORMAL)\s*(?:->|→)\s*(SURGE|ELEVATED|NORMAL)\b',clause)
assert mm and mm.group(1)=="NORMAL", mm
modes=[{'t':'11:58','backlog':8},{'t':'11:58','backlog':8},{'t':'12:17','backlog':0}]
modes=[m for i,m in enumerate(modes) if i==len(modes)-1 or modes[i+1].get('t')!=m.get('t')]
assert len(modes)==2
print("test_v158 PASS")
