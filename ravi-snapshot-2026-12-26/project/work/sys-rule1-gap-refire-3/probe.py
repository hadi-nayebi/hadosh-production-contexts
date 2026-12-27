#!/usr/bin/env python3
"""Builder probe for SYS-RULE1-GAP-REFIRE-3, beyond the reviewer
plants: dimension/slash-unit/number-word/dotdot variants from the
live census residual (512x288, 352/chunk, 0..5) and unseen spellings
(1280x720 unicode, 1280x720px, 7.3s/frame, 9.66/h), honest printed
forms, identifier/hash non-extraction, and hostile strengthening
shapes (silent, wrong-shape, missing fields, duplicate, container
and record wrong shape, valid repair). Through jobsdb.update on a
temp register (the real consumer). FAIL = hole or crash.
Run from PROJ: python3 work/sys-rule1-gap-refire-3/probe.py
"""
import copy, json, os, sys, tempfile
OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import jobsdb
CP = dict(scope="single", boundary="in scope: probe; out of scope: rest",
          reference="live claim census residual Dec 26",
          known_bad="dimension/slash fragment binds, hostile skip",
          live_shape="1280x720 x4 claims, 0.74s/f, 352/chunk, 0..5")
REVIEW = dict(id="REV-PROBE", type="review", status="scheduled",
              reviews=["PROBE"], est_min=5, claim_proof=copy.deepcopy(CP))
HOSTILE = [dict(shape="missing input", result="refused by name: probe")]
tmp = tempfile.mkdtemp()
def logfile(name, text):
    p = os.path.join(tmp, name)
    open(p, "w").write(text)
    return p
EMPTY = logfile("empty.log", "nothing printed here\n")
def ent(claim, log=EMPTY):
    return dict(claim=claim, source="probe", basis="all rows", cwd="PROJ",
                command="python3 work/sys-rule1-gap-refire-3/probe.py",
                log=log)
def attempt(derived=None, prev_status="running", prev_record="ABSENT",
            mutate=None):
    j = dict(id="PROBE", type="build", status=prev_status, worker="probe",
             est_min=5, claim_proof=copy.deepcopy(CP),
             started_at="2026-12-26T08:00:00-05:00", kind="system")
    if prev_record != "ABSENT":
        j["code_done"] = prev_record
    fd, path = tempfile.mkstemp(suffix=".json")
    os.write(fd, json.dumps(
        {"requests": [], "jobs": [j, copy.deepcopy(REVIEW)]}).encode())
    os.close(fd)
    try:
        def fn(d):
            if mutate:
                mutate(d["jobs"][0])
            else:
                d["jobs"][0].update(
                    status="code-done",
                    code_done=dict(derived=derived,
                                   hostile=copy.deepcopy(HOSTILE)))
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
    print(("PASS " if cond else "FAIL ") + name
          + ("" if cond else f"  {msg[:200]}"))
    if not cond:
        fails.append(name)

# extractor directly: census shapes, one token each
for claim, want in [
        ("still 1280x720", ["1280x720"]),
        ("draft 512x288", ["512x288"]),
        ("still 1280×720", ["1280×720"]),
        ("still 1280x720px", ["1280x720px"]),
        ("est @0.74s/f", ["0.74s/f"]),
        ("rate 7.3s/frame", ["7.3s/frame"]),
        ("channels 352/chunk", ["352/chunk"]),
        ("rate 9.66/h", ["9.66/h"]),
        ("awaiting 0..5", ["0..5"]),
        ("frames 1..1962", ["1..1962"]),
        ("chunk 842f/28.067s", ["842f", "28.067s"]),
        ("step3/40%/samples1", ["40%"]),
        ("fraction 32/35", ["32", "35"]),
        ("range 1-842", ["1", "842"]),
        ("mult 2x", ["2x"]),
        ("frame f490 card C1", []),
        ("sha b31cc73c/e3131006", []),
        ("hash 9e23b4b5", []),
        ("chunks B0..B3", []),
        ("PASS1130 EARLY134", [])]:
    got = jobsdb._claim_numbers(claim)
    chk(f"extract {claim!r} -> {want}", got == want, f"got {got}")

# fragment logs refuse, printed forms accept
for name, claim, logtext, want in [
        ("dimension fragments", "still 512x288", "w 512 h 288\n", False),
        ("dimension printed", "still 512x288", "still 512x288\n", True),
        ("dimension unicode frag", "still 1280×720", "1280x720\n", False),
        ("dimension unicode printed", "still 1280×720",
         "still 1280×720\n", True),
        ("dimension+unit frag", "still 1280x720px", "1280x720\n", False),
        ("dimension plain, unit log", "still 1280x720",
         "1280x720px\n", False),
        ("dimension inside larger", "still 1280x720",
         "11280x720\n", False),
        ("slash-unit frag", "rate 7.3s/frame", "wall 7.3s\n", False),
        ("slash-unit printed", "rate 7.3s/frame",
         "rate 7.3s/frame\n", True),
        ("slash-unit respelled", "est 0.74s/f", "0.74s/frame\n", False),
        ("number/word frag", "channels 352/chunk", "channels 352\n",
         False),
        ("number/word printed", "channels 352/chunk",
         "channels 352/chunk\n", True),
        ("number/word rate frag", "rate 9.66/h", "rate 9.66\n", False),
        ("dotdot frag", "awaiting 0..5", "x 0 y 5\n", False),
        ("dotdot printed", "awaiting 0..5", "awaiting 0..5\n", True),
        ("compound both printed", "chunk 842f/28.067s",
         "842f 28.067s\n", True),
        ("compound one missing", "chunk 842f/28.067s", "842f\n", False)]:
    ok, msg = attempt([ent(claim, logfile("c.log", logtext))])
    chk(f"{'accept' if want else 'refuse'} {name}", ok is want,
        f"ok={ok} {msg}")

# hostile strengthening on an already-invalid record
bad_before = dict(derived=[ent("problems 490")], hostile=[])
def strengthen(mutate, prev=bad_before):
    return attempt(prev_status="code-done",
                   prev_record=copy.deepcopy(prev), mutate=mutate)
for name, entry, want in [
        ("silent-PASS hostile",
         dict(shape="missing", result="PASS silently"), False),
        ("wrong-shape hostile", "junk", False),
        ("hostile missing shape", dict(result="refused by name: x"),
         False),
        ("hostile missing result", dict(shape="missing"), False),
        ("hostile empty result",
         dict(shape="missing", result=""), False),
        ("valid hostile repair",
         dict(shape="missing", result="refused by name: probe"), True)]:
    ok, msg = strengthen(
        lambda j, e=entry: j["code_done"]["hostile"].append(
            copy.deepcopy(e)))
    chk(f"strengthening {'accept' if want else 'refuse'} {name}",
        ok is want, f"ok={ok} {msg}")
# duplicate of an existing silent hostile entry is a new entry
silent_old = dict(derived=[ent("problems 490")],
                  hostile=[dict(shape="m", result="PASS silently")])
ok, msg = strengthen(
    lambda j: j["code_done"]["hostile"].append(
        dict(shape="m", result="PASS silently")), prev=silent_old)
chk("strengthening refuse duplicate silent hostile", ok is False,
    f"ok={ok} {msg}")
# both kinds new, one bad -> refuse; both good -> accept
ok, msg = strengthen(lambda j: (
    j["code_done"]["derived"].append(
        ent("PASS 23 lines", logfile("p.log", "PASS 23 lines\n"))),
    j["code_done"]["hostile"].append("junk")))
chk("strengthening refuse bound derived + junk hostile", ok is False,
    f"ok={ok} {msg}")
ok, msg = strengthen(lambda j: (
    j["code_done"]["derived"].append(
        ent("PASS 23 lines", logfile("p.log", "PASS 23 lines\n"))),
    j["code_done"]["hostile"].append(
        dict(shape="m", result="refused by name: probe"))))
chk("strengthening accept bound derived + valid hostile", ok is True, msg)
# changed container / record wrong shape refuses by name
for name, mutate in [
        ("hostile container junk",
         lambda j: j["code_done"].update(hostile="junk")),
        ("derived container junk",
         lambda j: j["code_done"].update(derived="junk")),
        ("record becomes string",
         lambda j: j.update(code_done="junk"))]:
    ok, msg = strengthen(mutate)
    chk(f"strengthening refuse {name}", ok is False, f"ok={ok} {msg}")
# string recorded record repaired with valid entries passes;
# repaired with a silent hostile refuses
ok, msg = attempt(prev_status="code-done", prev_record="junk",
                  mutate=lambda j: j.update(code_done=dict(
                      derived=[ent("PASS 23 lines",
                                   logfile("p.log", "PASS 23 lines\n"))],
                      hostile=copy.deepcopy(HOSTILE))))
chk("strengthening accept string-record repair", ok is True, msg)
ok, msg = attempt(prev_status="code-done", prev_record="junk",
                  mutate=lambda j: j.update(code_done=dict(
                      derived=[ent("PASS 23 lines",
                                   logfile("p.log", "PASS 23 lines\n"))],
                      hostile=[dict(shape="m",
                                    result="PASS silently")])))
chk("strengthening refuse string-record silent hostile", ok is False,
    f"ok={ok} {msg}")
# valid record: silent hostile append still refuses (weakening)
good_old = dict(
    derived=[ent("PASS 23 lines", logfile("p.log", "PASS 23 lines\n"))],
    hostile=copy.deepcopy(HOSTILE))
ok, msg = strengthen(
    lambda j: j["code_done"]["hostile"].append(
        dict(shape="m", result="PASS silently")), prev=good_old)
chk("strengthening refuse silent hostile on valid record", ok is False,
    f"ok={ok} {msg}")
print(f"PROBE {'FAIL' if fails else 'PASS'} {len(fails)} failures")
sys.exit(1 if fails else 0)
