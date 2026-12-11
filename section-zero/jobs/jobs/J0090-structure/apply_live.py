#!/usr/bin/env python3
"""P066: generic integration.playUntil support in system/compiler/v2/live.js (idempotent text patch, applied on the
current live head so it composes with other jobs' live.js edits).  Usage: apply_live.py <path/to/live.js>"""
import sys, re
p = sys.argv[1]; s = open(p).read()
if 'playUntil' in s: print('already patched'); sys.exit(0)
old = "    const spec = film.spec, dur = spec.duration, fps = film.fps;\n"
assert s.count(old) == 1, 'anchor line not found exactly once'
new = ("    const spec = film.spec, fps = film.fps;\n"
       "    // integration.playUntil (generic): the live page plays only the verified prefix of a longer timeline.\n"
       "    // A beat id = that beat's end (follows time-inserts), a number = seconds; ?full=1 plays the whole timeline.\n"
       "    const dur = (() => {\n"
       "      const pu = (spec.integration || {}).playUntil, full = new URLSearchParams(location.search).get('full') === '1';\n"
       "      if (full || pu == null) return spec.duration;\n"
       "      const b = typeof pu === 'string' ? (spec.beats || []).find(x => x.id === pu) : null;\n"
       "      const e = b ? b.end : (typeof pu === 'number' ? pu : spec.duration);\n"
       "      return Math.max(0, Math.min(spec.duration, e));\n"
       "    })();\n"
       "    const specPlay = dur < spec.duration ? Object.assign({}, spec, { duration: dur }) : spec;\n")
s = s.replace(old, new)
n = s.count('MuseAudio.create(spec,')
assert n == 1, f'MuseAudio.create(spec, found {n}x'
s = s.replace('MuseAudio.create(spec,', 'MuseAudio.create(specPlay,')
doc = " * keyboard (space, arrows +-5 s, [ ] previous/next beat, f fullscreen), shareable ?t= (seconds or beat id).\n"
if doc in s:
    s = s.replace(doc, doc + " * integration.playUntil (scene JSON, beat id or seconds) ends live playback at the verified prefix; ?full=1 ignores it.\n")
open(p, 'w').write(s); print('patched', p)
