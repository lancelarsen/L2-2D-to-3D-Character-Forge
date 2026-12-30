---
name: l2-character-design
description: Generate complete 2D character reference sets, including anatomy close-ups, for new or existing designs. Run visual character and creature design interviews with eight illustrated options per choice. Create or correct a 2D three-view turnaround, reusable art prompt or model brief for consistent 3D references.
---

# Character Design

## Build Without Shadows

Request diffuse, even light with no cast shadows, self-shadows, contact shadows, ambient occlusion, painted lighting stains or floor shadows on construction sheets and close-ups. Preserve anatomical detail, local color and deliberate markings.

## Check Every Object and Creature

Require **strictly greater than 95% silhouette IoU at every required angle** for each object, prop and creature. Keep stricter specialist thresholds. Freeze a consistent multi-view study first. Preserve original scores when resolving contradictory art. Repeat full-set passes on the reopened export until every view and visual check passes together. Exactly 95%, missing views and averages fail. Follow Character Forge's `references/object-accuracy.md` and run `scripts/object_views.py` or its exact equivalent.

For a full reference set, generate the **separate hair-free 2D head sheet** as soon as the styled portrait is approved. Attach that portrait as the identity reference. If an older set lacks the construction sheet, fill the gap before handing it to the 3D artist. Use Character Forge’s `references/faces.md` for the prompt. Respect a request for one picture or prompt.

For a build reference, use `$l2-character-anatomy` to mark the crown, chin, shoulder line, pelvis, joints and ground or their species equivalents. Supply an unobstructed study for ambiguous landmarks. Keep intentional stylization explicit. Follow the Forge guide in `references/anatomy.md`.

## Choose the Scope and Check Delivery

For a print-only miniature or relief, identify the final scale and separate the geometry that carries weight from small painted details. Check fragile tips and rear attachments. Follow "Prepare a Print Study" in Forge's `references/revision-review.md`. For a drawing request, deliver the study without claiming a printable file.

When the user asks broadly for new 2D character images or references, generate the complete set even without a 3D request. For example, “make new images for our original wizard” uses the existing design and calls for all nine references below. Honor a narrower list, count, scene, edit, prompt or interview. If the user names several sheets, include every one.

Before generating, track every applicable role. When the user asks to start over, recover the original identity and their explicit design choices. Exclude the discarded batch from generation inputs. A style reference contributes only the named feature. For example, carry the linen cut across characters without copying the donor's anatomy.

1. Hero design for identity.
2. Neutral barefoot A-pose in minimal fitted opaque clothing, front, right profile and rear. For adult male humanoids, default to a bare torso and bare feet in all three construction views. Use only the Dragonborn's opaque, natural oatmeal linen braies with a mid-thigh cut, folded waistband, short front drawstring and stitched hems. Where a tail passes through the cloth, show a fitted cutout with visible stitching around the entire edge.
3. Dedicated bare hand close-ups.
4. Dedicated bare foot close-ups including soles.
5. Styled portrait in front, profile, three-quarter and rear views.
6. A matching hair-free, clean-shaven head study showing the scalp, ear roots, lips, chin, jaw, nape and neck.
7. Matching clothed A-pose for each outfit with layer details.
8. Equipment and effects.
9. Signature poses.

Inspect existing art before counting it. Reuse an approved image only if it covers the required views and the user allows reuse. Generate a separate image for each missing sheet now. Check the results against the view requirements below and repair omissions. Continue through all applicable items without waiting for approval between sheets once the design is settled.

Before replying, reconcile the list against actual files. Link each generated or reused sheet and explain any inapplicable item. If blocked, finish independent sheets and identify unresolved items and reasons. Never report a partial set as complete. For 2D work stop after review.

## Interview With Images

Keep each numbered choice with its source sheet and role. Record idle and casting selections independently. Set aside any option the user reserves for a future character with its image and description. A number alone loses its meaning on the next sheet. Preserve the user's term for the species and carry its anatomy into every view.

For every new outfit option and turnaround, keep hanging fabric out of the path of both knees when walking and running. Use a short or fitted front, tuck sash ends into the belt or place long panels at the sides or back. A center slit can still leave a flap over each knee. Check the front and profile against a high step and redraw risky cuts before showing the options.

When developing a character or creature together, ask for the basic concept if missing. Skip decisions the user has already made. For each remaining visual choice, such as silhouette, ancestry, clothing, equipment or magic, follow this sequence.

1. Invent eight visibly distinct variations of that one feature. Automatically generate and show a single four-column, two-row image numbered 1 through 8 in reading order. Skip the text menu.
2. Use the latest approved image as reference. Preserve prior decisions, proportions, lighting, camera and scale. Show the whole figure for silhouettes and outfits. Frame faces or props closer for details.
3. Check that all eight choices are visible, distinct and correctly numbered. Repair missing or repeated options before presenting. If generation is unavailable, explain the limitation.
4. Ask one short question in chat and wait. Accept a number, a mix or a custom direction. Record the selected features in the subject brief and carry them into the next image.

Honor explicit requests for a different count or format. Once the design is settled, use only the chosen design for the three-view sheet. Omit interview numbers and alternate designs.

## Plan the Reference Set

For a full set, use the nine roles above and follow "Account for All Nine Roles" in the Forge guide `references/reference-set.md`. Check the actual files with `python -B scripts/reference_set.py sheets.json`. A successful file check still requires opening every sheet and checking its views. Keep the original outfit and each later outfit on the same base. Give long hair and beards a still-air profile showing the full fall against the shoulders, back and chest.

## Require a Separate Sheet for Each Tail

Use the Character Forge guide `references/tails.md`. Paint one consistent pose from front, rear, right, left, above, below and three-quarter cameras. Show the widest section growing out of the body, a smooth taper and any dorsal ridge centered through every bend. Continue the skin pattern through the attachment. Preserve intentional anatomical exceptions. Lock the bends, individual spines and tip. Register the three opposing pairs and fix conflicts before modeling. Freeze paintings and masks for the strict above-95% test on every angle.

Include a true side close-up that shows the back flowing into the first bend without an unintended hump, dip or kink. Show the same join from behind, below and at three-quarter view. For the base layer and each outfit, draw a rounded opening cut to fit the tail. Show the turned or bound hem and follow the stitches all the way underneath. Redraw any bunched fabric, bulky ring or pinched opening before using the art to fit the model.

## Require Separate Hand and Foot Sheets

Supply an isolated silhouette for every planned face, hand and foot angle, including both edges and the signature gesture. Preserve scale, wrist or ankle landmarks, joint positions and visible gaps across turns of a pose. Separate contact shadows from anatomy. Check opposing views against each other before modeling.

Compare opposing drawings of the same pose on one landmark-registered canvas. Use `scripts/reference_masks.py --opposing` and the controlling reference guidance in `references/quality.md`. Preserve originals, masks, registration and raw discrepancies. Follow the user's chosen close-ups for shape, even when the stance must change. Keep wrist and ankle placement, proportions and ground contact under review. See `references/hands.md` for conflicting poses. Never shift individual parts in a capture to clear a failed score.

Require **at most 2% silhouette error for the bare head, under 3% for the styled face and under 5% for each other part**. **Target 98–99% silhouette overlap or better for the body and each visible leg** in every matched view, for humans and creatures. Report the target separately from the minimum acceptance limit. Aim for 2% error on the styled face and 3% on hair, beard, each hand, each foot and every individual finger and toe. Check every matched angle, side and pose separately in paint and clay. Never average away a failure. Measure individual digits with gaps intact. Inspect skin for mottling, seams and baked shadows from above, below and both sides. Resolve visual defects, likeness, digit separation and ground contact before clothing or rigging.

For every full build, create or reuse two separate, high-resolution 2D references before modeling. Save a dedicated hand sheet and a dedicated foot sheet with the neutral body study. A full-body crop, action pose, glove or boot study cannot replace either sheet. Adapt to the species and record any genuinely absent structures.

- **Hands.** Show the bare wrist through every fingertip at matching scale from palm, back, both edges and turns toward palm and back. Include the thumb web, knuckle arc, pads, nails and joint creases. Add each distinct grip or gesture with effects and props hidden and restored.
- **Feet.** Show bare ankles, heels, arches, toe pads and tips from front, rear, both true sides, above, sole and three-quarter. Keep the standing views on one baseline. Show toe spread under load. Keep footwear separate.

Keep the hand and foot studies usable for the same accuracy review as the face. Record which side each drawing shows and mark the neutral and task poses separately. Include a scale reference, clear outlines and exposed joint landmarks. Preserve the art at native resolution. Identify mirrored or inferred views before modeling. For each side, hand off the approved references for the seven-view review in `references/hands.md`.

Count the digits and claws on each side in every unobstructed view. Check thumb side, finger and toe order, attachment points, claw direction, handedness and ground contact against the approved body. Account for hidden digits in profile. Correct errors in new art. For existing art record which compatible views govern each feature and preserve disputed originals. Save the accepted images and side assignments in the brief. Compare both sides of the neutral sculpt and the posed export with these references.

Before comparing individual digits to a visible surface ID pass, trace each visible pixel once. Check the thumb, palm, wrist cut and spaces between fingers on the painting. Run `inspect_siblings(parts, parent)` from the shared Forge file `scripts/visible_parts.py` with named grayscale masks from one view. Pass the whole hand separately as the parent. Include the palm if testing complete coverage. Shared pixels force a minimum error on at least one part. Preserve the original masks and review corrected boundaries against the drawing before refitting. Exclude hidden surfaces and masks that intentionally include one another.

## Preserve Facial Identity

For every visible head in a full reference set, generate and show two sheets together. Start with the approved portrait. Use it as the identity reference for the second sheet without hair. Keep the level square front, true profile, 45° three-quarter and rear in the same order and at the same scale. Lock the eye line, expression, skin color, markings and permanent appendages. Reveal the whole scalp, ear roots, jaw corners, underside of the chin, nape, neck and shoulder line. Preserve brows and lashes. Remove the beard, moustache, stubble, sideburns, mane, scalp hair, caps, painted hair shadows and obstructing accessories. An updo still hides the skull.

Show both sheets together. Compare visible eye and nose positions, the ear roots against the jaw, the skull against the hair volume, and the neck against the shoulders. Correct any drift in the construction sheet and label inferred surfaces. The bare drawing controls the first 3D face match. The styled portrait controls the later hair and beard fit. For a naturally hairless subject, one unobstructed study can serve both roles.

Use the reference step in `$l2-character-hair` for hairstyles, beards and manes. Show the part, direction, overlaps, silhouette gaps and ends consistently across the portrait views. When a hat obscures the crown, show it uncovered as well.

## Create the Turnaround

For a rotation, specify the subject's forward axis, which side faces the camera and which shoulder comes nearer. Track chin over sternum, hand on hilt, pouch side and blade direction together. Check that the whole figure turned as one piece. A generated angle can change the pose or swap sides. Label it a proposed drawing until checked. Use the approved mesh for a literal camera orbit when available.

For a local edit, name the exact source revision, the visible marks to change and the parts to protect. A circle can leave its center unselected. Inspect the filled region and keep nearby fingers, hardware and silhouettes outside it. If unchanged pixels are required, compare the original and result at native size with Forge's `scripts/protected_edit.py` or equivalent. Inspect both the changed area and the protected remainder. A prompt cannot establish pixel identity. See "Verify a Local Image Edit" in `references/revision-review.md`.

Start with a fixed camera instruction and a separate subject brief. If the user wants only a prompt, deliver the two blocks and stop. If they want art, generate the sheet with the available image tool and review the result before modeling.

## Camera Instructions

Create one landscape sheet in three equal columns. Show one complete subject at the same scale and baseline in front, strict right-facing profile and rear views. Use level orthographic cameras at 0°, 90° and 180°. Square the head, shoulders, pelvis and feet to the front camera unless the design requires a twist. Keep the pose fixed while the camera rotates. Leave room for every extremity, prop and base. Use even light, crisp edges and a plain contrasting background.

If the design includes a tail, wings, horns or other projecting parts, freeze each one from root to tip as the camera moves. Keep every bend, twist and attachment in the same place relative to the body. A tail curving toward the character's right appears on the viewer's left from the front and on the viewer's right from behind. Keep the same distance from the body centerline and the same height above the ground at each bend. Let the body hide parts naturally. Never swing a tail aside to make it visible.

For construction, use a relaxed A-pose with upper arms about 35 degrees from downward vertical, slight elbow bend, straight wrists and empty hands with gently separated fingers. Keep feet parallel and shoulder-width apart. Remove held items and effects. Leave space at the waist and around every fingertip. Use a wider canvas if needed. Always create or reuse a separate three-view A-pose sheet in minimal, fitted, opaque clothing for each humanoid build. Choose undergarments that fit the setting and leave joint landmarks visible. Keep hands empty and remove accessories and effects. Match the front, right profile and rear cameras, scale and pose on a separate sheet for each outfit. Use the base sheet for the first complete model before fitting any outfit. Use a T-pose if required by the target rig. Adapt to the creature's actual structure.

## Subject Brief

Specify silhouette, proportions, palette, materials, pose, costume layers, handedness, equipment orientation and intentional asymmetries. Identify any style reference separately from the design reference. Use the subject’s own left and right. For angled objects request a separate face-on study when the pattern or silhouette is ambiguous.

Trace each textile from its support to its free edge. Include knee clearance in outfit prompts. Preserve an explicitly requested long front and flag the need to test it in motion.

Specify the cut of sleeves and pants separately. Show how closely each follows the limb, where the fabric gathers and where each cuff ends. Match the taper, folds and seam placement across the front, side and rear views. When revising one garment, carry the approved fit of the others into every view.

## Check the Sheet

Before any 3D work, run Character Forge’s `scripts/view_alignment.py` with `--save` on each multiview master. Follow `references/view-alignment.md`. Compare shared landmarks, scale, handedness, cut and counts across every relevant pair, including the profile. Save original misses and corrected drawings separately. A three-quarter study is conditional on an unresolved depth or layer question.

Trace each projecting part from its root through every bend to the tip. Align the front and rear views on the body centerline and flip the rear view horizontally. Visible landmarks should overlap at the same scale. Check their heights and depth in profile. If a landmark is hidden, use a separate detail view. Correct any conflicting pose before modeling and keep the same pose on every outfit sheet.

Check corresponding upper arms and forearms separately, then hands, legs and feet. Use the signature pose only for gesture and placement. Overlay horizontal guides at crown, shoulders, hips, knees and floor. Compare spacing about the front midline, count fingers and fasteners, and trace each prop through the rotation. Flag foreshortening and inconsistent landmarks. Correct the sheet or label uncertain measurements before reconstruction. Save the exact prompt and inputs. Label later approximations as reconstructions.

## Shared Tools

For the full suite, locate `l2-2d-to-3d-character-forge` beside this installed skill or two levels above this file’s directory in the source checkout. Read `references/reference-set.md`, `references/faces.md`, `references/hands.md`, `references/cloth.md`, `references/turnaround.md` there for the detailed workflow and available tools. Resolve suite commands from that root. If installed alone, follow the steps above with the project’s own tools. State which measurements you could verify. Keep the task scoped to the requested work.

## Finish Each Character Turn

Follow the user's standing GitHub instructions, including for skill-only edits. When authorized, run the relevant checks, commit only this turn's changes, push to each owning GitHub repository and verify the remote commit before replying. Skip empty commits. Respect local-only requests and report any work left unpushed.

If the user has configured a private character source backup, follow its end-of-turn instructions too. Include new or revised originals and editable files from this turn, even outside the project checkout. Verify the private destination and the remote commit. Keep private assets out of shared skill repositories.

For temporary viewer checkouts, follow `$l2-model-viewer` before opening Site source. Use a detached worktree that shares the permanent viewer's Git history.

After verifying all required GitHub commits and backup contents, remove this turn's disposable staging files, downloads and test restores. Recheck exact paths and contents first. Preserve originals, deliverables, evidence, shared work and anything changed, unexpected or linked. If verification fails, keep the files. Confirm cleanup and report any leftovers.
