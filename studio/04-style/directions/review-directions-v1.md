# Style directions review v1 (fresh art director)

Reviewer: a fresh art director. I did not build these frames or write any earlier review.
Material: `directions-sheet.jpg` and the nine renders in `renders/`, each at 1920, 480 and 390 px, plus crops (scratch in `/tmp/crop02.png`, `/tmp/crop12.png`, `/tmp/mont_480.png`, `/tmp/mont_390.png`).
Read after the cold pass: `directions.md`, `05-keyframes/review-keyframes-v3.md`, `05-keyframes/keyframes-sheet.jpg`, `01-script/script-v8.md`, the three scripts' render settings (`dlib.py`, `b_wrap.py`, `c_wrap.py`) and `timings.json`.
My own checks: text contrast against a glyph ring, thread widths, and a 720p H.264 encode test on all nine frames (scratch in `/tmp/enc/`).

## Verdict in one paragraph
**Lock Direction A (Afterglow) as the base, as a hybrid with four conditions.** First, give people lit faces wherever the story needs acting; the silhouette treatment becomes one treatment among two, not the rule. Second, put the bible's baked surface skin back on the near hero surfaces. Third, use B's grains only as the material of the tokens and the cloud's flow, never as the world. Fourth, fix the cloud's base and the token flow's direction before any key frame is rebuilt. Reject B: in motion it is broken by construction. Reject C as the film's look: its cost is 1.5-2x budget, it blurs the subjects, and the denoiser will flicker it. Take only its coloured, faced figures and its warmer material values. My scores are lower than the builder's: A averages **5.2/10** on these three frames (builder: 5.8), C **4.5** and B **3.0**. Round 3 scored these same three frames 4, 3 and 3 (mean 3.3), so A is a real step of about +2 a frame, mostly from better staging, which helps all three directions. It is not yet a look the client would call finished. If every condition below is met, I estimate the 36-frame set could reach **45-55/100** on our calibrated scale. The client himself is likely to land 35-50. That is not SAND level, and nobody should promise him that.

## 1. Cold read (before reading directions.md, the v3 review or the script)

Looked at the sheet, then every frame at 1920, 480 and 390 px, plus 2-4x crops of the cloud base, the text-to-window stroke, the figure, the window neighbour and the home-city cloud.

**KF02 (city, cloud, "hamburger near me?")**
- A: the most finished-looking frame of the nine. A soft lilac-to-peach dusk; the river with its reflection and lamp beads gives the frame depth and a lead-in line. Problems: the cloud is a pile of identical spheres (cotton balls / popcorn) sitting on a hard, flat, glowing ellipse. The base reads as a disc or a saucer, not the underside of a cloud. The grains fall *down* out of that disc like rain or sparks, onto nothing in particular behind the towers, so the frame says "the cloud rains", not "her words rise into the cloud". The stroke runs from the text down to a lit dormer window. It reads as a speech-balloon tail pinning the words to the window, not as a stream leaving it, and it never connects to the cloud. The three towers are bare extruded boxes with scattered windows, and the right foreground is a big slab with a window grid, close to a "sea of windows". Trees are dark blobs. The look is a pleasant grey-box with good light.
- B: the same frame covered in salt. At full size every surface (towers, roofs, river, the cloud itself) is speckled, as if the render were noisy, corrupted or sandblasted. The cloud reads as a sponge. The darker, deeper sky is the best sky of the three. At 480 and 390 px the grain mostly disappears, so the idea is invisible at phone size but still costs bitrate.
- C: tilt-shift blur on the cloud and the far city, and the focus plane is on the foreground roof. **The subject of the line (the cloud) is out of focus.** The cloud base glows orange like a brazier or a lampshade, which reads as burning, and the rain becomes blurred dashes. The foreground gets warm terracotta brick and real bounce light, the richest materials of the three. The miniature reading makes the city a toy, and that works against a line about an enormous number.

**KF12 (balcony, "Running late.")**
- All three: the left half holds the story and the right half is about 45% empty wall, a drainpipe and a window. A second person sits at that window, **cut by the right frame edge at the neck**. The figure is about 47% of frame height, standing in profile, and no face reads at 390 px (the figure is about 60 px tall there). The "phone" is a 6x30 px white tick on the side of the head; it reads as a glowing ear or earring, not a phone. The arm is a tube with a mitten. The voice stroke is a thin curve rising from her mouth past the door jamb to the text. Its meaning (a voice becomes text) is clear enough, but it is a hairline at 390 px. Horizontal stubs stick out of both sides of the railing base and read as broken geometry. The interior is a door slab and a lamp.
- A: a backlit silhouette, so there is no face or skin at all. Very clean and soft, but it can't act.
- B: the same silhouette with grain on everything, so the wall reads as stucco or dust. **The neighbour in the window is missing**, which is an outright content error.
- C: skin, hair bun, a red jumper and a face in profile. The only version where she is a person. Flat mauve wall, a DOF-blurred neighbour (face dots readable at full size), the warmest and most humane of the three.

**KF20 (region at night)**
- All three: a NASA "Black Marble" style coastline seen from low orbit, with white town lights, a dotted road net, a river, and the home city glowing warm under a small cloud (about 80 px wide at 1080, about 16 px at 390). The horizon curves strongly for this altitude, as if through a fisheye. The sky is a sunset orange over a land already at full night. The lower-right 40% is empty sea. There are no people and no text. The town lights are 1-2 px specks, which will shimmer and smear in a 720p encode.
- A: the sea picks up the sky's colour, which is the most atmospheric version. B: grain on land and sea, with the sea turned muddy brown. C: darker and more contrasty, and the land is visibly a **raised slab with a cut edge** (a tabletop map), which suits the miniature idea but reads as a model, not the world.

**First impression across the set:** A is the one I'd show a client; C has the only humans; B is a texture experiment that hurts every frame. None of the nine yet looks like a finished film frame: the geometry is primitive (boxes, spheres, capsule people), there is no surface detail at any scale, and the compositions leave big dead areas.


## 2. Frame scores (0-10), with misreads

Calibrated to round 3 (21/100 overall, mean 3.67, best frames 6) and to a client who wants a finished, appealing, cinematic film. A 7 is a frame I'd put in front of him without apology. The builder's score is in brackets.

| Frame | Score | What works | Misreads and faults (what a normal viewer would see) |
|---|---|---|---|
| **A KF02** | **5** [5] | <ul><li>Open sky around the cloud: no lid, no storm.</li><li>The river's reflection and lamp beads lead the eye in.</li><li>Real air and haze; the dome and spire on the line.</li><li>Soft, calm palette.</li></ul> | <ul><li>**The flow reads as rain falling from the cloud.** It is dense at the base and fans out and thins going down, which is the silhouette of a shower. The plan says it rises from lit windows under the cloud. Those windows are hidden behind the skyline, so in this still the stream has **neither its source nor its destination in frame** (stream rule).</li><li>**The cloud base is a hard flat ellipse glittering with motes: a saucer or UFO.** This is the same fault as round 3's KF02, KF04 and KF31.</li><li>The cloud's body is uniform same-size spheres ("popcorn", "cotton balls").</li><li>The thread runs from her window to the line and stops. Nothing links the line to the cloud, so the line reads as a caption pinned to a window.</li><li>Three bare box towers, and the right foreground slab is a grid of about 90 identical windows (sea of windows, at small scale).</li><li>Trees are dark blobs.</li><li>Text 70 px em, 4.7-5.0:1: passes, with no margin over roof edges.</li></ul> |
| **B KF02** | **3** [4.5] | <ul><li>The deepest, most dramatic sky of the three.</li></ul> | <ul><li>Every surface is salt-and-pepper speckle, so it reads as **render noise, a corrupted file or sandstone**.</li><li>The cloud reads as a sponge.</li><li>At 390 px the grain is gone and it is A with dirt.</li><li>Text 4.50-4.74:1, at the limit.</li><li>Every fault of A applies too.</li></ul> |
| **C KF02** | **4** [5] | <ul><li>The best foreground materials: terracotta and plaster with real bounce light.</li><li>The cloud reflects in the river.</li><li>Text at 9-10:1.</li></ul> | <ul><li>**The subject of the line, the cloud, is out of focus**, and the focus is on a roof.</li><li>**The base glows orange like a brazier or lampshade**, so the cloud reads as burning.</li><li>The motes become blurred dashes.</li><li>The tilt-shift makes the city a toy, against a line about an immense number.</li></ul> |
| **A KF12** | **5** [6.5] | <ul><li>Staging fixed: she is at her own French window, behind a wall, in profile at the rail.</li><li>The voice thread rising into "Running late." makes the idea clear.</li><li>Clean, soft, graphic.</li></ul> | <ul><li>**The protagonist at the right window is cut by the frame edge at the neck.** That is a framing error, and she is the person the film is about.</li><li>About 45 % of the frame is empty wall and a drainpipe that splits the frame, with no "quiet stage" purpose.</li><li>A pure silhouette, so **no face and no acting** on a line about a person speaking.</li><li>**The "phone" is a 6x30 px white tick that reads as a glowing ear or an earring.**</li><li>The arm is a tube with a mitten.</li><li>Stubs stick out sideways at both ends of the railing base and read as broken geometry.</li><li>The interior is a door slab and a lamp.</li><li>The thread is about 5-7 px, thinner than the text's stems; it is a hairline at 390 px.</li></ul> |
| **B KF12** | **2** [5] | <ul><li>Nothing beyond A.</li></ul> | <ul><li>**The protagonist in the right window is missing**, which is a content error (the plan says her window holds the right edge).</li><li>The grain on the wall reads as dust or stucco, and warm speckle leaks through the wall.</li><li>Every fault of A applies too.</li></ul> |
| **C KF12** | **5** [5.5] | <ul><li>The only version where she is a person: skin, hair, a coral jumper, a profile.</li><li>The neighbour's face is legible at full size.</li><li>The warmest, most humane frame.</li></ul> | <ul><li>The same crop of the protagonist at the edge, now also blurred.</li><li>The wall is large and flat mauve, so real light shows how plain the set is.</li><li>The same phone tick, tube arm and railing stubs.</li><li>Render cost 50 s.</li></ul> |
| **A KF20** | **5.5** [6] | <ul><li>A huge step from round 3's node graph: a believable night coast, with towns grown along roads, a bay, rivers and farm lights.</li><li>Our city is warm under its small cloud.</li><li>The sea holds the sky's colour.</li></ul> | <ul><li>**The horizon curves too strongly for the altitude**, so it reads as fisheye or "tiny planet".</li><li>The lower-right 40 % is empty sea, a dead area.</li><li>The cloud is about 80 px (16 px at 390), so it reads as a glowing rock or meringue.</li><li>The near town's street grid shows as hash marks.</li><li>Sunset sky over a land at full night.</li><li>Nothing in the frame says **industrial** or **multiplied** (the line's idea). The frame shows "lights across a land", which is the electric parallel at best.</li><li>The 1-2 px town specks will shimmer in a camera move.</li></ul> |
| **B KF20** | **4** [5] | <ul><li>As A.</li></ul> | <ul><li>Grain over land and sea, so the sea goes muddy brown and loses the sky reflection, A's best quality.</li></ul> |
| **C KF20** | **4.5** [4.5] | <ul><li>Crisp lights and good contrast.</li></ul> | <ul><li>**The land is a raised slab with a visible cut edge**, so it reads as a tabletop model. That is the "world edge" fault round 3 was punished for.</li><li>The darkest and least atmospheric version.</li></ul> |

**Means: A 5.2, C 4.5, B 3.0.** None of the nine passes (7+).

**Repeated misreads across the set:**
- a cloud that rains instead of drinking in words
- a saucer base
- a person whose face can't be seen
- the protagonist cropped
- a fisheye planet
- (B) noise
- (C) a toy city with the subject out of focus


## 3. The directions judged on the four questions

| | A Afterglow | B Grains | C Miniature |
|---|---|---|---|
| **Carry 2:25 without monotony** | **At risk, fixable.** One dusk palette, silhouettes and flat pre-lit surfaces would flatten 36 shots. It needs: <ul><li>the colour script stepped (dusk, deep night region, cool 2017 morning interior, warm end)</li><li>two people treatments (backlit silhouette, lit face)</li><li>baked surface skin on the near hero sets</li></ul> | **No.** A uniform speckle over everything is one texture for 145 s. It also undercuts the tokens: if the world is made of grains, the token grains stop being special. | **Yes on variety** (physical light gives free variation in time of day and materials). **No on promise:** the whole film becomes "a model", and it can't change scale (KF20 shows the miniature idea breaking at region scale). |
| **Faces and acting** (her at her window, the family, the 2017 team at the board) | **Not as proposed.** "Faces are never seen" can't serve KF01/KF35 (her face lit by her screen), KF34 (the family at dinner) or KF24-KF29 (about 25 s of the 2017 team, where the acting *is* the explanation). A pre-lit look can still light a face: the same per-vertex light design with a motivated screen, board or lamp key on skin. **Condition 1 below.** | No: grains dissolve features at any size below a close-up. | **Best:** skin, hair and colour read, and the neighbour is a person. But the bodies are still tube-arm peg dolls; real light makes that more visible, not less. |
| **720p encode** (my test: a 2 s slow pan of each frame, 1280x720 H.264; CRF 23 bitrate, and SSIM and PSNR at a fixed 2.5 Mb/s) | **Good.** <ul><li>482-745 kb/s at CRF 23</li><li>SSIM 0.978-0.987 at 2.5 Mb/s</li></ul> Smooth gradients and few textures. Risk: the KF20 specks, which survive a pan in the test but will alias and shimmer when the camera moves in depth; town lights should be at least 2 px with a soft core. | **Bad, and worse than measured.** <ul><li>881-1,522 kb/s at CRF 23 (up to 3.2x A)</li><li>SSIM 0.90-0.96 at 2.5 Mb/s, the lowest of the nine</li></ul> That test pans one still, so the grains move as one image. In the real film they are re-sampled *every frame* by screen area. `b_wrap.py` sets each triangle's grain count from its current screen area and hashes grain positions off a running index, so any camera move reshuffles every grain. **The whole frame will boil.** That is fatal for a film with one continuous camera, before any encoder sees it. | **Good.** 406-669 kb/s, SSIM 0.977-0.990. Risk: OIDN (on in `dlib.py` for all three) at 20 spp with depth of field smears and flickers on moving shots, which the bible already found. |
| **Finishable at 25 s a frame on 4 cores** | **Probably**, with one proof still owed. 8.3-19.7 s at 1080p is measured *without motion blur and without baked textures*. The bible's moving test costs motion blur at about 6 s. KF20 at 19.7 s plus blur is near 25 s, and the 36k-building city frames are heavy. A moving test of the worst shot is required (condition 6). | Render 7.6-10.3 s, but grains take 3-13 s more to make per frame, because they must be rebuilt every frame (and boil). Grain counts of 2.7-5.0 M per frame and .blend files of 105-119 MB had to be dropped to meet the cap. | **No at 1080p.** 37.5-50.3 s at only 20 spp is 1.5-2x the budget (about 54 h against about 30 h). At a 720p master (the bible's last resort) it would be about 17-22 s. That is possible on paper, but it gives up the 1080p master and still carries the denoiser flicker. |


## 4. Against round 3 (same three frames)

| KF | Round 3 | Best direction here | What changed |
|---|---|---|---|
| 02 | 4: storm slab cloud, five grid towers, scattered words with no source | A 5 | <ul><li>Open sky round the cloud, one line, a river lead-in.</li><li>Still a flat saucer base, box towers and a window-grid slab.</li></ul> |
| 12 | 3: lamp through her face, neighbour inside the room, sticker rings | A 5 / C 5 | <ul><li>The staging error is solved: her own window, profile, rail, the voice thread.</li><li>New errors: the protagonist cropped at the neck, the phone reads as an ear.</li></ul> |
| 20 | 3: node graph or mould, stepped polygon coast | A 5.5 | <ul><li>Land reads as land.</li><li>New errors: fisheye horizon, dead sea, nothing industrial.</li></ul> |

**Most of the gain is staging and layout, not the look.**
- The re-solved staging (described in directions.md) is shared by all three directions.
- The pre-lit emission look itself loses round 3's one strength. Round 3 had baked brick and stone texture on her block, and this test has flat colour everywhere. The client's words were "no style, no skin, no texture".
- A cannot ship with fewer textures than round 3. That is why condition 2 exists.


## 5. Verdict and lock conditions

**Lock A (Afterglow) as the base look**, as this hybrid:
- A's pre-lit light and air for the world.
- C's faced, coloured figures, lit inside A's pre-lit set.
- The bible's baked surface skin on the near hero surfaces.
- B's grains only for the tokens.

Do not rebuild the 36 key frames until conditions 1-7 are met on these same three frames plus one face frame (KF01 or KF26), and a fresh reviewer scores that set at least 6 each.

1. **Faces where the story needs acting.**
   - People get two treatments:
     - **backlit silhouette** for distant or window-framed figures (KF12's neighbour can stay a silhouette at this size, if her phone reads)
     - **lit face** for her at her window (KF01, KF35), the family (KF34), and the 2017 team (KF24-KF29)
   - A lit face uses C's skin, hair and clothing values, lit by a motivated pre-lit key (screen, board or lamp) with a rim from the set's light.
   - Fix the bodies that light will expose: no tube arms or mitten hands, a bent elbow, and a hand that holds the prop.
   - The phone is a phone, about 14x28 px at this framing, with screen glow on the cheek, not a white tick.
2. **Surface skin back.**
   - The bible's UV-baked painterly albedo (plaster dabs, brick, stone, shadow, AO) on the near hero buildings and the rooms. These are the ones the camera comes within about 100 m of: her block, its quay neighbours, the neighbour's wall in KF12, the 2017 office, the station, the harbour office.
   - Generic city stays haze and silhouette.
   - The KF12 wall must not be a flat plane covering 45 % of the frame.
3. **The cloud, fixed once for all shots.**
   - The base is pouched and rimmed, never a flat ellipse. The motes **fade out before** they reach the base, so no lit ring forms. There is no orange internal glow from below (C's brazier).
   - The body uses fewer, larger forms (break up the same-size spheres).
   - Size and distance are locked so it reads the same in KF02, KF17 and KF20. In KF20 it must be at least 3 % of frame width (at least 60 px at 1080) or have a brighter rim, so it doesn't read as a rock.
4. **Token flow direction and stream rule.** In KF02, the rising flow must read as rising *in a still*:
   - each mote a short streak, bright head up and tail down
   - the column narrows as it rises into the base, not fanning out as it falls
   - its source windows in frame (raise the camera or the skyline cut)
   - her line's thread visibly joins that flow or continues toward the cloud
   - The falling flow (tokens to buildings, later acts) is a different, visibly different shape. Every stream shows a source and a destination in frame, or exits through a frame edge on its axis.
5. **Framing errors fixed in the key frames.**
   - KF12: the protagonist's window either fully in, with her head and shoulders whole, or out. Recompose to cut the dead wall (a longer lens or a tighter crop), so the two windows carry the frame. Remove the railing stubs.
   - KF20: flatten the horizon curvature to what the altitude justifies. Lift the camera's aim so the empty sea is at most 20 %. Make the frame say "industrial", for example the station's electric web brightening first, then the towns, on "multiplied".
   - KF02: replace the window-grid foreground slab with a designed facade (bays, cornice, sparse clustered lights). Towers from at least 3 archetypes.
6. **Prove the budget on motion.**
   - One timed moving shot, 60 frames at 1080p with motion blur, baked skin and a lit-face figure, on the heaviest A content (the KF19-KF21 region move or the KF02 city with the token flow). Mean at most 25 s.
   - Check for temporal artefacts on the same clip: speck shimmer, denoiser flicker on the water's glossy bounce, and haze banding.
   - Town and window lights at least 2 px with a soft core.
7. **Type.**
   - Must-read text stays at least 63 px em, title-safe, at least 4.5:1 against the glyph ring on **every frame of the move**, with no halo. A KF02 has about 0.2-0.5 of margin, so plan its path over the shaded roof mass.
   - Primary threads at least the text stem width (about 8 px at 1080) where they carry meaning.

**What to take from B:** only the cloud's flow and the words' break-up into tokens as grains (script lines 3 and 5-11). These grains must be **world-anchored** (fixed per object, not re-sampled per frame by screen area), or they boil.

**What to take from C:** the figure materials and colour, and the warmer terracotta and plaster values for the hero facades, rendered in A's pre-lit rule. Not the depth of field, not tilt-shift, not physical light.

**On the builder's bias note:** I agree C was under-tested on its look. But it fails on cost, on the denoiser flicker and on its story promise, regardless of extra polish. B fails on temporal stability regardless.


## 6. Estimated reachable score

| State | Our calibrated scale | Likely client score |
|---|---|---|
| These three frames as they stand (A) | about 5.2/10 a frame, which extrapolates to a set at about 35/100 | about 25-35 |
| All 36 frames rebuilt in the locked hybrid, conditions 1-7 met | **45-55/100**, with the best frames at 6-7 (KF04 sea, KF20 region, KF28 board, the face frames) | **35-50** |
| What it would take to go higher | Animator-quality posing and faces, a designed city kit, and paint-over keys before build (round 3 §6). These are outside what this direction alone changes. | |

**Caution on SAND.** It is still unseen, by me and by the builder. "Light, air, restraint" is an inference from its description. If his reference is texture-rich or photoreal-lit, A will read as too simple. Conditions 1 and 2 (faces and skin) are the hedge against that.

