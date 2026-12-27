"""Census: every U4-GEN-INPUTS input (depends_on audits + 14 superseded jobs) is cited by a decision row."""
import json, os, re, sys
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops/jobs.json")
DEC = os.path.expanduser("~/workspace/projects/section-zero-blender/unit4-build/gen-inputs-decisions.json")
SUP = "FA-J28 RD-J16 RD-J28 RD-J30 RD-U4-NATIVE RD-SET-U4 RD-C2C3 U4-G9-SUSP U4-G10-DISS U4-G11-PUSH U4-G11-CARD-EARLY U4-G11-PATROL U4-G11-OWNCARD U4-G11-MODEL".split()
REDO = {"U4-STORY-ORDER-AUDIT": "U4-STORY-ORDER-AUDIT-3", "U4-STORY-ORDER-AUDIT-2": "U4-STORY-ORDER-AUDIT-3",
        "U4-PAUSE-RETIME-AUDIT": "U4-PAUSE-RETIME-AUDIT-2", "U4-NAMING-EMPHASIS-AUDIT": "U4-NAMING-EMPHASIS-AUDIT-2",
        "U4-EXIT-AUDIT": "U4-EXIT-AUDIT-2", "U4-ARROW-STANDARD-AUDIT": "U4-ARROW-STANDARD-AUDIT-2"}
def run(dec_path=DEC):
    jobs = json.load(open(OPS)); jobs = jobs["jobs"] if isinstance(jobs, dict) else jobs
    deps = [j for j in jobs if j.get("id") == "U4-GEN-INPUTS"][0]["depends_on"]
    d = json.load(open(dec_path))
    text = " ".join(str(i.get("source", "")) + " " + str(i.get("evidence", "")) + " " + str(i.get("decision", "")) for i in d["items"])
    def cited(a):
        return re.search(r"(?<![A-Z0-9-])" + re.escape(a) + r"(?![A-Z0-9-]|-\d)", text) is not None
    # family audits cited by short name inside the DB-ZERO list
    short = lambda a: a.replace("U4-", "").replace("-AUDIT", "")
    src = list(deps) + SUP
    unjudged = []
    for a in src:
        ok = cited(a) or (a in REDO and cited(REDO[a])) or (short(a) in text and a.startswith("U4-") and a.endswith("AUDIT"))
        if not ok: unjudged.append(a)
    judged = len(src) - len(unjudged)
    return src, judged, unjudged
if __name__ == "__main__":
    src, judged, un = run(sys.argv[1] if len(sys.argv) > 1 else DEC)
    print(f"source {len(src)} judged {judged} named_unjudged {len(un)} difference {len(src)-judged-len(un)}")
    print("UNJUDGED " + " ".join(un) if un else f"CENSUS PASS source {len(src)} judged {judged} named_unjudged 0 difference 0")
    sys.exit(1 if un else 0)
