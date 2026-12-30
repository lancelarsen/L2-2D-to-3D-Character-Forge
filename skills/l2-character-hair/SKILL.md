---
name: l2-character-hair
description: Design, sculpt, compare, simulate or repair 3D character hair, curls, beards, moustaches, brows and manes. Use for floating locks, gravity, resting contact, hair physics, wind, collisions, curl recovery and matching earlier models or 2D studies.
---

# Character Hair

Before fitting 3D hair or a beard on a new or rebuilt face, verify the separate hair-free drawing and the bare sculpt. For an older character missing that drawing, generate it from the approved styled portrait. Remove the beard, moustache, stubble, caps and hair shadows from the construction study. Follow Character Forge’s `references/faces.md`. Require ten dedicated head revisions and a passing `scripts/bare_head.py` review, including 98% or more overlap per drawn view in paint and clay and a visual identity match.

Reuse a verified unchanged head for hairstyle swaps. Preserve its `bare_review_id` in the styled plan. Recheck both states on the final export. A focused style comparison or repair can stay scoped without granting full head approval.

Start with the actual saved model. For a comparison, find the requested earlier export, identify both versions and render matched close-ups. Reuse verified captures from those exports when available. Separate visible findings from suspected causes. Confirm the cause in the source or isolated geometry. Show the evidence and stop before editing either model. For a build or repair, save a baseline and keep the approved face, body, hairstyle and length.

## Preserve the Approved Head

For a rebuild from an earlier technique, compare the actual earlier and current exports in the same side, rear and three-quarter cameras. Identify the cross-section, path, taper, crossings and finer ridges that made the earlier locks work. Transfer that method to the approved drawings. A hat can conceal the earlier crown. Label the inferred part and verify it from current art.

If the portrait and construction drawings show different arrangements, compare their registered hair masks before fitting. Keep distinct approved styles on a single protected head. Record the reference, full length and close-ups for each. Fit the beard alone and check the mouth and jaw. Fit the hair alone and check the ears and nape. Inspect both together and remove both again. Preserve brows and lashes with the approved face. Use the buffer and capture checks in Character Forge's `references/hair-contact.md` when the face must stay unchanged.

## Establish the Hairline and Flow

Separate acceptance of the locks from acceptance of their roots. Hide the outer sweep and inspect the first visible row at each temple, behind both ears and around horns. Compare how much scalp and horn ridge remain visible in every matched view. When one curl is selected for both sides, reflect its shape in the head frame, reseat the roots on the receiving side and recompute contact. Keep the approved face fixed. Test removal, still-air settling, movement and recovery on that same export.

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

Compare close-up and full-length masks at the registered resolution. Check the beard separately, including cheek tufts and moustache forks. Keep the raw result where an ear, temple or lip in the drawing extends beyond the locked face. A comparison restricted to shared anatomy can explain a conflict. Only the original mask supplies the full score.

## Hair Physics

Apply [cloth physics](../l2-cloth-physics/SKILL.md) to every 3D hairstyle, beard and mane by default. Include swaps, repairs and head studies. Give each loose lock a moving guide or bind it to a simulated parent. Keep secured hair close to its anchors. Protect the approved brows and lashes. Account for each visible group in the export. A rigid sculpt, a visibility toggle or a camera turn alone leaves motion unfinished.

Test in still air first, then add a gentle, varying breeze. Use the same solver for head turns, starts, stops, Walk, Run, Jump and other supported actions. A head study can use measured or representative head trajectories while the body is missing. Label that preview and repeat the checks with the real rig, shoulders and outfit when available. Reopen the delivered viewer or animated asset and verify that motion plays there. Keep still-only work scoped when the user explicitly requests it.

Keep the approved still model and work on a separate copy. Record scale, rest curves, root frames, visible lock groups, the bare review ID and both removable layers. Preserve the face, skin, brows and scalp. Bind fine strands, lining and ridges to the lock they follow. Keep the hair and beard independently removable and test all four combinations.

### Establish the Resting Drape

Start with wind off. Map the scalp behind both ears, the ear roots and rims, and the nape as separate contact regions. Let the inner locks settle over the head under gravity. Preserve the exposed ear shape and the openings in the drawing. Inspect close views from both sides, behind and below. Measure along each supported stretch, including the transition from a pinned root to a free curl. Check the largest unsupported span as well as minimum clearance. A single clear point can hide a long floating section. Correct the lock path and its contacts before increasing wind.

Identify which inner locks should bear on the shoulders and back and which beard sections should touch the chest. Include the outer surface of any outfit. A curl can bridge a hollow or swing free below a contact. Keep those breaks, the thickness of the hair and the natural lift at the ends. Leave room for deliberate styling, short locks and a body that slopes away.

Fit the hanging mass under gravity with the scalp and jaw attachments fixed. Test support and penetration separately. A floating lock can clear a collider and still fail. Do not treat the old sculpt as the equilibrium until it passes. Inspect both profiles, obliques and the underside in color and clay. Check whether a dark opening is air or shadow on the lining.

Before fitting, mark several upper, middle and lower support regions on the model. Record the units, collision thickness and acceptable separation for the scale. Measure the inner surface against the matching body surface in 3D, excluding buried roots. For a life-size human, start with about 1 to 3 mm of clearance at intended contacts. Inspect the area between samples as well. A single touching vertex cannot establish support along the whole lock. Reject sustained unsupported gaps, flattened curls and penetration. Save the neutral fit and repeat the same measurements on the exported model after wind and motion die away, without a reset.

If the drawing holds a heavy lock away from its support and natural drape takes priority, keep the original registration, masks and full error scores. Identify the exact conflicting region and show the side views before and after. Judge that contact by the measured fit, silhouette flow and recovery. Keep the normal limits on every unaffected region and view. Report an exceeded reference limit as an exception, never as a numeric pass. Recheck contact whenever the support surface changes.

For a measured repair, follow `references/hair-contact.md` in Character Forge. Use `scripts/hair_contact.py` on registered clearance grids for each layer and style. Check the actual visible locks and the lining. Ease penetrating tips out locally before drawing the rest closer. Preserve volume along the outer crests. Quantify contact area and row coverage so a single touching strand cannot hide an unsupported mass.

### Simulate the Locks

Use the fixed time steps, inertia, damping, gravity, wind and contact handling in Character Forge's `references/cloth.md`. Simulate short chains or narrow strips along the major locks. Pin the roots in scalp or jaw space. Constrain segment lengths and restore each lock's original bends and twist. Use the verified hanging shape for recovery and let contacts release and reform. Ease stiffness toward the ends so adjacent curls can lag and settle independently. Keep the crown stable, the moustache subtle and the heavier beard slower than loose hair. Adjust for the actual style.

Test against the scalp, both ears, jaw, neck, shoulders, chest, back and any fitted clothing or headwear. Distinguish buried roots and intentional overlaps from new penetration. Keep free tips clear, preserve front-to-back order at crossings and check the visible surface after skinning. Correct the binding, contacts or stiffness if curls stretch, flatten or cut through the body. Leave the approved anatomy alone.

A closed rest mesh and stable guides can still hide folded triangles in motion. Check area, edge stretch and triangle orientation on the deformed surface at peaks and reversals. Compare in the local attachment frame and inspect flagged faces to distinguish a real fold from a rotating lock. Near a steep shoulder or neck edge, blend contact weights by distance in 3D. Abrupt changes from one depth sample to the next can pull adjacent vertices in opposite directions.

### Check the Moving Outfit

For Jump, follow `references/jump-checks.md` in Character Forge. Check head tilt in the crouch, lift during flight and delayed contact on landing. Track scalp and beard tips separately through recovery. Compare their peak times, residual motion before the last frame and velocity across the join. Recheck the resting drape with each supported cape and hairstyle.

For Walk or Run, follow the Forge guides `references/hair-contact.md` and `references/stride-checks.md`. Drive separate scalp and jaw guides with gait acceleration in still air. Compare the moving inner locks to the moving support in a common frame, including the ends of the beard near the clasp and the hair over the first cape fold. Measure each layer's free motion after removing its anchor's translation and rotation. A pinned wisp can cut into the collar while the main lock swings clear.

Repeat for each style with the cape on and off. If the cape lifts into the hair, ease the first bend below the resting locks and distribute it down the panel. If a rigid wisp catches, blend its free end onto the parent guide. Preserve the approved face, roots and rest curves. Recheck support after settling and replay the failed stride.

### Verify Motion and Recovery

1. Test calm air, a disturbance, wind from both sides at multiple strengths, reversal and release. Include starts, stops, turns and tilts supported by the rig. Inspect side, rear, underside and three-quarter views at peak motion and between keys. Separate a camera orbit from a moving head.
2. Measure root drift in the attachment frame, segment stretch, tip travel, attachment clearance, residual motion and settling time. Declare units, tolerances, the tested force range and sampling rate. Check independent response down and across locks. Reject rigid swings, runaway stretch, visible clipping, sliding roots or persistent drift. Test natural recovery without forcing the final frame back to rest.
3. Reopen the delivered file. Verify the uncovered face against the approved base and repeat the separate hair and beard checks below at rest and after settling. Use the original masks and cameras. Judge a moving pose against a matching reference when available. Keep testing and repairing until every applicable view and motion check passes.
4. Verify hide and restore, pause, restart and loop boundaries where supported. Distinguish live simulation from baked motion and test each delivered path. Report frame cost, collision coverage, visual exceptions and untested devices or poses. Preserve the still model as a fallback.

## Decide Whether It Passes

- Use `scripts/reference_masks.py` on registered isolated masks. Compare opposing 2D references with `--opposing` only when they show the same projected region and occlusion. Label different hairstyles, covered surfaces and unmatched views as visual comparisons. A head crop includes other anatomy.
- Measure **hair and beard separately** against their approved references. Aim for 3% silhouette error and require **under 5%** for each comparable view in paint and clay. Exactly 5% fails. Record any [resting drape exception](#establish-the-resting-drape) separately. Report individual errors, the worst view and missing evidence. Keep the suite's stricter face checks.
- Run `python scripts/mesh_integrity.py model.glb` on the saved export. Require watertight solids, zero open edges, zero degenerate triangles and consistent face winding. Inspect attachments, self-intersections and outward normals separately.
- A passing outline and closed mesh can still hide a lost curl. Reject visible failures in the part, flow, overlap, roots, tips or paint. For repair work, fix the first failed layer and repeat the same views before adding clothing. For review work, name what to preserve and show the strongest failure in paint and clay.

The suite is `l2-2d-to-3d-character-forge` beside the installed skill or two levels above this directory in the source checkout. Use its `references/quality.md` and `references/faces.md` for the shared checks.

## Finish Each Character Turn

Follow the user's standing GitHub instructions, including for skill-only edits. When authorized, run the relevant checks, commit only this turn's changes, push to each owning GitHub repository and verify the remote commit before replying. Skip empty commits. Respect local-only requests and report any work left unpushed.

If the user has configured a private character source backup, follow its end-of-turn instructions too. Include new or revised originals and editable files from this turn, even outside the project checkout. Verify the private destination and the remote commit. Keep private assets out of shared skill repositories.

For temporary viewer checkouts, follow `$l2-model-viewer` before opening Site source. Use a detached worktree that shares the permanent viewer's Git history.

After verifying all required GitHub commits and backup contents, remove this turn's disposable staging files, downloads and test restores. Recheck exact paths and contents first. Preserve originals, deliverables, evidence, shared work and anything changed, unexpected or linked. If verification fails, keep the files. Confirm cleanup and report any leftovers.
