"""Reviewer unseen plants through predicate+STALEHOLD+dashboard. Run from OPS."""
import copy, os, sys
sys.path.insert(0, os.getcwd())
import dashboard, drift_check as D, focus
NOW=1798301000.0
WAIT={"who":"hadi","since":"2026-12-26T07:33:00-05:00","delivered":["DAILY-U3-C6"]}
def reg(wait, extra_jobs=()):
    jobs=[{"id":"DAILY-U3-C6","status":"done","unit":"U3","preview_delivery":True},
          {"id":"SYS-UNRELATED","status":"done","unit":"U3"},
          {"id":"OLD-DAILY","status":"superseded","unit":"U3"}]+list(extra_jobs)+[
          {"id":"LOCK-U3","type":"ops","kind":"video","unit":"U3","status":"held","est_min":5,
           "depends_on":["DAILY-U3-C6"],"hold":"Waits on Hadi watching","waiting_on":wait}]
    return {"focus":{"unit":"U3","allowed_units":["U3","U4"]},"requests":[],"jobs":jobs}
def judge(label, wait):
    r=reg(copy.deepcopy(wait)); byid={j['id']:j for j in r['jobs']}
    pred=focus.waiting_on_hadi(r['jobs'][-1],byid,NOW)
    stale=[f['subject'] for f in D.r_stale_hold({'reg':r,'render':{},'now':NOW})]
    cnt=dashboard.register_totals(r)[1]['waiting-on-hadi']
    print(f"{label}: predicate={pred} stalehold={stale} dashboard={cnt} problems={focus.hadi_wait_problems(r['jobs'][-1],byid,NOW)}")
judge('control well-formed', WAIT)
judge('unseen who=hadi-nayebi', dict(WAIT,who='hadi-nayebi'))
judge('unseen keys Who/Since/Delivered', {"Who":"hadi","Since":WAIT['since'],"Delivered":["DAILY-U3-C6"]})
judge('unseen since Z future', dict(WAIT,since='2027-01-01T00:00:00Z'))
judge('unseen since space separator', dict(WAIT,since='2026-12-26 07:33:00-05:00'))
judge('unseen delivered unrelated done job', dict(WAIT,delivered=['SYS-UNRELATED']))
judge('unseen delivered superseded job', dict(WAIT,delivered=['OLD-DAILY']))
judge('unseen since long before delivery', dict(WAIT,since='2020-01-01T00:00:00-05:00'))
judge('unseen delivered nested list', dict(WAIT,delivered=[['DAILY-U3-C6']]))
judge('unseen waiting_on false', False)
