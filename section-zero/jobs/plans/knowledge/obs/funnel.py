#!/usr/bin/env python3
"""Learning ATOM funnel, counted from front matter (one method every run).

Learning ATOM = family ATOM and objective/body cites std.* or BREACHES.
Verified = ATOM row carrying a `## LEARNING VERDICT` or `## LEARNING VERIFY`
block (both spellings exist in old rows; counting only one undercounts).
Live is not derivable locally (needs live-branch check) -> reported as given
by caller, never invented here. Usage: funnel.py [--check]
--check exits 2 if a LEARN-VERIFY row is done but its target ATOM row has
no verdict block, OR any done Learning ATOM has no verdict block at all
(2026-12-13: 6119 done 00:23 passed the old check with no verdict — the
check only audited verify targets, never the done set itself)."""
import glob, os, re, sys
from collections import Counter

CTX = os.path.join(os.path.dirname(__file__), "..", "..", "jobs", "ctx")

def rows():
    for p in sorted(glob.glob(os.path.join(CTX, "*.md"))):
        txt = open(p, errors="ignore").read()
        if not txt.startswith("---") or txt.count("---") < 2:
            continue
        fm = txt.split("---", 2)[1]
        def g(k):
            m = re.search(rf'^{k}:\s*"?([^"\n]+)"?$', fm, re.M)
            return m.group(1).strip() if m else ""
        yield os.path.basename(p)[:-3], g("id"), g("family"), g("status"), txt

def main():
    if set(sys.argv[1:]) - {"--check"}:
        print("usage: funnel.py [--check]", file=sys.stderr)
        return 2
    c, verified, verify_targets, atom_ids = Counter(), [], {}, set()
    done_atoms = []
    learning_ids = set()
    verified_status = Counter()
    for num, rid, fam, status, txt in rows():
        if fam == "ATOM":
            atom_ids.add(num)
            if "std." in txt or "BREACHES" in txt:
                c[status] += 1; learning_ids.add(num)
                if status == 'done': done_atoms.append(num)
                # verified must use the SAME universe as the status counts:
                # counting every ATOM verdict (6140/6191 cite no std rule)
                # inflated verified past done (L-328 family, 2026-12-12 18:20).
                if re.search(r"^## LEARNING VER(DICT|IFY)\b", txt, re.M):
                    verified.append(num); verified_status[status] += 1
        m = re.match(r"LEARN-VERIFY-(\d+)", rid)
        if m and status == "done":
            verify_targets[m.group(1)] = num
    # L-328: verified spans statuses (done + blocked 6219 etc.), so ship the
    # breakdown beside the total or verified>done reads as two truths.
    vb = "+".join(f"{k} {v}" for k, v in sorted(verified_status.items()))
    print(f"pending {c['pending']} · parked {c['parked']} · done {c['done']} · blocked {c['blocked']} · "
          f"needs-target {c['needs-target']} · review-failed {c['review-failed']} · "
          f"verified {len(verified)} ({vb}) {sorted(verified, key=int)}")
    if "--check" in sys.argv:
        missing = [t for t in verify_targets if t not in verified and t in learning_ids]
        unverdicted = [n for n in done_atoms if n not in verified]
        if missing or unverdicted:
            print(f"REFUSED: LEARN-VERIFY done but no verdict block on {missing}; "
                  f"done Learning ATOMs with no verdict {unverdicted}")
            return 2
        print("check ok: every done Learning ATOM carries a verdict block")
    return 0

if __name__ == "__main__":
    sys.exit(main())
