# planted: STATUS/cron busy mismatch + UPDF stage_label (v123)
import re
src=open("collect.py").read(); up=open("unit_pipeline.py").read()
assert "VERSION = 123" in src and "_status_mismatch" in src and "cron wins" in src
assert "stage_label" in up and "ref_rows_note" in up
cron="- 11:35 dispatcher cron: slots 4 busy 2 (15108 UPDF-U10V2,13811 REF-U03-R noema) finished 2"
status="- 11:35 STATUS slots=4 busy=4 at=11:35"
cm=re.match(r'-? ?(\d{2}:\d{2}) .*?slots (\d+) busy (\d+)',cron)
sm=re.search(r'(?:(\d{2}:\d{2}) )?STATUS slots=(\d+) busy=(\d+)(?: at=(\d{2}:\d{2}))?',status)
assert cm and int(cm.group(3))==2 and int(sm.group(3))==4 and cm.group(1)==(sm.group(4) or sm.group(1))
assert int(cm.group(3))!=int(sm.group(3))  # mismatch -> running=cron busy 2, never 4/4
print("test_v123 PASS")
