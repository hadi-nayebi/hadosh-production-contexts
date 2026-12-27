#!/usr/bin/env python3
"""Reviewer unseen-spelling census + plants for REV-SYS-RULE1-GAP-REFIRE-3,
through jobsdb.update on a temp register (the real consumer).
Census: live derived claims searched for number shapes OUTSIDE the
builder's claimed grammar. Plants: unseen shapes entering code-done,
and strengthening shapes the builder probe does not contain.
FAIL = hole or crash."""
import copy, json, os, re, sys, tempfile
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import jobsdb

d = json.load(open(os.path.join(OPS, "jobs.json")))
claims = [e.get("claim", "") for j in d["jobs"]
          if isinstance(j.get("code_done"), dict)
          for e in (j["code_done"].get("derived") or [])
          if isinstance(e, dict)]
print("live derived claims", len(claims))
shapes = {
 "capital-X dimension": r"\d+X\d+",
 "triple dimension": r"\d+[x×]\d+[x×]\d+",
 "fraction digit/digit": r"(?<![\w.])\d+/\d+(?![\w])",
 "ratio digit:digit": r"(?<![\w.])\d+:\d+(?![\w])",
 "hyphen range plain": r"(?<![\w.])\d+-\d+(?![\w])",
 "dotdot with unit": r"\d+\.\.\d+[A-Za-z%]",
 "dimension with unit": r"\d+[x×]\d+[A-Za-z%]",
 "plus-minus": r"\d+\s*\+/-\s*\d+",
 "tilde range": r"\d+~\d+",
 "slash-unit digit tail": r"\d+[A-Za-z]/\d",
}
for name, pat in shapes.items():
    hits = [re.search(pat, c).group(0) for c in claims if re.search(pat, c)]
    print(f"census {name}: {len(hits)}", hits[:5])
for s in ["still 1280X720", "vol 1280x720x30", "half 1/2 done",
          "aspect 16:9", "range 5-10 frames", "span 0..5s",
          "size 1280x720px", "rate 3/worker", "tol 0.1+/-0.02"]:
    print("extract", repr(s), "->", jobsdb._claim_numbers(s))

CP = dict(scope="single", boundary="in scope: plant; out of scope: rest",
          reference="live claim census Dec 26", known_bad="unbound numbers enter",
          live_shape="dimension/slash-unit live")
REVIEW = dict(id="REV-PROBE", type="review", status="scheduled",
              reviews=["PROBE"], est_min=5, claim_proof=copy.deepcopy(CP))
HOSTILE = [dict(shape="missing input", result="refused by name: probe")]
tmp = tempfile.mkdtemp()
def logfile(name, text):
    p = os.path.join(tmp, name); open(p, "w").write(text); return p
EMPTY = logfile("empty.log", "nothing printed here\n")
FRAG = logfile("frag.log", "width 1280 height 720 half 1 of 2 aspect 16 by 9 range 5 to 10 span 0 to 5s size 1280x720\n")
def ent(claim, log=EMPTY):
    return dict(claim=claim, source="plant", basis="all rows", cwd="PROJ",
                command="python3 work/rev-sys-rule1-gap-refire-3/plants.py", log=log)
def attempt(derived=None, prev_status="running", prev_record="ABSENT", mutate=None):
    j = dict(id="PROBE", type="build", status=prev_status, worker="probe",
             est_min=5, claim_proof=copy.deepcopy(CP),
             started_at="2026-12-26T08:00:00-05:00", kind="system")
    if prev_record != "ABSENT":
        j["code_done"] = prev_record
    fd, path = tempfile.mkstemp(suffix=".json")
    os.write(fd, json.dumps({"requests": [], "jobs": [j, copy.deepcopy(REVIEW)]}).encode())
    os.close(fd)
    try:
        def fn(dd):
            if mutate: mutate(dd["jobs"][0])
            else: dd["jobs"][0].update(status="code-done",
                code_done=dict(derived=derived, hostile=copy.deepcopy(HOSTILE)))
        jobsdb.update(fn, path=path)
        return True, ""
    except ValueError as e:
        return False, str(e)
    except Exception as e:
        return None, f"CRASH {type(e).__name__}: {e}"
    finally:
        os.unlink(path)
fails = []
def chk(name, cond, msg=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f"  {msg[:200]}"))
    if not cond: fails.append(name)

# unseen shapes over fragment/empty logs must refuse (bind whole or not at all)
for claim, log in [("still 1280X720", EMPTY), ("vol 1280x720x30", FRAG),
                   ("half 1/2 done", FRAG), ("aspect 16:9", FRAG),
                   ("span 0..5s", FRAG), ("size 1280x720px", FRAG)]:
    ok, msg = attempt([ent(claim, log)])
    chk(f"refuse unbound unseen claim {claim!r}", ok is False, f"ok={ok} {msg}")
# honest printed forms pass
HONEST = logfile("honest.log", "still 1280x720 rate 0.74s/f span 0..5 per 352/chunk\n")
ok, msg = attempt([ent("still 1280x720 rate 0.74s/f span 0..5 per 352/chunk", HONEST)])
chk("honest dimension/slash/dotdot/number-word pass", ok is True, f"ok={ok} {msg}")
# fragment of a dimension in the log must not bind the whole, and a bare
# endpoint claim must not bind inside a dimension token in the log
ok, msg = attempt([ent("height 720", HONEST)])
chk("bare 720 does not bind inside 1280x720 log token", ok is False, f"ok={ok} {msg}")

# strengthening shapes beyond builder probe, on an invalid recorded record
INVALID = {"derived": [ent("bogus 999")], "hostile": copy.deepcopy(HOSTILE)}
def add_hostile(entry):
    return lambda j: j["code_done"]["hostile"].append(entry)
def add_derived(entry):
    return lambda j: j["code_done"]["derived"].append(entry)
ok, msg = attempt(prev_status="code-done", prev_record=copy.deepcopy(INVALID),
                  mutate=add_hostile({"shape": "x", "result": "PASS"}))
chk("silent-PASS hostile on invalid record refuses", ok is False, f"ok={ok} {msg}")
ok, msg = attempt(prev_status="code-done", prev_record=copy.deepcopy(INVALID),
                  mutate=add_hostile("a string"))
chk("wrong-shape hostile on invalid record refuses", ok is False, f"ok={ok} {msg}")
ok, msg = attempt(prev_status="code-done", prev_record=copy.deepcopy(INVALID),
                  mutate=add_hostile({"shape": "new", "result": "refused by name: y"}))
chk("valid hostile repair on invalid record passes", ok is True, f"ok={ok} {msg}")
ok, msg = attempt(prev_status="code-done", prev_record=copy.deepcopy(INVALID),
                  mutate=lambda j: j["code_done"].update(hostile="nope"))
chk("hostile container to string on invalid record refuses", ok is False, f"ok={ok} {msg}")
ok, msg = attempt(prev_status="code-done", prev_record=copy.deepcopy(INVALID),
                  mutate=lambda j: j.update(code_done="nope"))
chk("record to string refuses", ok is False, f"ok={ok} {msg}")
ok, msg = attempt(prev_status="code-done", prev_record=copy.deepcopy(INVALID),
                  mutate=add_derived(ent("still 1280x720")))
chk("unbound dimension derived on invalid record refuses", ok is False, f"ok={ok} {msg}")
# duplicate of an existing hostile entry appended (not new) on invalid record
ok, msg = attempt(prev_status="code-done", prev_record=copy.deepcopy(INVALID),
                  mutate=add_hostile(copy.deepcopy(HOSTILE[0])))
print("INFO duplicate hostile append on invalid record ok=", ok, msg[:120])
# deleting an entry while adding a valid one (weakening dressed as strengthening)
def swap(j):
    j["code_done"]["hostile"] = [{"shape": "new", "result": "refused by name: y"}]
ok, msg = attempt(prev_status="code-done", prev_record=copy.deepcopy(INVALID), mutate=swap)
chk("swap-out recorded hostile entry refuses (monotonic)", ok is False, f"ok={ok} {msg}")

print("PLANTS", "PASS" if not fails else "FAIL", len(fails), "failures", fails)
sys.exit(1 if fails else 0)
