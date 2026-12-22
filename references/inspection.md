# AI Inspection Before Human Review

For character and creature work, follow the [anatomy checks](anatomy.md) for proportions, local relief and joint placement. Keep the report with the other evidence for that export.

Do this inside the conversion. The agent running the skill provides the visual judgment. The local tools prepare evidence, measure differences and enforce coverage. They never decide that the artwork matches. Do not delegate the checklist to the user or send artwork to another service.

## Compare Standing Revisions

Use [at least ten critical revisions after the baseline](static-passes.md) on a full build or broad refit. Keep a dated or numbered baseline and all intervening views. Separate open seams, mesh crossings and ordinary occlusion. Check the same areas with and without their neighbors and keep both the failing sample and a nearby control. Compare the final export to the best earlier view and identify any lost detail.

Inventory projecting parts in the assembly review. [Inspect every attachment](static-passes.md#inspect-each-attachment) from the mounting surface through the first bend. For each measurable transition, add the [profile, control and two other angles](tools.md#measure-an-attachment). Complete both `attachment/<id>/curve` and `attachment/<id>/fit` from the reopened model. Require a visible match and physical clearance as well as passing local measurements.

## Prepare the Evidence

1. Match the list of supplied drawings and design features against the study. Add any missing camera, detail, prior correction or measurable contact before rendering. Preserve previous tests. If a close-up shows another pose, inspect it alongside the relevant detail and record which features it governs. Never force it into a false registration.
2. Use [Run the Study](tools.md#run-the-study) for the preview. For an existing saved model under review, run the final capture directly. Keep working files in a dedicated folder. Repeat on the final build in a separate folder.
3. Read `inspection/plan.json` and `measurements.json`. The plan links every check to a numbered PNG, named region, relevant measurements and warnings. Open the actual PNGs with an image viewer in small batches. Keep `inspection.html` and the sheets internal. A successful capture only means inspection can begin.

## Inspect Cloth at Rest and in Motion

Use [Measure Cloth Gaps and Clipping](cloth.md#measure-cloth-gaps-and-clipping) on the reopened model. Match the planned layers, sides and zones to the actual outfit. For every supported patch, keep separate results for clearance and excess space at rest, during movement and after release. Compare the worst pose for each finding with a nearby good frame. Use the reported camera, a low angle and the reverse with the outer layer hidden and restored. Keep any visible defect or unmeasured area open even if the overall silhouette passes.

## Face and Hand Checks

For every visible face, [verify the bare head against its own drawing](faces.md#verify-the-bare-head-before-hair) before styling. Inspect the seven fixed portrait cameras plus the rear in the linked face plans, with hair hidden and restored. Record a separate decision for each `face/` entry. Rerender after corrections and [verify the delivered file](faces.md#verify-the-delivered-face) before clothing or rigging.

For each hand, complete [Hands from Reference to Motion](hands.md) in the neutral and task poses. Review each `hand/` entry in the inspection plan. Count, shape and articulation are separate decisions. Inspect the empty form in clay before evaluating the grip or light effects. A hidden palm, cropped finger or missing reverse angle needs another camera.

Run [the saved hand and foot checks](hands.md#verify-hands-and-feet-like-faces) independently on the left and right. Record sole, arch, toe and heel findings in addition to the hand findings.

For each visible face, hand or foot, use [the study format](tools.md#prepare-the-study) to link its best fixed-camera crop to one or more other angles. Inspect every linked image at native resolution in Paint and Clay. Use Wipe on the registered views, then rotate through the intervening angles. Look again at normal play distance. Record a separate finding under each `anatomy/` ID. Include the specific evidence from both sides, any corrections and their verification.

- **Face.** Match the expression before refining small features. Compare eye line, pupil direction, catchlights, lid openings, brow angles, cheekbones, nose bridge and tip, nostrils, lip corners, chin and ear height. Look from both three-quarter directions and below the brow for floating lids, buried eyes and missing depth. Follow the hairline, moustache and overlapping locks into the collar. Check beard clearance against jewelry and clothing in motion. Preserve the subject's age and asymmetry.
- **Each hand.** Name the subject's side and follow the wrist into the thumb web and the base of each finger. Count the intended digits from both sides. Check knuckle spacing, length progression, curl, fingertips, nail placement, palm pads, folds and tendons. Inspect between digits for fused or detached skin, missing webbing and collapsed faces. Match which finger wears each ring, its finish, and the separate cuff details. Do not mirror one hand to solve a different pose.
- **Held items.** Check finger pressure, the thumb crossing and the contact path around the actual handle from several directions. Inspect the hidden inner grip with the item removed where possible. Test every swap and the extremes of supported movement. Keep a clean wrist transition. A strong silhouette alone can hide a finger passing through the handle.

Use the artwork's own anatomy for stylized characters and creatures. When a region is covered, inspect the visible boundary and state what is hidden. Retain confirmed anatomy from a clearer study when the full-body reference is too small. Never impose a human finger count on another species.

## Check a Reported Defect

Match the user's angle, crop and pose to the last saved model. Treat an arrow as a location hint. Inspect the original pixels underneath it. Keep this view and add one that reveals the same join from the other side. Mirror the camera where useful and preserve the subject's actual asymmetry.

1. Name the two surfaces, which should be in front and which details nearby should stay visible. For example, silver hair should begin just under the brim on each side. The forehead and both irises must remain visible. The nose, gaze and outer brim should hold their positions.
2. Use [visible surface checks](tools.md#measure-visible-surfaces) for opaque layers or the project's equivalent. Check each side separately. Reproduce the old defect with the same test. If it passes the broken model, inspect the sample locations, labels, grid and depth range before changing the model. Save the failing example where available.
3. Inspect full-size Paint and Clay at the marked angle and the reverse. Follow the seam through the turn. A zero projected gap can still hide a buried feature or physical intersection. Check depth, the uncovered layer and supported swaps. Recheck texture, shadows and material boundaries after baking.
4. In the linked view or detail's `resolution`, record the location, before and after results, limits, nearby features and any inference. Include a matched close-up for the user. Retain these checks in the subject's study. When a correction reveals a transferable failure, update the relevant skill step or test within the authorized scope. Keep character-specific settings in the study.

In one review, the low view had zero mean outline movement while the exposed strip shrank from 54.58 to 0.00 render pixels across 112 columns. The other side went from 10.62 to 0.00. These figures describe this example only. Recalculate them for each comparison.

## Report Every Snapshot

Use [Measure Every Snapshot](tools.md#measure-every-snapshot) before changing the model. Read `score` in each full view, detail and study, and `motion` in angle order. Compare the same probe coordinates at the original scale. Inspect the worst point and count missed samples. Check that a scan still follows the intended feature at both ends. If another object intrudes, record the overlap and the original outcome, justify the visible interval, rerun both versions and keep a wider view for inspection.

Use the mean of absolute distances. Compute the percentage reduction as `100 × (previous − current) / previous` before rounding. A negative value is a regression. If the earlier mean is zero, give the pixel change without a percentage. Distinguish an unchanged result from missing evidence. Include the actual sample count, 95th percentile and largest error in the saved report. Do not average overlapping crops into a model-wide percentage.

For layered parts, report the visible material and sample count inside the outline. In one model a trouser leg hid the boot leather. Check the seam between the straps and the purple lining separately. A correct material label still needs a visual color check.

When the user selects an earlier version of a part, preserve it as a reference in its own right. Compare its pose, depth, surface and attachment with the restored part. Use the prior mesh directly where possible. Report the artwork score even when the chosen shape increases its error. Keep unaffected parts fixed.

For a snapshot in chat, state how the mean changed, how many points were measured and what remains visible. A worked example follows.

> Across 25 grip points, the mean silhouette error fell from 3.27 to 0.70 pixels, a 79% improvement. The thumb still sits slightly high in the rear view.

Keep earlier landmark tests alongside the new snapshots. For example, in one revision the same 25 hand points held at 0.70 px while the wider grip and cuff outline fell from 5.61 to 2.08 px across 471 points. Give the two measurements separate names. Changing the region changes what the score means.

Use fresh evidence for each snapshot. Report regressions with equal prominence. Recheck them in the saved model and explain the cause or remaining uncertainty in `resolution`. Include an explanation on every view or detail with surface checks. Inspect each Spin sheet for shape changes as the model turns. Describe shifts as movement only.

## Look for Errors

| Evidence | What to Inspect |
| --- | --- |
| Every full view | Compare the pose, center of gravity, depth, negative space, size, angle and silhouette of each part at the same scale. Follow each boundary from top to bottom, including the base and attachment points. Check the opposite side even if it looks symmetric. |
| Every detail | Read its `inspect` prompt. Compare color, material, markings, count and orientation in Paint. Check volume, gaps, occlusion, fingers, thickness, seams and intersections in Clay. Slide Wipe across every suspect feature. Inspect original crops and renders at native size for fine work. Add another detail if the sheet hides something. |
| Registration | The sheet includes a half wipe and an overlay. In the outline diagnostic, cyan is artwork only, orange is model only and gray is shared. With no reliable mask the last panel blends the two images. Check the mask against the drawing. Verify the worst sample, missing spans and local offsets. A small average can hide a bad tip or a misplaced buckle. |
| Additional cameras | Inspect Paint and Clay together with Both. Follow joins around the model. Check contact, handedness and shape against the other angles and any separate detail studies. Investigate unexpected clipping. |
| Separate studies | Check each `study/` sheet against the original high-resolution detail drawing. Inspect the exact overlap order, surface accents and part count in the evidence. Where a pose is different, follow the study for the details it governs and the turnaround for placement. |
| Full turn | Open **all** Spin sheets. Follow the same features through every labeled frame, across sheet boundaries and from the last angle back to zero. Check for floating parts, gaps, sudden changes, clipping, mirrored paint and missing backs. Open the original `spin/NNN.webp` frames at quarter turns, around every warning and wherever a thumbnail is inconclusive. The file index is angle divided by step. Inspect suspicious transitions on the slider. |
| Visible hinges | [Track each surface landmark](rigging.md#track-visible-joint-landmarks) against its own pivot after skinning. Check the worst phase in profile and front views, the opposite crease, and the optimized mesh under deep flexion. |
| Assembly and controls | Recheck relevant swaps, contacts, motion and earlier fixes across views. Open the offline working page in a real browser at desktop and narrow widths. Operate the view buttons, detail crops, Paint, Clay, Wipe, Both where available and the Spin slider through 360°. Check the seam, controls and framing. Keep browser checks separate from judgments about the model. |

For a robed figure, compare the side silhouette of the torso and boots independently of the staff. Check the actual slope and separation of the two gold hems, grip around the shaft, pouch depth, beard volume, hat tip and both sides of the open hand. Repeat the same reasoning for the new subject's distinctive features.

## Record, Repair and Recheck

Edit only the agent responses in `inspection/notes.json`. Keep the comparison hash and all check IDs. Record one specific `observed` finding per full view, detail, labeled Spin range, assembly and controls. Identify the feature, location or angle, expected appearance and observed result. Include exact sizes or offsets when useful. For Spin describe what changes across the range. For controls give the tested sizes and outcomes. Never generate blanket passes from measurements, hashes, filenames, validation output or a previous review.

- Use `fix` for anything repairable. In `resolution`, identify the cause, affected views and planned correction. Use `blocked` for evidence you cannot inspect. Both stop delivery.
- Use `pass` only after visual inspection finds no outstanding correctable error. Explain any increased error or lost coverage. Resolve every warning in `resolution`, including reference conflicts, unknown depth, unrated scans, intentional crops and suspicious frames. Describe what you actually checked.
- Reserve `conflict` for genuinely incompatible drawings and `inferred` for unseen geometry. In `resolution`, cite the evidence, governing view, chosen solution and residual difference. One inconsistent landmark never excuses a visible mismatch elsewhere. A failed numerical limit still requires correction.

Collect all problems before editing. Fix shared causes in the editable source, starting with registration errors, structure, joins and then finish. Do not shift a camera to mask a defect, relax a threshold to get a pass, drop checks, or label a visible flaw as inferred. Regenerate in the same working folder for that stage. The tool archives earlier notes when the evidence changes. Review `recheck` in the new plan and `prior-*.json` for previous findings. Each earlier `fix` or `blocked` check requires before and after evidence in `resolution`. Inspect the neighboring parts and all other sheets again. Carry these checks into the separate final review. Continue this cycle in the same task.

## Verify Before Delivery

Use the same study, output folder, project and baseline as the capture. Include the same `--baseline PATH` if you overrode the sibling folder. Run the first command after inspecting the preview, then bake, capture and inspect the final asset before the second command.

```powershell
python -B "$skill/scripts/review.py" $study ./preview --project $project --verify
python -B "$skill/scripts/review.py" $study ./final --project $project --verify
```

The verifier reconstructs the expected evidence and checks the registered images, model resources, comparison, measurements, individual sheets, coverage and observations. On a failure, correct the cause and rerun the relevant checks. A verified preview stays private. A verified final writes the private comparison in `review.html` and the artwork and current model in `viewer.html`. See [Viewer Publishing](publishing.md) for hosted updates. A new capture archives the earlier approved page under `inspection/previous`. Use a fresh folder for older reports without an inspection record. Link the new verified file and report fixes and remaining uncertainties. If the toolchain differs, apply the same evidence, inspection and repair requirements to its final renders. If visual inspection is unavailable, keep the result unverified and explain the specific blocker.

Finish with the [final symmetry checks](quality.md#recheck-symmetry-before-delivery) on the exported and delivered versions. Confirm both hashes, review the same paired views and report any gaps separately from the reference scores.
