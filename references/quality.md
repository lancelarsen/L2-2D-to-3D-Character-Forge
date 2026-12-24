# Release Inspection

For character and creature work, follow the [anatomy checks](anatomy.md) for proportions, local relief and joint placement. Keep the report with the other evidence for that export.

For every visible head in a full reconstruction or broad refit, [verify the uncovered head](faces.md#verify-the-bare-head-before-hair) against dedicated 2D art before fitting hair or facial hair. Keep its ten revisions separate from the [ten critical base revisions](static-passes.md#verify-the-review-history). Report silhouette error as 100 times one minus IoU. Resolve missing evidence or visible differences before approval.

## Compare the Body and Legs

Show every original beside the corresponding view of the saved model, at matched scale, with the per-view score. Measure the full figure, the trunk and the visible portion of each leg separately. Keep the same occlusion rule on the reference and the render. Call out an inferred depth, hidden joint or unmatched pose. Report missing measurements explicitly. A full-figure score cannot establish a leg match.

Use `scripts/reference_masks.py leg` for a registered leg pair. The target starts at 98% and the stretch goal is 99%. A result over 99% also meets both. Preserve a stricter project request. Keep the original camera series when re-registering a conflicting drawing. Score separately posed studies as studies and never combine their best angles into one model score.

## Check Reference Consistency Before Modeling

Complete the [pairwise landmark and garment review](view-alignment.md) before the first fit. Record the source measurements and the handoff verification separately from export comparisons.

Register front and rear or opposite profiles from the same pose at one orthographic scale. Use independent landmarks and a shared floor. Inspect joint heights, tip order, handedness, occlusions and camera direction. Compare the same anatomical side across views. Mark inferred surfaces and unmatched poses. A missing reference cannot establish a pass.

Run `python scripts/reference_masks.py foot front.png rear.png --opposing` with isolated black-background grayscale masks. The second mask is mirrored once. For opposing silhouettes the larger of the two model errors is at least half the reference disagreement, by the triangle inequality for Jaccard distance. A lower bound at or above the limit blocks the pair. A smaller bound still requires visual review. Resolve the drawing or camera conflict, preserve the prior record and rerun all checks. Keep unresolved parts in review.

For an exported view omit `--opposing` and compare the reference mask to each rendered mask. Error equals 100 times the area outside the overlap divided by the union. Use `face_check.py` for the additional anatomical checks. Continue editing and reopening the export until every measurement and visual check passes or a specific reference or tooling blocker is documented.

Run this pass on every revision, including a material-only edit. Keep reports private. Finish the existing [inspection](inspection.md) and reference measurements as well.

### Choose the Controlling Reference

When a pair disagrees, first check scale, mirroring, camera, stance, occlusion and whether both images show the same styling. With the strict 5% per-view limit, a 10% disagreement already rules out one common projected mask. A 23% disagreement means at least 11.5% error on one side. Apply this bound only to the same isolated silhouette seen from opposing orthographic cameras. Use `scripts/head_consistency.py` for the inclusive bare-head limit.

Retain the source images and raw results. Record the controlling reference for each disputed region, who selected it and why. Follow an existing user decision, including [priority for hand and foot close-ups](hands.md#resolve-a-conflicting-stance). Resolve a genuine drawing error at its source when authorized. If two approved drawings show different hair arrangements, preserve each as a named variant on one head. Keep both scores with their own references. Never use the better score from a different variant, pose or crop to clear a failed view.

## Check Mesh Integrity and Hidden Surfaces

Run `python scripts/mesh_integrity.py model.glb > integrity.json` with NumPy and trimesh installed. Save the file hash and results for each exported mesh. Any failed solid blocks approval. Report these four checks separately.

- Watertight mesh. Every edge belongs to exactly two triangles.
- Zero open edges. Record boundary and nonmanifold edge counts separately.
- Zero degenerate triangles. Test for zero area, including repeated vertices. Inspect near-zero triangles at the working scale.
- Consistent face winding. Adjacent triangles traverse a shared edge in opposite directions. Check outward normals separately.

Check the original indices before any welding or repair. Inspect split seams and intentional open sheets separately. Record their intended boundaries, keep raw failures visible and never certify an open sheet as watertight. Check intersections and disconnected components separately.

### Diagnose a Suspected Gap

Reproduce the reported camera on the exact export. Compare paint, clay and the isolated surface from both rear obliques, profile, above and below. If a mark disappears in clay, inspect projected shadows, color seams and material sampling. If a ridge persists in clay, compare cross-sections and vertex displacement against the last clean surface. A smooth silhouette or passing topology report alone cannot establish the correct shape.

Assign each silhouette sample to the visible part with a depth or part mask before moving vertices. Keep covered anatomy anchored to its verified shape. Hair can define the profile beyond the back, just as a beard can hide the chest. Never pull the underlying torso out to meet either outline. Fit the covering mesh independently. Reopen the export, hide and restore each layer, compare the same sections and retest neighboring surfaces and all four checks.

### Separate Skin Color From Shape

At a suspected chest slit, mottled shoulder or stretched back, first reproduce the reported angle and save a clean control nearby. Capture the same frame in shaded paint, unlit base color and matte clay without textures or normal maps. Inspect with a moving light, shadows off and the hair, beard and wardrobe hidden individually. Compare the part IDs, depth, alpha, normals and wireframe before deciding on a fix.

| Observation | What to Check and Repair |
| --- | --- |
| The mark remains in unlit color | Inspect texture projection, vertex color, UV boundaries and baked shadows. Restore skin from clean nearby samples. Preserve deliberate age, markings and color variation. |
| Only the lit surface shows the mark | Isolate shadowing, roughness, tangents and normal interpolation. Compare authored normals with the ones the player imports. |
| The mark survives in clay | Cut a section across it. Check for a fold, deeply pinched crease, interpenetration or a true boundary. Inspect from the reverse side. |
| The torso spikes when the hair is hidden | Compare the skin to the last clean torso. Restore the covered region, then fit the visible lock to the correct surface. |

After a paint or normal repair, compare positions and triangle indices to the prior version. Check the newly exposed chest, jaw and nape under both light directions. When editing a GLB, refresh any declared accessor bounds for every changed stream, including vertex colors in their stored component units. Validate the final GLB and any separate layer files, then rebuild the viewer and verify the embedded data. Repeat the affected captures after any change to the export.

### Check Hair and Beard Shape

Follow [Character Hair](../skills/l2-character-hair/SKILL.md#compare-the-saved-result) for each visible hairstyle, mane and beard. A whole-head crop can include the skull, face and neck. Use separate masks for hair and beard. Inspect the internal shapes in clay even when both outlines pass. Record a missing curl, exposed root, abrupt seam or fused group of tips as a visual failure.

Measure the matching close-up and the complete visible length separately, including the ends. Compare original masks at their registered resolution. Show misses along the locked face or ears even when an additional comparison on shared anatomy looks better. If motion or a fit correction changes the profile, use the [rest and release checks](hair-contact.md) to separate a drape conflict from a regression. Keep contact, likeness and raw reference decisions separate. An exception stays visible in the release summary and cannot turn a failed numerical check into a pass.

## Capture the Export

The sweep saves painted and clay hand close-ups at the sides and in front of the chest. Check that every digit is in frame. Add dedicated [palm, back and edge views](hands.md#review-each-hand-on-export) for each hand. The preset crops can miss a raised hand or a long reach.

Walk and Run capture the front and both knee profiles at four matching phases per step. Review `hemWalk`, `kneesWalk`, `hemRun` and `kneesRun` for [fabric catching on either knee](cloth.md#keep-hanging-fabric-clear-of-the-knees). These views use still air where available. Action rigs without a calm track use the baked clip. Check framing and scrub between samples at peak lift. Walk also captures the waist, boots and side drape.

These sheets help locate defects. Use the [exported stride checks](stride-checks.md) for contact at keys and midpoints. Record lower bounds separately from measured surface distances. Include coverage from diagonal views with the cape hidden, followed by the same phases in the full outfit.

For Jump, [check the takeoff and landing intervals](jump-checks.md#check-the-export-between-keys) and [report the coverage of each test](jump-checks.md#verify-playback-and-report-coverage). Separate airborne clearance, horizontal slide, planted gaps and floor penetration.

Supply normalized footfall times in `motion.contacts.Walk` and `motion.contacts.Run` from 0 through 1 for uneven or repeated strides. Otherwise the sweep uses the second footfall from `motion.locomotion` or assumes two equal steps. Recapture both versions with the same sweep script before comparing images.

For [sleeve or pants work](cloth.md#fit-sleeves-and-pants-independently), append `--fit` to **both** capture commands below. The report pairs `sleeves-NN.jpg` with `pants-NN.jpg` by clip. Read each row from front to both profiles to rear. Compare the same row and column before and after. Captures cover the rest pose, listed actions, gait steps including limp variants and the jump where available. They use the default outfit and stride, with still air where supported.

Verify that the garment stays in frame. Reframe for unusual proportions, raised arms or long pants. Inspect the actual mesh at suspect contacts and add views of hidden seams. Check other outfits, motion limits and transitions separately. A sleeve or shadow can enter a pants crop, so confirm an approved garment stayed fixed on the exported mesh.

For animated galleries use the staged dist directory with catalog.json. Install the runtime dependencies with `npm ci` in assets/viewer/runtime. Install Playwright separately and set PLAYWRIGHT_PATH to its absolute module directory if needed. Install Chromium with Playwright or set CHROME_CHANNEL to chrome. Use Python with Pillow and NumPy.

```sh
node scripts/sweep.cjs /path/to/dist /work/before model-id
python scripts/sweep.py /work/before/model-id --symmetry before.npz --landmarks before.json
# After the repair and export
node scripts/sweep.cjs /path/to/revised/dist /work/after model-id
python scripts/sweep.py /work/after/model-id --previous /work/before/model-id --symmetry after.npz --landmarks after.json
```

Supply additional model IDs on the same capture command. Use a fresh output folder. The local renderer uses the viewer stage, a 640-pixel square canvas and the gallery's camera scale. For static assets and other runtimes, use their native capture tools with the same applicable views. Check the actual release player separately, including any prerendered Spin.

Prepare [joint landmark samples](rigging.md#track-visible-joint-landmarks) for each revision. At sampling time add a top-level `files` map from viewer URL paths without query strings to SHA-256 digests of the actual files the adapter evaluated. Include the motion model and any separate tracks. The sweep compares this map with `frames.json` and writes `landmarks.json`. Reusing samples from a different model or jump track fails.

Use `--landmark-gap "reason"` when samples are missing. This produces the visual sheets and blocks approval. For a design without applicable hinges, supply `--no-hinges "reason"` and review that exception. Check the declared inventory against the actual model. A passing report covers only the submitted patches, frames and controls.

## Check Paired Anatomy and Gear

Inventory left and right pairs before export. Record the authoritative side and any intentional differences. A staggered stance, bent knee or camera angle can hide a mismatch. Preserve the inside and outside of each foot, the big toe and the thumb when changing handedness.

1. Anchor each part to its own joint. Remove the pose using the ankle and toe direction for the shoe and the ankle and knee for the shaft. Keep the same physical units. Never rescale either half or center it on its bounding box. Check joint spacing and socket offsets separately.
2. Mirror the approved geometry, normals, material boundaries, seams and hardware. Reverse triangle winding and correct tangent handedness. Remap skin weights to the opposite joints and fit adjoining layers independently.
3. Sample the exported parts with `scripts/symmetry.py`. Store the shoe and shaft as separate pairs. For disconnected pieces use equal and opposite lateral offsets and reverse the second sample order. Check heel height, sole thickness, toe profile, cuff width, strap slope and buckle position. Report the worst local offset and mismatched labels per pair. A stable ankle cross section alone cannot establish a matching boot.
4. Compare opposite feet at equivalent heel strike, stance, toe-off and recovery from both sides. Confirm sole contact, toe clearance, cuff overlap and cloth clearance after rebaking. Preserve a deliberate limp or unequal load. Document any unsampled features.

## Verify Surface Symmetry

Identify each physical center plane before looking at apparent widths. Remove the pose and camera turn. Trace one half and wrap its reflection onto the actual surface. Test the finished composite, including underlying paint, embossed channels, border thickness, attachments and spacing between ribs. Compare a square view and two opposing oblique views with occluding gear removed. Preserve intentional heraldry, wear and handed equipment. Record each exemption and its evidence.

Use a project adapter to export a NumPy archive from the saved mesh. Include scalar string `sha256` of the GLB and a string vector `parts` naming every checked region. For each name P supply these arrays.

- `P_xyz` holds rows of corresponding surface points in the part's local coordinates, shaped rows Ã— columns Ã— 3. Local X is perpendicular to the mirror plane at zero. Pair the first and last columns inward, including the center column when present. Include edge and relief landmarks. Never recenter individual rows to hide drift.
- `P_tol` is a scalar geometric tolerance in those units. Set it before testing from export precision and the smallest meaningful feature.
- `P_labels` is a dense integer grid of final material or ornament classes in the same orientation. Sample equal physical positions on both halves. Exclude lighting. Inspect classification against the artwork so a blank mask cannot pass for missing detail. Test each layer separately where needed.

### Check Layer Fit On Both Sides

Test each fitted pair against the surrounding surfaces on the exported mesh. Count unwanted triangle crossings separately for each side. Check that fasteners still touch their supports. Distinguish intended overlaps from exposed intersections. After resizing a shell, inspect the lining and trim from the original camera angle and the opposite side. Repeat at maximum joint flexion and extension.

Include optional `contacts` in the NPZ as a list of unique test names. For each name, save `<name>_failures` as a nonnegative integer count. Any positive count fails the check. Use separate names for rest and motion. An empty contact report means fit is unverified.

Run `python scripts/symmetry.py samples.npz` for a quick check. The sweep also checks the model hash and writes symmetry.json. Any mismatched label or excessive position error fails. If data is missing, use `--symmetry-gap "reason"` to generate the other sheets with an explicit failed status. For a fully asymmetric design document why the test does not apply. Never treat a skipped check as proof of symmetry.

## Recheck Symmetry Before Delivery

1. **Record the pairs first.** Inventory the paired anatomy, equipment and repeated details in scope before editing. Record the approved source side in anatomical terms and the camera that identified it. Preserve deliberate differences such as scars, handed props and unequal loads. Record the reason for each exception. A pair hidden behind clothing still needs a check.
2. **Keep a common source.** For an exact pair, finish and simplify the approved side once. Reflect the complete surface with its normals, tangent handedness, winding, paint and remapped joint weights. Check the entire circumference through the joins. Four points on a cross section can miss a lump or a shading seam. Keep the original volume and placement when comparing the two sides.
   Protect the center seam and its first ring of neighbors during simplification. Verify that each welded edge has one adjoining face per half. A triangle lying entirely in the mirror plane would be duplicated by reflection. Check both halves for folds and inward triangles even when the mirror difference is zero.
3. **Reopen every final export.** Compare the neutral pair in clay and paint with matched light and cameras from the front, side, back and opposing obliques. Check the reflected overlay, full topology, shading and material boundaries. For skin, match the same bend and load after constraints at contact, support, push-off and recovery across the control range. Opposite limbs often reach the same phase half a cycle apart. Use paired test poses for an intentional limp. Also watch normal playback for clipping, sliding or sudden changes.
4. **Repeat at the destination.** Check the exact asset that the viewer or engine loads. Recheck the same close-ups, phases and release settings. A new bake, compression pass, rig edit or changed asset hash invalidates prior evidence for that asset. Rebuild and rerun the checks. Block sign-off on missing coverage or a mismatch. Record the file hash, number of vertices and matched poses per pair, worst errors with units, exceptions and unverified regions.

### Supply Final Pair Data

Use the surface archive above and run `python scripts/symmetry.py samples.npz --asset model.glb` on each saved export and its delivered copy. The sweep requires the same final evidence. Verify the declared inventory and array counts against the project record and loaded mesh. The checker can only test what the adapter supplies.

- Supply `required_parts` from the pre-edit inventory and `mirrored` with every exact pair in scope. Both are unique one-dimensional Unicode arrays. The first must match `parts`, the second is a subset. For a design with no exact pairs use an empty Unicode array and explain why in scalar string `mirror_exemption`. Keep the general surface checks for every region.
- For each exact pair P include scalar `P_kind` set to `static` or `skinned`. Use corresponding vertex order, positive X side first, in a common frame with X perpendicular to the mirror plane. Use a recorded index map through export. Read both sides from the final mesh without fitting, averaging or copying the source into the test.
- Supply `P_vertices` and `P_normals` shaped (2, N, 3), normalized unlit `P_paint` shaped (2, N, 3 or 4) and integer `P_faces` shaped (2, T, 3). Include all vertices and triangles of the patch. Remap triangle indices to the corresponding vertex order. The reflected side must have reversed winding. Check textures between vertices separately with the dense label mask and renders.
- For a skinned pair include normalized `P_weights` shaped (2, N, B) with both skeletons mapped into the same B bone roles. Supply `P_posed` shaped (2, F, N, 3) from at least two distinct matched poses of the actual rig. Use the same units throughout. Set `P_tol` to measured positional precision for the bind and posed surfaces. The maximum normal vector difference and per-channel paint and weight differences must each be at most 0.000001. Investigate any failure before repeating the export.

## Review Every Sheet

- Check the full turn at 15Â° intervals, four high and four low views at 35Â°, neutral lights and untextured clay. Compare the same angle across finishes. If a mark disappears in clay, check projected occluders, baked shadows, UV seams, color changes and missing trim. If it persists, check geometry, normals and intersections.
- Review the 4Ã— detail bands and each hand. Reframe missed areas and inspect suspect regions at 8Ã— in the player. Match reference crops to each visible component. For a figure include headwear, eyes, shoulders, elbows, hands, chest, belt, cloth layers, knees, boots, weapons, shield and cape. Include backs, soles and hidden returns. Record missing reference angles as inferred.
- Check size, placement and orientation in local coordinates across the symmetry plane. Trace each fastener, socket and strap to both supporting surfaces. Check seating, contact and believable load paths. Review equipped and disarmed views where supported.
- Review each available Walk, Run, left and right Limp and Jump sheet through contact, flight, landing and the loop seam. Inspect the sequence in motion. Run project intersection and stretch tests across frames. Check neighboring poses around each failure, especially elbows, belt, skirts and hems. Record any unavailable checks and why.

## Check the Joint Under the Surface

Require **at most 2% silhouette error for the bare head, under 3% for the styled face and under 5% for each other part**. **Target 98–99% silhouette overlap or better for the body and each visible leg** in every matched view, for humans and creatures. Report the target separately from the minimum acceptance limit. Aim for 2% error on the styled face and 3% on hair, beard, each hand, each foot and every individual finger and toe. Check every matched angle, side and pose separately in paint and clay. Never average away a failure. Measure individual digits with gaps intact. Inspect skin for mottling, seams and baked shadows from above, below and both sides. Resolve visual defects, likeness, digit separation and ground contact before clothing or rigging.

Continue correcting and retesting until each view and the separate local checks pass. Reopen each delivered variant before approving it.

Verify the [hand exercise](hands.md#prove-articulation) independently of the grip held during a gait. Check [all textiles](cloth.md#measure-bending-and-hem-shape) on the evaluated export. Confirm which panels were measured and which were checked visually. Frozen free hems, rigid fingers on an articulated hand and missing evidence block approval. A reduced rig needs equivalent proof from its visible surface.

Require separate [fixed-length and socket checks](rigging.md#verify-fixed-lengths) on the evaluated rig. Any stretch or compression beyond numerical precision blocks release, even if the feet stay planted.

For moving assemblies use [Rigging and Joint Checks](rigging.md). Identify a few points on each rigid surface in the saved asset, including its edges. Inspect their movement relative to the intended parent. Diagnose errors in the neutral pose separately from drift during motion. View the character undressed, fully equipped and with one layer at a time restored. Capture the first visible failure before changing weights or shrinking adjacent parts.

## Correct and Retest

Compare against the last accepted export from identical cameras. changes.json records grayscale RMSE per frame and zero-based [row, column] locations in 40-pixel tiles. Inspect every flag at native size. A mean drop above 22 gray levels or a loss of over 35% of strong local edge contrast suggests a shadow or erased ornament. These are prompts for review. An empty list cannot certify quality.

Keep a private record for each part with reference, frame IDs, observation, severity, cause, repair and retest evidence. Treat broken anatomy, penetration and detached equipment as blockers. Treat lost reference detail and visible material seams as major defects. Record minor deviations too. Preserve adjacent decoration when removing a defect. Fix the source, rebuild, recapture affected views and rerun the full regression set before release. Repeat until the evidence clears the findings or document the specific limitation and leave failed work unverified. Never publish an unresolved blocker as approved.

When a user spots a missed defect, reproduce it on the previous export. Add a general check and a passing control when the cause can recur. Keep project-specific coordinates and fixtures outside this shared skill.

## Verify Each Tail

Follow the [tail review](tails.md) for every tail. Compare the full visible tail on every matched angle, finish and export. Each must exceed 95% silhouette IoU. Repeat after any geometry, attachment or pose change.

## Verify Each Hand and Foot

Use the [same measurement and visual review as the face](hands.md#verify-hands-and-feet-like-faces) before rigging and on each delivered model. Include the neutral and posed views, the previously failing region and the nearest good control. Reject an incomplete, stale or failed report for either side. Preserve the previous verified export.
