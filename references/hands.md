# Hands from Reference to Motion

For a drawn spell, [check the closed fist against its stroke](spellcasting.md#trace-the-symbol-with-a-closed-fist). For an aimed push, [measure the open palm](spellcasting.md#measure-the-aiming-gesture) through the confirmation interval. Review both with the effects hidden.

A hand can have five separate digits, a clean silhouette and constant bone lengths while looking like five bent cords on a ball. Review the shape, the gesture and the movement separately on **each hand**. Keep them in the first sculpt review and the last export review. Fix the underlying form while the fingers are still easy to edit.

## Establish the Shape

For a humanoid, work from a relaxed, empty hand. Identify the subject’s side, palm direction, thumb side and the finger that carries any ring. Use the [hand study prompt](reference-set.md#reusable-prompts-for-supporting-sheets) if the full figure hides these details. Compare palm, back and edge views at the same scale. Add a view down the fingertips to resolve the palm arch. Judge an unusual hand against the approved anatomy. Preserve deliberate digit counts, claws, webbing, prostheses and asymmetry.

Record wrist width and thickness, palm length and breadth, thumb base, knuckle centers, web depths, joint centers and fingertips. Compare each digit’s length and widths at the base, middle and pad. Measure real lengths in a neutral local frame. A foreshortened finger in the action art gives a projected length only. Mark inferred depth and missing landmarks. Keep a separate silhouette trace so a good joint fit cannot hide an oversized palm or undersized pads.

## Check Each Finger in Isolation

Measure knuckle-to-pad length separately from claw length. Compare width and depth at the same fractions of each segment on both hands. For longer, more slender fingers, distribute the change along the segments and preserve joint volume. Check the claw bed, the visible joint before the claw and the gap between neighboring tips in relaxed and casting poses. A longer claw cannot correct a short finger.

Hide neighboring digits, claws, props and effects. Turn each finger and thumb through both edges in clay at close range. Follow the two outlines from the web to the pad. Then restore the neighbors and check the same angles. An overlapping finger can fill a gap in the silhouette while the nearer one narrows to a sliver.

On each saved model, sample the actual skin across each free segment, immediately before, through and after every bend. Measure width and depth in the local plane across the digit. Record the narrowest section, both neighboring sections and their units. Compare them with the approved taper and joint landmarks. Mark inferred depth where the drawing hides it. Exclude the claw and the intentional taper at the end of the fingertip.

Repeat on both hands in the relaxed pose, the signature gesture and through the transition. A pinch in the rest mesh needs a sculpt correction. A new crease that appears only in motion calls for a check of pivot placement, skin weights and rotation. Correct abrupt thinning, swelling or folding and repeat the checks on every export. Include the measurements and the weakest location in the `sections` review. Passing the whole-hand silhouette test cannot clear this finding.

## Sculpt One Neutral Hand First

1. **Wrist and palm.** Carry the forearm into a narrower wrist and a broad, gently cupped palm. Shape the heel, thumb mound, little-finger pad and shallow hollow between them. Preserve a flatter back with a knuckle ridge. Inspect the side thickness with the cuff hidden. Remove the seam where a wrist tube enters a palm primitive.
2. **Thumb.** Start the thumb low on the thumb side of the palm. Build the mound into the palm and leave a curved web to the index finger. Show a distinct base, bend and broad pad. Check that the pad can turn toward the fingertips. A fifth parallel tube, a spur added halfway down the index or a buried thumb fails.
3. **Fingers.** Stagger the knuckles across an arc. Shape each root, web, three segments and intervening bends. Match the reference’s length progression, splay and relaxed curl. Vary the cross section along each digit. Keep small planes over the knuckles and fullness under the segments. Look for a natural narrowing toward the little finger. Reject comb spacing, identical hooks, creases cut through the joint or a cylindrical profile from root to tip.
4. **Tips.** Round the pads and flatten the nail side. Seat each nail on the last segment with a visible bed where the reference shows it. Check that the pad projects past the nail bed and the nail faces away from the palm. Preserve intentional long nails separately from the shape of the fingertip.
5. **Continuous skin.** Join the webs, thumb base and palm in the actual surface. Place enough loops around bends for the inside to fold and the outside to keep its volume. Inspect for buried roots, visible caps, holes, sharp shading changes or clipping. Gloves need thickness, seams and ease at the knuckles. Give overlapping gauntlet plates separate rigid pivots over the bending glove.

Stop here for a clay review. Read the palm, back, both edges and fingertip silhouette without paint, jewelry, props, glow or a distracting background. Correct the master, then reflect it in a neutral wrist frame for the counterpart. Fix winding, tangents, joint axes and weights. Check thumb side and nail direction again. Pose the two hands independently.

## Pose for the Task

- **Rest and reach.** Keep a continuous wrist line. Relax the digits by different amounts. Check their spacing in depth as well as across the image.
- **Holding an object.** Fit the handle diameter and wrist position first. Wrap the fingers around the actual cross section and bring the thumb across. Inspect the inner grip with the item hidden, then show the item and check contact at the pads. Fix either floating pads or penetration. Try the smallest and largest supported handles.
- **Casting or presenting.** Pose the empty hands around a temporary volume. Distinguish supporting from hovering. Open the thumb web, offset the fingertips and aim the two palms at the intended point. Remove the volume, inspect both gestures, then restore the effect. Keep hovering clearance through wrist movement. Check that the light, rings and trails do not conceal an error.
- **Release.** Inspect halfway to the next pose. Allow fingers to uncurl and clear the prop, the other hand, cuffs, loose cloth and the body. Keep rings seated on the intended segment.

For a power grip, [check the contact patches](held-props.md#close-the-hand) on the evaluated hand. Inspect the distal thumb weights and web crease if opposition looks pinched or the tip lags behind.

## Prove Articulation

On an articulated humanoid master, place pivots through the volume of the digits. For each finger, flex the knuckle (MCP), middle joint (PIP) and end joint (DIP). For the thumb, provide a mobile base (CMC) with opposition, then the MCP and IP bends. Blend across the palm arch and thumb mound while keeping adjacent digits independent. Preserve [fixed segment lengths](rigging.md#verify-fixed-lengths). A single control may drive several joints if the skin actually bends at the right places.

Run a short isolated exercise on both sides. Start relaxed, spread, curl into a loose fist, touch the thumb pad to the index and then little finger, grip, release and return. Include the signature pose, both with and without the prop or effect. Check pad contact and joint direction in clay at the extremes and halfway between. Reject backwards bends, fingers moving as one block, web collapse, unintended crossings and twisting at the cuff.

For the numerical check, export one JSON object keyed by the hand names in the inventory. Each value is an array of frames, each containing 21 XYZ triples in one unscaled physical coordinate system. Track the evaluated joint centers and fixed tip landmarks through the exercise. Record the mapping and units. Use the same axes and order in every frame.

| Indices | Landmarks in Order |
| --- | --- |
| 0 | Wrist center |
| 1–4 | Thumb CMC, MCP, IP, tip |
| 5–8 | Index MCP, PIP, DIP, tip |
| 9–12 | Middle MCP, PIP, DIP, tip |
| 13–16 | Ring MCP, PIP, DIP, tip |
| 17–20 | Little MCP, PIP, DIP, tip |

```sh
python scripts/deformation.py hands exercise.json --expect left right --min-degrees ANGLE --tolerance EPS
```

Replace `ANGLE` with the smallest required bend in degrees above measured jitter for this exercise. Use measured positional precision in capture units for `EPS`. Start at the approved neutral pose. The tool removes wrist rotation with a palm frame and checks the 95th percentile change from frame zero at each joint and maximum segment drift in every frame. It reports the peak frames. A rigid wrist turn or a whole finger rotating at its base cannot satisfy the inner joint checks. Confirm that a locked finger fails and a known articulated example passes with the same settings.

Use this on a deliberate flex test. A hand may hold a steady grip for an entire walk. For a static sculpture inspect the actual visible form. For a different digit layout, adapt the landmark map and test to the design. On a simplified or baked export, compare the evaluated surface to the approved master at the same poses. Record any missing proof. Joint motion alone cannot verify shape, correct bend direction or opposition.

## Review Each Hand on Export

Use [named camera views](tools.md#prepare-the-study) for each hand. Save matching clay and painted evidence in neutral and in the intended pose. Keep the wrist, whole thumb and all fingertips in frame. Add low and high obliques for foreshortened gestures. Review the palm, thumb, individual digits, tips and contact in separate findings. Compare landmark errors, silhouette, open gaps and intended contacts per compatible view. Never average the two hands into a single score.

Inspect the saved mesh again at normal play distance and at the highest supported zoom, with any reduced detail or compression enabled. Repair a failed shape or gesture in the editable master. Repeat the same views and exercise before approving.

## Resolve a Conflicting Stance

Check neutral close-ups against one another as well as against the turnaround. Compare the same side and articulation at fixed scale. Mirror an opposing orthographic pair once. A flexed palm, extended back of the hand, loaded sole and curled toes can describe different poses. Keep the measured disagreements and record which views supply shape, depth, markings and placement. Use the [reference consistency test](quality.md#check-reference-consistency-before-modeling) only on matching projections.

When the user gives the close-ups priority, fit one neutral shape per side from the compatible studies. The spread palm controls finger spacing and a true edge controls thickness. Use the sole for the footprint and toe gaps, the front for spread under load and the outer side for heel and arch depth. Keep the turnaround for overall proportions and joint placement. Adjust stance through the joints where authorized, preserve segment lengths and recheck the wrist, ankle, floor and whole-body views. Save the revised neutral pose for later outfits. Keep the rejected outlines and their original scores.

Inspect top, sole and angled clay views for a thin bridge between neighboring toes. Check finger webs, pad depth and nail orientation with adjacent digits hidden and restored. Measure each digit in a fixed window with the empty space beside it intact. Check position, surface direction and shading across wrist and ankle joins. If a baseline lacks coverage, retain the warning and verify the recovered regions directly against the drawing.

### Wizard Reference Decision

For the original wizard, the user chose the separate hand and foot studies for neutral shape even if the stance changed. The linen views disagreed by 23.07% on the left hand, 8.77% on the right hand and 27.20% and 22.83% on the left and right feet. Even the close-ups changed pose. The spread palm and true edge controlled the hand. The sole, front and outer side controlled the foot. Opposite views with bent fingers, changed toe spread or a hidden heel informed surface detail. Keep these decisions with this wizard unless the user changes them. Establish the controlling views afresh on other characters.

## Verify Hands and Feet Like Faces

Apply the [same per-angle silhouette check](faces.md#check-every-matched-silhouette) to each side and pose. Every matched hand and foot view must exceed 95% IoU in both paint and clay. Treat a profile or casting pose at or below 95% as an open defect. Repair it, recapture all angles and verify the exact exports. Show all values and the weakest view. Keep independent feature, contact and movement checks.

Give each visible hand and foot its own plan, measurements, pass history and visual decision. Use the subject's left and right. Keep the camera transforms, lighting per view, source crops, baseline and feature limits fixed. Pose the empty hand first and the intended grip or casting gesture separately. Record loaded and unloaded foot contacts. Expose each surface, then inspect it again with clothing, props and effects restored.

Use the [portrait measurement format](faces.md#capture-and-measure) and the same scripts for all three kinds of anatomy. For each hand or foot, set `kind` to `hand` or `foot` and `subject` to its exact name in `anatomy`. A plan without `kind` remains a face plan. Give each of the following camera roles its own file stem. Save both `stem.png` and `stem-clay.png` as registered RGBA captures from the actual model in every pass, including the baseline.

| Part | Required Camera Roles | What to Inspect |
|---|---|---|
| Hand | `palm`, `back`, `edge`, `outer_edge`, `palm_turn`, `back_turn`, `gesture` | Wrist, both edges, palm cup, thumb web, knuckle arc, every finger bend, pad, nail bed and fingertip. Check negative space around the held object or spell. |
| Foot | `front`, `rear`, `outer`, `inner`, `above`, `sole`, `three_quarter` | Ankle, heel width, arch clearance, instep height, toe order and spread, pads, claw direction, ground contact and footwear clearance. |

Use the separate [hand and foot sheets](reference-set.md#hand-and-foot-sheets) at original resolution. Include every genuinely matching pose and angle in `views`. Keep unmatched angles for visual inspection only and identify inferred depth. Each matched view needs `regions`, `profiles` and `landmarks`. Use distinct registration points and validation landmarks. Trace both visible sides where possible. Check local means, peaks, coverage loss, landmark displacement and regression against the frozen controls. Include individual tips, digit gaps and a stable patch of skin. Set limits in the drawing's units before editing. Use at least one matched view per part. Where a second projection is needed to establish depth, obtain it or record the uncertainty.

Compare the original, previous and candidate side by side. Review paint in neutral and production light. Inspect clay from the opposite angle for fused fingers, floating claws, clipped heels and broken webs. If a registration error is found, retain the earlier study, explain the correction and replay every export under the corrected plan. Never move just the latest capture to improve its score.

Use these commands from the suite root, substituting each plan and its folders. Run the first command for each correction. Complete the `checks` in the corresponding notes, including the matching `review_id`, using the [visual review format](faces.md#verify-the-delivered-face). Reports and notes use the part name as a prefix, such as `hand-report.json`, `hand-notes.json`, `foot-report.json` and `foot-notes.json`.

```sh
python scripts/face_check.py left-hand.json baseline/left-hand pass1/left-hand
python scripts/face_check.py left-hand.json baseline/left-hand final/left-hand
python scripts/face_passes.py left-hand.json baseline/left-hand pass1/left-hand final/left-hand
python scripts/face_check.py left-hand.json baseline/left-hand final/left-hand --verify final/left-hand/hand-notes.json --asset character.glb
```

For a Godot study, [link each review](tools.md#prepare-the-study) in `limb_reviews`. Use a separate folder per side. The same evidence is required for standalone GLBs and custom viewers. Reopen each optimized or packaged file. Repeat the hand checks through opening, curling, the held gesture and release. Review the feet through support, toe-off, flight and recovery. Measure contact and fixed joint lengths separately from likeness.

Use the [face stopping rule](faces.md#decide-when-to-stop). Keep all attempts. If two corrections leave as many open issues, check registration and change approach. A pass count, a stronger overall silhouette or a plateau cannot clear a failed local check. Withhold approval before rigging, the first outfit and delivery until all required reports and visual observations verify against the selected files.
