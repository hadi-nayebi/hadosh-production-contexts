"""Turn the dashboard run's main-chat db rows into chat-scan.json for drift_check.py (H130).

The run uses the `db` tool (Python cannot reach the message store) with this query,
replacing SINCE with the previous run's start (ISO, EST):

SELECT to_char(e.created_at AT TIME ZONE 'America/New_York','YYYY-MM-DD"T"HH24:MI:SS') AS t,
       e.event_name AS en, left(m.body,300) AS b,
       length(m.body) AS blen, md5(left(m.body,300)) AS bmd5
FROM runtime.events e JOIN runtime.messages m ON m.event_seq=e.event_seq
WHERE e.created_at > (timestamp 'SINCE' AT TIME ZONE 'America/New_York')
  AND e.transcript_surface::text='main_chat'
  AND e.event_name IN ('message.assistant','delta.presentation','message.user')
ORDER BY e.event_seq LIMIT 200

(created_at filter first; a strpos/LIKE on message bodies over hours times out.)
Save the tool's JSON result VERBATIM (the whole object or just its rows list)
to a file, then:
    python3 chat_scan.py ROWS.json      -> writes chat-scan.json
Never shorten, summarise or paraphrase a body when saving (SYS-CLERK-FULL-
BODIES, Dec 26 2026: the 04:00 clerk saved snippets, so promise/ask
detection and the auditor VOICE scan judged snippets). blen/bmd5 bind each
saved body to the store's own text: convert() refuses by name any row whose
body is not exactly left(body,300) verbatim, and main() then writes nothing
and exits nonzero. On a refusal, re-run the query and save it verbatim;
never edit a body to fit. The 300-char cut is this script's one defined
truncation; no other cut is allowed.
A voice note = delta.presentation whose text starts "Voice note"; other presentations
(dashboard image, PDF link, letter sheets) are attachments, not replies.
"""
import datetime
import hashlib
import json
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
EVENTS = ("message.assistant", "delta.presentation", "message.user")


class RowRefused(ValueError):
    """A saved row that is not the store's verbatim text, refused by name."""


def _body(r):
    """The row's body, proven verbatim against blen/bmd5, or RowRefused."""
    if "b" not in r:
        raise RowRefused("chat row body missing: save the db result verbatim")
    b, blen, bmd5 = r["b"], r.get("blen"), r.get("bmd5")
    if b is None and blen is None and bmd5 is None:
        return ""  # the store body itself is null; nothing to shorten
    if not isinstance(b, str):
        raise RowRefused(f"chat row body is {type(b).__name__}, not text: "
                         "save the db result verbatim")
    if isinstance(blen, bool) or not isinstance(blen, int) or blen < 0:
        raise RowRefused(f"chat row blen {blen!r} is not the store body "
                         "length: re-run the header query (it selects blen) "
                         "and save the result verbatim")
    if not isinstance(bmd5, str):
        raise RowRefused(f"chat row bmd5 {bmd5!r} is not the store body "
                         "md5: re-run the header query (it selects bmd5) "
                         "and save the result verbatim")
    if len(b) != min(300, blen) or \
            hashlib.md5(b.encode()).hexdigest() != bmd5:
        raise RowRefused(
            f"chat row body is not verbatim: saved {len(b)} chars, store "
            f"body is {blen} chars (first 300 kept); a shortened or "
            "paraphrased body hides asks/promises from detection -- "
            "re-run the header query and save the result verbatim")
    return b


def convert(rows):
    out = []
    for r in rows:
        if not isinstance(r, dict):
            raise RowRefused(f"chat row is {type(r).__name__}, not an "
                             "object: save the db result verbatim")
        t = r.get("t")
        try:
            if not isinstance(t, str) or not t.isascii():
                raise ValueError
            datetime.datetime.strptime(t, "%Y-%m-%dT%H:%M:%S")
        except ValueError:
            raise RowRefused(f"chat row t {t!r} is not the query's ISO "
                             "timestamp: save the db result verbatim")
        en = r.get("en")
        if en not in EVENTS:
            raise RowRefused(f"chat row en {en!r} is not one of {EVENTS}: "
                             "save the db result verbatim")
        b = _body(r)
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
    try:
        scan = convert(rows)
    except RowRefused as e:
        print(f"chat_scan refused: {e}", file=sys.stderr)
        return 1
    json.dump(scan, open(os.path.join(HERE, "chat-scan.json"), "w"), indent=1)
    print(f"chat-scan.json: {len(scan)} items, {sum(1 for x in scan if x['kind']=='message' and x['role']=='assistant')} replies, "
          f"{sum(1 for x in scan if x['kind']=='voice')} voice notes")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
