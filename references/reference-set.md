# Character Reference Set

A broad request for new character images calls for all nine roles below, including for an existing character. Track each role from the start. Respect a narrower count, edit, prompt or scene. For a 2D request, stop after the artwork and its review.

When starting over, separate the original identity references and the user's retained choices from the rejected batch. Keep the rejected files for comparison only. Build a fresh set in a new location. Name the input that supplies each feature. An earlier wizard can supply the identity, a Dragonborn can supply the cut of the linen and an older sculpt can supply a hair technique without transferring any other features.

## What Each Sheet Establishes

| Sheet | What to Show | What It Establishes |
| --- | --- | --- |
| 1. Character Design | One fully equipped hero image or the approved equivalent | Identity, proportions, expression, materials, silhouette and mood |
| 2. Construction | [Neutral three-view turnaround](turnaround.md), empty hands, no held items or effects | Joint locations, usable proportions, hand and foot shape, clearances and centerline |
| 3. Hands | Bare wrists through fingertips, both edges, palms, backs, turns and the intended gesture | Spread, depth, thumb opposition, webs and nail direction |
| 4. Feet | Bare ankles through toe tips, both sides, front, heel, top, sole and three-quarter | Stance, arch, heel contact, toe order and gaps |
| 5. Styled Portrait | Front, profile, three-quarter and rear with the whole hairstyle and beard visible | Identity, age, expression, hairline, volume, growth and crossings |
| 6. Head Without Hair | Same four views without scalp hair, beard, moustache, stubble or cast hair shadows | Exposed scalp, ear roots, lips, chin, jaw, nape and neck |
| 7. Clothing and Armor | A matching neutral turnaround per outfit, underlying layers, isolated pieces and mounts | Layer order, fasteners, lining and free cloth |
| 8. Equipment and Effects | Each detachable item, its grip or mount, and separate spell studies | Size, orientation, contact points, sockets and removable effects |
| 9. Signature Poses | The same character performing defining gestures with the right kit | Attitude, reach, contact, balance and composition |

The table lists deliverables. Generate the uncovered head immediately after the styled portrait is settled. A long beard or mane can extend below a head crop. Include both profiles and a neutral shoulder-to-tip study when needed. Show where the hair meets the back, where the beard rests on the chest and where the ends hang free. Record the wind, posture and collar state. A clothed silhouette can describe a different resting shape from the linen study.

For each visible head, generate [styled and hair-free studies](faces.md#head-without-hair) in square front, profile, three-quarter and rear views. Attach the approved styled portrait when drawing the clean-shaven construction sheet. Compare shared facial landmarks at the same scale. Correct drift before sculpting. The uncovered drawing controls the first 3D match, including the skull, ear roots, lips, chin, jaw and neck. Keep the styled portrait for the later hair and beard fit.

Use detail studies for small or obscured features such as horn roots, tails, hair, hems or mechanisms. Preserve the approved design and label any inferred reverse or hidden construction. Skip irrelevant parts. A caster without a weapon may need a spell core, halo and hand-contact study. Do not add a weapon to fill the page.

## Tail Sheets

Require [a separate seven-view sheet per tail](tails.md). Rotate the camera around one pose. Check opposite silhouettes before modeling, including the attachment and the direction of the curl. Keep every angle above 95% silhouette IoU on the finished model.

## Hand and Foot Sheets

Plan artwork for all [seven camera roles](hands.md#verify-hands-and-feet-like-faces) per part. Keep the wrist and ankle pivots at marked positions, the joints in the same pose across rotations and the individual tips legible against an uncluttered background. Keep cast shadows separate. Compare opposing orthographic drawings at the same scale, [resolve any conflict in stance](hands.md#resolve-a-conflicting-stance) and record the controlling views before the [per-angle accuracy checks](faces.md#check-every-matched-silhouette). See the [wizard hand and foot decision](hands.md#wizard-reference-decision) and [wizard hair arrangements](hair-contact.md#wizard-style-decision) for two different ways to handle inconsistent art.

Preserve native-resolution details for [the same accuracy review as faces](hands.md#verify-hands-and-feet-like-faces). Identify the subject’s side, held pose, scale and visible landmarks on each study.

For every full build, create or reuse two separate, high-resolution 2D references before modeling. Save a dedicated hand sheet and a dedicated foot sheet with the neutral body study. A full-body crop, action pose, glove or boot study cannot replace either sheet. Adapt to the species and record any genuinely absent structures.

Use the [supporting prompts](#reusable-prompts-for-supporting-sheets) with the approved neutral design attached. Record the expected count and pattern in the prompt, including opposable digits or split hooves. Show both sides where they differ. For symmetric pairs label the master side, then verify the reflected counterpart. Keep one neutral pose per set of angles. Supplement it with a grip, bent toes or a raised heel on a separate view.

Count the digits and claws on each side in every unobstructed view. Check thumb side, finger and toe order, attachment points, claw direction, handedness and ground contact against the approved body. Account for hidden digits in profile. Correct errors in new art. For existing art record which compatible views govern each feature and preserve disputed originals. Save the accepted images and side assignments in the brief. Compare both sides of the neutral sculpt and the posed export with these references.

## Build the Neutral View First

Use the [construction prompt](turnaround.md#fixed-instructions). For an adult male humanoid in the established fantasy style, show a bare torso and bare feet with opaque natural oatmeal linen braies. Keep the folded waistband, short front drawstring, mid-thigh cut and stitched hems consistent through all three views. Add a fitted opening only for an actual tail. Preserve a different underlayer if the user selected one.

Once the design is selected, use a relaxed A-pose for a humanoid. Hold each upper arm **about 35 degrees away from the downward vertical**, with shoulders level, a slight natural elbow bend, wrists straight and empty open hands. Separate the fingers and thumb. Keep feet flat, parallel, about shoulder-width apart with weight balanced. Leave daylight at the waist and between the legs. Use a T-pose when required by the target rig or specifically requested. Adapt stance, support and paired limbs to the actual creature.

Always create or reuse a separate three-view A-pose sheet in minimal, fitted, opaque clothing for each humanoid build. Keep hands empty and remove accessories and effects. Match the front, right profile and rear cameras, scale and pose on a separate sheet for each outfit. Fully model and verify the base body first, including surfaces hidden by clothing. Save it as a reusable asset. Fit the first outfit and each later outfit as separate removable layers on that same body. Hide each outfit and check all three views for holes, missing anatomy or leftover garment details. Capture both a clothed view and an unobstructed view for obscured regions. Preserve attachment locations. Isolate long hair, capes and flowing panels in supporting views when needed. Widen the canvas or reduce the scale of **all** views together if the hands run out of space. Preserve each limb's actual dimensions. In true profile the arms can hide one another. Add a separate detail with the near arm omitted if torso depth is uncertain.

## Reusable Prompts for Supporting Sheets

Start each prompt with the same approved design and [model brief](turnaround.md#model-brief). Name the role of each attached reference. Keep the painting style, proportions, palette, markings and anatomical sides fixed. Use the three-view camera instructions only for the construction sheet and other actual turnarounds.

- **Head studies.** Use the [portrait prompt and hair-free companion](faces.md#establish-the-portrait). Attach the approved portrait for the second sheet.
- **Character design.** Show one full-length portrait of [subject] in [signature gesture] with [approved clothing and items]. Preserve the face, silhouette and complete extremities. Show where each item touches the body.
- **Clothing and armor.** Show the dressed neutral subject beside matching studies of [layers]. Expose the concealed attachment, inner face, overlap order and cloth fall. Keep attachment and hem landmarks consistent. Keep loose fabric clear of both knees through a walking or running stride. Show how each hem clears the leg in profile. Lay out each sleeve and both faces of any loose panels separately. Distinguish fitted wraps, soft cloth, flexible embroidery and rigid fittings.
- **Equipment and effects.** Show [items] in isolation at consistent scale from the face, edge and back. Show the grip or mounting surface. Separate [effect] into its source and visual layers. Include an unobstructed view of the receiving hand or socket.
- **Signature poses.** Keep the same anatomy and outfit. Show [actions] at full length with clear ground contact. Preserve handedness and natural reach. Change the pose and prop state only.
- **[Hand study](hands.md).** Enlarge the same relaxed [side] hand from the wrist through all fingertips. Show palm, back, both edges, palm turn and back turn at matching scale under soft light. Preserve thumb side, pad thickness, individual webs, knuckles, natural curl and nail shape. Keep the entire wrist and fingertips in frame. Separate the fingers gently. Remove gear and glow. Show each distinct gesture again with the prop or effect hidden and then visible from the same camera.
- **Foot study.** Enlarge the same bare [side] foot from ankle to toe tips at a common scale. Show level front, rear, outer and inner profiles, top, sole and three-quarter views. Use one floor line for all standing angles. Preserve heel shape, ankle knobs, arch, weight-bearing pads, toe order, spacing, nail beds and claw tips. Show [number and arrangement of toes] with all tips visible from above. Keep the floor contact visible and remove boots, effects and other obstructions.
- **Detail study.** Enlarge [feature] and show its attachment and reverse from useful angles under neutral light. Match its proportions and material boundaries to the full figure.

## Account for All Nine Roles

For a full set, save the actual sheet paths in a local JSON inventory. Run `python -B scripts/reference_set.py sheets.json` from Character Forge. Paths resolve relative to the inventory. Use a list for multiple heads, outfits or extra views of one role. Here is a sample layout.

```json
{
  "hero": "Hero.png",
  "construction": "Linen.png",
  "hands": "Hands.png",
  "feet": "Feet.png",
  "portrait": "Portrait.png",
  "bare_head": "Head.png",
  "outfits": ["Robes.png", "Travel.png"],
  "equipment": "Staff-and-Magic.png",
  "poses": "Poses.png"
}
```

The checker reports missing, unreadable, blank and repeated files together. Exit 0 means the files are ready for inspection. Open every image. Confirm that each view shows the right subject, side, pose, coverage and scale. A crop, alternate encoding, prompt or placeholder cannot supply a missing study. For a genuinely absent feature use a reason such as `"equipment": {"not_applicable": "No equipment or effects in the design"}`. For a naturally hairless, clean-shaven subject, record why the unobstructed portrait also covers the bare head. Review every exception. A failed generation stays missing.

Record which sheets are new or reused and which have passed visual review. Repair missing and inconsistent views, repeat the inventory, then link each sheet. If generation is blocked, finish the independent items and list the outstanding roles. For narrower requests check only the requested deliverables.

## Verify Before Handoff

1. Inspect every sheet. Compare crown, eye line, shoulders, elbows, wrists, belt, knees, ankles, soles and any extra appendages against the approved proportions. Report measurements in the same units or as fractions of total height. In front and back check corresponding neutral limb segments independently. Treat unequal projected lengths as a reason to investigate foreshortening or cropping.
2. Check eligibility for comparison. A casting pose cannot provide a reliable neutral arm length. Match camera, pose, layer state and equipment for each scored view. Do not score an empty-handed neutral render against equipped action art. Document disagreements and unknowns.
3. Record the chosen art, prompts, input roles, revision, intended view, layer state, intentional differences and remaining concerns. Preserve prior approved sources and their original consumer bindings. Repair a drifting view before using it for measurements.
4. For subsequent 3D work, establish symmetry in neutral joint space and [compare individual bind lengths](rigging.md#compare-paired-bind-lengths). Fit removable pieces and effects separately. Validate the neutral figure with layers hidden and restored, then reproduce the equipped pose with the same rigid lengths. Run the [static reviews](static-passes.md) before new motion. Each sheet answers a different design question. The ten or more reviews follow the baseline and track changes to one model.
