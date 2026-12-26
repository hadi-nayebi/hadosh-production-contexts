# How Unit 1 is built: scene from code

A guide for Hadi, so you can do this yourself. Written Dec 25, 2026, 1 AM.

## The big idea in one line

You don't edit the .blend file by hand. You write down **what** is in the scene (in small text files), and one script **builds** the .blend from those files every time.

Then a fix is never a patch on top of old work. A fix is a change to a text file, then a rebuild, then automatic checks.

## The four kinds of files

Think of a film set.

1. **Libraries (the prop store).** Things that are reused live in their own .blend files and are *linked*, never copied:
   - `kit/workshop_set.blend`: the room, bench, CRT, brush jar, the LANGUAGE MODELS sign, the tray.
   - `kit/assets/dictionary.blend`: the book, with its own little control rig.
   - `kit/assets/desk_words.blend`: the 3D words WORDS, NUMBERS, ENGLISH, 1, 2, 3.
   - `unit1-build/assets/u1_props.blend`: Unit 1's own props (prompt card, pencil, Echo, lamp, LLM word).
2. **The spec (the script for this shot).** Small JSON text files in `unit1-build/spec/`, one per layer:
   - `render.json`: Cycles settings, 1280×720, 30 fps, frames 1–1356.
   - `sets.json`: which library to link.
   - `layout.json`: where each thing sits at rest.
   - `anim.json`: the keyframes.
   - `u1-hide-render.json`: when each thing is present or absent.
   - `look.json`: animated material values (like the CRT glow).
   - `camera.json`: the camera rig.
   - `sound.json`: music and narration strips.
3. **The kit (the crew).** Shared Python functions in `kit/` that know *how* to do each job the professional way. Every unit uses the same kit, so Unit 1 and Unit 7 are made the same way.
4. **The builder.** `kit/build_unit.py` reads the spec, calls the kit, writes `Atelier-Ravi-GEN.blend`, then checks it.

## Example scene: the word WORDS flies out of the book

On screen: about 2.6 seconds in, the word WORDS pops out of the open dictionary as a tiny dot, flies in an arc, grows to full size, and lands on the desk.

### Step 1. The word is a library asset, not a loose object

The 3D word lives once in `desk_words.blend` as a collection called `Desk word | WORDS` (its profile, sides and enamel).

In the shot, the builder makes an **empty** (an invisible handle) called `DW | WORDS` and sets it to *instance* that collection.

- You animate the empty, never the word itself.
- Change the word's look once in the library, and every unit that uses it updates.

In Blender by hand: File > Link > pick the .blend > Collection > the word. Then Add > Collection Instance.

### Step 2. Where it rests

`layout.json` says the word rests at X −2.65, Y −1.28, Z 0.002: on the desk surface, world-up Z, no rotation, scale 1. That is its real place in the room. Only the camera moves around it.

### Step 3. The flight is a few keys, not hundreds

`anim.json` holds the motion as **sparse keys**, the way an animator would set them:

- **Position X and Y:** 2 keys each, frame 79 (at the book) and frame 95 (on the desk), straight line between them. Seen from above, a thrown object moves in a straight line.
- **Height Z:** keys at frames 79 and 95 with Bezier handles shaped so the curve is a true parabola (a real throw), then small keys at 104, 110 and 114 for the bounces you like.
- **Scale:** 0 at frame 78, a 3% dot at 79, full size at 87, the top of the arc. Later a small pulse to 1.1 at 903, and it shrinks away by 1125.

That's 16 frames of flight, the film's motion standard.

The old file had a key on **every frame**. That is the shortcut: it looks the same, but you can't edit it. To make the arc higher you would have to fix 16 keys by hand. Now you move one handle.

In Blender: Graph Editor, set 2 keys, handle type Free, drag the handles. Clean Channels removes keys that don't change anything.

### Step 4. Present or absent

Before frame 79 the word must not exist. The old way shrank it to scale 0.0001, so it was still there, just tiny. That's a shortcut.

The professional way: Object Properties > Visibility > "Show in Renders", keyed with **Constant** steps. `u1-hide-render.json` says hidden from frame 1, shown at frame 79.

Never use the viewport eye for this. That only changes what you see while working.

### Step 5. The glint

The enamel's shine is not keyed inside the material. The material reads a value through an **Attribute node** (type Instancer, name `glint`), and the empty carries that value as a keyed property.

That's why one library material can shine differently in each shot.

### Step 6. Build and check

One command builds the whole unit:

```
blender -b --factory-startup -P kit/build_unit.py -- unit1-build/spec unit1-final/Atelier-Ravi-GEN.blend
```

It starts from an **empty** Blender, applies layers 0 to 7 in order, and before saving it checks:

- every object's position on the checked frames matches the approved Unit 1 within a tiny tolerance, except the fixes we meant to make;
- the camera rig matches within about a thousandth of a pixel;
- every presence key matches the spec on every frame;
- the pencil tip stays on the ink line while drawing.

If anything is off, it **refuses to save**. Tonight it stopped three times, and each stop taught something:

- The pencil parts read 2.67 units out of place. Measured: the pencil was right. The check expected a mix of the old and new pencil methods. The check was fixed (same strictness).
- Everything then passed (camera, all positions, pencil on the ink line) until the dash check. One card edge shows 4 dashes at frame 674 where the check expects 6. A worker is measuring which side is wrong against the approved Unit 1.

Nothing unproven gets saved. A stop costs a few minutes. A wrong file costs a render.

## A second example: the pencil drawing the card's dashes

- **Old:** 12 separate dash objects popping on one by one, plus a pencil keyed on every frame.
- **New:** the dashes are **one stroke** per edge (a curve with a dash pattern, from `kit/ink_dash.py`). The ink reveals with the curve's *End* value. The pencil rides that same curve with a **Follow Path** constraint, so its tip can't leave the line.
- The rig lives inside `u1_props.blend`. The shot only keys one "how far drawn" number.

Same principle: the rig lives in the asset, and the shot animates a few controls.

## The method, as a checklist you can follow

1. **Inventory.** List every item and every motion in the unit, and how each one is built.
2. **Research.** For each item, find how professionals do it (Blender manual, Blender Studio practice) and write the source down.
3. **Judge.** Each item is either built the right way or it's a shortcut. Never "unsure".
4. **Library.** Anything reused goes into a library .blend, linked into shots.
5. **Spec.** Write what the shot needs (rest places, few keys, presence, look values, camera) as data.
6. **Build from empty.** One script, the same kit for every unit.
7. **Prove.** Compare against the approved version frame by frame, plus checks for your rules (one world frame, grids on the hub, arcs, pauses).
8. **Render only what changed.** Frames that are proven identical are reused.
9. **Watch and lock.** You watch, you lock. Corrections are spec edits, then a rebuild.

## Where to look

- Spec files: `~/workspace/projects/section-zero-blender/unit1-build/spec/`
- Builder: `kit/build_unit.py` (each layer is one function: `L0_render`, `L1_sets`, and so on up to `L7_sound`)
- Design notes: `unit1-build/DESIGN.md`, `unit1-build/ASSET-METHOD.md`
- Build log: `unit1-build/proof/gen-build.log`
