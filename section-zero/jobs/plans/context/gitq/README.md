# gitq — the only way commits reach muse/sz-jobs (GITQ-1837)
- Agents: `python3 plans/context/jobcommit.py <JOB-ID> "<what>" --author ravi [--files ...]`. Claim/running steps are held locally; the call at the job's END enqueues one commit with every file the job touched. Never call GitHub to commit.
- Pusher: `context/pusher.py --loop 60` (started by `context/pusher_supervise.sh`; pid/heartbeat/log in goal hidden_files/gitq/). One ref update per cycle; ~2 API calls per commit + 4 per cycle; own cap 2,500/hr; pauses when core.remaining < 800; stops on 403/429; killed cycles are recovered from INFLIGHT.jsonl.
- Pause: touch hidden_files/gitq/STOP. Status: `python3 context/pusher.py --status`.
- Who spends quota: hidden_files/gitq/CALLERS.log (set GH_CALLER).
- `syncdiff.py --push` is disabled; the pusher sweeps text drift (never job/report files or beat bodies).
