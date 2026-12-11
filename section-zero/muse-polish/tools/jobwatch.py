#!/usr/bin/env python3
"""jobwatch.py — the orchestrator's watchdog (P031, DISPATCH §3). Run every turn:
    python3 ~/workspace/section-zero/polish/tools/jobwatch.py [--json]
For every job marked `running` in plans/JOBS.md it shows: elapsed (this JOB only, from its own start), the reference
time, render-slot wait/hold attributed to the job, and how long since its last TIMINGS row. Flags:
    OVER   elapsed > 2 × reference          SILENT  no TIMINGS row (or start) for > 10 min
    SLOT   job waited > 60 s for a render slot (it is queueing, not working)
Reference = median duration of DONE jobs of the same category in JOBS.md when n ≥ 3 (job-level, apples to apples);
else the category median in tldr/STATS.md when n ≥ 3 and longer than 5 min; else Hadi's 20-minute target.
Also lists render-slot holders, the FIFO render queue per lane (queue position per job, P044), and any non-job process using > 30 % CPU for > 10 min (the stuck-shell case of 00:30).
Exit code 1 when anything is flagged, so a caller can't miss it."""
import datetime as dt, json, re, statistics, subprocess, sys, pathlib
P = pathlib.Path.home() / 'workspace/section-zero/polish'
NY = dt.timezone(dt.timedelta(hours=-5))   # EST (Dec); the logs are written in America/New_York
now = dt.datetime.now(NY).replace(tzinfo=None)

def hms(s):
    s = int(s); return f'{s // 3600}h{s % 3600 // 60:02d}m' if s >= 3600 else f'{s // 60}:{s % 60:02d}'
def took_s(t):
    t = t.strip()
    m = re.fullmatch(r'(?:(\d+)h)?(\d+)m', t) or None
    if m: return int(m[1] or 0) * 3600 + int(m[2]) * 60
    parts = [int(x) for x in t.split(':')] if re.fullmatch(r'\d+(:\d+){1,2}', t) else None
    if not parts: return None
    while len(parts) < 3: parts.insert(0, 0)
    return parts[0] * 3600 + parts[1] * 60 + parts[2]

# ---- jobs
rows = []
for ln in (P / 'plans/JOBS.md').read_text().splitlines():
    c = [x.strip() for x in ln.strip().strip('|').split('|')]
    if len(c) >= 10 and re.fullmatch(r'J\d{4}', c[0]): rows.append(c)
done_by_cat = {}
for c in rows:
    if c[9].startswith('done') and (t := took_s(c[8])): done_by_cat.setdefault(c[2], []).append(t)
stats = {}
sp = P / 'tldr/STATS.md'
if sp.exists():
    for ln in sp.read_text().splitlines():
        m = re.match(r'\|\s*([A-Z][\w-]*)[^|]*\|\s*(\d+)\s*\|\s*([\dhm:]+)\s*\|', ln)
        if m and (t := took_s(m[3])): stats[m[1]] = (int(m[2]), t)
def reference(cat):
    d = done_by_cat.get(cat, [])
    if len(d) >= 3: return statistics.median(d), f'job median n={len(d)}'
    if cat in stats and stats[cat][0] >= 3 and stats[cat][1] >= 300: return stats[cat][1], f'STATS n={stats[cat][0]}'
    return 1200, '20-min target'

# ---- render slot log: attribute waits/holds by job id appearing in the command (paths like plans/jobs/J0033-...)
slot = []
rl = P / 'plans/render_slot.log'
if rl.exists():
    for ln in rl.read_text().splitlines():
        c = [x.strip() for x in ln.split('|')]
        if len(c) >= 8 and re.match(r'\d{4}-', c[0]):
            slot.append({'t': c[0], 'lane': c[1], 'wait': int(c[3]), 'hold': int(c[4]), 'cmd': '|'.join(c[7:])})
# ---- TIMINGS last row per job / agent
last = {}
for ln in (P / 'TIMINGS.md').read_text().splitlines():
    m = re.match(r'\|\s*(\d\d)-(\d\d) (\d\d:\d\d:\d\d)[–-](\d\d:\d\d:\d\d)\s*\|(.*)', ln)
    if not m: continue
    end = dt.datetime.strptime(f'{now.year}-{m[1]}-{m[2]} {m[4]}', '%Y-%m-%d %H:%M:%S')
    for key in set(re.findall(r'J\d{4}|\b[0-9a-f]{8}\b', m[5])):
        if key not in last or end > last[key]: last[key] = end

out, flagged = [], False
for c in rows:
    if c[9] != 'running': continue
    jid, cat, agent, desc = c[0], c[2], c[4], c[5]
    try: start = dt.datetime.strptime(c[6], '%Y-%m-%d %H:%M:%S')
    except ValueError: start = None
    el = (now - start).total_seconds() if start else None
    ref, src = reference(cat)
    w = sum(s['wait'] for s in slot if jid in s['cmd']); h = sum(s['hold'] for s in slot if jid in s['cmd'])
    lr = max([x for x in (last.get(jid), last.get(agent), start) if x], default=None)
    quiet = (now - lr).total_seconds() if lr else None
    flags = []
    if el is not None and el > 2 * ref: flags.append('OVER')
    if quiet is not None and quiet > 600: flags.append('SILENT')
    if w > 60: flags.append('SLOT')
    if el is None: flags.append('NO-START')
    flagged |= bool(flags)
    out.append({'job': jid, 'cat': cat, 'agent': agent, 'what': desc[:70], 'elapsed_s': el, 'ref_s': ref, 'ref_src': src,
                'slot_wait_s': w, 'slot_hold_s': h, 'quiet_s': quiet, 'flags': flags})

# ---- FIFO render queue (P044): live tickets per lane, in serving order; attribute queue position to jobs
queue = {}
for lane in ('fast', 'heavy'):
    qd = P / 'plans/render_queue' / lane; tk = []
    if qd.is_dir():
        for t in sorted(x for x in qd.iterdir() if re.match(r'^\d{8}\.\d+$', x.name)):
            try:
                pid = t.name.split('.')[1]; head, cmd = (t.read_text().split('\n', 1) + [''])[:2]
                st = head.split()[1] if len(head.split()) > 1 else ''
                sp = pathlib.Path(f'/proc/{pid}/stat'); alive = sp.exists() and sp.read_text().split()[21] == st
            except Exception: continue
            if alive: tk.append({'ticket': int(t.name.split('.')[0]), 'pid': int(pid), 'since': ' '.join(head.split()[2:4]), 'cmd': cmd.strip()})
    queue[lane] = tk
for j in out:
    pos = [f'{lane}#{i + 1}' for lane, tk in queue.items() for i, t in enumerate(tk) if j['job'] in t['cmd']]
    j['queue_pos'] = pos
    if pos: j['what'] = f'[queued {",".join(pos)}] ' + j['what']

holders = {}
for name in ('render.lock', 'render.fast.lock'):
    f = P / 'plans' / (name + '.owner')
    holders[name] = f.read_text().strip() if f.exists() else ''
hogs = []
try:
    ps = subprocess.run(['ps', '-eo', 'pid,etimes,pcpu,args', '--sort=-pcpu'], capture_output=True, text=True).stdout.splitlines()[1:15]
    for ln in ps:
        pid, et, cpu, args = ln.split(None, 3)
        if float(cpu) > 30 and int(et) > 600 and not re.search(r'blender|chrome|review\.py|capture2|ffmpeg|hatch', args):
            hogs.append(f'{pid} {cpu}% {hms(int(et))} {args[:90]}'); flagged = True
except Exception as e: hogs.append(f'ps failed: {e}')

if '--json' in sys.argv:
    print(json.dumps({'now': f'{now:%Y-%m-%d %H:%M:%S}', 'jobs': out, 'slot_holders': holders, 'render_queue': queue, 'cpu_hogs': hogs}, indent=1))
else:
    print(f'jobwatch {now:%Y-%m-%d %H:%M:%S} EST — {len(out)} running')
    print(f'{"job":6} {"cat":7} {"elapsed":>8} {"ref":>7} {"slot wait":>9} {"quiet":>7}  flags  what')
    for j in out:
        f = lambda s: hms(s) if s is not None else '❔'
        print(f'{j["job"]:6} {j["cat"]:7} {f(j["elapsed_s"]):>8} {f(j["ref_s"]):>7} {f(j["slot_wait_s"]):>9} {f(j["quiet_s"]):>7}  '
              f'{",".join(j["flags"]) or "ok":6} {j["what"]}')
    for k, v in holders.items(): print(f'slot {k}: {v or "free"}')
    for lane, tk in queue.items():
        print(f'queue {lane}: ' + ('empty' if not tk else ' → '.join(f'#{i + 1} T{t["ticket"]} pid{t["pid"]} ({(re.search(r"J\d{4}", t["cmd"]) or [t["cmd"][:30]])[0]})' for i, t in enumerate(tk))))
    for hg in hogs: print('CPU HOG (not a render):', hg)
    if flagged: print('→ diagnose every flagged job now (DISPATCH §3 watchdog): slot wait / stuck process / dead worker; fix, close or re-queue.')
sys.exit(1 if flagged else 0)
