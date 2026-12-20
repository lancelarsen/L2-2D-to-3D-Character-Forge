# Three-View Turnaround Prompt

For a first sheet, see [Create Your First 2D Image](../README.md#create-your-first-2d-image). Copy the fixed instructions and append one completed model brief. Use the subject's own left and right throughout. The example replaces the blank brief. Use this sheet for neutral construction in the [five-sheet reference set](reference-set.md). Keep the signature gesture and held items for a separate study.

## Fixed Instructions

```text
Create a single 2D reference sheet for 3D modeling. Show exactly three full views of the same subject in one horizontal row. Use three equal columns with clear space between them. Keep the entire subject, base and accessories inside each column. Use a plain contrasting background, soft even lighting and crisp edges. Omit text, borders, cast shadows on the backdrop and extra detail panels.

Use level orthographic cameras with parallel projection, zero pitch and zero roll. Center each camera at the same height. Lock the design and pose. Move the camera around the subject's vertical axis at one fixed scale. Align the ground plane, top and corresponding landmarks across all three columns.

Left column, Front, 0 degrees. Show the subject straight on with zero yaw. Keep the front plane parallel to the image. For a character, square the hips, chest, shoulders and head to the camera. Both shoulders are equally far from the camera. Align the nose, sternum and center of the pelvis on one vertical line. No twist, head turn or three-quarter view.

Middle column, Profile, 90 degrees. Show the subject's right side in exact profile, facing the right edge of the page. Near and far shoulder joints line up in projection. Let nearer parts naturally hide farther ones.

Right column, Back, 180 degrees. Show the back square to the camera, with the same stance. The subject's right side appears on the viewer's left in Front and on the viewer's right in Back.

For a humanoid construction view use a relaxed A-pose. Both upper arms extend about 35 degrees away from the downward vertical. Keep the shoulders level, elbows slightly soft, wrists straight, fingers slightly spread and thumbs free. Both hands are empty. No held items, spells or dangling accessories. Feet flat, parallel and shoulder-width apart. Leave visible gaps between the arms and waist in front and back. Keep both upper arms the same length and both forearms the same length. Leave space around every fingertip. Always create or reuse a separate three-view A-pose sheet in minimal, fitted, opaque clothing for each humanoid build. Choose undergarments that fit the setting and leave joint landmarks visible. Keep hands empty and remove accessories and effects. Match the front, right profile and rear cameras, scale and pose on a separate sheet for each outfit. For a creature, use the natural equivalent. Use a T-pose if the target rig requires one.

If the design includes a tail, wings, horns or other projecting parts, freeze each one from root to tip as the camera moves. Keep every bend, twist and attachment in the same place relative to the body. A tail curving toward the character's right appears on the viewer's left from the front and on the viewer's right from behind. Keep the same distance from the body centerline and the same height above the ground at each bend. Let the body hide parts naturally. Never swing a tail aside to make it visible.

Match paired parts in shape, physical size, thickness and distance from the centerline unless the brief specifies a difference. Preserve the same attachment points, grips, markings and materials in all views. Keep angled accessories at their actual mounting angles, even when their faces become narrow or hidden. Never turn an accessory toward a new camera to show more detail.
```

## Model Brief

```text
Depict [subject, proportions and distinctive silhouette] in [art style, materials, colors and finish].
Use [neutral stance for this anatomy, joint landmarks, ground contact and base].
Matching pairs include [parts, shared sizes or proportions and mirrored placement].
On the subject's right, [features, attachments and angles]. On the subject's left, [features, attachments and angles].
For each projecting part, specify [root, direction of each bend, depth behind or in front of the body, and tip position relative to a body landmark].

Preserve [intentional asymmetries]. Show [front landmarks], [side depth and overlaps] and [rear details].
```

## Armored Warrior Example

```text
Depict a tall armored warrior in the style of a finely painted fantasy tabletop miniature. Use dark blue steel, warm gold edging, polished red stones and deep red cloth. Give the closed helmet a narrow cyan eye slit and a swept red plume.
Stand upright with feet shoulder-width apart on a thin round slate base. Keep both shoulders level.
Place one round red gem in a gold bezel on the front of each layered shoulder plate. Give both gems the same diameter and dome height, with identical bezel widths and mirrored spacing from the collar. Make each gem about one quarter of its shoulder plate's width.
Use the neutral A-pose with two empty hands. Show the chest engraving, matching forearm guards and gaps around the waist. Set aside the cloak and removable equipment. Keep the cloak fasteners visible.
```

For a separate equipment and pose study, show the embroidered red cloak from behind, the halberd in the warrior's right hand with its blade forward, and the navy sun shield on the left forearm. Center the red jewel on the local shield surface. Angle its outer edge back along the body. Keep each item in the same hand through the rotation.

## Check the Sheet Before Modeling

Trace each projecting part from its root through every bend to the tip. Align the front and rear views on the body centerline and flip the rear view horizontally. Visible landmarks should overlap at the same scale. Check their heights and depth in profile. If a landmark is hidden, use a separate detail view. Correct any conflicting pose before modeling and keep the same pose on every outfit sheet.

For full builds, check the empty hands against the [hand study](reference-set.md#reusable-prompts-for-supporting-sheets). Verify thumb side, wrist attachment, individual finger outlines and room for a grip. Trace each cloth layer to its support. Request a separate view for any hidden panel or obscured hand.

Check the centerline, shoulder depth and visible side surfaces for a slight turn in Front. Compare landmark heights across the row. Follow one distinctive item from Front to Back to catch a hand swap. Compare paired details with equal exposure and angle. If a new sheet drifts, correct the affected view while holding the design and scale fixed. For an existing off-axis sheet, register the actual camera and [check paired parts in 3D](sculpt.md#check-paired-parts).
