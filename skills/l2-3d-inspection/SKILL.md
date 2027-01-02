---
name: l2-3d-inspection
description: Audit 3D assets and animated exports for reference mismatches, symmetry, clothing gaps and clipping at rest and in motion, surface loss, broken joints and regressions.
---

# 3D Inspection

For every outfit, automatically run Character Forge’s `references/garment-clearance.md` procedure on the saved mesh and viewer copy. Check the entire garment against its moving supports at rest, at every key and halfway between keys. Include binding, embroidery, fasteners and openings. Block release on buried samples, missing clips, broken seams or visible gaps.


## Build Without Shadows

Check the actual renderer and the saved captures. Disable cast, self and contact shadows, floor blobs and ambient occlusion. Compare both revisions with identical neutral lighting. Orbit and scrub one full cycle with the camera fixed. Fail any moving shadow on the character. Compare against the unlit surface to locate baked marks.

## Check Every Object and Creature

Require **strictly greater than 95% silhouette IoU at every required angle** for each object, prop and creature. Keep stricter specialist thresholds. Freeze a consistent multi-view study first. Preserve original scores when resolving contradictory art. Repeat full-set passes on the reopened export until every view and visual check passes together. Exactly 95%, missing views and averages fail. Follow Character Forge's `references/object-accuracy.md` and run `scripts/object_views.py` or its exact equivalent.

First compare the source drawings to one another. Follow Character Forge’s `references/view-alignment.md` and verify the saved handoff with `scripts/view_alignment.py --verify` and independent landmark picks. Report source conflicts separately from model errors. Inspect both three-quarter renders for inferred depth.

## Reject False Likeness Passes

Test the user's complaint independently of the score. Reopen the reported angle at the original scale, pause the pose, and compare the reference, previous asset and candidate. Check a small turn to either side. For a perforated surface such as a rib cage, measure the occupied pixels with holes intact and inspect the openings separately. Label any filled outer contour as a diagnostic. An unchanged outline can hide a buried detail, lost gap or duplicated inner edge.

When a user gives a stricter overlap requirement, enforce it on every applicable view. For object and creature plans set `minimum_iou_percent` in `scripts/object_views.py` input. Where an approved angle must keep its overlap, supply that view's `protected_render` as described in "Run the Check" in Forge's `references/object-accuracy.md`. Keep raw scores for the original art separate from any corrected construction target. Show what changed in the worst view and what happened to the best approved view. See Forge's `references/revision-review.md`.

Compare same-scale artwork, prior clay and candidate clay at full size. Inspect the nasal wing and nostril arch, eyelid contact, cheek plane and inner ear in profile and an intermediate rotation. Check both sides under a second light. Record specific defects, edits, regressions and remaining gaps per revision. Reopen the exported mesh for final verification.

Report silhouette overlap separately for each camera. Also measure independent internal landmarks, feature curves and protected-region drift against frozen references. Identify inferred depth or curvature when no measured 3D reference exists. Never translate outline overlap into a percentage of facial likeness. Reject a visibly wrong result even when numerical tests pass.

Start a reported head mismatch with the approved uncovered artwork beside the uncovered model. For fixed opposing orthographic views, run Forge's `scripts/head_consistency.py` with the project's outline target before fitting. Use `--min-iou 99` for 99%. Follow "Check the Head Drawings Against Each Other" in `references/faces.md`. Keep conflicting views visible. Report the ceiling for the drawings separately from each measured model overlap. Recheck local contours at native resolution and under magnification. A clean silhouette can hide a pinched rim or a mouth seam that opens at a slight turn.

For full builds, broad refits and face reconstructions, generate or recover a separate 2D head study without hair or beard. Confirm the face agrees with the approved styled portrait. Check the bare model directly against the four hair-free drawings. Follow Character Forge’s `references/faces.md` and run `scripts/bare_head.py` after at least ten dedicated head revisions. Require at least 98% silhouette overlap per matched angle in paint and clay, local feature checks and visual likeness before styling. Recheck the export with hair hidden and restored. Keep narrower diagnostics scoped.

Run `$l2-character-anatomy` on the exact export. Recheck each proportion, paired surface landmark and bend independently in clay, paint and any supported motion. A symmetric silhouette can hide missing relief on both sides. Follow the Forge guide in `references/anatomy.md`.

Freeze the approved reference, prior export, cameras, units and lighting. Respect review-only requests. Otherwise repair defects in their editable source and recapture the same evidence. Distinguish measured failures, visual judgments and hidden surfaces inferred from other views.

## Verify Facial Contact and Mask Boundaries

Check the exported head for self-intersections at the mouth, eyelids and ear roots. A watertight mesh can still cross itself. Record the tested mesh, locations, pair count and test exclusions, including coplanar or adjacent triangles. Compare against the neutral base when a crossing appears. Check both the visible contour and vertex displacement inside approved regions.

When a painted detail extends beyond skin, report outline overlap against both the original mask and the documented skin estimate. Compare the affected area separately and show intermediate angles. Do not treat an inferred guide as independent likeness evidence.

## Verify the Base Before Advancing

For a full character reconstruction or broad refit, follow the Forge guide in `references/static-passes.md`. Keep baseline 000 and at least ten distinct, individually critiqued base revisions. Keep the approved underlayer. Defer outfits, props, rigging and motion until the base passes. After 010 run `scripts/static_reviews.py` against the review history and continue repairs until every required percentage and visual check passes. Verify the specialist reports on the same export. Missing evidence blocks approval. Show the base beside the art first. Label incomplete work as a diagnostic. Preserve narrower requests.

## Check the Neutral Model First

Compare empty hands, separated arms and exposed joint landmarks against the construction sheet. Verify corresponding bind lengths per segment before testing motion. Treat equal total reach as insufficient. Check the unobstructed base, then the dressed figure, then the equipped signature pose against their matching references. Record exceptions and uncertain hidden depth. Do not score different gestures as the same view.

For a character with interchangeable clothes, reload the saved body without any outfit. Compare the original body with the result after fitting, changing and removing the clothing in the same front, profile and back cameras. Check the face, hair, hands, feet and any appendages, plus every newly exposed surface. Flag missing geometry, stale visibility masks and clothing shadows baked into skin. Repeat in a matched pose when rigged.

## Inspect the Surface

Check the skin report's `transition` peaks and inspect the full paths through visible joins. Record any unexplained color step, band or reversal and its before and after measurements. Verify the center and both sides with the same framing, including oblique views. Block approval while an unintended band remains.

Automatically run `$l2-character-skin` on the exposed base and each delivered variant. Inspect every skin sheet, record the evidence behind each decision and repeat after repairs. See `references/skin.md` in the suite.

Run `python scripts/mesh_integrity.py model.glb` from the suite on every saved export. Require a watertight mesh, zero open edges, zero degenerate triangles and consistent face winding for every solid. Check the close-up in paint and clay with covering parts hidden and restored. A closed mesh can still have a spike. Fit each visible contour only to the part that creates it. See `references/quality.md` in the suite.

Compare every comparable reference in paint and clay. Report per-view silhouette and landmark errors and identify the worst region. Inspect a full rotation, intermediate angles, underside and close-ups. Compare local mirrored shapes in neutral pose, including boots, soles, buckles, armor decoration, engraving, insets and attachment positions. Mask intentional asymmetry explicitly. Inspect normals, seams, UVs, material IDs, flicker, dark projection artifacts and lost detail.

For suspected gaps or mottling, reproduce the reported angle and use "Separate Skin Color From Shape" in `references/quality.md`. Inspect lit, unlit and clay passes with each covering part hidden. Save raw counts per solid, including nonmanifold edges. Check outward normals and visible intersections separately. Validate all changed GLB streams, including vertex color bounds, and recheck the exact viewer asset.

## Inspect Every Attachment

For horns, tusks and other parts with a rounded cross-section, check the back and underside of each bend in clay under raking light. A dent can hide inside a correct outline. Cut a series of planes across the bend and its neighboring sections on both sides. Use the same cuts and scale before and after the repair.

For a section that should be convex, project one complete outer contour onto two perpendicular unit axes in the cutting plane. Pass those 2D points to `inward_depth(points)` in the suite’s `scripts/section_depth.py`. Measure the whole contour before selecting the affected side. Record the deepest point, its units and the largest intended groove depth. Inspect any recess wider or deeper than the intended detail. Keep separate loops apart and skip this test for deliberately concave shapes.

Correct the underlying curve first. Follow the growth rings around the bend in paint and clay, then check the join and the approved views again on the exported mesh.

Inventory the roots of tails, wings, horns, ears, straps and other projections before editing. Include the first bend and an adjacent section that already looks right. In the suite, declare each measurable join under `attachments` using `references/tools.md`. Use registered edge scans for mean, P95, peak error and direction. Reject clipping, missing samples or any failed local limit even when the whole view passes. For hidden joins, use isolated geometry and document the limits of the evidence.

Compare reference, previous and current profiles at the same scale. Turn to the mounting surface and an intermediate angle. Inspect cross-sections, taper and both edges in clay. Verify contact at the intended seat and clearance elsewhere, with nearby layers hidden and restored. Record curve and fit findings separately. Recheck the saved model and keep the failing example and control.

## Inspect Each Face

Check cross-sectional curvature on paired surfaces even when the silhouettes match. Use the Forge guide in `references/faces.md` and `scripts/section_curvature.py`. Compare each side’s front taper, widest depth and curvature across neighboring slices in the approved mesh and export. Log hidden depth as inferred unless independently measured. Repeat the original landmarks and inspect both obliques in paint and clay.

Require a separate `head_base` finding on the saved asset. Show the hair-free head beside its 2D study, then restore the style in the same cameras. Check the full crown, ear roots, jaw corners, throat and nape in front, profile, three-quarter and rear. Use clay for form, unlit color for painted seams and grazing light for mismatched finishes. Repeat at motion extremes when rigged. Reopen the export and confirm the hair can come off without revealing a gap or changing the face.

Require a `curvature` finding. Follow “Check Local Profile Curvature” in the Forge guide `references/faces.md`. Run the planned `arc` limits on visible smooth profiles and use `scripts/profile_curvature.py` for the isolated mesh. Report the worst local dent, turn and reversal before and after export. Inspect both sides and oblique views in clay and paint.

Record `jawline` separately. Check the front taper, both profiles, three-quarter turns and the view from below. Follow each jaw angle from the ear to the chin and back into the throat. Compare the best approved contour and the drawing. Use the bottom trace in `references/faces.md` on exposed edges. Inspect internal edges in clay and paint. Record the worst step, pinch or false shadow and recheck the saved result in motion when rigged.

Capture eight fixed close-ups in clay and paint per face. Check front, rear and both sides at shallow, three-quarter and profile angles. Inspect the uncovered head and restored assembly. Compare identity, depth, gaze, each lid and pupil, nose, lip seam, chin, skin, markings and attachment roots separately. Run `scripts/face_check.py` against matching artwork and verify the visual notes. Keep unmatched angles visual only. Repair local failures even if the silhouette passes. Withhold rigging until the saved portrait passes. Recheck likeness through supported motion.

Use feature limits and visual identity to decide when to stop. Keep the baseline and tolerances fixed across attempts. Run `scripts/face_passes.py` with the plan, baseline and successive pass folders. After two attempts without fewer failures, check registration and change methods. Preserve the best verified version. Neither a fixed number of passes nor a plateau clears an outstanding issue.

Before handoff, rigging or the first outfit, run `python scripts/face_check.py portrait.json baseline candidate --verify candidate/face-notes.json --asset character.glb --bare-head heads/Face` from Character Forge. Substitute the actual paths. Set the same `subject` on both plans and record the approved `bare_review_id` in the styled plan and hair-off delivery notes. Verify both states on the exact export, including standalone GLBs. Show each drawing alongside matching paint and clay captures and report regressions. Missing evidence keeps the face in review.

## Inspect Hair and Beards

Use `$l2-character-hair` to compare the saved versions. Trace major locks through both profiles, rear turns, crown and undercuts in clay and paint. Check roots, crossings, gaps and tips. Report hair and beard separately. A passing head outline cannot clear a lost curl or a visible seam.

Compare isolated head details and full-length masks per style. Test hair alone, beard alone, both and neither. Use `references/hair-contact.md` to verify the protected face and to check the visible locks against the chest and back. Measure support separately from penetration at rest and after release without a reset. Record any disagreement with the original full profile even when contact passes. Report an unresolved score under its own view and layer.

## Verify Each Tail

Follow Character Forge `references/tails.md`. Require a separate consistent seven-view sheet before sculpting each tail. Use registered paint and clay captures for all seven and every additional matched angle. Keep correcting the mesh and rechecking every export until each view exceeds 95% silhouette IoU. Check the widest section at the body, smooth taper and centered dorsal ridge against the approved anatomy. Inspect the intact join in close-up for a crease or break in the skin pattern, in clay and paint. Repeat in motion at both extremes of the side-to-side swing, the center crossing and maximum flexion. Check clothing and ground clearance.

Check the root profile, garment fit and stitched opening separately for each tail. Inspect the fitted cutout in each layer from behind and below. Trace the stitches around the entire hem. Reject unfinished edges, bunching, gaps and clipping. In motion, confirm the hem follows the tail base and the thread stays on the fabric, especially when a thigh lifts. If no clothing crosses the root, record that observation.

## Verify Each Hand and Foot

Check length, thickness and claw separation independently of outline overlap. Turn the casting hand edge-on with the effects off. Isolate each digit and inspect both sides of each bend for sudden thinning. Compare each planted foot in true profile and from below, including heel, arch, ankle, toe pads and the angle of every claw. Keep an approved foot unchanged during later leg and texture passes.

Compare opposing drawings of the same pose on one landmark-registered canvas. Use `scripts/reference_masks.py --opposing` and the controlling reference guidance in `references/quality.md`. Preserve originals, masks, registration and raw discrepancies. Follow the user's chosen close-ups for shape, even when the stance must change. Keep wrist and ankle placement, proportions and ground contact under review. See `references/hands.md` for conflicting poses. Never shift individual parts in a capture to clear a failed score.

Require **at most 2% silhouette error for the bare head, under 3% for the styled face and under 5% for each other part**. **Target 98–99% silhouette overlap or better for the body and each visible leg** in every matched view, for humans and creatures. Report the target separately from the minimum acceptance limit. Aim for 2% error on the styled face and 3% on hair, beard, each hand, each foot and every individual finger and toe. Check every matched angle, side and pose separately in paint and clay. Never average away a failure. Measure individual digits with gaps intact. Inspect skin for mottling, seams and baked shadows from above, below and both sides. Resolve visual defects, likeness, digit separation and ground contact before clothing or rigging.

Run `face_check.py` in paint and clay on every delivered variant. Keep the mask, cameras and baseline fixed. Document unmatched rotations in `visual_only`. Keep revising and retesting until all angles, local checks and visual findings pass. Report the minimum and individual scores. See `references/faces.md` in the suite.

Apply the face accuracy checks to every visible hand and foot separately. Freeze the approved art, original export, matching pose, camera, light and tolerances. Capture seven close-ups per part in paint and clay. Include both edges of the hand and the intended gesture. Check both sides of the foot, the sole and ground contact. Hide equipment and effects, then restore them.

Complete the `sections` check for each hand. Hide neighboring fingers and claws. Inspect each digit edge-on in clay. Record width and depth through the joints and along the shafts in neutral, in the main gesture and during the transition. Recheck every delivered mesh. Reject any unexplained pinch even if the combined silhouette exceeds 95%. See `references/hands.md` in the suite.

Use the suite’s `scripts/face_check.py` and `scripts/face_passes.py` with a dedicated hand or foot plan per side. Measure local color, profile and independent landmarks in each matched view. Record the worst error and any regressions. Inspect unmatched views visually. Correct failures and retest. After two attempts without fewer issues, check registration and change methods. Verify the reports and observations against each delivered file with `--verify` and `--asset`. Missing evidence or an unresolved defect blocks approval before rigging, the first outfit and delivery. Repeat on the moving rig. Follow `references/hands.md` in the suite.

## Inspect Each Hand and Textile

Make separate findings for each hand’s palm and wrist, thumb, fingers, tips and gesture. Require close-ups of the palm, back and edge in clay and paint. Hide props and glow. Repeat with them restored. Reject tubes, fused webs, missing opposition or floating contacts even if the landmark scores pass.

Review every garment in still air and through movement. Review both knees in Walk and Run from the front and both sides. Flag a loose panel that catches or bows forward on a rising knee even when the surfaces never intersect. Test the shape of the free edge independently of the panel’s swing. Check the trim as well as the cloth. Use `scripts/deformation.py` on moving panels and dedicated hand exercises, then verify the visible result.

Compare sleeves and pants separately against the drawing and the approved fit. Check both sides at the same bend. Look under raised arms and behind knees for brief breakthroughs, pinched folds and sliding cuffs. Recheck protected pieces on the exported mesh. For gallery captures add `--fit` to both sweep commands in `references/quality.md` and review matching rows.

## Verify Cloth Gaps and Clipping

Reopen each export. Check both sides in settled still air, through every supported motion and wind setting, and after natural recovery. At rest and at each sampled instant, report two findings for each supported area. Record the minimum signed clearance against the underlying layer and the median, 95th percentile and peak gap across the area. Compare each with its planned limit. A safe minimum can hide a floating edge. Check deliberate openings and free hems against the intended cut, motion and collision limits.

Reproduce the reported angle, then look from below, the reverse and both profiles. Hide and restore layers in clay and paint. Review the worst gap and the closest approach separately, including adjacent frames. Record side, layer pair, zone, units, clip, time, sample counts and any untested states. A visible defect, missing measurement or unresolved overlap blocks sign-off. Recheck both findings after every repair.

Follow "Measure Cloth Gaps and Clipping" in Forge's `references/cloth.md`. For animation, run `scripts/stride_checks.py --require-cloth` and verify `measurements.cloth` or equivalent evidence at every key, midpoint, motion extreme, transition and loop seam. A clearance-only report leaves support unverified.

## Compare Static Revisions

For full builds and refits, review the starting export and at least four actual revisions before motion unless the user sets a different scope. Keep going until each view and local feature passes. Revisit registration and method after two attempts without progress. Save one numbered front, profile and back sheet per pass using fixed cameras. Record the critique and carry each defect to the next pass. Measure gaps around joints, mesh crossings outside intentional joins and details hidden by neighboring parts separately. Compare isolated and assembled views, keep nearby controls and retest on the saved asset. Report regressions against the best earlier view.

## Check Each Visible Hinge

Run `scripts/joint_landmarks.py` using the inventory and sampling method in `references/rigging.md`. Test each visible kneecap against its own hinge even when both sides match. Verify surface position, flexion coverage and motion relative to both adjacent bones. Compare the worst frames in clay and paint with pivot and surface overlays. Inspect the opposite crease and check optimized triangles for folds. Include `--landmarks` in the release sweep. Record any missing evidence as a gap.

## Inspect Carried Objects

Verify grip contact and whole-hand penetration separately. Inspect the palm, thumb and each intended pad. Compare wrist-relative landmarks and distances across the rigid assembly. Measure the minimum and maximum tip gap over the supporting floor. Use the Forge guide `references/held-props.md` and `scripts/carry_check.py` for low carries.

Check the full shaft and both ends, then the changed hand, bracer and elbow paths against the body, belt gear and moving cloth. Review rest, both steps, Jump and supported wind and layer variants. Sample the exported keys and midpoints, refining near misses. Report the worst phases, uncovered cases and the restored empty-hand state.

## Inspect Spellcasting

For each drawn spell, compare the closed fist and leading light to the approved path using `trace_fist` in `scripts/spell_gesture.py`. Check every finger, corner and reversal. Verify stroke order and intended open or closed ends. The last mark starts the flare and the hold. The core forms inside the symbol afterward.

Run `charge_release` on continuous samples from the final mark through follow-through for both modes. Include the exact push and release. Compare all local finger rotations with the approved fist through push onset. Report the worst digit and time. Reject early opening, a palm-up windup, an interrupted open-hand confirmation or a palm that collapses at release. Resample gaps. For the wizard, check one second closed normally or three charged, then the same 0.42-second push.

Hide the effect and inspect the palm face-on, edge-on and from behind. Use `scripts/palm_aim.py` to measure each finger's reach, straightness and depth, thumb gap and palm direction. Verify the flat outward hand through release and follow-through. Restore effects. At matching gait, camera and release phase, check the charged core at 3× linear size and its gap to the opening fingers, especially in Jump. Check detachment across a skipped frame. Measure the first tangent and full flight against the aim line in profile and overhead. For a stationary barrier, verify ground contact and fixed world corners after deployment.

Use `grip_delta` to compare the loaded arm, every gripping digit, socket, staff root and both ends with the saved carry and with casting off at the same gait time. Check both strides and Jump at takeoff, apex, touchdown and compression. Offset spell time against movement time and include wind, charge changes, interruption and loop boundaries. Test the thumb against the cuff and the sleeve and bracer against the cloak separately. Inspect the closest deformed surfaces again after each fix. Use `references/spellcasting.md` in Character Forge and state exactly which samples and pairs passed.

## Inspect Motion

For Jump, use the Forge guide `references/jump-checks.md`. Inspect both sides of toe release and first contact, the apex, deepest compression and settling. Check knee and thigh clearance with the outfit on, then hide the cape to inspect shoulder and sleeve coverage. Record sample counts separately for each test and wind setting. A stride report without `measurements.jump` leaves the jump phases unverified.

For Walk and Run, follow `references/stride-checks.md` in Character Forge. Evaluate the exported mesh at every key and at least once midway between keys, including the seam. Check moving hair and beard against their actual supports, the cape against hair and trailing heels and both knees against clothing, cuffs and gear. Resolve overlapping bounds with a separating plane or triangle tests. Review coverage with occluding layers hidden and restored. Give signed gaps or conservative bounds with units, side, phase, sample counts and omissions. Treat a missing test as unverified.

Check both sides through a full cycle, transitions, frame boundaries, intermediate control values and loop seams. Include the fastest and slowest settings. Inspect both the bare rig and dressed character. Measure socket drift in pelvis space, plate deformation in bone space, contact slide in ground space and actual intersections on the deformed mesh. Distinguish a designed hidden overlap from a visible crossing. Check waist occlusion, head follow, staff clearance, knee centers, ankle silhouettes, grips and cloth layering.

## Report

Record asset version, view, phase, controls, expected behavior, observed error, tolerance and before/after evidence. Repeat affected and neighboring tests on the reopened export and target player. Flag every untested case. A clean sample set covers only the poses checked.

## Keep Joint Distances Fixed

Never stretch or shorten a rigid segment to reach a target. Lock each adjacent joint pair to its approved bind length on both sides throughout motion. Keep hip and shoulder sockets anchored to their parents. Disable stretch IK, animated bone scaling and independent socket translation. Allow joint rotation and shared body travel. The distance from hip to ankle can change as the knee bends, but hip to knee and knee to ankle must each stay fixed. Apply the same rule to arms, feet and other rigid chains.

If a target exceeds reach, change timing, flight, joint angles or shared body position. Limit the requested reach if necessary. Check the evaluated pose after IK, blending and export across the entire stride range, including intermediate values and transitions. Block release on any length change beyond measured numerical precision or any detached socket. Report missing verification explicitly.

## Check Painted Features

For every bilateral face, include `painted_symmetry` in the Forge face plan. Follow “Check Painted Feature Symmetry” in `references/faces.md`. Measure each local feature on registered, unlit front views. Compare with clay and paired obliques. Repeat on the delivered asset after changing textures, vertex colors or export settings.

## Recheck Symmetry Last

Compare the pre-edit inventory with the exported patches. Check every intended mirror across the full surface, winding, normals, paint and skin weights. Recheck under matching loads and review normal playback. An outline or a single frame cannot establish symmetry. Follow the final symmetry checks in `references/quality.md`. Resolve mismatches and missing coverage before sign-off.

## Shared Tools

For the full suite, locate `l2-2d-to-3d-character-forge` beside this installed skill or two levels above this file’s directory in the source checkout. Read `references/reference-set.md`, `references/faces.md`, `references/hands.md`, `references/cloth.md`, `references/quality.md`, `references/inspection.md`, `references/static-passes.md`, `references/rigging.md`, `references/tools.md` there for the detailed workflow and available tools. Resolve suite commands from that root. If installed alone, follow the steps above with the project’s own tools. State which measurements you could verify. Keep the task scoped to the requested work.

## Finish Each Character Turn

Follow the user's standing GitHub instructions, including for skill-only edits. When authorized, run the relevant checks, commit only this turn's changes, push to each owning GitHub repository and verify the remote commit before replying. Skip empty commits. Respect local-only requests and report any work left unpushed.

If the user has configured a private character source backup, follow its end-of-turn instructions too. Include new or revised originals and editable files from this turn, even outside the project checkout. Verify the private destination and the remote commit. Keep private assets out of shared skill repositories.

For temporary viewer checkouts, follow `$l2-model-viewer` before opening Site source. Use a detached worktree that shares the permanent viewer's Git history.

After verifying all required GitHub commits and backup contents, remove this turn's disposable staging files, downloads and test restores. Recheck exact paths and contents first. Preserve originals, deliverables, evidence, shared work and anything changed, unexpected or linked. If verification fails, keep the files. Confirm cleanup and report any leftovers.
