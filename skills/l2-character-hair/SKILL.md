---
name: l2-character-hair
description: Design, sculpt, compare or repair 3D character hair, curls, beards, moustaches, brows and manes from 2D studies or older models. Use when locks look fused, striped, flat, lumpy or tubular, when hair loses shape in clay, or when matching a previous character's hair quality.
---

# Character Hair

Before fitting 3D hair or a beard on a new or rebuilt face, verify the separate hair-free drawing and the bare sculpt. For an older character missing that drawing, generate it from the approved styled portrait. Remove the beard, moustache, stubble, caps and hair shadows from the construction study. Follow Character Forge’s `references/faces.md`. Require ten dedicated head revisions and a passing `scripts/bare_head.py` review, including 98% or more overlap per drawn view in paint and clay and a visual identity match.

Reuse a verified unchanged head for hairstyle swaps. Preserve its `bare_review_id` in the styled plan. Recheck both states on the final export. A focused style comparison or repair can stay scoped without granting full head approval.

Start with the actual saved model. For a comparison, find the requested earlier export, identify both versions and render matched close-ups. Reuse verified captures from those exports when available. Separate visible findings from suspected causes. Confirm the cause in the source or isolated geometry. Show the evidence and stop before editing either model. For a build or repair, save a baseline and keep the approved face, body, hairstyle and length.

## Establish the Hairline and Flow

Use matched styled and hair-free head sheets. Keep the anatomical scalp on the body. Group every style’s cap, roots, locks, cards, facial hair and accessories separately on the same head rig. Save the skull shape, ear and horn landmarks, hairline and attachment frame once. Fit each style to that frame. Remove, swap and restore the available styles, checking that no cap or shadow remains and that the face, ear roots, nape and skin weights stay unchanged.

- Identify the style and the reference that controls it. Separate the way the earlier model was sculpted from the current design. A hat can hide an entire crown. Mark that area as unknown on the older model.
- Register the head once using the eyes, ears and jaw. Keep the same scale, pose, cameras and lighting through the review. Compare front, both profiles, rear and three-quarter views. Add the crown, nape and underside when obscured. For 2D-only work show the part, fall, overlaps and tips in the portrait study and stop there.
- Trace the part, hairline, temple sweeps, volume behind the ears, nape, sideburns and silhouette breaks. For each major lock mark its root, first bend, widest section, crossings and end. Record which lock passes in front. Resolve inconsistent drawings before fitting. Preserve the source's texture, curl pattern and asymmetry.
- Keep hair, beard, moustache, brows, scalp, face, torso and costume independently selectable while fitting. Save part IDs for the export. Move the surface that owns each visible contour. Inspect the uncovered scalp, jaw, neck and back before and after the fit.

## Sculpt in Clay First

1. Establish the underlying volume and growth directions. Seat roots in the scalp or jaw. Preserve the part, exposed skin and the opening around each ear. Keep hidden support geometry inside the visible locks.
2. Build the large shapes that identify the style. On long wavy hair, sweep flattened sections along individual curves. Turn each section with its path, broaden through the bend, then taper in width and depth. Offset neighboring bends and let some ends curl back or lift free. Check from the side as well as behind.
3. Add smaller locks that emerge, cross and tuck under the larger ones. Leave the specific gaps in the reference. Stagger endings. If the entire back converges into one point, separate the main paths before adding grooves. For short crops, coils, braids or a smooth graphic shape, follow the reference's grouping and scale. Preserve deliberate solid shapes.
4. Build the beard from the sideburns, cheeks, jaw and chin. Bury the roots at varied heights. Layer the moustache over the beard and keep the mouth readable. Check the line immediately below the lip for exposed caps or a row of parallel tubes. Follow the brow ridge and preserve the expression.
5. Add shallow ridges and a few finer strands following each parent lock. Vary their start, lift, spacing and color. Use the direction of the lock to guide highlights. Reopen the export and check that smooth normals survived. Recheck with the light moved. Remove projected seams, baked shadows, repeated bands and stretched color under curls.

For swept solids, the suite's `scripts/hair_lock.py` takes a path of positions and half-widths. See the example under Build a Hair Lock in `references/tools.md`. Keep separate curves editable. Use a native equivalent for other pipelines. For cards or strands, check coverage, backfaces and alpha at delivery scale and identify intentional sheets in the topology report.

## Compare the Saved Result

Reopen the export. Pair paint and plain matte clay from each camera. Turn off color, textures and normal maps for clay. Inspect the same roots, bends, overlaps, ends and gaps at delivery size and close up. Trace a major lock through a turn. If the feature vanishes, inspect depth or a cross-section before deciding whether to change the sculpt or the paint.

| Finding | Next Check |
|---|---|
| Clear painted curls become a smooth lump in clay | Inspect the edge and depth of each bend. Separate the large locks first. |
| Ridges stay visible but end together like a comb | Change the paths, widths, overlaps and tip heights. Check the lower edge in silhouette. |
| A hard line crosses the crown or a shadow follows a tip | Compare clay, color alone and the surface IDs. Check projections, normals and intersections on both sides of the join. |
| A hat hides bad roots or hair pulls the back into a spike | Hide the covering part. Restore the clean underlying surface, constrain the roots and inspect with the layer restored. |

For a rigged asset test head turns, tilt and the most extreme pose with and without removable headwear. Look for sliding roots, shoulder penetration and clipping through the jaw, collar or back.

## Decide Whether It Passes

- Use `scripts/reference_masks.py` on registered isolated masks. Compare opposing 2D references with `--opposing` only when they show the same projected region and occlusion. Label different hairstyles, covered surfaces and unmatched views as visual comparisons. A head crop includes other anatomy.
- Measure **hair and beard separately** against their approved references. Aim for 3% silhouette error and require **under 5%** for each comparable view in paint and clay. Exactly 5% fails. Report individual errors, the worst view and missing evidence. Keep the suite's stricter face checks.
- Run `python scripts/mesh_integrity.py model.glb` on the saved export. Require watertight solids, zero open edges, zero degenerate triangles and consistent face winding. Inspect attachments, self-intersections and outward normals separately.
- A passing outline and closed mesh can still hide a lost curl. Reject visible failures in the part, flow, overlap, roots, tips or paint. For repair work, fix the first failed layer and repeat the same views before adding clothing. For review work, name what to preserve and show the strongest failure in paint and clay.

The suite is `l2-2d-to-3d-character-forge` beside the installed skill or two levels above this directory in the source checkout. Use its `references/quality.md` and `references/faces.md` for the shared checks.
