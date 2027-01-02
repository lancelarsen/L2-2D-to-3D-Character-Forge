---
name: l2-character-skin
description: Inspect exposed or covered skin on 3D characters and creatures. Use during construction, appearance repairs, rig and outfit changes, export review and viewer delivery to catch stray color, baked shadows and seams. Use rigging for bone influences.
---

# L2 Character Skin

## Build Without Shadows

Inspect skin under shadow-free, even light. Track the same patch through a full turn, movement and wardrobe changes. Check behind horns and ears, under the chin, along straps and between limbs. Preserve intended pigmentation and anatomical form. Reject shadows that sweep across skin or persist as baked stains.

## Check Color Across Joins

Follow the unlit color from the scalp down the neck into each shoulder, or across equivalent joins on other creatures. Check the center and both sides, including the ends of markings. Review the automatic `transition` peaks against the art and clay. Matching edge vertices can still hide a band on either side. Preserve anatomical variation and intentional pigment when blending. Recheck the same paths on the exported rig at rest and in motion.

## Check Facial Paint Against the Mesh

After pigment edits, run the painted feature symmetry check in Forge’s `references/faces.md` on the unlit front export. Inspect the texture and vertex tints separately when a highlight, pupil, lip seam or paired marking drifts. Protect intentional differences and recheck the adjacent skin, expression and markings after corrections.

## Check Every Export

Run automatically when building or revising a character with skin, even when hair or an outfit covers it. Compare the approved base, the saved asset and the actual viewer copy. For a focused repair, keep the same cameras and protect every approved feature. For a report only, preserve the live model.

Start with the approved skin palette. Inventory all skin-bearing materials and masks, including appendages, ears, palms, soles, eyelids, lips and skin underneath removable pieces. Include both sides of every join. Record intentional color changes, makeup, markings, scars and features such as scales. Preserve approved coverage when removing accessories. Inspect the unstyled head and restore every style.

## Separate Color From Shape

For markings and freckles, separate placement, edge softness, ink color and surrounding skin texture. Compare the unlit interior, the antialiased edge and a clean strip outside it at native resolution. Track the same marks across a seam and through a turn. Inspect bilateral motifs independently. Preserve intended irregular freckles.

When removing a stain, compare texture on each side at equal scale before and after smoothing. Inspect forearms, thighs and shoulders with straps off and back on. Watch for a rectangular paint boundary, a clipped half-mark or a smooth patch where fine grain disappeared. Match the neighboring skin without copying an entire patch of markings.

1. Freeze camera, pose, lights and exposure. Render matching lit paint, unlit base color including vertex tints, neutral clay without texture or normal maps, and a visible skin mask. Inspect a complete turn at least every 15 degrees plus views from above and below. Add close-ups every 5 degrees around suspicious marks. Restore each covering piece separately.
2. Use the automatic Forge review or the independent scan in `references/skin.md`. Check the mask against the actual visible skin. Review all flagged areas and any uncovered surfaces at full resolution. A number can highlight a mark, but cannot establish artistic intent.
3. Reproduce each suspect mark with the light moved, shadows disabled and nearby parts hidden. Isolate the texture, vertex tint, normal and material IDs. A fixed mark in unlit color points to the color source. A mark only in paint needs lighting and material checks. A mark in clay needs a section, normal and depth check. Examine seams on both sides in the same light. Distinguish normal anatomical shading from copied occlusion.
4. Repair the source responsible. Match local clean skin in linear color, preserve grain and the underlying form, and feather the transition over the surface. Keep the correction attached to the mesh during motion. Avoid global blur, skin whitening, view-dependent masks and changing bone weights to hide a texture boundary.
5. Repeat the same captures on the saved output. For color repairs, compare positions, topology, normals, joints, weights, protected pixels and silhouettes. Check both sides independently. Reopen the actual delivery asset and inspect any reduced copies or baked frames. Check the supported motions at contact and maximum bend, especially wrists, neck, tail root and ankles. Recheck seams after clothing or hair switches.

## Report the Evidence

Show before, unlit, clay and corrected views at the same angle. Record the worst patch and join measurements by side, residual issues, intentional variations and exact exports tested. A missed area, unexplained artifact or new regression keeps that area open. Reinspect after repair.

The suite lives beside this installed skill as `l2-2d-to-3d-character-forge`, or two levels above this folder in its source checkout. See `references/skin.md` and `references/quality.md`. With a standalone install, use equivalent captures and explain missing coverage. Follow the project's sharing, backup and release instructions.
