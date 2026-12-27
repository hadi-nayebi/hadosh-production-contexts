"""Known-bad probe: round 3 patch after two rejected rounds.

Prints register/launch guard outcomes for the live shapes named in
SYS-REDO-THIRD-PATCH-REFUSE (SYS-RULE1-GAP-REFIRE-3, U4-STORY-ORDER-
AUDIT-3: two shortcut verdicts, then a third patch round with no
rescope/redesign decision on the entry) plus the reference shape
(round entry carrying rescope_decision). Run from OPS so redo_chain
imports the live module:
  python3 ~/workspace/projects/section-zero-blender/work/sys-redo-third-patch-refuse/probe.py
"""
import copy, os, sys
sys.path.insert(0, os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import redo_chain as R

NOTE = "Ravi rescope: stop enumerating shapes; invert the grammar, removed cause named"

def chain(n_shortcut, with_next=False, note_on_next=False, note_on_old=False):
    jobs = []
    for i in range(1, n_shortcut + 1):
        j = {"id": "X" if i == 1 else f"X-{i}", "type": "build",
             "status": "done", "method_verdict": "shortcut"}
        jobs.append(j)
    if note_on_old and jobs:
        jobs[-1]["rescope_decision"] = NOTE
    if with_next:
        nxt = {"id": f"X-{n_shortcut + 1}", "type": "build",
               "status": "scheduled"}
        if note_on_next:
            nxt["rescope_decision"] = NOTE
        jobs.append(nxt)
    return jobs

# register round 3 after 2 shortcuts, no decision on entry
before = chain(2)
after = chain(2, with_next=True)
print("register round3 after 2 shortcuts, no decision:",
      "REFUSED" if R.new_redo_problems(before, after) else "ALLOWED")
# launch pre-registered round 3
before = chain(2, with_next=True)
after = copy.deepcopy(before); after[-1]["status"] = "running"
print("launch round3 after 2 shortcuts, no decision:",
      "REFUSED" if R.launch_problems(before, after) else "ALLOWED")
# reference: decision on entry
before = chain(2)
after = chain(2, with_next=True, note_on_next=True)
print("register round3 with rescope_decision on entry:",
      "REFUSED" if R.new_redo_problems(before, after) else "ALLOWED")
# stale decision on old round only
before = chain(2, note_on_old=True)
after = chain(2, with_next=True, note_on_old=True)
print("register round3, decision only on round2 entry:",
      "REFUSED" if R.new_redo_problems(before, after) else "ALLOWED")
# round 2 after 1 shortcut (boundary inside)
before = chain(1)
after = chain(1, with_next=True)
print("register round2 after 1 shortcut, no decision:",
      "REFUSED" if R.new_redo_problems(before, after) else "ALLOWED")
print("capped chains at 2 shortcuts:", sorted(R.capped_chains(chain(2))))
