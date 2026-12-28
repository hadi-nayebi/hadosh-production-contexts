# Direction 10 · R2 camera study

This is an unrendered Blender source study. The older review and its entry points remain separate. This study supplies no replacement for an approved soundtrack, scene or finished movie.

## Continuity rule

Name the subject that connects each beat to the next. Retain its geometry, attachment and visible motion while the camera changes the scale. A repeated concept uses the established asset. In a reverse move the viewer must be able to recognize the exact instance visited on the way in.

The white arrow already visible in the previous unit leads this shot. Its original shaft is made locally deformable for the wide view. Its tip and the original boat name remain attached to the existing rig. One camera and the original English chart carry the viewer up to a raised boat map, past the difference between two tips and back through that same map. The new geometry consists of the supports for the comparisons, travel highlights, shader controls, the ending family and the linkage from the straight view to the existing 500-word sphere.

| Time in Unit 10 | Visible relationship to check |
|---|---|
| 0–6 s | Same original white tip and yacht as the previous unit. The known directions locate the surface. Avoid a second introduction to the globe. |
| 6–21 s | The lamp separates from the surface. The linked boat grid opens once. The camera follows the mean up to the tips. |
| 21–34 s | The short step spans exactly the two tips. The hub behind them stays in view. |
| 34–51 s | The near white shaft passes out of frame on the right. Canoe and kayak light up along the existing spokes as we go back. |
| 51–58 s | First the same hub, then the surface. Continue the surface color into distant haze. |
| 58–124 s | Carry the name under the white arrow. Add the family names in order. Join the comparison steps on their actual supports. Pass the noun hub before the center. |
| 124–139 s | The carried step extends into its own family at the center. The viewer should see one head. |
| 139–176 s | The common center, same lamps and white arrow survive the widening. Restore the actual three-dimensional bends, then reveal the other branches at their shared joints. |

## Compile a disposable picture proof

Use a fresh copy of the editable Unit 10 study with all its linked assets present. This source tree by itself omits the binary profiles, grid, fonts and word data. Add this directory alongside `filmwork/kit` as `filmwork/r2`. Keep the old files unchanged. Use Blender 4.3.2, Python 3 and Node 18 or newer. From this directory run the following in order.

```sh
node layout.cjs
blender -b --factory-startup --python-exit-code 1 -P build_r2.py
blender -b Direction-10-R2-Blocking.blend --python-exit-code 1 -P ../render10.py -- proof 1:1800
python3 join_r2.py /path/to/Direction-Unit-09-R2.mp4 proof entry.mkv
```

The short proof tests the opening and first passage. For the complete picture proof use a new output directory and frames 1 through 5280. The previous unit contributes its actual last 150 frames and 240,000 stereo sample frames. Only the review has this five-second lead-in. The join tool checks the prior movie digest, clock and decoded prefix. The new portion is silent unless a matching stereo WAV is supplied as the fourth argument. The lossless join is for inspection. A review encode, mix, editable delivery and full assembly require separate verification.

## What the tests establish

The layout calculation covers 5,280 frame times. Blender supplies the inherited first six seconds of camera registration. The analytic checks from second six measure signed shell crossings, the two border intersections of the shaft during travel, the first lamp's position, grid incidence from the actual eye at each contact, and approximate bounds for the comparisons. The model uses the small English chart as a local projection of the larger sphere. During registration the chart and camera turn together about the selected tip. The raised family remains clear of the surface until the return. The shaft has a finite physical endpoint at the center.

Run the Blender checks before judging the shot. Inspect the clean reopened file for missing links and rendered differences. Check the previous-unit join and both sides of each contact at normal speed and on a phone. Contrast, occlusion, arrowhead contact, type collisions, the surface-to-haze transition and continuity of perceived motion all require rendered review. A successful projection calculation alone does not establish any of them.
