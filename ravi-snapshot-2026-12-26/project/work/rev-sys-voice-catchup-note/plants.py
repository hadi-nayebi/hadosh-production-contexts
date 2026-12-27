"""Reviewer plants for SYS-VOICE-CATCHUP-NOTE: unseen shapes beyond builder probe."""
import copy, os, sys
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import drift_check as D

OUTAGE = {"id": "V-0855", "start": "2026-12-26T08:55:00-05:00",
          "end": "2026-12-26T09:16:00-05:00", "disclosed": True,
          "catchup": {"t": "2026-12-26T09:18:00-05:00",
                      "path": "~/workspace/your_files/voice/ravi-2026-12-26-0917-catchup.mp3",
                      "covers_start": "2026-12-26T08:55:00-05:00",
                      "covers_end": "2026-12-26T09:16:00-05:00"}}
REPLY = "2026-12-26T08:58:00-05:00"

def run(reply_t, outages):
    ctx = {"chat": [{"role": "assistant", "kind": "message", "t": reply_t,
                     "text": "text only reply"}], "voice_outages": outages}
    try:
        f = D.r_voice(ctx)
        return f"findings={len(f)} " + "; ".join(x["evidence"][:80] for x in f)
    except Exception as e:
        return f"RAISED {type(e).__name__}: {e}"

def variant(**kw):
    o = copy.deepcopy(OUTAGE); o.update(kw); return {"items": [o]}
def cu(**kw):
    c = dict(OUTAGE["catchup"]); c.update(kw); return variant(catchup=c)

cases = [
 ("huge-int start 10**400", REPLY, variant(start=10**400)),
 ("huge-int catchup t", REPLY, cu(t=10**400)),
 ("inf end", REPLY, variant(end=float("inf"))),
 ("epoch-float window", REPLY, variant(start=1798289700.0, end=1798290960.0)),
 ("12-digit epoch string start", REPLY, variant(start="179828970000")),
 ("disclosed=1", REPLY, variant(disclosed=1)),
 ("disclosed='true'", REPLY, variant(disclosed="true")),
 ("catchup t == reply t", REPLY, cu(t=REPLY)),
 ("catchup t in future 2030, window huge", "2026-12-26T12:00:00-05:00",
  {"items": [{**OUTAGE, "start": "2026-01-01T00:00:00-05:00",
              "end": "2030-01-01T00:00:00-05:00",
              "catchup": {**OUTAGE["catchup"], "t": "2030-01-02T00:00:00-05:00",
                          "covers_start": "2026-01-01T00:00:00-05:00",
                          "covers_end": "2030-01-01T00:00:00-05:00"}}]}),
 ("path .opus unseen ext", REPLY, cu(path="~/workspace/your_files/voice/ravi-2026-12-26-0917-catchup.opus")),
 ("path .MP3 upper", REPLY, cu(path="~/workspace/your_files/voice/ravi-2026-12-26-0917-catchup.MP3")),
 ("path .mp3.exe", REPLY, cu(path="~/workspace/your_files/voice/ravi-2026-12-26-0917-catchup.mp3.exe")),
 ("id whitespace only", REPLY, variant(id="   ")),
 ("id unhashable list", REPLY, variant(id=["V-0855"])),
 ("catchup falsy 0", REPLY, variant(catchup=0)),
 ("catchup falsy ''", REPLY, variant(catchup="")),
 ("items tuple", REPLY, {"items": (OUTAGE,)}),
 ("zero-length window reply at instant", "2026-12-26T09:00:00-05:00",
  variant(start="2026-12-26T09:00:00-05:00", end="2026-12-26T09:00:00-05:00")),
]
for name, t, outages in cases:
    print(f"{name}: {run(t, outages)}")
