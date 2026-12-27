"""OPS-DASH-ADMIT-ORDER-REPEAT probe: idle-slot admit order vs Hadi wait.

Scenarios through the real consumer (constraint_panel.metrics + diag):
 A held waiting Hadi, no proven session -> no-action note naming the wait
 B held waiting Hadi + proven session ready -> DO NOW admit still fires
 C prose/malformed waiting_on -> DO NOW admit (never silence on prose)
 D no wait, no proven session -> DO NOW admit (unchanged)
 E live register -> no DO NOW admit; note names the held wait job
 F Blender live -> no idle entry at all
"""
import copy, json, os, sys, time
OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import constraint_panel as c

NOW = time.time()
RENDER = dict(done=0, total=10, s_per_frame=None, eta=None)
DAILY = {"t": NOW - 60, "what": "joined film"}


def base_reg():
    return {"focus": {"unit": "U3", "allowed_units": ["U3", "U4"]}, "jobs": [
        {"id": "DAILY-U3-C6", "status": "done", "unit": ["U3"],
         "preview_delivery": True},
        {"id": "LOCK-U3", "status": "held", "unit": ["U3"],
         "depends_on": ["DAILY-U3-C6"],
         "waiting_on": {"who": "hadi", "since": "2026-12-26T07:33:00-05:00",
                        "delivered": ["DAILY-U3-C6"]}},
        {"id": "SYS-X", "status": "running", "kind": "system",
         "unit": ["all"]}]}


def idle_entries(reg, live=False):
    m = c.metrics(reg, [], NOW, live=live, render=RENDER, daily=DAILY)
    return [x for x in c.diag(m, working=True)
            if "Constraint idle" in x["problem"]], m


fails = []

# A: held + no proven -> no-action note
ent, m = idle_entries(base_reg())
print("A entries:", ent)
if not (len(ent) == 1 and ent[0]["sev"] == 1
        and ent[0]["change"].startswith("No action required")
        and "LOCK-U3" in ent[0]["problem"] + ent[0]["change"]
        and "DO NOW" not in ent[0]["change"]):
    fails.append("A held+no-proven must be a no-action note naming LOCK-U3")

# B: proven session ready -> DO NOW admit
reg = base_reg()
reg["jobs"].append({"id": "RENDER-U3", "status": "scheduled",
                    "type": "render", "render_kind": "draft",
                    "unit": ["U3"], "depends_on": []})
ent, m = idle_entries(reg)
print("B entries:", ent, "admit:", m.get("admit"))
if not (len(ent) == 1 and ent[0]["sev"] == 3
        and ent[0]["change"].startswith("DO NOW: Ravi admit")):
    fails.append("B proven session must still order DO NOW admit")

# B2: waiting_blender_admission session -> DO NOW admit
reg = base_reg()
reg["jobs"].append({"id": "U3-GEN", "status": "waiting_blender_admission",
                    "unit": ["U3"], "depends_on": []})
ent, m = idle_entries(reg)
print("B2 entries:", ent)
if not (len(ent) == 1 and ent[0]["change"].startswith("DO NOW: Ravi admit")):
    fails.append("B2 waiting-admission session must order DO NOW admit")

# C: prose waiting_on -> DO NOW admit (fail closed)
for label, wo in [("prose", "hadi"), ("malformed", {"who": "hadi"}),
                  ("future", {"who": "hadi",
                              "since": "2999-01-01T00:00:00-05:00",
                              "delivered": ["DAILY-U3-C6"]}),
                  ("ghost-delivered", {"who": "hadi",
                                       "since": "2026-12-26T07:33:00-05:00",
                                       "delivered": ["NOPE"]})]:
    reg = base_reg()
    reg["jobs"][1]["waiting_on"] = wo
    ent, m = idle_entries(reg)
    print(f"C {label} entries:", ent)
    if not (len(ent) == 1 and ent[0]["change"].startswith("DO NOW: Ravi admit")):
        fails.append(f"C {label} waiting_on must not silence the order")

# D: no wait at all -> DO NOW admit (unchanged)
reg = base_reg()
del reg["jobs"][1]["waiting_on"]
ent, m = idle_entries(reg)
print("D entries:", ent)
if not (len(ent) == 1 and ent[0]["sev"] == 3
        and ent[0]["change"].startswith("DO NOW: Ravi admit")):
    fails.append("D no wait must keep the DO NOW admit order")

# E: live register
reg = json.load(open(os.path.join(OPS, "jobs.json")))
ent, m = idle_entries(reg)
print("E live entries:", ent, "admit:", m.get("admit"))
if any(x["change"].startswith("DO NOW: Ravi admit") for x in ent):
    fails.append("E live register still orders DO NOW admit")

# F: Blender live -> silent
ent, m = idle_entries(base_reg(), live=True)
print("F entries:", ent)
if ent:
    fails.append("F live Blender must have no idle entry")

# G: hostile reg shapes never raise, never silence
for label, reg in [("none", None), ("list", []), ("jobs-str", {"jobs": "x"}),
                   ("job-list", {"jobs": [[]]}),
                   ("waiting-list", {"focus": {"unit": "U3"}, "jobs": [
                       {"id": "LOCK-U3", "status": "held",
                        "waiting_on": []}]})]:
    try:
        ent, m = idle_entries(copy.deepcopy(reg))
        print(f"G {label} entries:", ent)
        if any(x["change"].startswith("No action required") for x in ent):
            fails.append(f"G {label} hostile shape silenced the order")
    except Exception as e:
        fails.append(f"G {label} raised {type(e).__name__}: {e}")

print("PROBE", "FAIL " + "; ".join(fails) if fails else "PASS")
sys.exit(1 if fails else 0)
