# Three-View Turnaround Prompt

For a first sheet, see [Create Your First 2D Image](../README.md#create-your-first-2d-image). Copy the fixed instructions and append one completed model brief. Use the subject's own left and right throughout. The example replaces the blank brief.

## Fixed Instructions

```text
Create a single 2D reference sheet for 3D modeling. Show exactly three full views of the same subject in one horizontal row. Use three equal columns with clear space between them. Keep the entire subject, base and accessories inside each column. Use a plain contrasting background, soft even lighting and crisp edges. Omit text, borders, cast shadows on the backdrop and extra detail panels.

Use level orthographic cameras with parallel projection, zero pitch and zero roll. Center each camera at the same height. Lock the design and pose. Move the camera around the subject's vertical axis at one fixed scale. Align the ground plane, top and corresponding landmarks across all three columns.

Left column, Front, 0 degrees. Show the subject straight on with zero yaw. Keep the front plane parallel to the image. For a character, square the hips, chest, shoulders and head to the camera. Both shoulders are equally far from the camera. Align the nose, sternum and center of the pelvis on one vertical line. No twist, head turn or three-quarter view.

Middle column, Profile, 90 degrees. Show the subject's right side in exact profile, facing the right edge of the page. Near and far shoulder joints line up in projection. Let nearer parts naturally hide farther ones.

Right column, Back, 180 degrees. Show the back square to the camera, with the same stance. The subject's right side appears on the viewer's left in Front and on the viewer's right in Back.

Match paired parts in shape, physical size, thickness and distance from the centerline unless the brief specifies a difference. Preserve the same attachment points, grips, markings and materials in all views. Keep angled accessories at their actual mounting angles, even when their faces become narrow or hidden. Never turn an accessory toward a new camera to show more detail.
```

## Model Brief

```text
Depict [subject, proportions and distinctive silhouette] in [art style, materials, colors and finish].
Use [stance or orientation, hand positions, ground contact and base].
Matching pairs include [parts, shared sizes or proportions and mirrored placement].
On the subject's right, [features, attachments and angles]. On the subject's left, [features, attachments and angles].
Preserve [intentional asymmetries]. Show [front landmarks], [side depth and overlaps] and [rear details].
```

## Armored Warrior Example

```text
Depict a tall armored warrior in the style of a finely painted fantasy tabletop miniature. Use dark blue steel, warm gold edging, polished red stones and a deep red cloak. Give the closed helmet a narrow cyan eye slit and a swept red plume.
Stand upright with feet shoulder-width apart on a thin round slate base. Keep both shoulders level.
Place one round red gem in a gold bezel on the front of each layered shoulder plate. Give both gems the same diameter and dome height, with identical bezel widths and mirrored spacing from the collar. Make each gem about one quarter of its shoulder plate's width.
In the warrior's right hand, place an upright halberd with the blade facing forward. On the left forearm, place a navy shield with a gold sunburst. Angle its outer edge back along the body. Center the shield's red stone between the two rims at its own height.
Keep the hands in their distinct poses. Show the chest engraving in front, the depth of the layered shoulder plates in profile, and the gold sun embroidered on the cloak from behind. Let the body hide the far arm and shield wherever they overlap in profile.
```

## Check the Sheet Before Modeling

Check the centerline, shoulder depth and visible side surfaces for a slight turn in Front. Compare landmark heights across the row. Follow one distinctive item from Front to Back to catch a hand swap. Compare paired details with equal exposure and angle. If a new sheet drifts, correct the affected view while holding the design and scale fixed. For an existing off-axis sheet, register the actual camera and [check paired parts in 3D](sculpt.md#check-paired-parts).
