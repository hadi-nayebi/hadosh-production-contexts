"""Turn the dashboard run's main-chat db rows into chat-scan.json for drift_check.py (H130).

The run uses the `db` tool (Python cannot reach the message store) with this query,
replacing SINCE with the previous run's start (ISO, EST):

SELECT to_char(e.created_at AT TIME ZONE 'America/New_York','YYYY-MM-DD"T"HH24:MI:SS') AS t,
       e.role AS r, e.event_name AS en, left(m.body,300) AS b
FROM runtime.events e JOIN runtime.messages m ON m.event_seq=e.event_seq
WHERE e.created_at > (timestamp 'SINCE' AT TIME ZONE 'America/New_York')
  AND e.transcript_surface::text='main_chat'
  AND e.event_name IN ('message.assistant','delta.presentation','message.user')
ORDER BY e.event_seq LIMIT 200

(created_at filter first; a strpos/LIKE on message bodies over hours times out.)
Save the tool's JSON result (the whole object or just its rows list) to a file, then:
    python3 chat_scan.py ROWS.json      -> writes chat-scan.json
A voice note = delta.presentation whose text starts "Voice note"; other presentations
(dashboard image, PDF link, letter sheets) are attachments, not replies.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))


def convert(rows):
    out = []
    for r in rows:
        b = r.get("b") or ""
        en = r.get("en")
        if en == "delta.presentation":
            kind = "voice" if b.lower().startswith("voice note") else "attachment"
            out.append({"t": r["t"], "role": "assistant", "kind": kind, "text": b})
        elif en == "message.assistant":
            if b.startswith("[[hatch_widget:") and b.rstrip().endswith("]]"):
                continue  # widget-only bubble, not a written reply
            out.append({"t": r["t"], "role": "assistant", "kind": "message", "text": b})
        else:
            out.append({"t": r["t"], "role": "user", "kind": "message", "text": b})
    return out


def main(argv):
    d = json.load(open(argv[1]))
    rows = d.get("result", d).get("rows", []) if isinstance(d, dict) else d
    scan = convert(rows)
    json.dump(scan, open(os.path.join(HERE, "chat-scan.json"), "w"), indent=1)
    print(f"chat-scan.json: {len(scan)} items, {sum(1 for x in scan if x['kind']=='message' and x['role']=='assistant')} replies, "
          f"{sum(1 for x in scan if x['kind']=='voice')} voice notes")


if __name__ == "__main__":
    main(sys.argv)
