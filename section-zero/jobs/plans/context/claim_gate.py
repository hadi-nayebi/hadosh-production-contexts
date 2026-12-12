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
if __name__=="__main__":
    # n-469 regression: gh7/5 + remint 6974-6978 over existing must FAIL
    e=gate(5,8,0,7,[6974,6975,6976,6977,6978],6978,set(range(6974,6979)),["6974 BUILD-SHARE-1322"],"prev body","this body")
    print("n-469 gate:", "FAIL as required" if e else "PASS BUG", e)
    e2=gate(5,8,0,4,[7007,7008,7009,7010,7011],7006,set(range(6900,7007)),["no rows here"],"prev body","this body")
    print("cycle1350 gate:", "PASS" if not e2 else f"FAIL {e2}")
    sys.exit(0 if e and not e2 else 1)
