# U6-LIGHT-SWEEP (MF6)

Hadi call, build recommended, flag for Hadi: the flicker is rebuilt as one
travelling sweep with fades per arrow; if he wants the flicker instead, the
glow_runs items come out and the segment objects return. Timing, path, colour
and peak alpha are kept from v5g; only the pops go.

Measured from the accepted v5g dump (derive.log): each family is 14 segment
objects, 12 drawn and 2 never drawn (indices 0 and 13, alpha never above the
drawn threshold). Short step GEN 1843-1871 travels mean tip to step tip;
long direction GEN 1873-1894 travels hub to house-mean tip, ending at the
house word. Segment alpha is a bell profile by index (peak 0.691225 short,
0.780097 long), rgb constant per family.

Build route: kit glow_runs in unit6-build/spec/arrows.json (kit/arrow_layer.py
plan_bend/build_bend, the U5 travelling-glow pattern; tube radius is the tip
arrow shaft_d/2 by kit construction). Centre track is the alpha-weighted
segment centroid, sparse-refit, clamped along the start-to-tip axis so the
fixed-length tube never sticks out behind the start or past the tip while
forming. Length is the full-formation centre span plus median segment z-scale:
0.011604 short, 0.155185 long. Alpha keys are the measured peak-alpha curve
rate-limited to 0.15 per frame with both ends at 0, so the tube fades in and
out (check.log: max_frame_alpha_step 0.15, endpoints 0).

Declared: intended-differences MF6 applied plus 28 Light on entries; layout
excluded reason updated (segments are not library props, census unchanged);
TODO light_sweep row dropped. Mean shaft/tip edge fade stays with
U6-ARROW-EXTRAS, named in MF6.

Evidence: derive.py/derive.log (derivation + apply), check.py/check.log
(plan, fades, intended census, 5 hostile plants refused by name),
dryrun-1836-2323.log, measure.log, before.sha256.
