import sys, os
OPS=os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
sys.path.insert(0,OPS)
import focus, throughput, drift_check
focus.STAGE_LIMITS_APPROVED=True
cur={"video_per_h":1.0,"video_done":2,"lead_med_min":None,"system_job_min":30.0,"bottleneck":"slot","awaiting_review":3}
hist=[{"video_per_h":1.0,"video_done":2,"lead_med_min":None,"system_job_min":30.0,"vs_prev":"flat_or_worse"}]
j=throughput.judge(dict(cur),[dict(hist[0])])
print('throughput verdict',j.get('verdict'))
print('throughput order:',j.get('order'))
assert 'Done when at most 1 system job runs' in j['order']
def greg(n_rev,extra=()):
    return {"focus":{"allowed_units":["U2"]},"jobs":
      [{"id":f"c{i}","unit":"U2","status":"code-done","type":"build"} for i in range(n_rev)]+
      [{"id":f"B-READY{i}","unit":"U2","status":"scheduled","type":"build","kind":"video"} for i in range(3)]+list(extra)}
for n_rev in (3,4):
  for n_sys in (0,1,2):
    reg=greg(n_rev,[{"id":f"SYS{i}","unit":"U2","status":"running","type":"ops","kind":"system"} for i in range(n_sys)])
    orders=[x["order"] for x in drift_check.r_mix({"reg":reg,"throughput":{"verdict":"cut_system","bottleneck":"slot"},"process_review":{}})]
    cut=[o for o in orders if "cut system jobs" in o]
    launch=[o for o in orders if o.startswith("DO NOW") and "launch" in o]
    print(f"awaiting={n_rev} sys_running={n_sys} cut_order={bool(cut)} launch_orders={launch}")
    assert bool(cut)==(n_sys>1)
print('PROBE2 PASS')
