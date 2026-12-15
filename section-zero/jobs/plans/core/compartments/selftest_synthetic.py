#!/usr/bin/env python3
"""Synthetic selftest for compartments_core: a tiny 2-unit video with NO episode names.

Good video passes with 0 findings; resolution, audio-swap re-timing and one-standard re-timing are
checked numerically; then every check id in CHECKS has at least one planted bad case that must produce a
finding with THAT check id (not just any finding).
"""
import copy
import json

import compartments_core as core

STDS = {'lead-in': -0.25, 'land': -0.02, 'gap': 0.3,
        'pulse_min_spacing_s': 0.5, 'pulse_duration_s': 0.4}
SHA_A1, SHA_A2, SHA_B1 = 'a' * 64, 'b' * 64, 'c' * 64


def take(name, sha, dur, n, pause=0.2):
    return {"take": f"takes/{name}.wav", "take_sha256": sha, "take_dur_s": dur, "lead_s": 0.25, "tail_s": 0.2,
            "pause_after_s": pause, "transcript": " ".join(f"w{i}" for i in range(1, n + 1)),
            "words": {"take_sha256": sha, "method": "synthetic",
                      "items": [{"id": f"{name}.w{i}", "w": f"w{i}", "t0": round(0.4 * (i - 1), 3),
                                 "t1": round(0.4 * (i - 1) + 0.3, 3)} for i in range(1, n + 1)]}}


def unit_a():
    return {"schema": "compartments/3", "unit": {
        "id": "u-a",
        "visual": {"background": {"asset": "bg-plain"}, "assets": {"bg-plain": {"kind": "background", "path": "bg.png"}, "s1": {"kind": "sfx", "path": "s1.wav"}}, "carry_out": [{"node": "dot", "state": {"on": True}}]},
        "sfx": [{"id": "swoosh", "asset": "s1", "at": ["@a2", 0.0]}],
        "nodes": [{"id": "title", "time": [["@a1", 0.5], ["@a2", 1.0]]}],
        "beats": [
            {"id": "a1", "audio": take("a1", SHA_A1, 3.0, 7),
             "sfx": [{"id": "tick", "asset": "s2", "at": {"word": "a1.w3", "off": 0.0}}],
             "visual": {
                 "camera": {"keys": [{"at": 0.0}, {"at": {"word": "a1.w2", "off": "std:land"}}]},
                 "layers": [
                     {"id": "dot", "time": [{"word": "a1.w1", "off": "std:lead-in"}, {"voice_end": True}]},
                     {"id": "glow", "time": [{"ref": "camera.key:1", "off": "std:gap"},
                                             {"take": "a1", "edge": "end"}]},
                     {"id": "flash", "at": {"ref": "glow.start", "off": 0.1},
                      "time": [{"ref": "glow.start", "off": 0.0}, 2.5]}]}},
            {"id": "a2", "audio": take("a2", SHA_A2, 2.0, 4, pause=0.0),
             "visual": {"background": {"asset": "bg-dark"},
                        "layers": [{"id": "bar", "time": [{"open": "a2"}, 2.0]}]}}]}}


def unit_b():
    return {"schema": "compartments/3", "unit": {
        "id": "u-b",
        "visual": {"background": {"asset": "bg-plain"}, "carry_in": [{"node": "dot", "state": {"on": True}}]},
        "beats": [
            {"id": "b1", "audio": take("b1", SHA_B1, 2.5, 5),
             "visual": {"layers": [{"id": "ring", "time": [{"word": "b1.w2", "off": 0.0}, 2.0]}]}},
            {"id": "b2", "audio": {"silent_s": 1.5}, "visual": {"layers": [{"id": "hold", "time": [0.0, 1.5]}]}}]}}


def root():
    return {"schema": "compartments/3", "video": {
        "units": [{"id": "u-a", "include": "u-a.json"}, {"id": "u-b", "include": "u-b.json"}],
        "assets": {"m1": {"kind": "music", "path": "m1.wav"}},
        "music": {"asset": "m1", "track": "continuous", "ducking": "derived-from-speech",
                  "anchors": [{"at": "@u-a", "bar": 1}, {"at": "@b1", "bar": 9}]},
        "master": {"lufs": -14}, "standards": "standards.json"}}


def ua(d): return d['unit']
def bt(d, i): return d['unit']['beats'][i]
def vis(d, i): return d['unit']['beats'][i]['visual']
def lay(d, i, j): return d['unit']['beats'][i]['visual']['layers'][j]
def aud(d, i): return d['unit']['beats'][i]['audio']
def words(d, i): return d['unit']['beats'][i]['audio']['words']['items']


def P(check, name, fn, base=unit_a, **kw):
    d = base()
    fn(d)
    return check, name, d, kw


FOREIGN = {'b1', 'b1.w2', 'ring', 'b2', 'hold'}

PLANTS = [
    P('C01', 'take longer than its beat container (dur_s declared)', lambda d: bt(d, 0).update(dur_s=2.5)),
    P('C01', 'negative lead', lambda d: aud(d, 0).update(lead_s=-0.1)),
    P('C02', 'word onset past take end', lambda d: words(d, 0)[6].update(t0=3.2, t1=3.4)),
    P('C03', 'word end past take end', lambda d: words(d, 0)[6].update(t1=3.3)),
    P('C04', 'word t0 > t1', lambda d: words(d, 0)[2].update(t0=1.0, t1=0.9)),
    P('C04', 'words out of order', lambda d: words(d, 0)[3].update(t0=0.1, t1=0.2)),
    P('C05', 'speech overlap within a beat', lambda d: words(d, 0)[3].update(t0=1.0)),
    P('C06', 'speech overlap between adjacent beats (negative pause)', lambda d: aud(d, 0).update(pause_after_s=-0.8)),
    P('C07', 'visual numeric time outside its beat', lambda d: lay(d, 1, 0)['time'].__setitem__(1, 2.9)),
    P('C07', 'sfx numeric time outside its beat', lambda d: bt(d, 0)['sfx'][0].update(at=9.0)),
    P('C08', 'pointer target missing (word)', lambda d: lay(d, 0, 0)['time'].__setitem__(0, {"word": "a1.w99"})),
    P('C08', 'pointer target missing (ref)', lambda d: lay(d, 0, 1)['time'].__setitem__(0, {"ref": "ghost.end"})),
    P('C09', 'pointer wrong type (word -> a layer id)', lambda d: lay(d, 0, 0)['time'].__setitem__(0, {"word": "glow"})),
    P('C09', 'pointer wrong type (ref -> a word)', lambda d: lay(d, 0, 1)['time'].__setitem__(0, {"ref": "a1.w2.end"})),
    P('C09', 'pointer wrong point (sfx has no key:3)', lambda d: lay(d, 0, 1)['time'].__setitem__(
        0, {"ref": "tick.key:3"})),
    P('C10', 'pointer outside the unit (word of u-b)', lambda d: lay(d, 0, 0)['time'].__setitem__(
        0, {"word": "b1.w2"}), foreign_ids=FOREIGN),
    P('C10', 'pointer outside the unit (unit: key)', lambda d: lay(d, 0, 0)['time'].__setitem__(
        0, {"unit": "u-b", "word": "b1.w2"})),
    P('C11', 'pointer cycle', lambda d: (lay(d, 0, 1)['time'].__setitem__(0, {"ref": "flash.start"}))),
    P('C12', 'chain never reaches a timed source', lambda d: lay(d, 0, 2)['time'].__setitem__(0, {"ref": "dot.end"})
      or lay(d, 0, 0)['time'].__setitem__(1, "carry")),
    P('C13', 'resolved time outside its container', lambda d: lay(d, 0, 1)['time'].__setitem__(
        0, {"ref": "camera.key:1", "off": 30.0})),
    P('C14', 'unknown standard', lambda d: lay(d, 0, 0)['time'][0].update(off='std:lead-inn')),
    P('C15', 'duplicate element id in the unit', lambda d: lay(d, 1, 0).update(id='dot')),
    P('C16', 'per-beat music', lambda d: bt(d, 1).update(music={"asset": "m1"})),
    P('C16', 'music as an sfx kind', lambda d: bt(d, 0)['sfx'][0].update(kind='music')),
    P('C16', 'root music split into tracks', lambda d: d['video'].update(music=[{"asset": "m1"}, {"asset": "m2"}]),
      base=root),
    P('C17', 'beat repeats the unit background', lambda d: vis(d, 0).update(background={"asset": "bg-plain"})),
    P('C17', 'no background anywhere', lambda d: ua(d)['visual'].pop('background')),
    P('C17', 'two backgrounds in a beat', lambda d: lay(d, 1, 0).update(role='background')),
    P('C18', 'word table outside its audio block', lambda d: bt(d, 0).update(words=aud(d, 0).pop('words'))),
    P('C18', 'words_ref to an onset file', lambda d: (aud(d, 0).pop('words'), aud(d, 0).update(words_ref='x.json'))),
    P('C18', 'duplicated audio block (copy in visual)', lambda d: vis(d, 0).update(audio=copy.deepcopy(aud(d, 0)))),
    P('C18', 'one take in two beats', lambda d: aud(d, 1).update(take=aud(d, 0)['take'])),
    P('C19', 'word table made from another take', lambda d: aud(d, 0)['words'].update(take_sha256='f' * 64)),
    P('C20', 'stored film time key', lambda d: lay(d, 1, 0).update(start_s=12.0)),
    P('C20', 'time neither number nor pointer', lambda d: lay(d, 1, 0)['time'].__setitem__(0, {"bar": 3})),
    P('C21', 'unit included twice', lambda d: d['video']['units'].append({"id": "u-a", "include": "u-a-old.json"}),
      base=root),
    P('C21', 'beats stored at video level', lambda d: d['video'].update(beats=[{"id": "a1"}]), base=root),
    P('C22', 'music anchored to a word', lambda d: d['video']['music']['anchors'].append({"at": {"word": "a1.w1"}}),
      base=root),
    P('C22', 'stored ducking keys', lambda d: d['video']['music'].update(duck_keys=[{"at": "@a1", "gain": 0.1}]),
      base=root),
    P('C23', 'carry_in != previous carry_out', lambda d: ua(d)['visual'].update(
        carry_in=[{"node": "dot", "state": {"on": False}}]), base=unit_b,
      prev_carry_out=[{"node": "dot", "state": {"on": True}}]),
    P('C24', 'beat without audio block', lambda d: bt(d, 1).pop('audio')),
    P('C25', 'wrong schema', lambda d: d.update(schema='visual-compartments/2')),
    P('C25', 'more than one unit in a unit file', lambda d: d.update(units=[d.pop('unit')])),
    P('C26', 'word with zero duration (t1 == t0)', lambda d: words(d, 0)[2].update(t1=words(d, 0)[2]['t0'])),
    P('C27', 'word tokens != transcript tokens (misspelt word)', lambda d: words(d, 0)[2].update(w='wrong')),
    P('C28', 'registered asset without kind', lambda d: ua(d)['visual']['assets']['bg-plain'].pop('kind')),
    P('C28', 'registered asset with unknown kind', lambda d: ua(d)['visual']['assets']['s1'].update(kind='hologram')),
    P('C28', 'root registered asset without kind', lambda d: d['video']['assets']['m1'].pop('kind'), base=root),
    P('C27', 'word tokens != transcript tokens (duplicated word)',
      lambda d: words(d, 0).insert(3, dict(words(d, 0)[2], id='a1.w3b', t0=1.1, t1=1.15))),
    # Noema BEAT-CHOREO-ADD r2: ghost target, kind camera, banana off/duration sealed clean
    P('C29', 'choreo ghost target + camera kind + banana off/duration',
      lambda d: bt(d, 0).update(choreo=[{"target": "ghost", "kind": "camera",
                                         "anchor": {"word": "nosuch", "off": "banana"},
                                         "duration": "banana"}])),
    P('C29', 'choreo target not a layer on the beat',
      lambda d: bt(d, 0).update(choreo=[{"target": "bar", "kind": "motion",
                                         "anchor": {"word": "a1.w2", "off": 0.0}, "duration": 0.3}])),
    P('C29', 'pulse on an unstressed onset',
      lambda d: bt(d, 0).update(choreo=[{"target": "dot", "kind": "pulse",
                                         "anchor": {"word": "a1.w2", "off": 0.0}, "duration": 0.3}])),
    P('C29', 'two pulses closer than pulse_min_spacing_s',
      lambda d: (words(d, 0)[1].update(stressed=True), words(d, 0)[2].update(stressed=True),
                 bt(d, 0).update(choreo=[
                     {"target": "dot", "kind": "pulse",
                      "anchor": {"word": "a1.w2", "off": 0.0}, "duration": 0.3},
                     {"target": "glow", "kind": "pulse",
                      "anchor": {"word": "a1.w3", "off": 0.0}, "duration": 0.3}]))),
    P('C29', 'pulse longer than pulse_duration_s',
      lambda d: (words(d, 0)[1].update(stressed=True),
                 bt(d, 0).update(choreo=[{"target": "dot", "kind": "pulse",
                                           "anchor": {"word": "a1.w2", "off": 0.0},
                                           "duration": 0.9}]))),
]


def check(d, **kw):
    if 'video' in d:
        return core.check_root(d)
    return core.check_unit(d, STDS, None, **kw)


def run():
    ok = True
    fa, res, U = core.check_unit(unit_a(), STDS, want_resolved=True)
    fb = core.check_unit(unit_b(), STDS, prev_carry_out=unit_a()['unit']['visual']['carry_out'])
    fr = core.check_root(root(), {'u-a': unit_a(), 'u-b': unit_b()})
    good = not fa and not fb and not fr
    print(f'{"PASSED " if good else "FAILED "} synthetic 2-unit video: {len(fa) + len(fb) + len(fr)} findings '
          f'{(fa + fb + fr)[:2]}')
    ok &= good
    # a1: w2 onset = 0.25 + 0.4 = 0.65; camera.key:1 = 0.63; glow.start = 0.93; flash.peak = 1.03
    # a2 opens at 0.25 + 3.0 + 0.2 + 0.2 = 3.65; title.end = 3.65 + 1.0
    exp = {'a1.camera.key:1': 0.63, 'glow.start': 0.93, 'flash.peak': 1.03, 'title.end': 4.65,
           'swoosh.at': 3.65, 'glow.end': 3.25, 'dot.end': 0.25 + 2.4 + 0.3}
    bad = {k: (res.get(k), v) for k, v in exp.items() if res.get(k) is None or abs(res[k] - v) > 1e-6}
    print(f'{"PASSED " if not bad else "FAILED "} resolution of numbers + 5 pointer kinds: {bad or exp}')
    ok &= not bad
    d2 = unit_a()
    for w in words(d2, 0):
        w['t0'] = round(w['t0'] + 0.1, 3)
        w['t1'] = round(w['t1'] + 0.1, 3)
    f2, r2, _ = core.check_unit(d2, STDS, want_resolved=True)
    sw = not f2 and abs(r2['glow.start'] - res['glow.start'] - 0.1) < 1e-6 and abs(r2['title.end'] - 4.65) < 1e-6
    print(f'{"PASSED " if sw else "FAILED "} audio swap re-times pointers: glow.start {res["glow.start"]} -> '
          f'{r2.get("glow.start")}, numbers stay: title.end {r2.get("title.end")}')
    ok &= sw
    f3, r3, _ = core.check_unit(unit_a(), dict(STDS, gap=0.5), want_resolved=True)
    st = abs(r3['glow.start'] - res['glow.start'] - 0.2) < 1e-6
    print(f'{"PASSED " if st else "FAILED "} one standard edit re-times its events: glow.start -> {r3["glow.start"]}')
    ok &= st
    # C27 normalization: hyphen split in items vs hyphenated transcript (and case/punctuation) must PASS
    d4 = unit_a()
    words(d4, 0)[1].update(w='three')
    words(d4, 0)[2].update(w='-dimensional')
    aud(d4, 0).update(transcript='W1, three-dimensional w4 w5 w6 w7.')
    f4 = core.check_unit(d4, STDS)
    hy = not f4
    print(f'{"PASSED " if hy else "FAILED "} hyphen/case/punctuation normalization passes C27: {f4[:2]}')
    ok &= hy
    # a legal pulse + motion pass C29 (stressed onset, spacing, duration)
    d5 = unit_a()
    words(d5, 0)[1].update(stressed=True)
    bt(d5, 0).update(choreo=[{"target": "dot", "kind": "pulse",
                              "anchor": {"word": "a1.w2", "off": 0.0},
                              "duration": "std:pulse_duration_s"},
                             {"target": "glow", "kind": "motion",
                              "anchor": {"word": "a1.w4", "off": "std:land"}, "duration": 0.6}])
    f5 = core.check_unit(d5, STDS)
    ch = not f5
    print(f'{"PASSED " if ch else "FAILED "} legal choreo pulse+motion pass C29: {f5[:2]}')
    ok &= ch
    covered, hit = set(), 0
    for cid, name, d, kw in PLANTS:
        f = check(d, **kw)
        got = [x for x in f if x['check'] == cid]
        print(f'{"REFUSED" if got else "MISSED "} {cid} {name}: {json.dumps(got[0] if got else f[:1])}')
        ok &= bool(got)
        hit += bool(got)
        if got:
            covered.add(cid)
    missing = sorted(set(core.CHECKS) - covered)
    print(f'{"OK" if ok and not missing else "FAIL"}: checks {len(core.CHECKS)} (covered by a planted test '
          f'{len(covered)}), planted tests {hit}/{len(PLANTS)} refused with the right check id'
          f'{"; uncovered " + str(missing) if missing else ""}')
    return 0 if ok and not missing else 1


if __name__ == '__main__':
    raise SystemExit(run())
