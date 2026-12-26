---
id: section-zero-daily-review
title: Section Zero daily review and backup
enabled: true
owner: goal:section-zero-blender-film
mode: task
schedule:
  kind: daily
  timezone: America/New_York
  time: 21:30:21
timeout_secs: 3600
delivery:
  - chat_id: b1a7caa4-cacb-4b71-98fd-5a2098633395
metadata:
  tags: [cron:timing-window-start:21:00:00, cron:timing-window:3600s]
  originating_chat_context_json: '{"chat_id":"b1a7caa4-cacb-4b71-98fd-5a2098633395","origin_provider":"main","chat_kind":"direct","event_kind":"message","require_mention":false,"device_id":"0feccf2516fe2029"}'
  presentation_locale: en-US
---
Daily review session with Hadi for Section Zero (Hadi asked Dec 23, 2026, 01:19 EST). This is a session to discuss TOGETHER, plus one daily sync of Ravi's local work to remote spaces.

REPORTS VISIBLE (Hadi, Dec 25, 2026 19:03, his words in substance): "every cron job must have a report and every report must be responded by you. And have prefixes for these reports." So every run ends with a report whose first word is exactly "DAILY REVIEW:". Ravi posts it in the main chat for Hadi and replies under it with "RAVI → DAILY REVIEW:".

Hadi's words in substance: keep dashboard/ops history local during the day; once a day, in this review, push to remote spaces. Ravi's job/process work (dashboards, ops data, job docs, worker skills, lessons, protocols) and Ravi's own files (SOUL.md, IDENTITY.md, AGENTS.md, MEMORY.md, custom skills/connectors) go in the private Muse repos, on Ravi's own branches (like previous Muse versions did), not in hadosh-production-contexts. hadosh-production-contexts is for the project itself (the video). Hadi wants to share the Muse repos with ChatGPT later. In the first session, Ravi and Hadi agree the best way to run this review and consolidate the protocol for updating remote spaces; follow that protocol in later sessions once it is written down.

Access found Dec 23: Hadi's GitHub token (custom.github-pat; helper ~/workspace/custom-connectors/custom.github-pat/bin/gh_api.py, reread its CONNECTOR.md first) has push to private repos hadi-nayebi/muse-backup (branches luna/archive, noema, ravi/archive, ravi/section-zero-content), hadi-nayebi/muse-goals (archer, luna/archive, ravi/archive, ravi/section-zero-ops), hadi-nayebi/muse-harness (archer, luna/archive, ravi/archive). Those ravi/* branches belong to the previous Ravi: never overwrite or force-push them; create new branches.

Each run:
1. Build the day's review: run python3 ~/workspace/goals/section-zero-blender-film/hidden_files/ops/daily.py and performance.py for today (America/New_York); look at both images. Summarise: work done, job performance by type (estimate vs actual, overruns), resources, work debt over the day (asks-ledger.md), lessons learned and soul/identity/skill changes made today.
2. Prepare the backup: list what changed locally since the last sync (ops git log, SOUL.md, IDENTITY.md, AGENTS.md, MEMORY.md, ~/workspace/custom-skills, ~/workspace/custom-connectors docs only, ~/workspace/projects/section-zero-blender/kit and job docs). Never include credentials, tokens, voice notes or large media.
3. If a sync protocol has been agreed and is saved at ~/workspace/goals/section-zero-blender-film/hidden_files/ops/sync-protocol.md, follow it: one commit per repo/branch with the gh_api.py commit command (never force), then read back each branch to confirm, and record commit SHAs in sync-protocol.md's log. If no protocol is saved yet, do NOT push: propose one (which repo/branch for what, e.g. muse-goals ravi2/section-zero-ops for dashboards+ops, muse-backup ravi2/self for soul/identity/memory/skills, muse-harness ravi2/harness for kit/protocols — names to agree with Hadi) and bring it to Hadi to decide together.
4. Message Hadi, starting with "DAILY REVIEW:": the daily image and the performance image attached on their own lines, the link [All dashboards so far (PDF)](sandbox://workspace/goals/section-zero-blender-film/files/dashboard/all-dashboards.pdf), a short plain summary, what was backed up (or the proposal awaiting his decision), and one or two questions for discussion, each with full context. Hadi is dyslexic: include a voice note of the same message (spoken_audio skill, natural speech, no file names or IDs) on its own line.
