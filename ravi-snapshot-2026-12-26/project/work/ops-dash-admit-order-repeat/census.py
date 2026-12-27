"""Census: every live module line emitting a DO NOW admit order.

Source = ops *.py + ops/roles/*.py (tests, scratch, sync, backups named
unjudged with reason). Each emitter judged: gated on a proven session /
released queue / named ready job, or the fixed constraint_panel diag.
"""
import glob, os, re
OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
pat = re.compile(r"DO NOW[^\"]*admit|admit the (next|ready|first)")

judged = {
    "constraint_panel.py": "fixed here: waiting_hadi + no proven -> note",
    "drift_check.py": "r_constraint needs blender_waiting; r_admit needs "
                      "proven film + open render (both proven-gated)",
    "render_policy.py": "queued final only when queue released/admissible",
    "roles/render_wrangler.py": "names a ready Blender job or says none waits",
    "focus.py": "docstring quoting the old order, not an emitter",
}
source = judged_n = 0
unjudged = []
for path in sorted(glob.glob(os.path.join(OPS, "*.py"))
                   + glob.glob(os.path.join(OPS, "roles", "*.py"))):
    rel = os.path.relpath(path, OPS)
    hits = [ln.strip()[:100] for ln in open(path, errors="replace")
            if pat.search(ln)]
    if not hits:
        continue
    if os.path.basename(path).startswith(("test_", "backup_")):
        unjudged.append((rel, len(hits), "test/backup, not a live emitter"))
        continue
    source += len(hits)
    if rel in judged:
        judged_n += len(hits)
        print(f"JUDGED {rel} hits {len(hits)}: {judged[rel]}")
    else:
        unjudged.append((rel, len(hits), "live emitter not classified"))
for rel, n, why in unjudged:
    print(f"NAMED-UNJUDGED {rel} hits {n}: {why}")
named = sum(n for _, n, _ in unjudged
            if "not classified" not in _)
print(f"source {source} judged {judged_n} named_unjudged {named} "
      f"difference {source - judged_n}")
