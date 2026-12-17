#!/usr/bin/env python3
"""audio_checks — generic, video-agnostic proof commands for audio-link and pause job types.

Exit 0 = proven · 1 = finding (printed, one per line) · 2 = usage / unreadable input. Never a traceback.

  audio_checks.py beat-index <unit_file> <beat_id>
      prints the beats[] index of beat_id (the named lookup that fills <i> in target_paths);
      exit 1 if the id is missing or appears twice.
  audio_checks.py ready-link <unit_file> <beat_id> --manifest <manifest.json> --entry <entry_id>
      claim-time gate: the beat exists with non-empty beat text (an old audio.transcript never
      substitutes for missing beat text, Noema r4), and the manifest entry exists with a relative
      take path, a full sha256, a positive duration, a transcript, word items that themselves join
      to that transcript with distinct ids and ordered non-overlapping spans t1 > t0 inside the
      duration, words.take_sha256 == take_sha256, and provenance {source, generator, voice};
      the entry transcript equals the beat text at claim (Noema BEAT-AUDIO-LINK r3/r4).
  audio_checks.py link-note <note> --instance ID --manifest <manifest.json> --entry <entry_id> --voice <label>
      submit note bound to proof (Noema r3): exactly one line each of instance/take_sha256/
      manifest_entry/provenance/voice/result; take_sha256 and manifest_entry equal the manifest
      entry, provenance is exactly "<source> / <generator>" from the entry, voice equals both
      --voice (current_voice) and the entry provenance voice, result >= 3 distinct words.
  audio_checks.py link <unit_file> <beat_id> --manifest <manifest.json> --entry <entry_id> --voice <label>
                  [--take-root <dir>] [--lead S] [--tail S]
                  [--pause-min S --pause-max S] [--pause <S|none>]
      beat.audio is exactly the compartments/3 speech shape {take, take_sha256, take_dur_s, lead_s, tail_s,
      transcript, words:{take_sha256, items}} (+ optional pause_after_s), never silent_s; take, sha, duration,
      transcript and every word item equal the manifest entry, and the word items themselves are valid
      (join to the transcript, distinct ids, ordered non-overlapping spans t1 > t0, Noema r4); the entry
      carries provenance source, generator and voice, and voice == --voice (the current-stage voice
      standard); with --take-root the take must resolve inside take_root (no ../, absolute or symlink
      escape) and the real take file hashes to take_sha256; lead_s/tail_s equal --lead/--tail (the minted
      plan values, default 0/0; Noema r2); pause_after_s, when present, sits inside
      [--pause-min, --pause-max] (the A12 range) and --pause pins it to the value the beat carried at
      mint ('none' = the key must be absent), so a re-link neither drops nor invents a pause (Noema r4).
  audio_checks.py ready-unit <unit_file> [--silent-ok id1,id2]
      claim-time gate for unit audio work: every beat carries a linked speech take (take + full sha256),
      except beats named in --silent-ok (silent by the approved plan).
  audio_checks.py pauses <before_unit> <after_unit> --min S --max S --listen <listen.json>
      every beat except the last has a numeric pause_after_s inside [S, S]; the last beat has none (any pause_after_s key on it, including 0, refuses);
      nothing but pause_after_s differs between before and after; the listen record names the render file
      (exists, sha256 matches, ffprobe duration == render_dur_s +-0.1 s) and holds exactly one seam per
      non-last beat: {after, verdict: changed|kept, old, new, why}; old/new equal the real before/after
      values, verdict matches whether the value changed, and every changed seam has a why of >= 3 distinct words.
      A no-change diff passes only when every seam is recorded as listened-and-kept.
  audio_checks.py render <unit_file> --take-root <dir> --out <file.wav>
      audio-only render of the unit from compartments/3 timing; prints {render, render_sha256, render_dur_s,
      expected_dur_s} — the values the listen record copies.
  audio_checks.py --selftest

Manifest shape (written by the take-registration job): {"entries": [{"id", "take", "take_sha256",
"take_dur_s", "transcript", "words": {"take_sha256", "items": [{"id","w","t0","t1"}]},
"provenance": {"source", "generator", "voice"}}]} or a top-level object keyed by entry id.
"""
import hashlib, json, os, re, subprocess, sys, tempfile

SHA = re.compile(r"^[0-9a-f]{64}$")
SPEECH_KEYS = {"take", "take_sha256", "take_dur_s", "lead_s", "tail_s", "transcript", "words"}
OPTIONAL_KEYS = {"pause_after_s"}
EPS = 1e-6


class Usage(Exception):
    pass


def load(path):
    # UNIT-AUDIO-FEEL r6: duplicate JSON keys at every level sealed
    # last-wins (pause 5.0 then 0.6, beat id banana then b1, listen
    # render_sha256 zeros then real). Strict load everywhere.
    def no_dup(pairs):
        out = {}
        for k, v in pairs:
            if k in out:
                raise ValueError(f"duplicate JSON key {k!r}")
            out[k] = v
        return out
    def no_const(c):
        raise ValueError(f"non-finite JSON constant {c}")
    try:
        return json.load(open(path), object_pairs_hook=no_dup,
                         parse_constant=no_const)
    except (OSError, ValueError) as e:
        raise Usage(f"unreadable {path}: {e}")


def beats_of(doc):
    u = doc.get("unit") if isinstance(doc, dict) else None
    b = u.get("beats") if isinstance(u, dict) else None
    if not isinstance(b, list):
        raise Usage("unit file has no unit.beats list (not compartments/3)")
    return b


def find_beat(doc, bid):
    idx = [i for i, b in enumerate(beats_of(doc)) if isinstance(b, dict) and b.get("id") == bid]
    return idx


def entry_of(manifest, eid):
    m = load(manifest)
    ents = m.get("entries") if isinstance(m, dict) and isinstance(m.get("entries"), list) else None
    if ents is not None:
        hit = [e for e in ents if isinstance(e, dict) and e.get("id") == eid]
        if len(hit) != 1:
            return None, [f"manifest entry {eid!r}: found {len(hit)}, want exactly 1"]
        return hit[0], []
    if isinstance(m, dict) and isinstance(m.get(eid), dict):
        return m[eid], []
    return None, [f"manifest entry {eid!r} missing"]


def num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _tokens(t):
    return re.findall(r"[a-z0-9']+", str(t).lower())


def word_items_errs(items, transcript, dur, label):
    # Noema BEAT-AUDIO-LINK r4: items were only compared to the manifest and bounded by
    # duration, so banana/split/empty words with duplicate ids and zero-length spans sealed
    # when the manifest itself was wrong in exactly the way the link copies it.
    errs = []
    if not isinstance(items, list) or not items:
        return [f"{label}: words.items missing or empty"]
    ids, prev_t1 = [], None
    for it in items:
        if not isinstance(it, dict):
            errs.append(f"{label}: word item {it!r} is not an object")
            continue
        if set(it) != {"id", "w", "t0", "t1"}:
            errs.append(f"{label}: word item keys {sorted(it)} != exact id/w/t0/t1 (Noema link r6)")
        wid, w, t0, t1 = it.get("id"), it.get("w"), it.get("t0"), it.get("t1")
        if not isinstance(wid, str) or not wid.strip():
            errs.append(f"{label}: word item id missing")
        ids.append(wid)
        if not isinstance(w, str) or not w.strip():
            errs.append(f"{label}: word {wid!r} has empty w")
        if not (num(t0) and num(t1)):
            errs.append(f"{label}: word {wid!r} t0/t1 not numbers")
            continue
        if t1 <= t0:
            errs.append(f"{label}: word {wid!r} span [{t0}, {t1}] is zero-length or reversed (t1 must exceed t0)")
        if t0 < -EPS or (num(dur) and t1 > dur + EPS):
            errs.append(f"{label}: word {wid!r} [{t0}, {t1}] outside [0, {dur}] (words_past_duration)")
        if prev_t1 is not None and t0 < prev_t1 - EPS:
            errs.append(f"{label}: word {wid!r} starts {t0} before the previous word ends {prev_t1} (unordered/overlapping spans)")
        prev_t1 = t1 if prev_t1 is None else max(prev_t1, t1)
    if len(set(map(str, ids))) != len(ids):
        errs.append(f"{label}: word ids not distinct: {ids}")
    joined = _tokens(" ".join(str(it.get("w", "")) for it in items if isinstance(it, dict)))
    if joined != _tokens(transcript):
        errs.append(f"{label}: word items join to {joined} != transcript tokens {_tokens(transcript)}")
    return errs


def entry_errs(e):
    errs = []
    take = e.get("take")
    if not isinstance(take, str) or not take:
        errs.append("manifest entry: take path missing")
    elif os.path.isabs(take) or ".." in take.replace("\\", "/").split("/"):
        # Noema r4: ../outside/evil.wav and an absolute path to the same bytes passed link.
        errs.append(f"manifest entry: take {take!r} escapes take_root (must be a relative path inside it)")
    if not SHA.match(str(e.get("take_sha256", ""))):
        errs.append("manifest entry: take_sha256 not a full sha256")
    if not num(e.get("take_dur_s")) or e["take_dur_s"] <= 0:
        errs.append("manifest entry: take_dur_s not a positive number")
    if not isinstance(e.get("transcript"), str) or not e["transcript"].strip():
        errs.append("manifest entry: transcript missing (Noema r4: a transcript-less entry passed ready-link)")
    w = e.get("words")
    if not isinstance(w, dict) or not isinstance(w.get("items"), list) or not w["items"]:
        errs.append("manifest entry: words.items missing or empty")
    else:
        if w.get("take_sha256") != e.get("take_sha256"):
            errs.append("manifest entry: words.take_sha256 != take_sha256 (Noema r4)")
        errs += word_items_errs(w["items"], e.get("transcript", ""), e.get("take_dur_s"), "manifest entry")
    p = e.get("provenance") if isinstance(e.get("provenance"), dict) else {}
    for k in ("source", "generator", "voice"):
        v = str(p.get(k, "")).strip()
        if not v or v.lower() in ("null", "none", "todo", "tbd", "?"):
            errs.append(f"manifest entry: provenance.{k} missing (missing_provenance)")
    return errs


def beat_text(b):
    # Noema r4: empty beat text fell back to a pre-existing audio.transcript, so the
    # text-fill producer could be missing and ready-link still passed at claim.
    t = b.get("text")
    return t if isinstance(t, str) and t.strip() else ""


def cmd_beat_index(unit, bid):
    idx = find_beat(load(unit), bid)
    if len(idx) != 1:
        return [f"beat {bid!r}: found {len(idx)} times, want exactly 1"]
    print(idx[0])
    return []


def cmd_ready_link(unit, bid, manifest, eid):
    doc = load(unit); idx = find_beat(doc, bid)
    if len(idx) != 1:
        return [f"beat {bid!r}: found {len(idx)} times, want exactly 1"]
    errs = []
    if not beat_text(beats_of(doc)[idx[0]]):
        errs.append(f"beat {bid}: no text (BEAT-TEXT-FILL not landed)")
    e, ee = entry_of(manifest, eid)
    if ee:
        return errs + ee
    errs += entry_errs(e)
    # Noema BEAT-AUDIO-LINK r3: mismatched locked words passed ready-link and only failed
    # after work in link; compare manifest transcript to beat text at claim.
    bt = beat_text(beats_of(doc)[idx[0]])
    if bt and e.get("transcript") != bt:
        errs.append(f"beat {bid}: manifest transcript {e.get('transcript')!r} != beat text {bt!r} (ready-link, at claim)")
    return errs


def cmd_link_note(note, iid, manifest, eid, voice):
    # Noema BEAT-AUDIO-LINK r3: fake take_sha256/manifest_entry/provenance/voice passed presence-only note.
    if not note or not os.path.isfile(note) or os.path.getsize(note) == 0:
        return [f"note {note!r} missing or empty"]
    t = open(note, encoding="utf-8").read(); errs = []; vals = {}
    for k in ("instance", "take_sha256", "manifest_entry", "provenance", "voice", "result"):
        hits = re.findall(rf"^{k}:[ \t]*(\S.*?)\s*$", t, re.M)
        if len(hits) != 1: errs.append(f"note `{k}:` present {len(hits)} times, want exactly 1")
        else: vals[k] = hits[0]
    e, ee = entry_of(manifest, eid)
    if ee: return errs + ee
    errs += entry_errs(e)
    prov = e.get("provenance") if isinstance(e.get("provenance"), dict) else {}
    want = {"instance": iid, "take_sha256": e.get("take_sha256"), "manifest_entry": eid,
            "provenance": f"{prov.get('source')} / {prov.get('generator')}", "voice": voice}
    for k, w in want.items():
        if vals.get(k) != w: errs.append(f"note {k} {vals.get(k)!r} != {w!r}")
    if prov.get("voice") != voice:
        errs.append(f"manifest provenance voice {prov.get('voice')!r} != current voice {voice!r}")
    if distinct_words(vals.get("result", "")) < 3:
        errs.append("note result has fewer than 3 distinct words")
    return errs


def distinct_words(t):
    return len({w.lower() for w in re.findall(r"[A-Za-z][A-Za-z']+", str(t))})


def cmd_link(unit, bid, manifest, eid, voice, take_root=None, lead=0.0, tail=0.0,
             pause_min=None, pause_max=None, pause=None, lead_max=None, tail_max=None):
    doc = load(unit); idx = find_beat(doc, bid)
    if len(idx) != 1:
        return [f"beat {bid!r}: found {len(idx)} times, want exactly 1"]
    b = beats_of(doc)[idx[0]]
    a = b.get("audio")
    e, ee = entry_of(manifest, eid)
    if ee:
        return ee
    errs = entry_errs(e)
    if not isinstance(a, dict):
        return errs + [f"beat {bid}: no audio block"]
    if "silent_s" in a:
        errs.append(f"beat {bid}: silent_s is not a linked take")
    keys = set(a)
    if SPEECH_KEYS - keys:
        errs.append(f"beat {bid}: audio missing keys {sorted(SPEECH_KEYS - keys)}")
    if keys - SPEECH_KEYS - OPTIONAL_KEYS:
        errs.append(f"beat {bid}: audio has extra keys {sorted(keys - SPEECH_KEYS - OPTIONAL_KEYS)}")
    for k in ("take_dur_s", "lead_s", "tail_s"):
        if k in a and (not num(a[k]) or a[k] < 0):
            errs.append(f"beat {bid}: {k} {a[k]!r} not a number >= 0")
    # Noema BEAT-AUDIO-LINK r2: lead_s 999 passed and re-timed the beat; lead/tail must equal the minted plan values (default 0/0)
    for k, want in (("lead_s", lead), ("tail_s", tail)):
        if k in a and num(a[k]) and abs(a[k] - float(want)) > 0.001:
            errs.append(f"beat {bid}: {k} {a[k]} != minted plan value {want}")
    # Noema link r6: a minted 999 re-times unchecked; bound lead/tail by the
    # standards range minted as --lead-max/--tail-max (A12 pause range).
    for k, mx in (("lead_s", lead_max), ("tail_s", tail_max)):
        if mx is not None and k in a and num(a[k]) and a[k] > float(mx) + EPS:
            errs.append(f"beat {bid}: {k} {a[k]} above standards max {mx}")
    if a.get("take") != e.get("take"):
        errs.append(f"beat {bid}: take {a.get('take')!r} != manifest {e.get('take')!r}")
    if a.get("take_sha256") != e.get("take_sha256"):
        errs.append(f"beat {bid}: take_sha256 != manifest (manifest_sha_mismatch)")
    if not SHA.match(str(a.get("take_sha256", ""))):
        errs.append(f"beat {bid}: take_sha256 not a full sha256")
    if num(a.get("take_dur_s")) and num(e.get("take_dur_s")) and abs(a["take_dur_s"] - e["take_dur_s"]) > 0.002:
        errs.append(f"beat {bid}: take_dur_s {a['take_dur_s']} != manifest {e['take_dur_s']}")
    if a.get("transcript") != e.get("transcript"):
        errs.append(f"beat {bid}: transcript != manifest transcript")
    bt = beat_text(b)
    if not bt:
        errs.append(f"beat {bid}: no beat text (BEAT-TEXT-FILL not landed; an old audio.transcript does not substitute)")
    elif a.get("transcript") != bt:
        errs.append(f"beat {bid}: audio.transcript != beat text")
    # Noema r4: pause_after_s was an unbounded optional key (999 and -5 sealed); bound it by
    # the A12 range and pin it to the minted pre-link value so a re-link preserves it exactly.
    if "pause_after_s" in a:
        pv = a["pause_after_s"]
        if not num(pv):
            errs.append(f"beat {bid}: pause_after_s {pv!r} not a number")
        elif pause_min is not None and pause_max is not None and not (pause_min - EPS <= pv <= pause_max + EPS):
            errs.append(f"beat {bid}: pause_after_s {pv} outside A12 range [{pause_min}, {pause_max}]")
        elif pv < 0:
            errs.append(f"beat {bid}: pause_after_s {pv} is negative")
    if pause is not None:
        if str(pause).lower() == "none":
            if "pause_after_s" in a:
                errs.append(f"beat {bid}: pause_after_s {a['pause_after_s']!r} invented by the link (beat carried none at mint)")
        elif "pause_after_s" not in a:
            errs.append(f"beat {bid}: pause_after_s dropped by the link (beat carried {pause} at mint)")
        elif not num(a["pause_after_s"]) or abs(a["pause_after_s"] - float(pause)) > 0.001:
            errs.append(f"beat {bid}: pause_after_s {a['pause_after_s']!r} != minted pre-link value {pause}")
    w = a.get("words") if isinstance(a.get("words"), dict) else None
    if w is None:
        errs.append(f"beat {bid}: words is not an object {{take_sha256, items}}")
    else:
        if w.get("take_sha256") != a.get("take_sha256"):
            errs.append(f"beat {bid}: words.take_sha256 != take_sha256")
        items = w.get("items") if isinstance(w.get("items"), list) else None
        mi = (e.get("words") or {}).get("items") if isinstance(e.get("words"), dict) else None
        if items is None:
            errs.append(f"beat {bid}: words.items is not a list")
        else:
            if items != mi:
                errs.append(f"beat {bid}: word items differ from manifest (shifted or invented onsets)")
            # Noema r4: equality with a wrong manifest is not validity; validate the items
            # themselves against the linked transcript and duration.
            errs += word_items_errs(items, a.get("transcript", ""), a.get("take_dur_s"), f"beat {bid}")
    pv = str(((e.get("provenance") or {}) if isinstance(e.get("provenance"), dict) else {}).get("voice", ""))
    if pv and pv != voice:
        errs.append(f"beat {bid}: provenance voice {pv!r} != current voice standard {voice!r}")
    if take_root:
        # Noema r4: ../outside/evil.wav and an absolute path to the same bytes passed because
        # only the hash was compared; the resolved path must stay inside take_root.
        root = os.path.realpath(take_root)
        tp = os.path.realpath(os.path.join(root, str(a.get("take", ""))))
        if os.path.commonpath([root, tp]) != root:
            errs.append(f"beat {bid}: take {a.get('take')!r} escapes take_root")
        elif not os.path.isfile(tp):
            errs.append(f"beat {bid}: take file missing under take_root: {tp}")
        elif hashlib.sha256(open(tp, "rb").read()).hexdigest() != a.get("take_sha256"):
            errs.append(f"beat {bid}: real take file sha != take_sha256")
        else:
            # Noema link r6: text bytes with a matching hash sealed; probe the
            # real take as audio and tie measured duration to take_dur_s.
            r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                                "stream=codec_type:format=duration", "-of", "json", tp],
                               capture_output=True, text=True)
            try:
                pj = json.loads(r.stdout or "{}")
                measured = float(pj["format"]["duration"])
                has_audio = any(s.get("codec_type") == "audio" for s in pj.get("streams", []))
            except Exception:
                measured, has_audio = None, False
            if not has_audio or measured is None:
                errs.append(f"beat {bid}: take does not probe as audio (text bytes seal no more)")
            elif num(a.get("take_dur_s")) and abs(measured - a["take_dur_s"]) > 0.15:
                errs.append(f"beat {bid}: measured take duration {measured:.3f} != take_dur_s {a['take_dur_s']}")
    return errs


TIME_KEYS_FEEL = {"starttime", "time", "at", "frame", "durationms", "t",
                  "pauseafter", "timestamp", "start", "end"}
# pauseAfterS is the renamed pause_after_s (r6); the exact legit key
# pause_after_s itself is of course allowed.
TIME_KEYS_EXACT = {"pauseAfterS", "pauseAfter", "startTime", "durationMs"}

def _take_errs(b, take_root, label):
    """Take identity/timing shape (UNIT-AUDIO-FEEL r6): relative take
    inside take_root, non-zero real sha, unique timing agreement.
    With take_root the real file hashes and probes to take_dur_s."""
    errs = []
    a = b.get("audio") if isinstance(b.get("audio"), dict) else {}
    bid = b.get("id")
    if "silent_s" in a:
        if not num(a.get("silent_s")) or a["silent_s"] <= 0:
            errs.append(f"beat {bid}: silent_s {a.get('silent_s')!r} not positive")
        if num(b.get("dur_s")) and abs(b["dur_s"] - a.get("silent_s", -1)) > 0.15:
            errs.append(f"beat {bid}: dur_s {b['dur_s']} != silent_s {a.get('silent_s')}")
        return errs
    take, sha, tdur = a.get("take"), a.get("take_sha256"), a.get("take_dur_s")
    if not isinstance(take, str) or not take:
        return [f"beat {bid}: no linked speech take"]
    if os.path.isabs(take) or ".." in take.replace("\\", "/").split("/"):
        errs.append(f"beat {bid}: take {take!r} escapes take_root")
    if not SHA.match(str(sha or "")) or set(str(sha)) == {"0"}:
        errs.append(f"beat {bid}: take_sha256 is not a real full sha256")
    if not num(tdur) or tdur <= 0:
        errs.append(f"beat {bid}: take_dur_s {tdur!r} not a positive number")
    lead, tail = a.get("lead_s", 0), a.get("tail_s", 0)
    if not num(lead) or not num(tail) or lead < 0 or tail < 0:
        errs.append(f"beat {bid}: lead_s/tail_s not numbers >= 0")
    elif num(tdur) and "dur_s" in b:
        if not num(b["dur_s"]) or abs(b["dur_s"] - (lead + tdur + tail)) > 0.15:
            errs.append(f"beat {bid}: dur_s {b.get('dur_s')!r} != lead+take_dur+tail "
                        f"{lead + tdur + tail:.3f} (truncated/invented timing)")
    if isinstance(b.get("text"), str) and b["text"].strip() \
            and isinstance(a.get("transcript"), str) \
            and a["transcript"] != b["text"]:
        errs.append(f"beat {bid}: audio.transcript != beat text")
    if take_root and not errs:
        root = os.path.realpath(take_root)
        tp = os.path.realpath(os.path.join(root, take))
        if os.path.commonpath([root, tp]) != root:
            errs.append(f"beat {bid}: take {take!r} escapes take_root")
        elif not os.path.isfile(tp):
            errs.append(f"beat {bid}: take file missing under take_root: {tp}")
        elif hashlib.sha256(open(tp, "rb").read()).hexdigest() != sha:
            errs.append(f"beat {bid}: real take file sha != take_sha256")
        else:
            measured = _probe_dur(tp)
            if measured is None:
                errs.append(f"beat {bid}: take does not probe as audio")
            elif num(tdur) and abs(measured - tdur) > 0.15:
                errs.append(f"beat {bid}: measured take duration {measured:.3f} != take_dur_s {tdur}")
    return errs

def _unit_shape_errs(doc, take_root=None):
    errs = []
    beats = beats_of(doc)
    ids = [b.get("id") if isinstance(b, dict) else None for b in beats]
    if len(set(ids)) != len(ids) or None in ids:
        errs.append(f"duplicate or missing beat ids: {ids}")
    def walk(x, path="unit"):
        if isinstance(x, dict):
            for k, v in x.items():
                if k in TIME_KEYS_EXACT or \
                        re.sub(r"[^a-z0-9]", "", k.lower()) in TIME_KEYS_FEEL:
                    errs.append(f"{path}.{k} stores time under a renamed key")
                walk(v, f"{path}.{k}")
        elif isinstance(x, list):
            for i, v in enumerate(x):
                walk(v, f"{path}[{i}]")
    walk(doc.get("unit") if isinstance(doc, dict) else {})
    for b in beats:
        if isinstance(b, dict):
            errs += _take_errs(b, take_root, "unit")
    return errs

def cmd_ready_unit(unit, silent_ok, take_root=None):
    doc = load(unit)
    errs = []
    ids = [b.get("id") if isinstance(b, dict) else None for b in beats_of(doc)]
    for sid in sorted(silent_ok):
        if sid not in ids:
            errs.append(f"--silent-ok {sid!r} names no beat of this unit")
    errs += _unit_shape_errs(doc, take_root)
    for b in beats_of(doc):
        bid = b.get("id") if isinstance(b, dict) else None
        a = b.get("audio") if isinstance(b, dict) and isinstance(b.get("audio"), dict) else {}
        if "silent_s" in a and bid not in silent_ok:
            errs.append(f"beat {bid}: silent_s, not named in --silent-ok")
        elif "silent_s" not in a and bid in silent_ok:
            errs.append(f"beat {bid}: named silent-ok but carries a speech take")
    return errs


def _strip_pauses(doc):
    d = json.loads(json.dumps(doc))
    for b in beats_of(d):
        if isinstance(b, dict) and isinstance(b.get("audio"), dict):
            b["audio"].pop("pause_after_s", None)
    return d


def _probe_dur(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", path],
                       capture_output=True, text=True)
    try:
        return float(json.loads(r.stdout)["format"]["duration"])
    except Exception:
        return None


def cmd_pauses(before, after, lo, hi, listen, before_sha256=None,
               instance=None, unit_id=None, take_root=None):
    B, A = load(before), load(after)
    errs = []
    # r6: before snapshot binds to the minted source sha; a fabricated
    # before file with invented old pauses sealed before.
    if before_sha256:
        real = hashlib.sha256(open(before, "rb").read()).hexdigest()
        if real != before_sha256:
            errs.append("before snapshot sha256 != minted source sha (fabricated before)")
    errs += _unit_shape_errs(B, take_root)
    errs += _unit_shape_errs(A, take_root)
    bb, ab = beats_of(B), beats_of(A)
    if [x.get("id") for x in bb] != [x.get("id") for x in ab]:
        return ["beat ids or order changed between before and after"]
    if _strip_pauses(B) != _strip_pauses(A):
        errs.append("something other than pause_after_s changed")
    pv = lambda b: (b.get("audio") or {}).get("pause_after_s") if isinstance(b.get("audio"), dict) else None
    for i, b in enumerate(ab):
        v = pv(b)
        if i == len(ab) - 1:
            # UNIT-AUDIO-FEEL r5: last-beat pause_after_s 0 passed against
            # the stated "last beat none" rule. Any key present refuses.
            if isinstance(b.get("audio"), dict) and "pause_after_s" in b["audio"]:
                errs.append(f"last beat {b.get('id')}: pause_after_s {v!r} precedes nothing (last beat none, including 0)")
            continue
        if v is None:
            errs.append(f"beat {b.get('id')}: pause_after_s missing")
        elif not num(v):
            errs.append(f"beat {b.get('id')}: pause_after_s {v!r} not a number")
        elif not (lo - EPS <= v <= hi + EPS):
            errs.append(f"beat {b.get('id')}: pause_after_s {v} outside [{lo}, {hi}]")
    L = load(listen)
    if not isinstance(L, dict):
        return errs + ["listen record is not an object"]
    # r6: exact listen record bound to this instance and unit; extra
    # banana/winner/wrong-instance/wrong-unit keys sealed before.
    if set(L) != {"instance", "unit", "render", "render_sha256",
                  "render_dur_s", "seams"}:
        errs.append(f"listen keys {sorted(L)} != exact instance/unit/render/"
                    "render_sha256/render_dur_s/seams")
    if instance is not None and L.get("instance") != instance:
        errs.append(f"listen instance {L.get('instance')!r} != {instance!r}")
    if unit_id is not None and L.get("unit") != unit_id:
        errs.append(f"listen unit {L.get('unit')!r} != {unit_id!r}")
    rp = L.get("render")
    if not isinstance(rp, str) or not os.path.isfile(rp):
        errs.append(f"listen: render file missing: {rp!r}")
    else:
        if hashlib.sha256(open(rp, "rb").read()).hexdigest() != L.get("render_sha256"):
            errs.append("listen: render_sha256 != real render file")
        d = _probe_dur(rp)
        if d is None or not num(L.get("render_dur_s")) or abs(d - L["render_dur_s"]) > 0.1:
            errs.append(f"listen: render_dur_s {L.get('render_dur_s')!r} != real {d}")
    seams = L.get("seams") if isinstance(L.get("seams"), list) else []
    by = {}
    for s in seams:
        k = (s or {}).get("after")
        if k in by:
            errs.append(f"listen: seam after {k} recorded twice")
        by[k] = s or {}
    for i, b in enumerate(ab[:-1]):
        bid = b.get("id"); s = by.pop(bid, None)
        if s is None:
            errs.append(f"listen: no seam recorded after {bid}"); continue
        if set(s) != {"after", "verdict", "old", "new", "why"}:
            errs.append(f"listen: seam {bid} keys {sorted(s)} != exact after/verdict/old/new/why")
        old, new = pv(bb[i]), pv(b)
        # r6: strict numeric old/new; seam new true against pause 1.0
        # sealed because bool equals 1.
        if not (num(s.get("new")) and (s.get("old") is None or num(s.get("old")))):
            errs.append(f"listen: seam {bid} old/new {s.get('old')!r}/{s.get('new')!r} not strict numbers")
        elif s.get("old") != old or s.get("new") != new:
            errs.append(f"listen: seam {bid} old/new {s.get('old')!r}/{s.get('new')!r} != real {old!r}/{new!r}")
        want = "kept" if old == new else "changed"
        if s.get("verdict") != want:
            errs.append(f"listen: seam {bid} verdict {s.get('verdict')!r}, real diff says {want}")
        if distinct_words(s.get("why", "")) < 3:
            errs.append(f"listen: seam {bid} without a why of >= 3 distinct words")
    for k in by:
        errs.append(f"listen: seam after {k!r} is not a non-last beat of this unit")
    return errs


def cmd_render(unit, take_root, out):
    """Audio-only unit render from compartments/3 timing (beat dur = dur_s or lead+take+tail, silent_s;
    open(next) = open + dur + pause_after_s). Prints the layout and the rendered duration."""
    t, inputs, filt, errs = 0.0, [], [], []
    doc = load(unit)
    shape = _unit_shape_errs(doc, take_root)
    if shape:
        return shape
    for b in beats_of(doc):
        a = b.get("audio") if isinstance(b.get("audio"), dict) else {}
        pause = a.get("pause_after_s", 0) or 0
        if not num(pause): return [f"beat {b.get('id')}: pause_after_s {pause!r} not a number"]
        if "silent_s" in a:
            dur = float(b.get("dur_s", a["silent_s"]))
        else:
            if not a.get("take"): return [f"beat {b.get('id')}: no take to render"]
            tp = os.path.join(take_root, a["take"])
            if not os.path.isfile(tp): return [f"beat {b.get('id')}: take file missing {tp}"]
            lead = float(a.get("lead_s", 0) or 0)
            dur = float(b.get("dur_s", lead + float(a.get("take_dur_s", 0)) + float(a.get("tail_s", 0) or 0)))
            k = len(inputs) // 2; inputs += ["-i", tp]
            ms = int(round((t + lead) * 1000))
            filt.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=mono,adelay={ms}[a{k}]")
        t += dur + float(pause)
    t -= float(pause)
    if not inputs: return ["unit has no speech take to render"]
    n = len(inputs) // 2
    fc = ";".join(filt) + ";" + "".join(f"[a{k}]" for k in range(n)) + f"amix=inputs={n}:normalize=0,apad,atrim=0:{t:.3f}[o]"
    r = subprocess.run(["ffmpeg", "-v", "error", "-y"] + inputs + ["-filter_complex", fc, "-map", "[o]", out],
                       capture_output=True, text=True)
    if r.returncode != 0: return [f"render failed: {r.stderr.strip()[:200]}"]
    print(json.dumps({"render": out, "render_sha256": hashlib.sha256(open(out, "rb").read()).hexdigest(),
                      "render_dur_s": round(_probe_dur(out) or 0, 3), "expected_dur_s": round(t, 3)}))
    return []


def cmd_feel_note(note, instance, listen):
    """Strict known-key submit note (UNIT-AUDIO-FEEL r6): heading/
    table/checkbox/zero-width duplicate seams_changed, heading FAILED
    result, table render_sha256, FAILED/negated/banana results,
    status FAILED and extra banana sealed before. Counts and sha
    bind to the listen record; filename binds to the instance."""
    if not note or not os.path.isfile(note):
        return [f"note {note!r} missing"]
    # MINTGATE: the layer-contract form <instance>.files/submit.md binds the
    # instance through its directory name; the legacy inbox form through the file name.
    _contract = (os.path.basename(note) == "submit.md"
                 and os.path.basename(os.path.dirname(os.path.abspath(note))) == f"{instance}.files")
    if os.path.basename(note) != f"{instance}-submit.md" and not _contract:
        return [f"note filename {os.path.basename(note)!r} != {instance}-submit.md"]
    ls = [l.rstrip("\n") for l in open(note, encoding="utf-8")]
    keys = ("instance", "seams_changed", "seams_kept", "render_sha256", "result")
    errs, vals = [], {}
    for l in ls:
        if not l.strip():
            continue
        m = re.fullmatch(r"(instance|seams_changed|seams_kept|render_sha256|result): (\S.*)", l)
        if not m:
            errs.append(f"note carries unknown/contradictory line: {l!r}")
        elif m.group(1) in vals:
            errs.append(f"note duplicate key {m.group(1)}")
        else:
            vals[m.group(1)] = m.group(2).strip()
    for k in keys:
        if k not in vals:
            errs.append(f"note {k}: line missing")
    if errs:
        return errs
    if vals["instance"] != instance:
        errs.append(f"note instance {vals['instance']!r} != {instance!r}")
    try:
        L = load(listen)
        seams = L["seams"]
        changed = sum(1 for x in seams if x.get("verdict") == "changed")
        kept = sum(1 for x in seams if x.get("verdict") == "kept")
    except Exception as e:
        return errs + [f"listen record unreadable/strict JSON refused: {e}"]
    if vals["seams_changed"] != str(changed):
        errs.append(f"note seams_changed {vals['seams_changed']!r} != listen {changed}")
    if vals["seams_kept"] != str(kept):
        errs.append(f"note seams_kept {vals['seams_kept']!r} != listen {kept}")
    if vals["render_sha256"] != L.get("render_sha256"):
        errs.append("note render_sha256 != listen render_sha256")
    res = vals["result"]
    if re.search(r"(?i)\b(failed|fail|failure|error|blocked|nothing)\b", res):
        errs.append(f"note result {res!r} reports failure on a submit note")
    elif re.search(r"(?i)\b(not|no|never|without)\s+(?:\w+\s+)?"
                   r"(tuned|listened|done|checked|sealed|submitted)\b", res):
        errs.append(f"note result {res!r} is a negated result")
    elif not re.search(r"(?i)\b(tuned|listened|done|checked|sealed|submitted|"
                       r"complete|completed|passed|verified|recorded)\b", res):
        errs.append(f"note result {res!r} is not a positive result line")
    if distinct_words(res) < 3:
        errs.append("note result has fewer than 3 distinct words")
    return errs

# ----------------------------------------------------------------- selftest
def selftest():
    d = tempfile.mkdtemp(); n = ok = 0
    import itertools; seq = itertools.count()
    def t(cond, label):
        nonlocal n, ok
        n += 1; ok += bool(cond); print(("PASS " if cond else "FAIL ") + label)
    take = os.path.join(d, "takes", "b1.wav"); os.makedirs(os.path.dirname(take))
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=f=440:r=8000", "-t", "2", take], check=True)
    sha = hashlib.sha256(open(take, "rb").read()).hexdigest()
    items = [{"id": "w1", "w": "hello", "t0": 0.1, "t1": 0.6}, {"id": "w2", "w": "world", "t0": 0.7, "t1": 1.4}]
    entry = {"id": "e1", "take": "b1.wav", "take_sha256": sha, "take_dur_s": 2.0, "transcript": "hello world",
             "words": {"take_sha256": sha, "items": items},
             "provenance": {"source": "tts run 7", "generator": "tts-x", "voice": "stage-voice"}}
    man = os.path.join(d, "m.json"); json.dump({"entries": [entry]}, open(man, "w"))
    good_audio = {"take": "b1.wav", "take_sha256": sha, "take_dur_s": 2.0, "lead_s": 0.0, "tail_s": 0.2,
                  "transcript": "hello world", "words": {"take_sha256": sha, "items": items}}
    def unit(audio, text="hello world", extra=None):
        bs = [{"id": "b0", "text": "x", "audio": {"silent_s": 1.0}}, {"id": "b1", "text": text, "audio": audio}]
        if extra: bs += extra
        p = os.path.join(d, f"u{next(seq)}.json"); json.dump({"schema": "compartments/3", "unit": {"id": "u", "beats": bs}}, open(p, "w")); return p
    tr = os.path.join(d, "takes")
    t(cmd_link(unit(good_audio), "b1", man, "e1", "stage-voice", tr, 0.0, 0.2) == [], "good link accepted (lead/tail equal the minted plan values)")
    big = dict(good_audio, lead_s=999.0)
    t(cmd_link(unit(big), "b1", man, "e1", "stage-voice", tr, 0.0, 0.2) != [], "lead_s 999 vs minted 0 refused (Noema link r2 d1)")
    t(cmd_link(unit(good_audio), "b1", man, "e1", "stage-voice", tr) != [], "tail_s 0.2 with no plan value (default 0/0) refused")
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()) as so:
        r = cmd_beat_index(unit(good_audio), "b1")
    t(r == [] and so.getvalue().strip() == "1", "beat-index resolves b1 to index 1")
    t(cmd_beat_index(unit(good_audio), "b9") != [], "beat-index refuses a missing id")
    t(cmd_beat_index(unit(good_audio, extra=[{"id": "b1"}]), "b1") != [], "beat-index refuses a duplicate id")
    lit = {"take": "b1.wav", "sha": sha, "duration_s": 2.0, "words": items}
    t(cmd_link(unit(lit), "b1", man, "e1", "stage-voice") != [], "old literal output shape refused as a finding, no traceback (Noema r1 step 2)")
    shifted = json.loads(json.dumps(good_audio)); shifted["words"]["items"][0]["t0"] = 0.3
    t(cmd_link(unit(shifted), "b1", man, "e1", "stage-voice") != [], "shifted onsets inside duration refused (Noema r1 step 3)")
    zero = json.loads(json.dumps(good_audio)); zero["take_sha256"] = "0" * 64; zero["words"]["take_sha256"] = "0" * 64
    t(cmd_link(unit(zero), "b1", man, "e1", "stage-voice") != [], "invented all-zero sha refused (Noema r1 step 3)")
    t(cmd_link(unit({"silent_s": 2.0}), "b1", man, "e1", "stage-voice") != [], "silent_s as a link refused (Noema r1 step 3)")
    past = json.loads(json.dumps(good_audio)); past["words"]["items"][1]["t1"] = 2.5
    t(cmd_link(unit(past), "b1", man, "e1", "stage-voice") != [], "word past take end refused")
    noprov = dict(entry); noprov["provenance"] = {}
    man2 = os.path.join(d, "m2.json"); json.dump({"entries": [noprov]}, open(man2, "w"))
    t(cmd_link(unit(good_audio), "b1", man2, "e1", "stage-voice", None, 0.0, 0.2) != [], "manifest entry without provenance refused (Noema r1 d5)")
    t(cmd_link(unit(good_audio), "b1", man, "e1", "final-clone", None, 0.0, 0.2) != [], "wrong-stage voice refused (Noema r1 standards)")
    # Noema link r6 plants
    t(cmd_link(unit(dict(good_audio, lead_s=999.0)), "b1", man, "e1", "stage-voice", tr, 999.0, 0.2, lead_max=1.0, tail_max=1.0) != [],
      "minted lead 999 above standards max refused (r6)")
    extra_key = json.loads(json.dumps(good_audio)); extra_key["words"]["items"][0]["banana"] = 1
    manx = json.loads(json.dumps(entry)); manx["words"]["items"][0]["banana"] = 1
    man4 = os.path.join(d, "m4.json"); json.dump({"entries": [manx]}, open(man4, "w"))
    t(cmd_link(unit(extra_key), "b1", man4, "e1", "stage-voice", tr, 0.0, 0.2) != [],
      "word item extra key refused (r6)")
    text_take = os.path.join(d, "takes", "text.wav"); open(text_take, "w").write("not audio at all")
    tsha = hashlib.sha256(open(text_take, "rb").read()).hexdigest()
    tentry = dict(entry, take="text.wav", take_sha256=tsha, words={"take_sha256": tsha, "items": items})
    man5 = os.path.join(d, "m5.json"); json.dump({"entries": [tentry]}, open(man5, "w"))
    taudio = dict(good_audio, take="text.wav", take_sha256=tsha, words={"take_sha256": tsha, "items": items})
    t(cmd_link(unit(taudio), "b1", man5, "e1", "stage-voice", tr, 0.0, 0.2) != [],
      "text-bytes take with matching hash refused by probe (r6)")
    open(take, "ab").write(b"tamper")
    t(cmd_link(unit(good_audio), "b1", man, "e1", "stage-voice", tr, 0.0, 0.2) != [], "take file not matching sha refused")
    t(cmd_ready_link(unit(good_audio), "b1", man, "e1") == [], "ready-link accepts filled beat + registered take")
    t(cmd_ready_link(unit(good_audio, text=""), "b1", man, "e1") != [], "ready-link: empty beat.text refused even with an old audio.transcript (Noema r4)")
    t(cmd_ready_link(unit({}, text=""), "b1", man, "e1") != [], "ready-link refuses a beat with no text (Noema r1 step 1)")
    t(cmd_ready_link(unit(good_audio), "b1", man, "nope") != [], "ready-link refuses an unregistered take (Noema r1 step 1)")
    # Noema BEAT-AUDIO-LINK r3 plants
    t(cmd_ready_link(unit(good_audio, text="completely different words"), "b1", man, "e1") != [], "ready-link refuses manifest transcript != beat text at claim (r3)")
    badentry = dict(entry); badentry["transcript"] = "other words"
    man3 = os.path.join(d, "m3.json"); json.dump({"entries": [badentry]}, open(man3, "w"))
    t(cmd_ready_link(unit(good_audio), "b1", man3, "e1") != [], "ready-link refuses wrong manifest transcript (r3)")
    ln = os.path.join(d, "link-note.md")
    def lnote(**over):
        v = {"instance": "I-1", "take_sha256": sha, "manifest_entry": "e1",
             "provenance": "tts run 7 / tts-x", "voice": "stage-voice", "result": "linked take words proven"}
        v.update(over); open(ln, "w").write("".join(f"{k}: {x}\n" for k, x in v.items())); return ln
    t(cmd_link_note(lnote(), "I-1", man, "e1", "stage-voice") == [], "link-note good note accepted (r3)")
    t(cmd_link_note(lnote(take_sha256="0" * 64, manifest_entry="WRONG", provenance="banana", voice="clone-voice"),
                    "I-1", man, "e1", "stage-voice") != [], "link-note fake sha/entry/provenance/voice refused (r3 plant)")
    t(cmd_link_note(lnote(voice="clone-voice"), "I-1", man, "e1", "stage-voice") != [], "link-note voice != current_voice refused (r3)")
    lnote(); open(ln, "a").write("voice: clone-voice\n")
    t(cmd_link_note(ln, "I-1", man, "e1", "stage-voice") != [], "link-note duplicate voice line refused (r3)")
    # Noema BEAT-AUDIO-LINK r4 plants
    def man_of(ent, name):
        p = os.path.join(d, name); json.dump({"entries": [ent]}, open(p, "w")); return p
    banana = [{"id": "w1", "w": "banana", "t0": 1.9, "t1": 1.9},
              {"id": "w1", "w": "split", "t0": 1.9, "t1": 1.9},
              {"id": "w1", "w": "empty", "t0": 0, "t1": 0}]
    bent = dict(entry, words={"take_sha256": sha, "items": banana})
    baud = dict(good_audio, words={"take_sha256": sha, "items": banana})
    t(cmd_link(unit(baud), "b1", man_of(bent, "mb.json"), "e1", "stage-voice", None, 0.0, 0.2) != [],
      "banana/split/empty duplicate-id zero-span items copied from manifest refused (r4 d1)")
    t(cmd_ready_link(unit(baud), "b1", man_of(bent, "mb.json"), "e1") != [],
      "ready-link refuses the banana manifest at claim (r4)")
    over = [{"id": "w1", "w": "hello", "t0": 0.1, "t1": 0.9}, {"id": "w2", "w": "world", "t0": 0.7, "t1": 1.4}]
    oent = dict(entry, words={"take_sha256": sha, "items": over})
    oaud = dict(good_audio, words={"take_sha256": sha, "items": over})
    t(cmd_link(unit(oaud), "b1", man_of(oent, "mo.json"), "e1", "stage-voice", None, 0.0, 0.2) != [],
      "overlapping word spans refused (r4)")
    notr = dict(entry); del notr["transcript"]
    t(cmd_ready_link(unit(good_audio), "b1", man_of(notr, "mnt.json"), "e1") != [],
      "ready-link refuses a manifest entry with no transcript (r4)")
    t(cmd_link(unit(good_audio), "b1", man_of(notr, "mnt.json"), "e1", "stage-voice", None, 0.0, 0.2) != [],
      "link refuses a manifest entry with no transcript (r4)")
    wsha = dict(entry, words={"take_sha256": "f" * 64, "items": items})
    t(cmd_ready_link(unit(good_audio), "b1", man_of(wsha, "mws.json"), "e1") != [],
      "ready-link refuses words.take_sha256 != take_sha256 (r4)")
    # take escaping take_root: same bytes outside the root, three spellings
    outside = os.path.join(d, "outside.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=f=440:r=8000", "-t", "2", outside], check=True)
    osha = hashlib.sha256(open(outside, "rb").read()).hexdigest()
    for label, tpath in (("../outside.wav", "../outside.wav"), ("absolute path", outside)):
        eent = dict(entry, take=tpath, take_sha256=osha, words={"take_sha256": osha, "items": items})
        eaud = dict(good_audio, take=tpath, take_sha256=osha, words={"take_sha256": osha, "items": items})
        t(cmd_link(unit(eaud), "b1", man_of(eent, "me.json"), "e1", "stage-voice", tr, 0.0, 0.2) != [],
          f"take escaping take_root via {label} refused (r4)")
    link_in = os.path.join(tr, "link.wav")
    if os.path.lexists(link_in): os.remove(link_in)
    os.symlink(outside, link_in)
    sent = dict(entry, take="link.wav", take_sha256=osha, words={"take_sha256": osha, "items": items})
    saud = dict(good_audio, take="link.wav", take_sha256=osha, words={"take_sha256": osha, "items": items})
    t(cmd_link(unit(saud), "b1", man_of(sent, "msy.json"), "e1", "stage-voice", tr, 0.0, 0.2) != [],
      "take escaping take_root via symlink refused (r4)")
    # pause_after_s bounds + preservation
    for pv in (999, -5):
        paud = dict(good_audio, pause_after_s=pv)
        t(cmd_link(unit(paud), "b1", man, "e1", "stage-voice", None, 0.0, 0.2, 0.0, 2.0, str(pv)) != [],
          f"pause_after_s {pv} outside the A12 range refused (r4)")
    paud = dict(good_audio, pause_after_s=0.4)
    t(cmd_link(unit(paud), "b1", man, "e1", "stage-voice", None, 0.0, 0.2, 0.0, 2.0, "0.4") == [],
      "pause_after_s inside A12 and preserved from mint accepted (r4)")
    t(cmd_link(unit(good_audio), "b1", man, "e1", "stage-voice", None, 0.0, 0.2, 0.0, 2.0, "0.4") != [],
      "pause_after_s dropped by a re-link refused (r4)")
    t(cmd_link(unit(paud), "b1", man, "e1", "stage-voice", None, 0.0, 0.2, 0.0, 2.0, "none") != [],
      "pause_after_s invented by a link refused (r4)")
    t(cmd_ready_unit(unit(good_audio), set()) != [], "ready-unit refuses a silent_s beat not named silent (Noema feel r1 step 1)")
    t(cmd_ready_unit(unit(good_audio), {"b0"}) == [], "ready-unit accepts when the silent beat is named")
    # pauses
    def pu(p1, p2=None, junk=None):
        a1 = dict(good_audio); a2 = dict(good_audio, take="b2.wav")
        if p1 is not None: a1["pause_after_s"] = p1
        if p2 is not None: a2["pause_after_s"] = p2
        bs = [{"id": "b1", "audio": a1}, {"id": "b2", "audio": a2}, {"id": "b3", "audio": {"silent_s": 1.0}}]
        if junk: bs[0]["note"] = junk
        bs[1]["audio"]["pause_after_s"] = p2 if p2 is not None else bs[1]["audio"].get("pause_after_s")
        if p2 is None: bs[1]["audio"].pop("pause_after_s", None)
        p = os.path.join(d, f"p{next(seq)}.json"); json.dump({"unit": {"beats": bs}}, open(p, "w")); return p
    rend = os.path.join(d, "r.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=f=300:r=8000", "-t", "3", rend], check=True)
    rsha = hashlib.sha256(open(rend, "rb").read()).hexdigest()
    def lis(seams, render=rend, rs=None, rd=3.0):
        p = os.path.join(d, f"l{next(seq)}.json")
        json.dump({"instance": "I-1", "unit": "u1", "render": render, "render_sha256": rs or rsha, "render_dur_s": rd, "seams": seams}, open(p, "w")); return p
    bef = pu(0.3, 0.3)
    S = lambda a, v, o, nw, why="rhythm sits right here": {"after": a, "verdict": v, "old": o, "new": nw, "why": why}
    good_l = lis([S("b1", "changed", 0.3, 0.6, "lands too soon after question"), S("b2", "kept", 0.3, 0.3)])
    t(cmd_pauses(bef, pu(0.6, 0.3), 0.0, 2.0, good_l) == [], "good pause change with listen record accepted")
    t(cmd_pauses(bef, pu(30, 30), 0.0, 2.0, lis([S("b1", "changed", 0.3, 30, "a b c"), S("b2", "changed", 0.3, 30, "a b c")])) != [],
      "30 s pauses refused by range (Noema feel r1 d1)")
    t(cmd_pauses(bef, pu(None, None), 0.0, 2.0, lis([S("b1", "changed", 0.3, None, "a b c"), S("b2", "changed", 0.3, None, "a b c")])) != [],
      "missing pause_after_s refused (Noema feel r1 d1)")
    t(cmd_pauses(bef, pu("long", 0.3), 0.0, 2.0, good_l) != [], "string pause is a finding, not a crash (Noema feel r1 d1)")
    t(cmd_pauses(bef, pu(0.3, 0.3), 0.0, 2.0, lis([])) != [], "no-change diff with no listen record refused (Noema feel r1 d5)")
    t(cmd_pauses(bef, pu(0.3, 0.3), 0.0, 2.0, lis([S("b1", "kept", 0.3, 0.3), S("b2", "kept", 0.3, 0.3)])) == [],
      "no-change diff with every seam listened-and-kept accepted")
    t(cmd_pauses(bef, pu(0.6, 0.3), 0.0, 2.0, lis([S("b1", "changed", 0.3, 0.6, "x"), S("b2", "kept", 0.3, 0.3)])) != [],
      "changed seam without a real why refused")
    t(cmd_pauses(bef, pu(0.6, 0.3), 0.0, 2.0, lis([S("b1", "changed", 0.3, 0.6, "banana banana banana"), S("b2", "kept", 0.3, 0.3)])) != [],
      "changed seam why 'banana banana banana' refused: distinct words (Noema feel r2 d1)")
    t(cmd_pauses(bef, pu(0.6, 0.3), 0.0, 2.0, lis([S("b1", "kept", 0.3, 0.3), S("b2", "kept", 0.3, 0.3)])) != [],
      "listen record lying about a change refused")
    t(cmd_pauses(bef, pu(0.6, 0.3), 0.0, 2.0, lis([S("b1", "changed", 0.3, 0.6, "lands too soon here"), S("b2", "kept", 0.3, 0.3)], rs="f" * 64)) != [],
      "render sha mismatch refused (listen never happened on this file)")
    t(cmd_pauses(bef, pu(0.6, 0.3), 0.0, 2.0, lis([S("b1", "changed", 0.3, 0.6, "lands too soon here"), S("b2", "kept", 0.3, 0.3)], render=os.path.join(d, "none.wav"))) != [],
      "missing render file refused")
    t(cmd_pauses(bef, pu(0.6, 0.3, junk="x"), 0.0, 2.0, good_l) != [], "a change outside pause_after_s refused")
    last = pu(0.3, 0.3); dd = json.load(open(last)); dd["unit"]["beats"][2]["audio"]["pause_after_s"] = 1.0; json.dump(dd, open(last, "w"))
    t(cmd_pauses(bef, last, 0.0, 2.0, lis([S("b1", "kept", 0.3, 0.3), S("b2", "kept", 0.3, 0.3)])) != [], "pause on the last beat refused")
    last0 = pu(0.3, 0.3); dd = json.load(open(last0)); dd["unit"]["beats"][2]["audio"]["pause_after_s"] = 0; json.dump(dd, open(last0, "w"))
    t(cmd_pauses(bef, last0, 0.0, 2.0, lis([S("b1", "kept", 0.3, 0.3), S("b2", "kept", 0.3, 0.3)])) != [], "last-beat pause_after_s 0 refused (UNIT-AUDIO-FEEL r5)")
    ru = os.path.join(d, "ru.json")
    json.dump({"unit": {"beats": [{"id": "b1", "audio": dict(good_audio, take="r.wav", take_sha256=rsha, take_dur_s=3.0, pause_after_s=0.5)},
                                  {"id": "b2", "audio": {"silent_s": 1.0}}]}}, open(ru, "w"))
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()) as so:
        rr = cmd_render(ru, d, os.path.join(d, "out.wav"))
    t(rr == [] and abs(json.loads(so.getvalue())["render_dur_s"] - 4.7) < 0.05, "render lays out take + pause + silent beat (4.7 s)")
    json.dump({"unit": {"beats": [{"id": "b1", "audio": dict(good_audio, take="r.wav", take_sha256=rsha, take_dur_s=3.0, pause_after_s=0.5)},
                                  {"id": "b2", "audio": dict(good_audio, take="r.wav", take_sha256=rsha, take_dur_s=3.0)}]}}, open(ru, "w"))
    with contextlib.redirect_stdout(io.StringIO()) as so:
        rr = cmd_render(ru, d, os.path.join(d, "out3.wav"))
    t(rr == [] and abs(json.loads(so.getvalue())["render_dur_s"] - 6.9) < 0.05, "render lays out two takes (+0.2 tail each) + pause (6.9 s)")
    json.dump({"unit": {"beats": [{"id": "b1", "audio": {"take": "none.wav"}}]}}, open(ru, "w"))
    t(cmd_render(ru, d, os.path.join(d, "out2.wav")) != [], "render refuses a missing take file")

    # UNIT-AUDIO-FEEL r6 plants
    dup_p = os.path.join(d, "dup.json")
    open(dup_p, "w").write('{"unit": {"beats": [{"id": "b1", "audio": '
                           '{"pause_after_s": 5.0, "pause_after_s": 0.6}}]}}')
    try:
        load(dup_p); dup_ok = False
    except Usage:
        dup_ok = True
    t(dup_ok, "r6: duplicate JSON pause_after_s refused")
    fab = pu(0.9, 0.9)
    fab_l = lis([S("b1", "changed", 0.9, 0.6, "lands too soon here"), S("b2", "kept", 0.3, 0.3)])
    bef_sha = hashlib.sha256(open(bef, "rb").read()).hexdigest()
    t(cmd_pauses(fab, pu(0.6, 0.3), 0.0, 2.0, fab_l, before_sha256=bef_sha) != [],
      "r6: fabricated before snapshot refused by minted source sha")
    t(cmd_pauses(bef, pu(0.6, 0.3), 0.0, 2.0, good_l, before_sha256=bef_sha,
                 instance="I-1", unit_id="u1") == [],
      "r6: honest before-sha/instance/unit bound pauses accepted")
    bad_l = lis([S("b1", "changed", 0.3, 0.6, "lands too soon here"), S("b2", "kept", 0.3, 0.3)])
    lj = json.load(open(bad_l)); lj["banana"] = 1; json.dump(lj, open(bad_l, "w"))
    t(cmd_pauses(bef, pu(0.6, 0.3), 0.0, 2.0, bad_l) != [],
      "r6: listen extra banana key refused")
    lj = json.load(open(good_l)); lj["instance"] = "WRONG"; json.dump(lj, open(bad_l, "w"))
    t(cmd_pauses(bef, pu(0.6, 0.3), 0.0, 2.0, bad_l, instance="I-1") != [],
      "r6: listen wrong instance refused")
    seam_bool = lis([{"after": "b1", "verdict": "changed", "old": 0.3, "new": True,
                      "why": "lands too soon here"}, S("b2", "kept", 0.3, 0.3)])
    t(cmd_pauses(bef, pu(1.0, 0.3), 0.0, 2.0, seam_bool) != [],
      "r6: seam new true against pause 1.0 refused")
    seam_extra = lis([dict(S("b1", "changed", 0.3, 0.6, "lands too soon here"), banana=1),
                      S("b2", "kept", 0.3, 0.3, why="banana")])
    t(cmd_pauses(bef, pu(0.6, 0.3), 0.0, 2.0, seam_extra) != [],
      "r6: seam extra key and kept why banana refused")
    zero_u = unit(dict(good_audio, take_sha256="0" * 64,
                       words={"take_sha256": "0" * 64, "items": items}))
    t(cmd_ready_unit(zero_u, {"b0"}) != [], "r6: ready-unit all-zero take_sha256 refused")
    esc_u = unit(dict(good_audio, take="../outside.wav"))
    t(cmd_ready_unit(esc_u, {"b0"}) != [], "r6: ready-unit take escaping take_root refused")
    t(cmd_ready_unit(unit(good_audio), {"banana"}) != [],
      "r6: ready-unit silent-ok banana id refused")
    _ra = ["ready-unit", "u.json", "--silent-ok", "--take-root", "takes"]
    t(silent_ok_arg(_ra) == set() and opt(_ra, "--take-root") == "takes",
      "w3b L146: empty --silent-ok before --take-root reads as the empty list, take-root kept")
    t(silent_ok_arg(["ready-unit", "u.json", "--silent-ok"]) == set(),
      "w3b L146: trailing empty --silent-ok reads as the empty list")
    t(silent_ok_arg(["ready-unit", "u.json", "--silent-ok", "b0,b2", "--take-root", "takes"]) == {"b0", "b2"},
      "w3b L146: filled --silent-ok list still read")
    dup_beat = pu(0.3, 0.3); dd = json.load(open(dup_beat))
    dd["unit"]["beats"][1]["id"] = "b1"; json.dump(dd, open(dup_beat, "w"))
    t(cmd_pauses(bef, dup_beat, 0.0, 2.0, good_l) != [],
      "r6: duplicate beat id refused")
    trunc = pu(0.6, 0.3); dd = json.load(open(trunc))
    dd["unit"]["beats"][0]["dur_s"] = 0.01; json.dump(dd, open(trunc, "w"))
    t(cmd_pauses(bef, trunc, 0.0, 2.0, good_l) != [],
      "r6: dur_s 0.01 truncating the take refused")
    baddur = pu(0.6, 0.3); dd = json.load(open(baddur))
    dd["unit"]["beats"][0]["audio"]["take_dur_s"] = 999; json.dump(dd, open(baddur, "w"))
    t(cmd_pauses(bef, baddur, 0.0, 2.0, good_l) != [],
      "r6: take_dur_s 999 refused")
    timed = pu(0.6, 0.3); dd = json.load(open(timed))
    dd["unit"]["beats"][0]["start_time"] = 4; json.dump(dd, open(timed, "w"))
    t(cmd_pauses(bef, timed, 0.0, 2.0, good_l) != [],
      "r6: stored start_time refused")
    fn = os.path.join(d, "I-1-submit.md")
    note_ok = (f"instance: I-1\nseams_changed: 1\nseams_kept: 1\n"
               f"render_sha256: {rsha}\nresult: pauses tuned by ear done\n")
    open(fn, "w").write(note_ok)
    t(cmd_feel_note(fn, "I-1", good_l) == [], "r6: honest feel-note accepted")
    for extra in ("## seams_changed: 999\n", "| seams_changed | 999 |\n",
                  "- [ ] seams_changed: 999\n", "seams_changed\u200b: 999\n",
                  "## result: FAILED\n", "| render_sha256 | deadbeef |\n",
                  "status: FAILED\n", "banana: split\n", "the work FAILED\n"):
        open(fn, "w").write(note_ok + extra)
        t(cmd_feel_note(fn, "I-1", good_l) != [],
          f"r6: feel-note strict refuses {extra.strip()!r}")
    for res in ("FAILED nothing tuned today", "banana orange grape",
                "not tuned not listened not done"):
        open(fn, "w").write(note_ok.replace("pauses tuned by ear done", res))
        t(cmd_feel_note(fn, "I-1", good_l) != [],
          f"r6: feel-note result {res!r} refused")
    open(os.path.join(d, "banana.md"), "w").write(note_ok)
    t(cmd_feel_note(os.path.join(d, "banana.md"), "I-1", good_l) != [],
      "r6: feel-note banana.md refused")
    os.makedirs(os.path.join(d, "I-1.files"), exist_ok=True)
    open(os.path.join(d, "I-1.files", "submit.md"), "w").write(note_ok)
    t(cmd_feel_note(os.path.join(d, "I-1.files", "submit.md"), "I-1", good_l) == [],
      "MINTGATE: contract path I-1.files/submit.md accepted")
    os.makedirs(os.path.join(d, "I-2.files"), exist_ok=True)
    open(os.path.join(d, "I-2.files", "submit.md"), "w").write(note_ok)
    t(cmd_feel_note(os.path.join(d, "I-2.files", "submit.md"), "I-1", good_l) != [],
      "MINTGATE: another instance's .files/submit.md refused")
    print(f"audio_checks selftest {ok}/{n}")
    return 0 if ok == n else 1


def opt(a, name, default=None):
    if name in a:
        i = a.index(name)
        if i + 1 >= len(a): raise Usage(f"{name} needs a value")
        return a[i + 1]
    return default


def silent_ok_arg(a):
    # fixbind-w3b (HARDENING L146, owner major L3xI3=9): the minted command is
    # `--silent-ok <silent_beats> --take-root R`; an honest all-speech unit
    # fills silent_beats empty, and the old opt() read consumed `--take-root`
    # as the silent list and refused the claim. A flag-shaped or missing value
    # is the empty list.
    if "--silent-ok" not in a: return set()
    i = a.index("--silent-ok")
    v = a[i + 1] if i + 1 < len(a) and not a[i + 1].startswith("--") else ""
    return set(filter(None, v.split(",")))


def main(a):
    try:
        if a[:1] == ["--selftest"]: return selftest()
        if len(a) >= 3 and a[0] == "beat-index": errs = cmd_beat_index(a[1], a[2])
        elif len(a) >= 3 and a[0] == "ready-link":
            errs = cmd_ready_link(a[1], a[2], opt(a, "--manifest"), opt(a, "--entry"))
        elif len(a) >= 2 and a[0] == "link-note":
            if not opt(a, "--voice"): raise Usage("link-note needs --voice <current voice standard>")
            errs = cmd_link_note(a[1], opt(a, "--instance"), opt(a, "--manifest"), opt(a, "--entry"), opt(a, "--voice"))
        elif len(a) >= 3 and a[0] == "link":
            if not opt(a, "--voice"): raise Usage("link needs --voice <current voice standard>")
            errs = cmd_link(a[1], a[2], opt(a, "--manifest"), opt(a, "--entry"), opt(a, "--voice"), opt(a, "--take-root"),
                            float(opt(a, "--lead", 0)), float(opt(a, "--tail", 0)),
                            float(opt(a, "--pause-min")) if opt(a, "--pause-min") is not None else None,
                            float(opt(a, "--pause-max")) if opt(a, "--pause-max") is not None else None,
                            opt(a, "--pause"),
                            float(opt(a, "--lead-max")) if opt(a, "--lead-max") is not None else None,
                            float(opt(a, "--tail-max")) if opt(a, "--tail-max") is not None else None)
        elif len(a) >= 2 and a[0] == "ready-unit":
            errs = cmd_ready_unit(a[1], silent_ok_arg(a), opt(a, "--take-root"))
        elif len(a) >= 2 and a[0] == "render":
            errs = cmd_render(a[1], opt(a, "--take-root"), opt(a, "--out"))
        elif len(a) >= 3 and a[0] == "pauses":
            errs = cmd_pauses(a[1], a[2], float(opt(a, "--min")), float(opt(a, "--max")),
                              opt(a, "--listen"), opt(a, "--before-sha256"),
                              opt(a, "--instance"), opt(a, "--unit"),
                              opt(a, "--take-root"))
        elif len(a) >= 2 and a[0] == "feel-note":
            errs = cmd_feel_note(a[1], opt(a, "--instance"), opt(a, "--listen"))
        else:
            print(__doc__); return 2
    except (Usage, TypeError, ValueError) as e:
        print(f"audio_checks: {e}", file=sys.stderr); return 2
    for e in errs: print(e)
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
