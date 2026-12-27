# U4-RENDER-SETTINGS-AUDIT (Dec 26, 2026)

Read-only prep. Evidence: audit.py, settings.csv (62 rows),
known-bad.log, run.log, rerun.log (re-run log diff-empty).
Source: unit4-build/dump/dump-v3.json scene + scene camera data.
Contract: kit/render_preset.py PRESET + apply. Locked reference:
Unit 1 GEN, Unit 2 and Unit 3 source dumps (Unit 3 GEN eval dump
stores no scene settings, same limit as the font audit).

## Known-bad first
Plants through classify()+judge() together: EEVEE, lowercase
cycles, Filmic, AgX, denoise on, draft samples, adaptive on,
bounces, GPU, NaN filter, string filter, draft percent, wrong
fps, motion blur on, DOF on and wrong lens all FAIL by name;
contract rows PASS; synonym keys (render_engine, eevee,
colour_space) land near-miss, named. Reference dumps: judged 25
each, FAIL 0 in all 3. KNOWN-BAD PASS, plants 22, refs 3.

## Census
Source count 62 = judged 28 + named unjudged 34, sum 62. The
universe is every flattened scene leaf plus the camera data
leaves plus absent contract keys named 5 (threads, pixel filter
type, display device, output format, draft profile): the dump
does not store them, so GEN sets and proves them, never assumes.
Verdicts: PASS 26, FAIL 1, NAMED 1, NAMED-UNJUDGED 34.

## Findings for U4-GEN-INPUTS (decide before spec fill)
1. The renderer already matches the contract: CYCLES on CPU,
   samples 3, denoise off, adaptive off, max_bounces 0,
   transparent 5, persistent on, filter 1.5, 1280x720 at 100,
   fps 30, Standard view, look None, exposure 0.0, gamma 1.0,
   motion blur off, film not transparent, lens 35.0 PERSP.
   GEN applies kit/render_preset.py anyway and proves it with
   render_preset.check, so the match is built, not inherited.
2. FAIL: camera DOF is on, the one contract break. Aperture is
   animated (keys 5, span 1 to 1893, vmin_rounded 0.64,
   vmax_rounded 64.0) with focus distance animated too
   (vmin_rounded 4.0, vmax_rounded 6.1): a focus pull the
   contract forbids (blur/DOF 0; locked Units 1-3 DOF off).
   GEN sets use_dof False via the preset and drops the aperture
   and focus keys, or the focus pull is declared to Hadi as a
   deliberate exception before spec fill. Never carry it silently.
3. Dead second view layer: compositor Mix Fac 0.0 with no
   animation, so Under the prints renders every frame and
   contributes nothing; output is ViewLayer alone (collections
   19, Dissolve linked surfaces excluded; Under the prints
   excludes Printed surfaces). GEN either drops the dead layer
   (halves layer render cost, same picture) or declares an
   animated Fac dissolve and proves it. Do not rebuild a layer
   whose output is multiplied by 0.0.
4. light_tree False is NAMED, not judged: the preset does not
   set it, Unit 1 GEN has it True, Units 2-4 False. GEN sets it
   explicitly one way film-wide (preset gains the key) so units
   cannot drift; with max_bounces 0 and one sun it changes cost,
   not look, but it is set, not inherited.
5. Absent from the dump, GEN proves at build: threads 2,
   pixel_filter_type BLACKMAN_HARRIS (only filter width 1.5 is
   stored), display device Rec709, output format/codec, and the
   draft profile (every 3rd frame, 40 percent, samples 1) which
   is a GEN render choice, never a source setting. Sequencer
   strips 0 and use_sequencer False: no sequencer route.
