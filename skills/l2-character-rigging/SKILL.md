---
name: l2-character-rigging
description: Fit or repair skeletons, skin weights, joints, foot pivots and rigid armor on an existing character. Diagnose bending plates or stretching limbs.
---

# Character Rigging

For every outfit, automatically run Character Forge’s `references/garment-clearance.md` procedure on the saved mesh and viewer copy. Check the entire garment against its moving supports at rest, at every key and halfway between keys. Include binding, embroidery, fasteners and openings. Block release on buried samples, missing clips, broken seams or visible gaps.


Use `$l2-character-anatomy` before binding and again on the skinned export. Verify joint centers, fixed segment lengths and visible surface landmarks in neutral, bent and loaded poses. Follow the Forge guide in `references/anatomy.md`.

Map the actual anatomy first. For digitigrade legs, extra limbs, wings or mechanical linkages, identify each pivot, load path, contact surface and permitted translation. Apply the human examples only where that structure exists. One tracked point can reveal displacement. To separate a rigid shift from bending, compare several noncollinear points and their pairwise distances.

Before rigging a full character, confirm the bare head passed against the separate hair-free 2D drawing before the styled review. Keep the approved head and `bare_review_id` when skinning. Reopen the rig, hide and restore the hair and beard, and verify both states against the same references with `face_check.py --verify`, `--asset` and `--bare-head`. Follow Character Forge’s `references/faces.md`.

Rig the complete body independently of armor, robes, boots and gear. Reuse its skeleton, joint positions and bind pose across outfits. Attach garment-specific bones beneath the shared rig without changing the body’s bone lengths. Test the same poses on the body alone, dressed and after removal. Check that all body surfaces return and deform as before.

Keep the approved rest mesh and work on a skinned copy. Inspect units, rest transforms, bind matrices and bone hierarchy. Locate paired joints in anatomical space before applying the pose. Fit hips inside the pelvis, knee axes through the leg, ankles at the malleoli and toe pivots under the ball of each foot. Mirror the complete neutral feet and boots, including thickness, soles, closure placement and pivots. Preserve outward toe rotation separately.

## Verify the Base Before Advancing

For a full character reconstruction or broad refit, follow the Forge guide in `references/static-passes.md`. Keep baseline 000 and at least ten distinct, individually critiqued base revisions. Keep the approved underlayer. Defer outfits, props, rigging and motion until the base passes. After 010 run `scripts/static_reviews.py` against the review history and continue repairs until every required percentage and visual check passes. Verify the specialist reports on the same export. Missing evidence blocks approval. Show the base beside the art first. Label incomplete work as a diagnostic. Preserve narrower requests.

## Check Paired Bind Lengths

Use the neutral construction pose, typically an empty-handed A-pose. Before skinning and again on export, compare every matching left and right joint-to-joint length in the same physical frame. Verify upper arms and forearms independently, then thighs, shins and other paired segments. A fixed but unequal pair can pass a motion test. Resolve unexplained differences before posing. Run `scripts/rig_check.py bind.json --pairs pairs.json --tolerance VALUE` from the suite root with declared left/right names and measured precision. Review unpaired entries and document real exceptions.

## Align the Visible Bend

Mark each visible hinge independently in the neutral body. For each knee, locate the patellar relief, rear crease, hip, pivot and ankle in front and profile. Set expected axial, lateral and depth offsets from the approved design. Preserve natural surface depth. Both sides can be wrong by the same amount.

Track stable skin patches through extension and deep flexion with `scripts/joint_landmarks.py` as described in `references/rigging.md`. Check the weights if the cap follows one segment rigidly. If the pivot is sound, refit the contour, paint and articulation around it. Recheck the optimized mesh for pinching and inverted faces.

## Bind Each Tail

Use `references/tails.md` in Character Forge. Start at the broad pelvic attachment and follow the centerline through the taper. Use the dorsal surface to control roll so any ridge stays centered. Spread the bend over the root and adjacent body surface. Check all copies of shared vertices across UV and material boundaries with skinning and corrective shapes active. Sweep to both sides, extend and curl. Inspect the exported join for gaps, pinching, a dark ring or sliding scales at the clothing opening.

For each fitted tail cutout, bind the stitches to the hem. Blend the movement of the tail base into the surrounding fabric. Test opposite swings with each thigh raised. Check from below that the lower edge stays rounded and the thread follows the fabric without sliding.

## Bind and Stress the Rig

For an exposed skeleton, follow forearm bones through the wrist into the hand in neutral, twist and grip. Inspect the gaps from the palm and back without sleeves. Use the visible joint surfaces to place pivots. Keep neighboring bones rigid and preserve intended joint space.

For detachable parts, record each piece's parent, local bind transform and equipped owner. Release from the evaluated pose with continuous world position and orientation. On return, check each piece against its original socket before handing control back to the rig. Repeat after a different hit direction and with another loadout. Look for duplicates, missing gear and accumulated offsets.

Use continuous weights for skin and cloth. Keep a rigid shell and its metal edging together. Weight flexible trim to its local cloth surface. Limit blending to concealed overlaps. A shin plate should follow the shin all the way down to the ankle guard. Let overlapping guards articulate over the boot. Test deep bends, toe-off, twist and both sides of the stride with removable layers hidden and shown.

Lock the hip sockets in pelvis space. Solve fixed-length limbs with a stable knee direction. When a target is out of reach, adjust the shared body position or contact timing. Check that a single thigh never slides out of its socket. Preserve head follow-through, grip transforms and equipment pivots.

## Protect the Face

Hide the hairstyle and inspect head turns, nods and tilts from both sides and behind. Let the neck carry the turn gradually while the jaw retains its shape. Across a material split, match paired boundary positions, normals and joint weights. Check the reduced export for opening seams, a pivot ring, stretching or a pinched throat. Restore each fitted style and repeat.

Start with a verified neutral portrait. Compare it with the skinned rest pose in the same seven cameras. Keep each globe seated through gaze changes. Sample supported blinks, brow poses, jaw opening and expressions independently, together and between keys. Check lid closure, iris alignment, lips, teeth, hair, markings and attachments at extremes and after returning to neutral. Repeat on the exported rig. Distinguish static likeness from tested motion.

## Bind Removable Hair and Beards

Use `$l2-character-hair` and the Forge guide `references/hair-contact.md` for moving locks. Bind the verified resting shape to a separate set of guides in head or jaw space. Keep skin, brows, lashes, body weights and approved expression controls unchanged. Match the weights across split boundaries and carry ridges, lining and wisps with their parent curl. Blend influence by smooth 3D distance near steep neck and shoulder contours. Check the skinned surface for folds between keys even when guide lengths pass.

Keep stable layer IDs on every rigid and skinned part in the saved model. Importers can place skinned mesh nodes outside their original group. Verify that each switch reaches every part and keeps any shared guides available. Compare the uncovered face before and after binding on every variant.

## Verify Each Hand and Foot

Compare opposing drawings of the same pose on one landmark-registered canvas. Use `scripts/reference_masks.py --opposing` and the controlling reference guidance in `references/quality.md`. Preserve originals, masks, registration and raw discrepancies. Follow the user's chosen close-ups for shape, even when the stance must change. Keep wrist and ankle placement, proportions and ground contact under review. See `references/hands.md` for conflicting poses. Never shift individual parts in a capture to clear a failed score.

Require **at most 2% silhouette error for the bare head, under 3% for the styled face and under 5% for each other part**. **Target 98–99% silhouette overlap or better for the body and each visible leg** in every matched view, for humans and creatures. Report the target separately from the minimum acceptance limit. Aim for 2% error on the styled face and 3% on hair, beard, each hand, each foot and every individual finger and toe. Check every matched angle, side and pose separately in paint and clay. Never average away a failure. Measure individual digits with gaps intact. Inspect skin for mottling, seams and baked shadows from above, below and both sides. Resolve visual defects, likeness, digit separation and ground contact before clothing or rigging.

Run `face_check.py` in paint and clay on every delivered variant. Keep the mask, cameras and baseline fixed. Document unmatched rotations in `visual_only`. Keep revising and retesting until all angles, local checks and visual findings pass. Report the minimum and individual scores. See `references/faces.md` in the suite.

Apply the face accuracy checks to every visible hand and foot separately. Freeze the approved art, original export, matching pose, camera, light and tolerances. Capture seven close-ups per part in paint and clay. Include both edges of the hand and the intended gesture. Check both sides of the foot, the sole and ground contact. Hide equipment and effects, then restore them.

Use the suite’s `scripts/face_check.py` and `scripts/face_passes.py` with a dedicated hand or foot plan per side. Measure local color, profile and independent landmarks in each matched view. Record the worst error and any regressions. Inspect unmatched views visually. Correct failures and retest. After two attempts without fewer issues, check registration and change methods. Verify the reports and observations against each delivered file with `--verify` and `--asset`. Missing evidence or an unresolved defect blocks approval before rigging, the first outfit and delivery. Repeat on the moving rig. Follow `references/hands.md` in the suite.

## Exercise the Hands and Loose Panels

For an articulated humanoid, place three bending segments per finger. Give the thumb a mobile opposing base and two bends. Test spread, curl, thumb-to-finger contact, grip and release. Inspect the skin in clay. A digit pivoting in one rigid piece fails. Prevent neighboring fingers from pulling one another. Check hand length, independent bends and the palm web on each side.

Give loose fabric independent motion across and down each panel. Check the lining and border for rigid weights. Run `scripts/deformation.py` on the evaluated finger exercise and the free fabric before approving the rig.

## Rig a Casting Arm

For a drawn symbol, solve to the closed fist's knuckles in the casting plane. Include the rotated offset from wrist to tracing point in the forearm reach. Share the ordered path and spell time with the stroke. Preserve the elbow bend direction at each corner. Check the farthest point in every gait before sizing the symbol.

Keep the approved local rotations of every casting digit, including the thumb, through the entire charge and the start of the push. Release the knuckle target as the elbow gathers. The wrist should travel with the body. Begin uncurling only as the arm drives forward. Use the same flat-palm target for standard and charged casts. Give the enlarged effect clearance by adjusting its distance from the palm along the aim line. Preserve the arm pose, finger lengths and socket scale.

Use the wrist, middle knuckle and index-to-little span to build a palm frame. Check its sign on each side. Solve the desired world orientation in the moving parent's local frame. Split forearm roll from wrist extension, share the roll over the twist joints and preserve segment lengths. Adjust the elbow plane before adding wrist bend. Check both the wrist surface and the cuff rim at maximum extension.

Limit the action to the free shoulder, elbow, twist controls, wrist and fingers. Exclude the staff arm, its socket and all gripping digits. Check that shared parents and secondary constraints leave the loaded wrist on its approved path. Restore the underlying rotations before each mixer update, including constant channels. Verify seeking, cancelling mid-hold, changing charge during a push and returning to the current gait without drift. See `references/spellcasting.md` in Character Forge.

## Bind a Carried Item

Trace the weights through every distal pad, especially a thumb tip that follows the wrist during opposition. Correct local weights and preserve a separate open hand. Use a reversible grip shape for soft compression. Check the posed normals, webbing and cuff after export.

Attach rigid pieces through a single unscaled hand frame. Measure off-axis landmarks at the grip and both ends in wrist space, then compare their pairwise distances with bind values. The first test catches slipping or twisting. The second catches bending or scaling. Keep hard fittings out of cloth and finger blends. See `references/held-props.md` in Character Forge.

## Check the Rig Under Load

For Jump, use `references/jump-checks.md` in Character Forge. Track the lowest deformed sole separately from the planted heel, ball or toe patch. If the tread sinks only between keys, add samples around release and touchdown and refit the foot targets. Keep the floor, segment lengths and sockets fixed. Recheck each kneecap at peak lift and deepest compression.

For Walk and Run, use `references/stride-checks.md` in Character Forge. Keep the approved anatomy and underlayer intact when adding weights. Compare original bind attributes, indices and materials separately from new skin channels. Track a fixed anterior surface patch against each knee hinge through flexion and recheck boot clearance in shin space.

Fit the heel, forefoot and toe pivots to the actual tread. Look under the foot during push-off. Long triangles spanning the flex line can open a gap even with correct pivots. Subdivide the affected boot surface locally and blend its weights across the bend. Recheck the boot sole, cuff, skin coverage and protected model.

## Verify the Export

Sample the actual exported skin between keys. Compare socket coordinates in pelvis space, segment lengths, plate vertices in bone space, boot contacts and opposite-side pivots. Inspect front, side, rear and below for collapses and holes. Return the rig, rest transform conventions, joint map, contact landmarks and worst errors with their phases.

## Keep Joint Distances Fixed

Never stretch or shorten a rigid segment to reach a target. Lock each adjacent joint pair to its approved bind length on both sides throughout motion. Keep hip and shoulder sockets anchored to their parents. Disable stretch IK, animated bone scaling and independent socket translation. Allow joint rotation and shared body travel. The distance from hip to ankle can change as the knee bends, but hip to knee and knee to ankle must each stay fixed. Apply the same rule to arms, feet and other rigid chains.

If a target exceeds reach, change timing, flight, joint angles or shared body position. Limit the requested reach if necessary. Check the evaluated pose after IK, blending and export across the entire stride range, including intermediate values and transitions. Block release on any length change beyond measured numerical precision or any detached socket. Report missing verification explicitly.

## Recheck Symmetry Last

Map weights by anatomical bone role and compare the complete skin on both sides in neutral and matching flexion. Recheck the exported and delivered rig after all constraints. Preserve intentional differences in the performance. Follow the final symmetry checks in `references/quality.md`. Resolve mismatches and missing coverage before sign-off.

## Shared Tools

For the full suite, locate `l2-2d-to-3d-character-forge` beside this installed skill or two levels above this file’s directory in the source checkout. Read `references/reference-set.md`, `references/faces.md`, `references/hands.md`, `references/cloth.md`, `references/rigging.md`, `references/motion.md` there for the detailed workflow and available tools. Resolve suite commands from that root. If installed alone, follow the steps above with the project’s own tools. State which measurements you could verify. Keep the task scoped to the requested work.

## Finish Each Character Turn

Follow the user's standing GitHub instructions, including for skill-only edits. When authorized, run the relevant checks, commit only this turn's changes, push to each owning GitHub repository and verify the remote commit before replying. Skip empty commits. Respect local-only requests and report any work left unpushed.

If the user has configured a private character source backup, follow its end-of-turn instructions too. Include new or revised originals and editable files from this turn, even outside the project checkout. Verify the private destination and the remote commit. Keep private assets out of shared skill repositories.

For temporary viewer checkouts, follow `$l2-model-viewer` before opening Site source. Use a detached worktree that shares the permanent viewer's Git history.

After verifying all required GitHub commits and backup contents, remove this turn's disposable staging files, downloads and test restores. Recheck exact paths and contents first. Preserve originals, deliverables, evidence, shared work and anything changed, unexpected or linked. If verification fails, keep the files. Confirm cleanup and report any leftovers.
