# Sculpting from Multiple Views

The reusable pattern is an editable Godot sculpt built from measured sections and named parts, with the source artwork guiding shape and paint. Run the review and correction loop autonomously inside the request. Group feedback before rebuilding. Save full baking and packaging for the stable design.

## Start with the Project

Identify the host's axes, scale, pivot, materials, attachment conventions and export format. Inspect a similar working asset and its build script if available. Record source revisions and preserve attribution when reusing code. Scope generation to the requested model. Check whether a batch tool would overwrite other assets.

For a standalone Godot project, keep an editable scene or procedural source alongside the saved model. Measure in one consistent unit and convert to meters once. Record the world up and forward directions in the study. Keep the artwork, camera registration and source dependencies together so another machine can repeat the capture.

## Gather Every Correction in One Study

Keep one record per subject. Include the original views, corrected references, calibrated camera settings, physical dimensions or relative scale, stable anchors, replaceable layers and a close-up list. At the same ground height, compare the widths and depths of each region. Distinguish true shared points, such as a jewel center, from changing occluding edges. Only the former can triangulate reliably.

Record a small feature table. For example, for a cloak note which view owns the emblem, count the rings and spokes, mark its center, trace its borders, record where stitching crosses a pleat, and identify the attachment seam. Track each feature through shape, paint and final verification. Keep reference observations, conflicts, inferences and verified matches distinct. A correction to one study should replace only the affected observations.

Where the drawings disagree, check crop, scale, pose, handedness, perspective and occlusion first. Use the clearest explicit source for each feature. Let the profile determine depth, the rear determine the pattern on the back and a corrected close-up determine the thumb. Preserve the strongest shared constraints across views. Do not stretch each render independently to force agreement.

## Check Paired Parts

1. Identify the center plane of the body or component that owns the pair. Compare corresponding landmarks in a neutral pose. A turned torso, a tilted mount or a partly hidden edge can change the visible width. Use the clearest face-on view and check depth from another angle. Keep a difference when the brief calls for it or the views consistently show it after accounting for pose and projection.
2. Build one master part or share its dimensions. Mirror the mount in the owner's local frame, then apply each side's pose. Keep lettering readable and preserve any side-specific decoration. For paired gems, share the stone diameter, dome height and bezel width. Keep the original view angle when comparing the assembled model to the drawing.
3. Measure each side along corresponding local axes in the same units, including any scale inherited from its parents. Check that the mount centers coincide when reflected across the center plane before posing. Record both sizes, their absolute difference, the mount offset and the tolerance in the study. Identical copies should agree to numerical precision.
4. Inspect both parts face-on at the same scale, then turn the assembly to check fit and clearance. Repeat the measurements and visual checks on the saved model.

If the measurements agree and one gem still looks smaller, inspect its tilt, overlap and camera registration. If the measurements differ without a design reason, correct the shared dimensions or inherited scale. Record any remaining disagreement with the artwork.

## Build the Editable Master

Save and inspect the [complete body](equipment.md#start-with-one-body) before fitting any garment. Build feet inside the boots, a torso under the breastplate and legs under the robe. Use the body’s own materials under removable pieces. Keep each outfit in a separate assembly that references the same body.

- Implement the sculpt as deterministic, named functions. Use a table of landmarks and cross sections, then derive joints, parts, seams and attachments from them. Store each part's local frame, vertex and index ranges or stable node ID so a fix can be isolated. Use one seed for any procedural variation.
- At matching heights, trace the left and right edges from the front and the near and far depths from the profile. Recover a center and independent radii for each section. Add directional control points for asymmetry and top-view constraints. Fit intermediate sections to folds, bends and taper. Keep ring order and starting angle consistent. Join corresponding samples with indexed triangles and check outward normals and winding.
- Sweep variable sections along hair locks, curved rims, raised piping and handles. Transport the cross-section orientation along the curve to prevent twists. Give fabric an inner face and real thickness where it turns back. Fit the underlying form first, then fitted layers, then loose outer layers. Derive trim from the same fold path.
- For faces, fix eye line, pupil direction, nose projection, cheekbones, mouth and jaw before small marks. Model eyelids, brows, beard groups and hair overlap in relief. For hands, establish a local palm frame, thumb side and fingertip direction first. Join the fingers to the palm as one continuous skin surface. Check each digit from above and below. Sculpt a grip around the actual handle radius. Check the webbing, the four pads, and the opening through the fist.
- Fit both sides of a join to the same curve. For a hat, keep the approved outer silhouette and tilt. Shape a separate, rounded inner band that follows the brow. Begin the larger hair locks under that band, flatten them where compressed, then let them regain volume and divide into staggered waves. Blend the ear into the side locks where the artwork covers it. Check the roots before adding flyaways. Keep room for the forehead and expression. If headwear comes off, check the complete bare head too.
- Give thin edges, holes, cutouts and pieces visible in profile enough geometry to survive rotation. Put resolution where it improves a named feature. Preserve the high-detail source for later poses, materials and swaps.

## Match the Paint to the Surface

Use the approved artwork directly for observable colors and markings where possible. Sample clean patches away from highlights, shadows and the backdrop. Trace identifiable symbols and lettering accurately. Keep the exact motif order, stroke weights and mirrored or unmirrored direction. If marks are unreadable, mark them unresolved instead of inventing text.

Bind the artwork to the surface using an atlas, UVs, vertex data or a combination. Project only onto visible, correctly facing surfaces. Separate overlapping regions so an arm cannot paint onto the robe behind it. Use panel coordinates or distance along the fold for embroidery. Follow the actual hem and seam so stars do not repeat across pleats. Inspect the backs of cuffs, panel edges and hidden caps while rotating. Preserve metal, cloth, skin and leather differences under changed light.

Check geometry with plain materials and check markings separately in diffuse or neutral light. Inspect the actual shader in motion. Match local material colors without copying fixed studio highlights into every viewing angle. Confirm fine lines remain readable after mipmapping and import. Keep the editable paint sources with the sculpt.

If the skin looks mottled or a dark line resembles a gap, [compare the same region in three finishes](quality.md#separate-skin-color-from-shape). Hide the covering layers. Use nearby clean skin as the paint control and the last approved surface as the shape control. Preserve authored normals through import and update bounds for any edited GLB attributes.

## Prevent Repeat Work

Build the preview from the same geometry used by the final bake. Test difficult parts together at full density. For a new Godot sculpt, expose `sculpt()` and `bake(samples)` returning an indexed `ArrayMesh`. Make zero samples skip ambient visibility only. Keep vertex order, normals, materials, UVs, tags and all geometry identical. For existing projects check the bake code before using this shortcut.

| Inspect Early | What to Check |
| --- | --- |
| Hat and hair | Compare the peak, bend and tip. Look up along the brim from both sides. Check the inner edge for sawtooth cuts, blunt ends and bare triangles between locks. |
| Boots and lining | Check the material between straps. End the hidden leg inside the boot, turn the lining beneath the trim and check both layers as the knee turns. |
| Hands | [Sculpt the neutral hand](hands.md#sculpt-one-neutral-hand-first). Look down the palm, measure signed thumb offset, inspect knuckle spacing and web depth and check pads and nails in profile. |
| Held item | Sample around and along the grip. Verify visible pads and the inner opening against every supported handle. |
| Clothing and book | Check both directions for intersecting triangle edges before merging. Sample depth across the knee and each hem after merging. [Map free cloth](cloth.md#find-what-holds-each-piece) and inspect oblique views. |
| Layer boundaries | Verify one owner per triangle, item contacts, hidden surfaces, and restoration after removal. |

Apply checks to the new subject's dimensions. Log where samples were taken and by how much they met or missed the limit. Use a known bad case when available to check that a regression is detectable. For unchanged parts, compare actual positions and indices by local part ID, including appearance channels when relevant. Vertex counts alone can stay constant while the shape changes.

Fix registration errors before the body, body before garments, garments before attachments and paint. Batch independent corrections. Reuse accepted parts and compare neighboring seams after refitting. Rerun affected checks on the preview, then inspect the full set of views. Aim for one final bake after the preview passes. Reopen and inspect that exact output. If a final-only defect appears, repair the cause and verify again.
