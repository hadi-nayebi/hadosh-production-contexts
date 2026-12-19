# SCENE-U5 - FAIL (RV-C1, scene, 16:28 EST)

- seams: B048|B049 2.7, B050|B051 35.5 (look jump), B053.1|B054 6.3, B056|B057 1.8
- pdf: U5 APPROVED v7 p11 P120 vs p12 P121

- **MAJOR** U5-S2->U5-S3 seam B050->B051 is a look jump: B050 last frame (t=344.89) still shows the blurred workshop photograph + tray behind ghost labels; B051 first (t=345.49) is clean void with labels ~2x size. PDF U5 v7 P120 says the print is shown then DISSOLVED with arrows kept, and CHOREOGRAPHY_v7 says backgrounds are stripped from B048 on. Scene entry carry u5-s3-carry-in does not hide it. Evidence: rvc1/sweep-merged/pair-B050-B051.jpg ; pdf page 11 P120, page 12 P121
- **minor** B053.1->B054 framing jump (far view to side crop, origin dots gone) - beat-level, flagged in SWEEP-1600. Evidence: rvc1/sweep-merged/pair-B053.1-B054.jpg
- **minor** B048->B049 dot becomes a half-disc beside the photo thumbnail (beat-level, see BEAT-B048 FAIL). Evidence: rvc1/sweep-merged/pair-B048-B049.jpg

Pre-seal review of a DRAFT (queue says capture pending, not merged). Frames rendered by RV-C1 from a scratch merge of VB/scene_nodes/U1..U7.json into a hardlink copy of staging (rvc1/tree, root sha256 ee401d974989a430), boundary -0.3 s/+0.3 s, under capture.lock. Scene/unit nodes draw under the beat layer, so at the sampled frames the visible picture is the beat layer; the container nodes change nothing visible there.
