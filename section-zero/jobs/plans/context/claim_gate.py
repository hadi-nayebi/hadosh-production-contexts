#!/usr/bin/env python3
"""Claim gate (BRIEF rule 23, t-028/r-113): assert BEFORE any claim/mint.
prod==5 rev==8 refetch==0 planned gh<=4, minted rows > max existing and
absent from ctx rows + last-20 HQ bodies, canonical dup-hash prev!=this."""
import hashlib, re, sys
def canon(body):
    return hashlib.sha256(re.sub(r'this [0-9a-f]{8}','this 00000000',body).encode()).hexdigest()[:8]
def gate(prod,rev,refetch,gh_planned,minted,maxrow,existing_rows,hq_bodies,prev_body,this_body):
    errs=[]
    if prod!=5: errs.append(f"prod {prod}!=5")
    if rev!=8: errs.append(f"rev {rev}!=8")
    if refetch!=0: errs.append(f"refetch {refetch}!=0")
    if gh_planned>4: errs.append(f"gh {gh_planned}>4")
    for r in minted:
        if r<=maxrow: errs.append(f"row {r}<=maxrow {maxrow}")
        if r in existing_rows: errs.append(f"row {r} exists in ctx")
        if any(re.search(rf'\b{r}\b',b) for b in hq_bodies): errs.append(f"row {r} in last20 HQ")
    if canon(prev_body)==canon(this_body): errs.append("dup-hash prev==this")
    return errs

ID_RE=re.compile(r'^[A-Z0-9][A-Z0-9-]*$')
def id_ok(job_id): return bool(ID_RE.match(job_id or ''))
def gate_yield(runway, claimed_order, runway_cause, minted_open_counts, claimed, landed, held):
    """Rule 24 (audit 28/29): ordered row first (or flip-with-cause), mint only on a
    counted OPEN line, claimed == landed + held. n-477..n-481 skipped 6111 again."""
    errs=[]
    if runway and (not claimed_order or claimed_order[0]!=runway[0]) and not runway_cause:
        errs.append(f"runway-first: {runway[0]} not claimed first, no cause")
    for row,cnt in minted_open_counts.items():
        if cnt<=0: errs.append(f"row {row} minted on counted OPEN={cnt}")
    if claimed!=landed+held: errs.append(f"claimed {claimed}!=landed {landed}+held {held}")
    return errs

def reserved_row(next_md):
    """Row id of NOEMA_NEXT's reserved JSON slot (table row 1 when the RESERVED SLOT line is present)."""
    if 'RESERVED SLOT' not in (next_md or ''): return None
    m=re.search(r'^\| 1 \| (\d+) \|',next_md,re.M)
    return int(m.group(1)) if m else None
def gate_json_slot(next_md, claimed_order, json_writes=0):
    """NOEMA-RESERVED-SLOT (r-129, 2026-12-12 15:09): when NOEMA_NEXT lists a reserved stage_writer/JSON
    row, a cycle that does not claim it (or land json_writes>=1) is REFUSED."""
    r=reserved_row(next_md)
    if r is None or json_writes>=1: return []
    if r not in (claimed_order or []):
        return [f"json-slot: reserved JSON row {r} not claimed this cycle (json_writes={json_writes})"]
    return []
if __name__=="__main__":
    # n-469 regression: gh7/5 + remint 6974-6978 over existing must FAIL
    e=gate(5,8,0,7,[6974,6975,6976,6977,6978],6978,set(range(6974,6979)),["6974 BUILD-SHARE-1322"],"prev body","this body")
    print("n-469 gate:", "FAIL as required" if e else "PASS BUG", e)
    e2=gate(5,8,0,4,[7007,7008,7009,7010,7011],7006,set(range(6900,7007)),["no rows here"],"prev body","this body")
    print("cycle1350 gate:", "PASS" if not e2 else f"FAIL {e2}")
    # n-477 regression: prod11/rev3 gh5, runway 6111 skipped, mint on OPEN=0 must FAIL
    e3=gate(11,3,0,5,[7030],7029,set(),[],"prev","this")+gate_yield([6111,6139],[7030],"",{7031:0},14,14,0)
    print("n-477 gate:", "FAIL as required" if e3 else "PASS BUG", e3)
    e4=gate_yield([6111],[6111],"",{6111:4},13,13,0)
    print("yield-good:", "PASS" if not e4 else f"FAIL {e4}")
    print("id f-string:", "FAIL as required" if not id_ok('f"GAPCLOSE-B051-1400"') else "PASS BUG",
          "| id clean:", "PASS" if id_ok("GAPCLOSE-B051-1400") else "FAIL")
    import os
    if len(sys.argv)>1 and sys.argv[1]=="--json-slot":
        # live use: claim_gate.py --json-slot <claimed rows comma-separated> [json_writes]
        nm=open(os.path.expanduser("~/workspace/section-zero/polish/plans/hq/NOEMA_NEXT.md")).read()
        cl=[int(x) for x in sys.argv[2].split(",") if x.strip()] if len(sys.argv)>2 else []
        jw=int(sys.argv[3]) if len(sys.argv)>3 else 0
        ee=gate_json_slot(nm,cl,jw); print("json-slot gate:", "PASS" if not ee else f"REFUSED {ee}"); sys.exit(1 if ee else 0)
    nm_bad="RESERVED SLOT (row 1...)\n| # | row |\n|---|\n| 1 | 3206 | LAYER-B055-2 | B055 |\n| 2 | 7107 | GAPCLOSE-X | B052 |"
    e5=gate_json_slot(nm_bad,[7107,7108,7109,7110],0)  # planted: n-489 shape, context rows only, no JSON claim
    print("json-slot planted:", "FAIL as required" if e5 else "PASS BUG", e5)
    e6=gate_json_slot(nm_bad,[3206,7107],0)
    print("json-slot claimed:", "PASS" if not e6 else f"FAIL {e6}")
    sys.exit(0 if e and not e2 and e3 and not e4 and e5 and not e6 and e3 and not e4 and not id_ok('f"X"') else 1)
