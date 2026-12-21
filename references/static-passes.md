# Static Reviews Before Motion

For character and creature work, follow the [anatomy checks](anatomy.md) for proportions, local relief and joint placement. Keep the report with the other evidence for that export.

For a full reconstruction or broad refit, save the complete standing base as 000. Perform at least ten critical revisions, 001 through 010. Start a refit from the current export. A shorter requested study ends as a diagnostic. Keep narrow repairs and review-only work scoped to the request.

For every visible face, [verify the hair-free head](faces.md#verify-the-bare-head-before-hair) before fitting hair. Keep those ten revisions separate from the complete base history.

## Critique the Base

Keep the approved minimal underlayer and empty hands. Work on the base alone. Defer outfit modeling, props, effects, rigging and motion, including parallel assignments, until the base passes. Keep a rejected earlier build as evidence. A failure in its construction method calls for a new baseline.

1. Register the original views and opposing silhouettes. Freeze scale, pose, cameras, lighting, masks, local tolerances and any inferred surfaces. Resolve contradictions before fitting.
2. Inspect the last saved export in clay and paint. Identify the most important visible defect, its likely cause and the repair. Change the editable model, reopen the new export and check it at the same angles. Record progress and regressions against the prior and best revisions. Choose the next repair from that evidence.
3. Across the ten revisions cover overall proportions, torso depth, joints, facial likeness, ears and hair roots, hair volume, both hands and individual fingers, both feet and individual toes, contact and negative space, and skin and surface detail. Adapt coverage to the subject. Inspect shallow turns for flat features hidden by painted shading. Revisit weak areas as needed.
4. Count a revision only after a distinct export and a fresh critique. Ten cameras, solver loops, renamed files, or ten edits followed by one review do not qualify. Preserve good geometry. After two stalled repairs, recheck registration and change the method.
5. Use measurements throughout for diagnosis. After 010, run the [percentage checks](quality.md) on the selected export. Continue 011, 012 and onward until every view and part passes in both modes and visual inspection confirms likeness. Show each error beside its limit, including any missing result. Where conflicting evidence prevents further work, identify the conflict and keep the base in review.

## Verify the Review History

Run `python -B scripts/static_reviews.py ROOT` from the Forge checkout before starting any outfit or releasing a full reconstruction. This applies to standalone builds too. Exit 1 means more revisions or repairs. Exit 2 means incomplete or invalid evidence. Exit 0 means check the specialist reports and visual evidence before approval. The checker cannot judge a critique, establish that a mask came from a particular render, or detect an omitted angle in a custom inventory.

- Save camera and landmark settings in `ROOT/registration.txt`. In `ROOT/plan.json` set `anatomy` to `humanoid` or `custom`, `hair` to a boolean and `checks` to a map from every comparable mask ID to its kind. For custom anatomy document the parts and absences in `anatomy_notes`. Freeze the inventory before baseline review.
- Use `body-front`, `body-profile`, `body-back` and matching hair IDs when present. In new plans declare `beard` independently of `hair`. With `"beard": true` supply `beard-front` and `beard-profile` plus any other visible angles. Keep the original signed plans. For a style change, [measure the facial hair and scalp hair separately](quality.md#check-hair-and-beard-shape) on the revised asset.
- Include `face-front`, `face-profile` and all other comparable angles. Use IDs such as `hand-left-1-palm`, `foot-right-1-sole`, `finger-left-2-back` and `toe-right-5-above`. Use 1 for each hand and foot and 1 through 5 for digits, starting at the thumb or big toe. Kinds are body, face, hair, beard, hand, foot, finger and toe. Save registered grayscale masks in `ROOT/reference/ID.png`.
- In each numbered folder save one `model.*` in its native export format, plus PNGs named sheet, details, wipe, ids, turn and each view-mode pair such as `front-clay.png` or `back-paint.png`. Preserve the full review evidence below. From 010 onward include `masks/ID-paint.png` and `masks/ID-clay.png` for every planned comparison.
- Run `python -B scripts/static_reviews.py ROOT --fingerprint 010` with the current folder number. Save its JSON as that folder's `review.json`. Add written fields `defect`, `cause`, `change`, `comparison`, `regression` and `next`. For 000 describe the original construction and baseline. Include an `open` list of outstanding defects and a `visual` object with boolean findings for identity, anatomy, contacts, attachments, surface and reload. Keep the measured reports and observations supporting each finding. Never regenerate old fingerprints to hide a change.
- In a camera study use `"static_review": {"scope":"base"}` and store ROOT at `static-reviews` inside the capture directory. Anatomy studies default to base. For a derivative use scope `derived` and supply `base_sha` for the verified base. For a genuinely limited repair use scope `focused` and record its `reason`. Never use a focused review to approve a new base. Keep review files private.

## Include Every Tail

Declare the number of tails in `tails` in the static plan. For each [tail](tails.md), supply checks of kind `tail` named `tail-1-front`, `tail-1-rear`, `tail-1-right`, `tail-1-left`, `tail-1-above`, `tail-1-below` and `tail-1-three-quarter`. Start at 1 and repeat for each tail. Include every additional matched view. Each must exceed 95% silhouette IoU.

## Keep the Evidence Comparable

- Freeze the artwork, model revision, support plane, pose, orthographic cameras, crop, lighting and color transform. Use one scale and the same landmarks throughout. Fit front, true profile and back to the source once. Capture all three model views even if a drawing is missing. Mark any unpaired view as unmeasured.
- List the shapes and spaces that define identity. Label details visible in only one view, areas hidden by another part and contradictions between drawings. Preserve real depth when a long accessory disappears in one drawing. Inspect its reverse and account for it in the residuals.
- After each pass, save separate full-resolution front, profile and back renders plus a numbered three-view sheet. Preserve the prior files. Include clay, paint, surface IDs, close-ups, a wipe against the art and a turn between the three cameras. Review at both full-figure and detail scale.
- Before the next edit, record what changed, what improved, what regressed, the specific evidence and the next repair. Compare each view to the art, the previous pass and its best earlier result. Report shape, landmark and color errors separately. Increased cloth depth can improve shading and worsen the outline. Keep and explain those differences.
- End with the saved asset reloaded in its target renderer. Repeat the same views and local tests. Include every pass in the review and name the remaining discrepancies. Keep existing animation available for regression checks. Defer new motion work while the standing fit is unresolved.

## Decide When to Stop

Before editing, set separate limits for each comparable view and each critical join. Choose values from the drawing scale, line width and an accepted neighboring feature. For a clean orthographic drawing, a starting whole-view budget might be a mean below 0.4% of the subject height and a 95th percentile below 1%. Document how the source supports the limits. Measure short transitions in source pixels with their own peak and direction limits. A single bad bend can occupy less than 1% of the outline.

For a full build, continue beyond revision ten while any required view, local measurement, contact or visual check fails. If two consecutive attempts stall, check registration, conflicting views and the construction method. Preserve the best verified geometry. Report any remaining blocker before proceeding to motion. For a focused repair, compare the frozen baseline and the new mesh, including unaffected controls.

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
