#!/usr/bin/env python3
"""Skills panel for the Section Zero ops dashboard (Hadi, Dec 24, 2026 13:04):
how many running workers have skills and how many have none, every skill in use with
its last update and age, and which skills are stale against Hadi's newest standards.
Rule text lives in skills-watch.json and is drawn on the panel.

Usage (check only): python3 skills_panel.py   -> prints the metrics and orders as JSON
"""
import json, os, re, subprocess, time, datetime as dt
from zoneinfo import ZoneInfo

OPS = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.expanduser("~")
SKILLS_DIR = os.path.join(HOME, "workspace", "custom-skills")
TZ = ZoneInfo("America/New_York")


def _skill_path(p):
    p = p.strip()
    if p.startswith("~"):
        return os.path.expanduser(p)
    if p.startswith("/"):
        return p
    if p.startswith("workspace/"):
        return os.path.join(HOME, p)
    if p.startswith("custom-skills/"):
        return os.path.join(HOME, "workspace", p)
    return os.path.join(SKILLS_DIR, p if p.endswith(".md") else os.path.join(p, "SKILL.md"))


def _name(path):
    return os.path.basename(os.path.dirname(path)) if path.endswith("SKILL.md") else os.path.basename(path)


def _git_time(path):
    try:
        out = subprocess.run(["git", "-C", os.path.dirname(path), "log", "-1", "--format=%ct", "--", path],
                             capture_output=True, text=True, timeout=5)
        return int(out.stdout.strip()) if out.returncode == 0 and out.stdout.strip() else None
    except Exception:
        return None


_MON = {m: i for i, m in enumerate(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}


def _last_lesson_date(text):
    """Newest dated line in the Lessons section ('Dec 24, 2026' or '2026-12-24')."""
    i = text.lower().find("## lessons")
    sec = text[i:] if i >= 0 else ""
    best = None
    for m in re.finditer(r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) (\d{1,2}), (\d{4})", sec):
        d = dt.date(int(m.group(3)), _MON[m.group(1)], int(m.group(2)))
        best = d if best is None or d > best else best
    for m in re.finditer(r"(\d{4})-(\d{2})-(\d{2})", sec):
        d = dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        best = d if best is None or d > best else best
    return best


def _parse_local(s):
    return dt.datetime.strptime(s, "%Y-%m-%d %H:%M").replace(tzinfo=TZ).timestamp()


def load_watch():
    p = os.path.join(OPS, "skills-watch.json")
    try:
        return json.load(open(p))
    except Exception as e:
        return {"rule": [f"skills-watch.json unreadable: {e}"], "aging_hours": 24, "standards": []}


def _worker_jobs(w, jobs):
    """Every job a live worker carries: job.worker holds the worker id (one
    worker, several jobs — SLOT/K1p, A05/C4), else the worker name's first
    token(s) are job ids ("A05/C4 arrows", "B11 U6 speed drum"). Returning
    only the first match counted such workers as skill-less (Dec 24 15:46)."""
    wid = str(w.get("id", ""))[:8]
    mine = [j for j in jobs if wid and wid in str(j.get("worker") or "")]
    if mine:
        return mine
    first = str(w.get("name", "")).strip().split(" ")[0] if str(w.get("name", "")).strip() else ""
    ids = [t for t in re.split(r"[/,+]", first) if t]
    return [j for j in jobs if j.get("id") in ids]


def metrics(reg, workers, now=None):
    now = now or time.time()
    watch = load_watch()
    jobs = (reg or {}).get("jobs", [])
    aging_s = float(watch.get("aging_hours", 24)) * 3600
    # standards: watch file + any jobs.json request carrying a `carry` list
    standards = []
    for s in watch.get("standards", []):
        try:
            standards.append(dict(s, t=_parse_local(s["time"])))
        except Exception:
            pass
    for r in (reg or {}).get("requests", []):
        if r.get("carry"):
            m = re.search(r"(\d{1,2}):(\d{2})", str(r.get("source", "")))
            t = None
            if r.get("time"):
                try:
                    t = _parse_local(r["time"])
                except Exception:
                    t = None
            standards.append(dict(id=r["id"], text=r.get("text", ""), carry=r["carry"], marker=r.get("marker"), t=t))

    # 1. workers with / without skills
    live = [w for w in workers if w.get("status") == "running"]
    rows_w, with_n, without = [], 0, []
    for w in live:
        mine = _worker_jobs(w, jobs)
        # With skills = any job the worker carries lists skills that exist;
        # a missing skill file is still flagged per-job in section 2 below.
        skills = [s for j in mine for s in (j.get("skills") or [])]
        missing = [s for s in skills if not os.path.exists(_skill_path(s))]
        ok = any((j.get("skills") or []) and
                 all(os.path.exists(_skill_path(s)) for s in j["skills"]) for j in mine)
        why = "" if ok else ("no job in jobs.json" if not mine else ("no skills listed" if not skills else
                             "missing: " + ", ".join(_name(_skill_path(s)) for s in missing)))
        rows_w.append(dict(worker=w.get("name") or w.get("id"),
                           job="/".join(j["id"] for j in mine) or None, ok=ok, why=why))
        if ok:
            with_n += 1
        else:
            without.append(rows_w[-1])
    # running jobs with no live worker are counted on the requests panel; here only skill gaps
    run_jobs_noskill = [j["id"] for j in jobs if j.get("status") == "running" and not j.get("skills")]

    # 2. every skill used by an open job (running or scheduled)
    use = {}
    for j in jobs:
        if j.get("status") not in ("running", "scheduled"):
            continue
        for s in j.get("skills") or []:
            p = _skill_path(s)
            u = use.setdefault(p, dict(running=0, scheduled=0, jobs=[]))
            u[j["status"]] += 1
            u["jobs"].append(j["id"])
    skills = []
    for p, u in use.items():
        exists = os.path.exists(p)
        text = open(p, encoding="utf-8", errors="replace").read() if exists else ""
        mt = os.path.getmtime(p) if exists else None
        gt = _git_time(p) if exists else None
        last = max([x for x in (mt, gt) if x] or [0]) or None
        name = _name(p)
        stale = []
        for s in standards:
            if name not in s.get("carry", []):
                continue
            mk = s.get("marker")
            if mk:
                if not re.search(mk, text, re.I):
                    stale.append(s)
            elif s.get("t") and last and last < s["t"]:
                stale.append(s)
        age = (now - last) if last else None
        state = "missing" if not exists else ("stale" if stale else ("aging" if age and age > aging_s else "ok"))
        skills.append(dict(name=name, path=p, exists=exists, last=last, git=gt is not None, age_s=age,
                           lesson=_last_lesson_date(text).isoformat() if text and _last_lesson_date(text) else None,
                           running=u["running"], scheduled=u["scheduled"], jobs=u["jobs"],
                           stale=[dict(id=s["id"], text=s.get("text", ""), time=s.get("time")) for s in stale],
                           state=state))
    order = {"missing": 0, "stale": 1, "aging": 2, "ok": 3}
    skills.sort(key=lambda s: (order[s["state"]], -(s["running"]), -(s["age_s"] or 0)))
    return dict(live=len(live), with_skill=with_n, without=without, workers=rows_w, run_jobs_noskill=run_jobs_noskill,
                skills=skills, rule=watch.get("rule", []), aging_hours=watch.get("aging_hours", 24),
                n_stale=sum(s["state"] in ("stale", "missing") for s in skills),
                n_aging=sum(s["state"] == "aging" for s in skills))


def diag(m):
    """Directive orders (Hadi, Dec 23 14:52): DO NOW, done-when."""
    out = []
    for w in m["without"]:
        if w["job"]:
            out.append(dict(sev=3, problem=f"{w['worker']} ({w['job']}) runs without skills: {w['why']}.",
                            change=f"DO NOW: Ravi give {w['job']} its skills in jobs.json and send them to the worker, "
                                   "or create the missing skill first. Done when the Skills panel counts it with skills."))
        else:
            out.append(dict(sev=3, problem=f"{w['worker']} runs with no job in jobs.json, so no skills.",
                            change=f"DO NOW: Ravi add the job for {w['worker']} to jobs.json with its skills list. "
                                   "Done when the Skills panel counts it with skills."))
    for s in m["skills"]:
        if s["state"] == "missing":
            out.append(dict(sev=3, problem=f"Skill {s['name']} is listed by {', '.join(s['jobs'][:3])} but does not exist.",
                            change=f"DO NOW: Ravi create {s['name']}/SKILL.md before those jobs run. Done when the file exists."))
        elif s["state"] == "stale":
            st = s["stale"][-1]
            more = f" (+{len(s['stale']) - 1} more)" if len(s["stale"]) > 1 else ""
            out.append(dict(sev=3, problem=f"Skill {s['name']} misses Hadi's {st.get('time', '')[-5:]} standard: {st['text']}{more}.",
                            change=f"DO NOW: Ravi update {s['name']} with {st['text']}{more}. "
                                   "Done when the Skills panel shows it current."))
        elif s["state"] == "aging":
            out.append(dict(sev=2, problem=f"Skill {s['name']} is in use and untouched for {s['age_s'] / 3600:.0f} h.",
                            change=f"DO NOW: Ravi review {s['name']} against the newest standards and add a dated "
                                   "'Last reviewed' line. Done when its age is under 24 h."))
    return out


def _age_txt(a):
    if a is None:
        return "?"
    if a < 3600:
        return f"{a / 60:.0f} min"
    if a < 48 * 3600:
        return f"{a / 3600:.0f} h"
    return f"{a / 86400:.0f} d"


SHORT = {"section_zero_standards": "standards", "section_zero_narration_fal": "fal", "section_zero_unit_upgrade": "unit upgrade",
         "worker_build": "build", "worker_review": "review", "worker_research": "research", "worker_publish": "publish",
         "worker_ops": "ops", "blender_film_atomic_changes": "atomic changes"}


def _short_name(n):
    return SHORT.get(n, n)


def compact_lines(m):
    """Phone view: problems first (one line each, max 3), then every skill's last update on one wrapped line."""
    probs = []
    for s in m["skills"]:
        if s["state"] in ("missing", "stale"):
            need = (" needs: " + s["stale"][-1]["text"] + (f" (+{len(s['stale']) - 1})" if len(s["stale"]) > 1 else "")) if s["stale"] else " missing file"
            probs.append(("STALE" if s["state"] == "stale" else "MISSING", _short_name(s["name"]) + need))
        elif s["state"] == "aging":
            probs.append(("AGING", f"{_short_name(s['name'])} untouched {_age_txt(s['age_s'])}"))
    for w in m["without"][:2]:
        probs.insert(0, ("NO SKILL", f"{w['job'] or w['worker']}: {w['why']}"))
    ages = "Last update: " + " · ".join(f"{_short_name(s['name'])} {_age_txt(s['age_s'])}"
                                        for s in sorted(m["skills"], key=lambda s: s["age_s"] or 0))
    return probs[:3], ages


def height_in(m, max_rows, compact=False, level=0):
    """level (phone): 0 rule line + 2 age lines; 1 one age line; 2+ counts line + problems only."""
    if compact:
        probs, ages = compact_lines(m)
        if level >= 2:
            return (0.98 + 0.32 * len(probs) + 0.15 + 0.3) / 0.955
        if level == 1:
            return (1.12 + 0.32 * len(probs) + 0.30 + 0.15 + 0.3) / 0.955
        return (1.12 + 0.32 * len(probs) + 0.30 * 2 + 0.15 + 0.3) / 0.955
    n = min(len(m["skills"]), max_rows)
    hidden = len(m["skills"]) - n
    return (1.30 + 0.33 * (n + (1 if hidden else 0)) + 0.40 + 0.12 + 0.3) / 0.955


def draw(fig, cell, m, max_rows, now, h, compact=False, level=0):
    """h = dashboard helper namespace: INK, MUTED, PANEL, shrink, _fit_in, _text_width_in, FancyBboxPatch."""
    ax = fig.add_subplot(cell); ax.axis("off"); h.shrink(ax, 0.3)
    H_in = ax.get_position().height * fig.get_figheight()
    W_in = ax.get_position().width * fig.get_figwidth()
    iy = lambda inch: 1 - inch / H_in
    bad = len(m["without"]) + m["n_stale"]
    red, amber, green = "#C62828", "#B26A00", "#00664A"
    ax.add_patch(h.FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0.0,rounding_size=0.02", transform=ax.transAxes,
                                  facecolor="#FDE7E7" if bad else ("#FFF4E0" if m["n_aging"] else h.PANEL),
                                  edgecolor=red if bad else (amber if m["n_aging"] else h.MUTED), lw=2.5 if bad else 1.5))
    ax.text(0.025, iy(0.36), "Skills", fontsize=22, fontweight="bold", color=h.INK, transform=ax.transAxes, va="center")
    head = f"{m['with_skill']} of {m['live']} workers with skills · {len(m['without'])} without"
    ax.text(0.975, iy(0.36), head, fontsize=17, fontweight="bold", color=red if m["without"] else green,
            transform=ax.transAxes, va="center", ha="right")
    line = (f"{len(m['skills'])} skills in use · {m['n_stale']} stale (missing Hadi's newest standard) · "
            f"{m['n_aging']} aging (>{m['aging_hours']:.0f} h)")
    ax.text(0.025, iy(0.78), h._fit_in(line, 0.95 * W_in, 16, True), fontsize=16, fontweight="bold",
            color=red if m["n_stale"] else h.INK, transform=ax.transAxes, va="center")
    if not (compact and level >= 2):
      ax.text(0.025, iy(1.12), h._fit_in(f"Rule: stale = Hadi standard missing from skill · aging = in use, untouched "
                                        f"{m['aging_hours']:.0f} h · times = last file edit", 0.95 * W_in, 13),
            fontsize=13, color=h.MUTED, transform=ax.transAxes, va="center")
    if compact:
        probs, ages = compact_lines(m)
        y = 1.14 if level >= 2 else 1.44
        for word, txt in probs:
            col = amber if word == "AGING" else red
            ax.text(0.025, iy(y), word, fontsize=14, fontweight="bold", color="white", transform=ax.transAxes,
                    va="center", bbox=dict(boxstyle="round,pad=0.25", fc=col, ec="none"))
            ax.text(0.025 + 1.05 / W_in, iy(y), h._fit_in(txt, 0.95 * W_in - 1.1, 16, True), fontsize=16,
                    fontweight="bold", color=h.INK, transform=ax.transAxes, va="center")
            y += 0.32
        for k, ln in enumerate(h._wrap_in(ages, 0.95 * W_in, 15)[:(2, 1, 0, 0)[min(level, 3)]]):
            ax.text(0.025, iy(y + 0.30 * k), ln, fontsize=15, color=h.INK, transform=ax.transAxes, va="center")
        return
    rows = m["skills"][:max_rows]
    pill = {"missing": ("MISSING", red), "stale": ("STALE", red), "aging": ("AGING", amber), "ok": ("current", green)}
    for i, s in enumerate(rows):
        y = iy(1.52 + 0.33 * i)
        word, col = pill[s["state"]]
        ax.text(0.025, y, word, fontsize=14, fontweight="bold", color="white", transform=ax.transAxes, va="center",
                bbox=dict(boxstyle="round,pad=0.25", fc=col, ec="none"))
        when = dt.datetime.fromtimestamp(s["last"], TZ).strftime("%b %-d %-I:%M %p") if s["last"] else "—"
        right = f"{when} · {_age_txt(s['age_s'])} · ▶{s['running']} sched {s['scheduled']}"
        ax.text(0.975, y, right, fontsize=14, color=h.MUTED, transform=ax.transAxes, va="center", ha="right")
        name = s["name"].replace("section_zero_", "sz_")
        if s["state"] == "stale":
            name += " — needs: " + s["stale"][-1]["text"]
        avail = 0.95 * W_in - 1.25 - h._text_width_in(right, 14) - 0.3
        ax.text(0.025 + 1.25 / W_in, y, h._fit_in(name, max(avail, 0.5), 16, s["state"] != "ok"), fontsize=16,
                color=h.INK, fontweight="bold" if s["state"] != "ok" else "normal", transform=ax.transAxes, va="center")
    extra = []
    if len(m["skills"]) > len(rows):
        extra.append(f"+{len(m['skills']) - len(rows)} more skills (current first hidden)")
    if m["without"]:
        extra.append("without: " + ", ".join(f"{w['job'] or w['worker']} ({w['why']})" for w in m["without"][:2]))
    if extra:
        ax.text(0.025, iy(1.52 + 0.33 * len(rows)), h._fit_in(" · ".join(extra), 0.95 * W_in, 15), fontsize=15,
                color=red if m["without"] else h.MUTED, transform=ax.transAxes, va="center")


if __name__ == "__main__":
    import jobsdb
    reg = jobsdb.read(os.path.join(OPS, "jobs.json"))
    workers = json.load(open(os.path.join(OPS, "workers.json"))).get("workers", [])
    m = metrics(reg, workers)
    print(json.dumps(dict(metrics=m, orders=diag(m)), indent=1, default=str))
