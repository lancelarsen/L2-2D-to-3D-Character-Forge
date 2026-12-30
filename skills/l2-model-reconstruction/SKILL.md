---
name: l2-model-reconstruction
description: Build or refine a static editable 3D model from multiple drawings or photos. Use for geometry, alignment, painting, UVs or mesh baking.
---

# Model Reconstruction

## Check Every Object and Creature

For a stricter required minimum per view, set the plan's top-level `minimum_iou_percent` to that percentage. Read "Run the Check" in Forge's `references/object-accuracy.md`. Repeat the affected local tests on the reopened export. An updated construction guide cannot replace a failing measurement against the original.

Require **strictly greater than 95% silhouette IoU at every required angle** for each object, prop and creature. Keep stricter specialist thresholds. Freeze a consistent multi-view study first. Preserve original scores when resolving contradictory art. Repeat full-set passes on the reopened export until every view and visual check passes together. Exactly 95%, missing views and averages fail. Follow Character Forge's `references/object-accuracy.md` and run `scripts/object_views.py` or its exact equivalent.

Before blocking out or refitting from multiple drawings, follow `references/view-alignment.md` in Character Forge. Remeasure the most important visible points independently. Run `scripts/view_alignment.py` with `--verify` on the actual sources. If evidence is missing, do the drawing pass first. Resolve mismatches in 2D before touching the affected geometry.

## Build the Profile in Clay

Use one physical form through the turn. For a nose, follow the same opening, rim, wing and inner wall from below through profile to front. Check the far opening as it disappears. Inspect sections for duplicate cavities, a painted second rim or a pinched bridge. A camera change must leave the neutral mesh, pigment, pose and visibility rules fixed. Confirm the repair in a second renderer with viewer corrections off.

For a hard shell with soft parts, establish straight edges, parallel faces, corner radii, lid arc and pivot in sections before adding grain or flesh. Verify closed dimensions, then isolate each moving insert. Keep the shell rigid through opening and travel unless the design explicitly changes its shape.

For opposing orthographic head drawings, run Forge's `scripts/head_consistency.py` with the project's per-view outline target before fitting. Use `--min-iou 99` for 99%. Preserve the master pair and identify conflicting landmarks in the secondary views. Check the nostril rim and mouth seam in both projections and at an intermediate angle. Keep the surface continuous where an edit meets a protected region.

For a side-profile rebuild, fit the skull and jaw against the profile while constraining widths from the front. Use anatomical topology with eyeballs under wrapping lids, recessed nostrils with a rim, continuous cheek planes and a pinna with a recessed bowl and raised folds. Check between the master angles under raking light before adding detail.

Save a baseline and measure the protected region in registered coordinates. Show changes in the approved view after every edit. If repeated local adjustments introduce pinching, replace the underlying surface or topology before further fitting. Keep geometric detail independent of pigment and custom shading.

For full builds, broad refits and face reconstructions, generate or recover a separate 2D head study without hair or beard. Confirm the face agrees with the approved styled portrait. Check the bare model directly against the four hair-free drawings. Follow Character Forge’s `references/faces.md` and run `scripts/bare_head.py` after at least ten dedicated head revisions. Require at least 98% silhouette overlap per matched angle in paint and clay, local feature checks and visual likeness before styling. Recheck the export with hair hidden and restored. Keep narrower diagnostics scoped.

Use `$l2-character-anatomy` to record the approved proportions and local surface landmarks during construction. Check them again on the neutral base before rigging. Compare side-lit clay and paint so a correct outline cannot hide missing relief. Follow the Forge guide in `references/anatomy.md`.

For every full build, create or reuse two separate, high-resolution 2D references before modeling. Save a dedicated hand sheet and a dedicated foot sheet with the neutral body study. A full-body crop, action pose, glove or boot study cannot replace either sheet. Adapt to the species and record any genuinely absent structures. Verify digit count and side, wrist and ankle transitions, pads and ground contact. Resolve missing views before shaping these parts.

Inventory the supplied views and preserve the originals. Record scale, axes, support plane, camera projections, crop bounds and uncertainty. Register reliable landmarks across views. Keep depth unresolved when the available rays cannot establish it.

Use the neutral construction view for proportions and the approved hero for identity. Start with relaxed, empty hands. Always create or reuse a separate three-view A-pose sheet in minimal, fitted, opaque clothing for each humanoid build. Keep hands empty and remove accessories and effects. Match the front, right profile and rear cameras, scale and pose on a separate sheet for each outfit.

Fully model and verify the base body first, including surfaces hidden by clothing. Save it as a reusable asset. Fit the first outfit and each later outfit as separate removable layers on that same body. Hide each outfit and check all three views for holes, missing anatomy or leftover garment details. Match each corresponding limb segment in neutral 3D, then fit layers and props. Validate the neutral silhouette before reproducing the action. Record any depth inferred from posed art.

## Separate Skin From Painted Details

Inspect the outer eye, brow and ear at high magnification before fitting a bare head. Trace skin separately from lashes, brow hairs, jewelry and painted shadows. Keep the original art and mask alongside the revised guide. Mark inferred skin edges and check the turn between the approved cameras for ridges.

For closed lips, retain the neutral mesh correspondence. If contact surfaces cross, restore their ordering and move both walls together. Check the mouth corners and the profile for daylight. Preserve approved external contours and record any change at the seam.

For mottling, a dark slit or an unexpected ridge, follow "Separate Skin Color From Shape" in Character Forge's `references/quality.md`. Compare shaded paint, unlit base color and clay. Inspect part IDs and sections with the beard and hair off. Repair the first faulty layer. Reopen the export with the target player's normals and material settings.

## Verify the Base Before Advancing

For a full character reconstruction or broad refit, follow the Forge guide in `references/static-passes.md`. Keep baseline 000 and at least ten distinct, individually critiqued base revisions. Keep the approved underlayer. Defer outfits, props, rigging and motion until the base passes. After 010 run `scripts/static_reviews.py` against the review history and continue repairs until every required percentage and visual check passes. Verify the specialist reports on the same export. Missing evidence blocks approval. Show the base beside the art first. Label incomplete work as a diagnostic. Preserve narrower requests.

## Build in Parts

Block out the silhouette and negative spaces. Keep the face, hands, feet, fitted layers, props and removable ornaments separately editable. Fit local forms before attaching them. Choose the better observed side for genuinely paired anatomy, reflect in a neutral local frame, then pose each side. Match both mounting positions, sizes, relief and engraved paths. Preserve handed objects, text and deliberate wear.

Fit angled surfaces in their own planes. Rectify the art before applying it to the surface and rotate the finished part into its carrying pose. Check thickness, edges, fasteners and hidden backs. Seat settings directly on curved surfaces. Build complete soles and enough volume at each ankle to survive flexion.

## Shape the Attachment

For a scaled character, use an approved patch as the reference for plate shape, overlap, color and relief. Continue it from hands through wrists and arms, feet through ankles and legs, and across the shoulders, chest, back, neck and tail where the design calls for scales. Let size and direction change with anatomy. Inspect the transitions under grazing light at rest and in flexion. Protect approved digit, claw and foot shapes while extending surface detail.

For every projection, mark the seat on the parent surface, the direction it leaves, its first bend and a point on the next stable section. Check the profile, mounting view and a turn between them. Fit the visible edge and body-facing edge separately. Preserve the intended width and taper as the part clears the surrounding layers. Check the cross-sections in isolation. A round tube forced around a seam can add an unintended elbow. A flattened root can hide a pinch.

Keep the accepted seat, free length and tip fixed for a local repair. Inspect contact with the parent and clearance to each layer, including binding and stitching. Reopen the saved mesh, repeat the local edge and direction tests and inspect the assembled turn in clay and paint. Use the attachment checks in `references/static-passes.md` and `references/tools.md`.

## Match Each Face

Check how the face widens from front to back. Follow “Check Cross-Sectional Curvature” in the Forge guide `references/faces.md`. Match the forward taper and crest across neighboring slices on both sides while preserving the approved silhouette, attachment seams and landmarks. Recheck after reduction.

Finish the hair-free head first. Sculpt the scalp, ear attachments, jaw underside and nape. Make the neck flow into the jaw and skull without a circular ledge or overlapping shells. Keep baked hair shadows and caps with the hairstyle. Compare skin tone, normals and surface response across the join under neutral and grazing light.

Follow "Check the Jawline" in `references/faces.md`. Keep the approved jaw as a control. Compare the front taper and both jaw corners, then trace the underside from chin to throat in profile. Check for a shelf or notch from below and through both three-quarter turns. Recheck after nearby edits and on the exported mesh.

Register the face separately from the figure. In bare clay, shape the skull, eye sockets, lids, cheeks, nose, lips, jaw and chin using front and profile landmarks. Keep pupils on the eyes. Keep permanent markings and anatomical horns in the bare comparison. Once the head passes, restore hair, facial hair and ornaments one layer at a time. Compare front, both shallow turns, three-quarter views, profiles and rear in paint and clay. Run `scripts/face_check.py` with the approved portrait, then fix, recapture and verify each feature on the saved mesh before rigging. Preserve the actual species, expression and intentional asymmetry.

Use feature limits and visual identity to decide when to stop. Keep the baseline and tolerances fixed across attempts. Run `scripts/face_passes.py` with the plan, baseline and successive pass folders. After two attempts without fewer failures, check registration and change methods. Preserve the best verified version. Neither a fixed number of passes nor a plateau clears an outstanding issue.

Before handoff, rigging or the first outfit, run `python scripts/face_check.py portrait.json baseline candidate --verify candidate/face-notes.json --asset character.glb --bare-head heads/Face` from Character Forge. Substitute the actual paths. Set the same `subject` on both plans and record the approved `bare_review_id` in the styled plan and hair-off delivery notes. Verify both states on the exact export, including standalone GLBs. Show each drawing alongside matching paint and clay captures and report regressions. Missing evidence keeps the face in review.

## Sculpt Hair and Beards

Use `$l2-character-hair` for hair, manes and facial hair. If an old sculpt fuses skin and hair, reconstruct and verify the uncovered head before adding separate locks. Preserve the approved head, chest and back. Move the covering part to fit its own contour. Build primary locks in clay and check the overlap, taper and depth through a turn before painting finer strands. See `references/tools.md` for the swept lock example and `references/hair-contact.md` for resting fit and four-state verification.

## Verify Each Tail

Follow Character Forge `references/tails.md`. Require a separate consistent seven-view sheet before sculpting each tail. Use registered paint and clay captures for all seven and every additional matched angle. Keep correcting the mesh and rechecking every export until each view exceeds 95% silhouette IoU. Check the widest section at the body, smooth taper and centered dorsal ridge against the approved anatomy. Inspect the intact join in close-up for a crease or break in the skin pattern, in clay and paint. Repeat in motion at both extremes of the side-to-side swing, the center crossing and maximum flexion. Check clothing and ground clearance.

Cut a rounded opening in every layer the tail passes through, starting with the undergarments. Fit it to the tail's width and angle without narrowing the root. Turn or bind the edge and stitch the entire hem. Hide the tail to inspect the cutout, then restore it and check the fit from behind and below. Keep the stitching on the removable garment.

## Verify Each Hand and Foot

Compare opposing drawings of the same pose on one landmark-registered canvas. Use `scripts/reference_masks.py --opposing` and the controlling reference guidance in `references/quality.md`. Preserve originals, masks, registration and raw discrepancies. Follow the user's chosen close-ups for shape, even when the stance must change. Keep wrist and ankle placement, proportions and ground contact under review. See `references/hands.md` for conflicting poses. Never shift individual parts in a capture to clear a failed score.

Require **at most 2% silhouette error for the bare head, under 3% for the styled face and under 5% for each other part**. **Target 98–99% silhouette overlap or better for the body and each visible leg** in every matched view, for humans and creatures. Report the target separately from the minimum acceptance limit. Aim for 2% error on the styled face and 3% on hair, beard, each hand, each foot and every individual finger and toe. Check every matched angle, side and pose separately in paint and clay. Never average away a failure. Measure individual digits with gaps intact. Inspect skin for mottling, seams and baked shadows from above, below and both sides. Resolve visual defects, likeness, digit separation and ground contact before clothing or rigging.

Run `face_check.py` in paint and clay on every delivered variant. Keep the mask, cameras and baseline fixed. Document unmatched rotations in `visual_only`. Keep revising and retesting until all angles, local checks and visual findings pass. Report the minimum and individual scores. See `references/faces.md` in the suite.

Apply the face accuracy checks to every visible hand and foot separately. Freeze the approved art, original export, matching pose, camera, light and tolerances. Capture seven close-ups per part in paint and clay. Include both edges of the hand and the intended gesture. Check both sides of the foot, the sole and ground contact. Hide equipment and effects, then restore them.

Use the suite’s `scripts/face_check.py` and `scripts/face_passes.py` with a dedicated hand or foot plan per side. Measure local color, profile and independent landmarks in each matched view. Record the worst error and any regressions. Inspect unmatched views visually. Correct failures and retest. After two attempts without fewer issues, check registration and change methods. Verify the reports and observations against each delivered file with `--verify` and `--asset`. Missing evidence or an unresolved defect blocks approval before rigging, the first outfit and delivery. Repeat on the moving rig. Follow `references/hands.md` in the suite.

## Sculpt Hands and Cloth Separately

Build one relaxed hand from the wrist through the cupped palm, thumb mound, webs, staggered knuckles, individual bends, pads and nails. Review palm, back and edge in clay before mirroring the neutral anatomy. Pose each hand independently. Reject ball palms, tube fingers, missing thumb opposition and pointed skin tips. Check again without props, cuffs and glow.

Isolate each finger and thumb. Measure both dimensions across the skin before, through and after each bend. Preserve pad volume and a continuous taper when fitting overlapping outlines. Recheck in motion on both saved hands. A pinched shaft blocks delivery even above 95% silhouette overlap. See the `sections` check in `references/hands.md`.

Map every textile. Give hanging panels depth, folds and enough geometry for independent movement across the hem and down the length. Fit lining and flexible trim to the same surface. Keep hard fittings separate.

Shape sleeves and pants independently over the verified body. Take sections perpendicular to each limb and compare width and depth with the outfit drawing. Taper the biceps, cuff, thigh and knee locally. Preserve the intended folds, cuff thickness and room to bend. Check both sides and verify that approved garments stayed fixed after export. See `references/cloth.md` for the fitting procedure.

## Revise Before Motion

For a full build or broad refit, freeze the first complete standing model. Unless the brief says otherwise, critique and revise it at least four times. Continue while any required view, attachment or fit check fails. After two stalled attempts, recheck the reference and change methods. Review likeness and gesture, fitted armor or other rigid layers, cloth and finishes, then how the parts fit together. Carry each finding into the next edit. Render the same front, profile and back cameras after each revision. Retain each sheet, the critique and the closest earlier matches. Model the hidden returns, linings and attachment points when the drawing shows only one side.

## Bake and Compare

Run `$l2-character-skin` automatically before fitting coverings and after export. Inventory exposed skin and hidden returns, protect deliberate pigmentation and check material joins in unlit color and clay. Follow `references/skin.md` in the suite.

Run `python scripts/mesh_integrity.py model.glb` from the suite on every saved export. Require a watertight mesh, zero open edges, zero degenerate triangles and consistent face winding for every solid. Check the close-up in paint and clay with covering parts hidden and restored. A closed mesh can still have a spike. Fit each visible contour only to the part that creates it. See `references/quality.md` in the suite.

Use Godot and a separate saved mesh by default. Compare clay, surface IDs and painted views. Reject projected background, baked shadows, duplicate faces and seams. Keep approved engraving when removing dark patches. Compare silhouettes and landmarks per view at native resolution, including hands and obscured edges. Reopen the export and repeat the checks with identical cameras. Hand off the editable source, baked asset, part names, coordinate system, scale and measured differences.

## Recheck Symmetry Last

Keep the approved side as the source for each exact pair. Simplify it once, then mirror the full mesh and its surface details. Check the entire contour around each join after export and again on the delivered asset. Follow the final symmetry checks in `references/quality.md`. Resolve mismatches and missing coverage before sign-off.

## Shared Tools

For the full suite, locate `l2-2d-to-3d-character-forge` beside this installed skill or two levels above this file’s directory in the source checkout. Read `references/reference-set.md`, `references/faces.md`, `references/hands.md`, `references/cloth.md`, `references/sculpt.md`, `references/static-passes.md`, `references/tools.md` there for the detailed workflow and available tools. Resolve suite commands from that root. If installed alone, follow the steps above with the project’s own tools. State which measurements you could verify. Keep the task scoped to the requested work.

## Finish Each Character Turn

Follow the user's standing GitHub instructions, including for skill-only edits. When authorized, run the relevant checks, commit only this turn's changes, push to each owning GitHub repository and verify the remote commit before replying. Skip empty commits. Respect local-only requests and report any work left unpushed.

If the user has configured a private character source backup, follow its end-of-turn instructions too. Include new or revised originals and editable files from this turn, even outside the project checkout. Verify the private destination and the remote commit. Keep private assets out of shared skill repositories.

For temporary viewer checkouts, follow `$l2-model-viewer` before opening Site source. Use a detached worktree that shares the permanent viewer's Git history.

After verifying all required GitHub commits and backup contents, remove this turn's disposable staging files, downloads and test restores. Recheck exact paths and contents first. Preserve originals, deliverables, evidence, shared work and anything changed, unexpected or linked. If verification fails, keep the files. Confirm cleanup and report any leftovers.
