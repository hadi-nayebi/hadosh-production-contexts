#!/usr/bin/env python3
"""Builder probe for SYS-RULE1-GAP-REFIRE-4 (re-scoped grammar
inversion), through jobsdb.update on a temp register (the real
consumer) plus extractor checks. Every maximal digit-bearing token
binds whole as printed; exemptions only the named list (hashes,
identifiers, paths) proven against the live census (census.py).
FAIL = hole, crash, or an honest/exempt form refused. Run from PROJ:
python3 work/sys-rule1-gap-refire-4/probe.py
"""
import copy, json, os, sys, tempfile
OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import jobsdb

CP = dict(scope="single", boundary="in scope: probe; out of scope: rest",
          reference="live claim census Dec 26",
          known_bad="fragment-bound counts enter",
          live_shape="fraction 32/35 in 54 live claims")
REVIEW = dict(id="REV-PROBE", type="review", status="scheduled",
              reviews=["PROBE"], est_min=5, claim_proof=copy.deepcopy(CP))
HOSTILE = [dict(shape="missing input", result="refused by name: probe")]
tmp = tempfile.mkdtemp()
def logfile(name, text):
    p = os.path.join(tmp, name); open(p, "w").write(text); return p
EMPTY = logfile("empty.log", "nothing printed here\n")
FRAG = logfile("frag.log",
    "width 1280 height 720 half 1 of 2 aspect 16 by 9 span 0 to 5s "
    "size 1280x720 counts 32 35 tail 842f 2 hour 06 min 27 "
    "gap 21.2px sign 5 rows 1479 dot 74 0.74 hex 31 version 4 3 2 "
    "date 2026 12 26 count 42 total 27 0 arrows 19 pass 1130 "
    "hyphen 42 under 42 pair 19 5 sum 63 67 n 124 objects 1376 "
    "plus 2 ordinal 3 short 123\n")
def ent(claim, log=EMPTY):
    return dict(claim=claim, source="probe", basis="all rows", cwd="PROJ",
                command="python3 work/sys-rule1-gap-refire-4/probe.py",
                log=log)
def attempt(derived=None, prev_status="running", prev_record="ABSENT",
            mutate=None):
    j = dict(id="PROBE", type="build", status=prev_status, worker="probe",
             est_min=5, claim_proof=copy.deepcopy(CP),
             started_at="2026-12-26T09:00:00-05:00", kind="system")
    if prev_record != "ABSENT":
        j["code_done"] = prev_record
    fd, path = tempfile.mkstemp(suffix=".json")
    os.write(fd, json.dumps(
        {"requests": [], "jobs": [j, copy.deepcopy(REVIEW)]}).encode())
    os.close(fd)
    try:
        def fn(dd):
            if mutate: mutate(dd["jobs"][0])
            else: dd["jobs"][0].update(status="code-done",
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
    if not cond: fails.append(name)

# extractor: bound tokens whole, exempt tokens absent, no crash
for claim, want in [
        ("half 32/35 done", ["32/35"]),
        ("still 1280X720 vol 1280x720x30 size 1280x720px",
         ["1280X720", "1280x720x30", "1280x720px"]),
        ("aspect 16:9 time 06:27 date 2026-12-26 version 4.3.2",
         ["16:9", "06:27", "2026-12-26", "4.3.2"]),
        ("gap +21.2px sign -5 rows 1_479 total 1,479 dot .74 hex 0x1F",
         ["+21.2px", "-5", "1_479", "1,479", ".74", "0x1F"]),
        ("count42 total27/0 arrows19 PASS1130 total-42 total_42",
         ["count42", "total27/0", "arrows19", "PASS1130",
          "total-42", "total_42"]),
        ("pair 19B+5C sum 63+67 n=124 objects=1376 plus 2+ ordinal 3rd",
         ["19B+5C", "63+67", "n=124", "objects=1376", "2+", "3rd"]),
        ("frame f490 card C1 gate G11 rc0 mp4 unit3 python3.11 "
         "float64 sha256", []),
        ("hash 9e23b4b5 trunc e6ecc3aa...4901 job U3-GEN-C6 LIVE-5 "
         "range c01-c06 frames f1305-1318 list C1/C2/C3 "
         "hashes b31cc73c/e3131006 path draft/u3/compare.json "
         "file u3_props.blend test test_rules_0155 look L5_look "
         "script script_sha256", []),
        ("short hex abc123 binds", ["abc123"]),
        ("no digits here", [])]:
    got = jobsdb._claim_numbers(claim)
    chk(f"extract {claim!r}", got == want, f"got {got} want {want}")
for bad in [None, 42, ["32/35"], {"claim": "32/35"}, True]:
    try:
        got = jobsdb._claim_numbers(bad)
        chk(f"extract wrong-type {type(bad).__name__} no crash",
            got == [], f"got {got}")
    except Exception as e:
        chk(f"extract wrong-type {type(bad).__name__} no crash",
            False, f"CRASH {e}")

# fragment-only logs refuse every bound shape (known-bad first)
for claim in ["still 1280X720", "vol 1280x720x30", "half 1/2 done",
              "aspect 16:9", "counts 32/35", "tail 842f/2",
              "at 06:27", "gap +21.2px", "sign -5", "rows 1_479",
              "total 1,479", "dot .74", "hex 0x1F", "version 4.3.2",
              "date 2026-12-26", "count42", "total27/0", "arrows19",
              "PASS1130", "total-42", "total_42", "pair 19B+5C",
              "sum 63+67", "n=124", "objects=1376", "plus 2+",
              "ordinal 3rd", "short abc123"]:
    ok, msg = attempt([ent(claim, FRAG)])
    chk(f"refuse fragment-bound {claim!r}", ok is False,
        f"ok={ok} {msg}")

# honest printed-whole forms pass
HONEST = logfile("honest.log",
    "still 1280X720 vol 1280x720x30 half 1/2 aspect 16:9 counts 32/35 "
    "tail 842f/2 at 06:27 gap +21.2px sign -5 rows 1_479 total 1,479 "
    "dot .74 hex 0x1F version 4.3.2 date 2026-12-26 count42 "
    "total27/0 arrows19 PASS1130 total-42 total_42 pair 19B+5C "
    "sum 63+67 n=124 objects=1376 plus 2+ ordinal 3rd short abc123\n")
ok, msg = attempt([ent(
    "still 1280X720 vol 1280x720x30 half 1/2 aspect 16:9 counts 32/35 "
    "tail 842f/2 at 06:27 gap +21.2px sign -5 rows 1_479 total 1,479 "
    "dot .74 hex 0x1F version 4.3.2 date 2026-12-26 count42 "
    "total27/0 arrows19 PASS1130 total-42 total_42 pair 19B+5C "
    "sum 63+67 n=124 objects=1376 plus 2+ ordinal 3rd short abc123",
    HONEST)])
chk("honest printed-whole forms pass", ok is True, f"ok={ok} {msg}")

# exempt names pass over an empty log (nothing to bind)
ok, msg = attempt([ent(
    "frame f490 card C1 gate G11 rc0 mp4 unit3 python3.11 float64 "
    "sha256 hash 9e23b4b5 trunc e6ecc3aa...4901 job U3-GEN-C6 "
    "LIVE-5 range c01-c06 frames f1305-1318 list C1/C2/C3 "
    "hashes b31cc73c/e3131006 path draft/u3/compare.json "
    "file u3_props.blend test test_rules_0155 look L5_look "
    "script script_sha256", EMPTY)])
chk("exempt named tokens pass empty log", ok is True, f"ok={ok} {msg}")

# log boundary: a fragment claim does not bind inside a larger token
BOUND = logfile("bound.log",
    "counts 132/35 size 1280x720 pct 40% sign +11 dot .74 "
    "comma 1,479 frac (32/35), rate 0.74s/f. gap (-24.6px) n=5 ~7\n")
for claim, want in [("counts 32", False), ("counts 35", False),
                    ("height 720", False), ("pct 40", False),
                    ("sign 11", False), ("dot 74", False),
                    ("comma 479", False), ("frac 32/35", True),
                    ("rate 0.74s/f", True), ("gap -24.6px", True),
                    ("n 5", True), ("approx 7", True)]:
    ok, msg = attempt([ent(claim, BOUND)])
    chk(f"boundary {claim!r} want {want}", ok is want,
        f"ok={ok} {msg}")

# strengthening regression: silent-PASS hostile on invalid record
INVALID = {"derived": [ent("bogus 999")],
           "hostile": copy.deepcopy(HOSTILE)}
ok, msg = attempt(prev_status="code-done",
                  prev_record=copy.deepcopy(INVALID),
                  mutate=lambda j: j["code_done"]["hostile"].append(
                      {"shape": "x", "result": "PASS"}))
chk("silent-PASS hostile on invalid record refuses", ok is False,
    f"ok={ok} {msg}")
ok, msg = attempt(prev_status="code-done",
                  prev_record=copy.deepcopy(INVALID),
                  mutate=lambda j: j["code_done"]["derived"].append(
                      ent("counts 32/35", FRAG)))
chk("unbound fraction derived on invalid record refuses", ok is False,
    f"ok={ok} {msg}")

print("PROBE", "PASS" if not fails else "FAIL", len(fails), "failures",
      fails)
sys.exit(1 if fails else 0)
