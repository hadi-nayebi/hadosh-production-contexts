# U4-COMPOSITOR-AUDIT (Dec 26, 2026)

Read-only census of every compositor node and link in the Unit 4 dump
(detail extractor: mute, blend, use_alpha, use_clamp, layer, scene, inputs
and outputs, links by socket index), against the locked Unit 3 precedent.

## Known-bad first (`known-bad.log`, PASS)

Plants through classify()+judge() and the graph judge together, plants 26
bad 0: clean PASS; muted MUTED, mute string NONFINITE; unknown, lowercase
and plural type UNKNOWN-TYPE near-miss named, known other type
UNDECLARED-TYPE; missing and empty layer FAIL-MISSING-LAYER, wrong scene
FAIL-SCENE; NaN and bool Fac NONFINITE, Fac over range
FAIL-FACTOR-RANGE; unconnected Mix image and Composite image
FAIL-UNCONNECTED; lowercase blend UNKNOWN-BLEND; use_alpha string
NONFINITE; duplicate name, orphan node, missing Composite output, bad
link endpoint, index, type and duplicate link all refused by name; Fac
fcurve path naming a ghost node or a NaN range refused. Reference locked
Unit 3 source: same declared types, detail_nodes 0 in that dump,
fac_fcurves 1, Crossfade Fac span [126, 146] vmin 0.0 vmax 1.0, an
animated dissolve. GEN spec: compositor False, view_layers ['ViewLayer'],
layer 0, declared off with one layer.

## Unit 4 result (`run.log`, `nodes.csv`, rerun diff-empty)

- Census: source 4 judged 4 named_unjudged 0 difference 0, verdicts
  PASS 4. Types: CompositorNodeRLayers 2, CompositorNodeMixRGB 1,
  CompositorNodeComposite 1, types_list_agrees True. muted 0,
  unknown_type 0, undeclared_type 0, missing_layer 0, nonfinite 0,
  unconnected 0, synonym_count_outside 0.
- Wiring: links source 3 judged 3, verdicts PASS 3. Render Layers
  (layer ViewLayer) into Mix input 1, Render Layers.001 (layer Under the
  prints) into Mix input 2, Mix into Composite input 0.
  composite_outputs 1, orphans [], graph_flags [].
- Inputs total 5 linked 3 unlinked 2: Mix Fac 0.0 and Composite Alpha
  1.0, both judged defaults. Outputs total 63 linked 3 unlinked 60,
  the Render Layers pass list, only Image linked on each.
- Mix: blend MIX, use_alpha False, use_clamp False, fac 0.0, w_first
  1.0, w_second 0.0, second_input_dead True. Anim fcurves 0, fac_anim
  {}, images 0, groups 0. The Fac never moves, so the Under the prints
  layer contributes nothing to the picture on any frame, unlike the
  Unit 3 Crossfade. compositor True, use_compositing True,
  use_single_layer False, both view layers use True: the dead layer is
  still rendered every frame.
- This revises the collection audit's layer-split reading: the split is
  wired but weighted to nothing. The Dissolve surfaces in Under the
  prints never reach the output at Fac 0.0; the Printed surfaces in
  ViewLayer are the whole picture.

## Decisions for U4-GEN-INPUTS

(1) GEN compositor declared node by node or declared off: reproducing
the source picture needs one view layer and no compositor, as in the
locked Unit 3 GEN spec; reproducing the tree as wired keeps a dead
second layer, declared as dead, never presented as a dissolve.
(2) If a dissolve between Printed and Dissolve surfaces is intended,
the Fac must animate as the Unit 3 Crossfade did; that changes the
picture and is declared before spec fill, never inherited silently.
(3) GEN check re-proves nodes declared, zero MUTED, zero UNKNOWN-TYPE,
zero UNDECLARED-TYPE, zero FAIL-MISSING-LAYER, zero FAIL-UNCONNECTED,
composite_outputs 1, orphans [], and the Mix weights from Fac default
plus any Fac fcurve. (4) Layer inputs name declared view layers only;
a rendered layer with weight 0.0 is dropped or declared with its cost.

## Named limits

Node settings beyond the detail fields (hide, label, custom properties,
group internals) are not in the dump; groups 0 and images 0 live, so no
nested tree or image node can act. Socket defaults are recorded only for
numeric inputs; colour defaults read None and are judged only where a
required image input is unlinked. The Unit 3 reference dump carries no
node detail, so its mute and wiring are unjudged there; its Fac fcurve
and the GEN spec are the precedent read.
