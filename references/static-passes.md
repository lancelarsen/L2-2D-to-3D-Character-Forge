# Static Reviews Before Motion

For a full reconstruction or a broad refit, use the current export as iteration 1. Make at least four revisions, inspecting each one before choosing the next changes. For a new model, use the first complete standing sculpt as iteration 1. Follow a requested pass count. Keep small repairs and review-only requests scoped to the brief.

## Keep the Evidence Comparable

- Freeze the artwork, model revision, support plane, pose, orthographic cameras, crop, lighting and color transform. Use one scale and the same landmarks throughout. Fit front, true profile and back to the source once. Capture all three model views even if a drawing is missing. Mark any unpaired view as unmeasured.
- List the shapes and spaces that define identity. Label details visible in only one view, areas hidden by another part and contradictions between drawings. Preserve real depth when a long accessory disappears in one drawing. Inspect its reverse and account for it in the residuals.
- After each pass, save separate full-resolution front, profile and back renders plus a numbered three-view sheet. Preserve the prior files. Include clay, paint, surface IDs, close-ups, a wipe against the art and a turn between the three cameras. Review at both full-figure and detail scale.
- Before the next edit, record what changed, what improved, what regressed, the specific evidence and the next repair. Compare each view to the art, the previous pass and its best earlier result. Report shape, landmark and color errors separately. Increased cloth depth can improve shading and worsen the outline. Keep and explain those differences.
- End with the saved asset reloaded in its target renderer. Repeat the same views and local tests. Include every pass in the review and name the remaining discrepancies. Keep existing animation available for regression checks. Defer new motion work while the standing fit is unresolved.

## Decide When to Stop

Before editing, set separate limits for each comparable view and each critical join. Choose values from the drawing scale, line width and an accepted neighboring feature. For a clean orthographic drawing, a starting whole-view budget might be a mean below 0.4% of the subject height and a 95th percentile below 1%. Document how the source supports the limits. Measure short transitions in source pixels with their own peak and direction limits. A single bad bend can occupy less than 1% of the outline.

For a full build, continue beyond pass five while any required view, local measurement, contact or visual check fails. If two consecutive attempts stall, check registration, conflicting views and the construction method. Preserve the best verified geometry. Report any remaining blocker before proceeding to motion. For a focused repair, compare the frozen baseline and the new mesh, including unaffected controls.

## Inspect Each Attachment

1. Trace each projecting part from its seat through the first bend. Include anatomical roots, equipment mounts and textile joins. Mark the departure direction, width, depth, taper, next stable section and tip. Record deliberate angles and where the drawing hides the join.
2. Freeze a true profile at the original registration. Select a crop covering the seat and first bend, plus a separate control along the same edge. Set [local edge and direction limits](tools.md#measure-an-attachment) before touching the shape. Check the previous model first. For a reported defect, demonstrate that the test detects it while the control passes.
3. Inspect the mounting surface and an intermediate turn in paint and clay. Isolate the part to check for a pinched cross-section, abrupt bulge or kink on the hidden side. Restore neighboring layers one at a time. Confirm continuous contact in the intended region. Test the remaining surface against the parent, garment, binding, seams and nearby fittings as applicable.
4. For a local correction, preserve sound landmarks and the free end. Fit both edges independently where the join is compressed. Ease the section back to its natural shape. Follow any deliberate bend in the artwork. A straight line can be just as wrong as an extra bend.
5. Reopen the delivery file. Show the drawing, previous profile and correction together at identical scale. Repeat the scans and physical checks. Keep separate findings for shape and fit. If the join is hidden or has no comparable drawing, identify the inference and inspect real cross-sections and contact in multiple views. Leave unsupported measurements unscored.

## Where to Look on Each Pass

1. **Baseline.** Check proportions, centerline, stance, gesture and the negative space around the limbs. Mark the first broken contacts on both sides. Record defects on the unchanged export alongside a nearby known-good area. Preserve a crop for each finding.
2. **Likeness and Gesture.** Run the [portrait review](faces.md#capture-and-measure) at native size on this revision, the preserved baseline and the saved final asset. Recheck after any face or attachment change. Trace the hairline, crown, horns and ears through both profiles. Separate stacked contours in depth. Complete the [neutral hand review](hands.md#sculpt-one-neutral-hand-first) on each side. Save unobstructed palm, back and edge close-ups in clay and paint. Check the gesture with held objects and effects both shown and hidden.
3. **Hard Surfaces.** Build the large plate sweeps, overlapping edges and joint clearance before etching them. Trace rims across seams, hinges and wrapped UVs. Check matching relief in local coordinates on paired parts. Look behind knees and elbows and under heels and toes. Rotate the assembly to catch repeated bands or ornament that disappears.
4. **Cloth and Materials.** Trace every panel from its sewn attachment to its free hem. Compare tension, gravity, lining, thickness, folds and the way the border turns with the fabric. Inspect the gap to neighboring armor and the spaces between the legs. Check the color of the cloth away from highlights. Protect the attachment while changing the free drape. Complete the [textile inventory](cloth.md#find-what-holds-each-piece). Check the cut, lining and flexible trim for every hanging piece. Reserve proof of bending and recovery for the first motion test.
5. **Fit and Visibility.** Review the whole character again, starting with the worst prior crop. Inspect the actual overlaps, including newly exposed seams, from both sides and below. Repair, export and recheck with the same controls. Review face and hands again at the end. If a defect survives, fix it within scope or label it unresolved.

These are starting points. Carry a confirmed defect into the very next pass, even if its subject appears later in the list. A pass requires a new model or a genuine baseline and a critique. A new camera or a second render of the same mesh does not count as a revision.

## Distinguish Three Kinds of Fit Problems

| Symptom | Test | Repair and Control |
| --- | --- | --- |
| A wrist, collar or boot opens at a seam | Sweep rays around the joint at several heights in its local frame. Check both ends, the underside and the intended opening. | Fit the return edge or underlying surface. Verify coverage around the full seam and preserve a known open area. |
| Two parts cut through each other | Test triangles from both parts in the assembled pose. Inspect the crossing locations. Also check containment, near-coplanar faces and minimum separation where relevant. | Define the sewn or sliding contact region before testing. Report contacts inside it separately. Test the free area, the opposite side and the adjacent part after repair. |
| Trim vanishes or a hand hides a detail | Render the detail and its carrier alone, then add one neighbor at a time with the same depth camera. Compare visible area and the deepest obstruction. | Preserve intentional overlap. Repair the obstructing form or mounting depth. Check that the detail itself still has the right width, length and placement. |

Use stable part or material IDs where possible. If color selects a material, validate the mask on every revision. Record the sample counts alongside percentages. A thinner border can hide fewer pixels just by losing detail. Confirm each finding visually and retain a failing and a passing example. Do not tune the camera, exclusions or thresholds to make a failing model pass.

## Measure a Suspect Layer

From the suite root, run the [depth check](../scripts/layer_check.py) with NumPy installed. An adapter must supply three registered 2D arrays in one NPZ file. Use the nearest depth for the detail alone (`detail`), its own supporting surface without the detail (`carrier`) and the potential blocker alone (`neighbor`). Larger depths face the camera. Use negative infinity for a miss.

```sh
python -B scripts/layer_check.py layers.npz --tolerance 0.05 --min-visible 1000 --max-hidden 0
```

The sample limits above illustrate a free edge that should remain visible. Choose limits from the art and a known control before editing. Tolerance uses the adapter's depth units. The check excludes points already behind the carrier, counts how many remaining points the neighbor hides, and reports the worst row and column. It fails when the visible count is too low, including an empty detail, or the neighbor hides too large a fraction. Check the carrier count separately for unexpected losses. Depth alone cannot establish a mesh crossing or clearance in motion.

For full reporting and the saved-model checks, continue with [AI Inspection](inspection.md).
