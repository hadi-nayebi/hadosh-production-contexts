"""Ravi's writer: renders type files from authored specs onto TEMPLATE.md layout."""
import re, sys, json, math, os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def bucket(m):
    for b in (5,10,20,30,60):
        if m<=b: return b
    raise SystemExit(f"estimate {m} > 60: split first")
INST='''instance_id: ""
type_version: ""
lifecycle: ""
held_on: ""
objective: ""
source: []
scope: {video: "", unit: "", segment: "", scene: "", beat: ""}
target_files: []
target_paths: []
may_create_paths: []
depends_on_instances: []
parent_instance: ""
redo_of: ""
deadline: ""
claimed_by: ""
claimed_at: ""
maker_run: ""
held_since: ""
held_minutes: 0
done_at: ""
own_minutes: ""
attempts: 0'''
def q(v): return json.dumps(v, ensure_ascii=False)
def render(s):
    b=bucket(s['est'])
    for k in ('flow','comp','deliv','std'):
        assert s.get(k), f"{s['id']}: missing {k}"
    for d in s['deliv']:
        assert d.get('check'), f"{s['id']}: deliverable without a proof command"
    fm=[f"type_id: {s['id']}",f"title: {q(s['title'])}",f"group: {s['group']}",f"subgroup: {s['sub']}",
        f"version: {s.get('version',1)}"]+([f"style_examples: {str(s['style_examples']).lower()}  # C164/D32: inj_style approved+contrast+bad examples at pickup, style_sha pinned at claim"] if 'style_examples' in s else [])+["status: draft-for-review"]+([f"graduated_version: {s['graduated_version']}",f"graduated_at: {q(s['graduated_at'])}"] if s.get('graduated_version') else [])+[f"kind: {s.get('kind','atomic')}",f"children: {q(s.get('children',[]))}",
        f"owner: {s.get('owner','lane')}"]+([f"role: {s['role']}"] if s.get('role') else [])+\
       [f"default_lane: {s.get('lane','builder')}",f"side_chats: {q(s.get('chats',[s.get('lane','builder')]))}",
        f"filter_tags: {q(s['tags'])}",f"ready_when: {q(s['ready'])}",
        f"pick_when: {q('lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope')}",
        f"do_not_pick_when: {q(s['nopick'])}",f"inputs: {q(s['inputs'])}",f"output: {q(s['output'])}",
        f"estimated_minutes: {s['est']}",f"size_bucket: {b}",f"kill_at_minutes: {2*b}",
        f"reviewer: {q(s.get('reviewer','non-maker'))}",f"review_method: {q(s['review'])}",
        f"film_or_system: {s.get('fs','film')}",f"skills_to_load: {q(s.get('skills',[]))}",f"standards_groups: {q(s.get('std',[]))}",
        f"instance_fill: {q(s['fill'])}",
        f"info_flow: {q(s['flow'])}",f"compartment: {s['comp']}"+(f"\nab_role: {s['ab_role']}" if s.get('ab_role') else "")+(f"\nab_existing: {s['ab_existing']}" if s.get('ab_existing') else ""),  # ab_role: Hadi 2026-12-15 21:07, every type declares its A/B role
        f"deliverables: {q(s['deliv'])}",
        f"hadi_verdict: {str(s.get('hadi',False)).lower()}",f"git_schema: {q(s.get('git',{}))}  # overrides only; TEMPLATE + groups/<group>.md default",
        f"written_by: {s.get('written_by','Ravi')}","reviewed_by: \"\"","# ----- instance fields (empty in the type) -----",INST]+[f"{k}: \"\"" for k in s.get('extra_inst',[])]
    body=[f"# {s['id']} — {s['title']}","","## 1. Start",s['start'],"",
      "If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.","",
      "## 2. Context gathering (before any change)"]+[f"{i}. {c}" for i,c in enumerate(s['context'],1)]+["",
      "## 3. Steps (stamp each step's start time in the job file)",
      f"1. {s.get('claim_step','Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.')}"]+\
      [f"{i}. {t}" for i,t in enumerate(s['steps'],2)]+\
      [f"{len(s['steps'])+2}. Seal (1 min): {s.get('seal','final commit with the stamp → readback at remote head → one-line note to the lead inbox')}.","",
      "## 4. Done-check (deterministic, against this instance's front matter)",
      (f"- {s['done_scope']}" if s.get('done_scope') else "- Commit touches exactly `target_files` (asset files, job file, inbox note); asset job: no JSON file is written, so no `target_paths` apply." if s.get('nojson') else
       "- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`"+(" plus `may_create_paths`." if s.get('create') else "; no key added or removed."))]+\
      [f"- {d}" for d in s['done']]+["",
      "## 5. Report + git stamp",f"Subject: `<instance_id> {s['stamp']}`",
      f"Trailers: `Job-Type: {s['id']}@v{s.get('version',1)}` · `Lifecycle: {s.get('lifecycle_trailer','SUBMITTED')}` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`",
      ]+([f"Report line: {s['report']}"] if s.get('report') else [])+["",
      "## 6. Failure",
      "- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.",
      f"- Kill at {2*b} min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.",
      "- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input)."]+[f"- {f}" for f in s.get('fail',[])]
    return "---\n"+"\n".join(fm)+"\n---\n\n"+"\n".join(body)+"\n"
if __name__=="__main__":
    specs=json.load(open(sys.argv[1]))
    for s in specs:
        d=os.path.join(ROOT,s['group']); os.makedirs(d,exist_ok=True)
        out=os.path.join(d,s['id']+".md")
        if os.path.exists(out):  # refuses to overwrite a newer file from a stale spec (2026-12-15 08:20 near-miss)
            ov=re.search(r"^version:\s*(\d+)",open(out).read(),re.M)
            if ov and int(ov.group(1))>int(s.get('version',1)):
                sys.exit(f"REFUSED {out}: file v{ov.group(1)} newer than spec v{s.get('version',1)}; edit the spec first")
        open(out,"w").write(render(s)); print(s['group']+"/"+s['id']+".md")
