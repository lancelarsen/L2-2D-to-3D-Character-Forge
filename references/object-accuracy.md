# Object and Creature Accuracy

Every distinct prop, object and creature needs its own multi-view study and a matching exported model. A material variant may share a study only while shape, fit and moving parts remain identical. Keep existing stricter anatomy, face, equipment and motion checks.

## Before Modeling

- Freeze the original art, units, landmarks, physical state and required cameras. Include front, true profile, rear and oblique at minimum. For a flat item use plan, low side, underside and oblique. Add other visible sides, mechanisms, openings and hidden construction as needed.
- Follow [View Alignment](view-alignment.md). Check the ruler, matching features and opposing silhouettes first. Inspect the full sheet for crossed quadrant boundaries. Fit perspective from artwork landmarks before fitting geometry. Record the camera, independent scale evidence and uncertainty. Keep perspective measurements separate from calibrated orthographic evidence.
- A front and reflected rear with 90% overlap or less on the same orthographic canvas cannot both exceed 95%. Preserve the originals and their scores. Resolve genuine contradictions with corrected art or a separate dimensioned construction drawing. Name the controlling sources, independent marks and disputed features. Freeze the new target before modeling. Get the user's decision for a design change. Never make a target from the candidate mesh, move the camera to rescue a score, or report a corrected target as a match to the original.

## Before Delivery

1. Keep a baseline. Use the same cameras, uniform scale and registration on every pass. Capture the reopened export, including hardware, tips, holes and negative space. Never crop a defect or stretch a view.
2. Require **strictly greater than 95% silhouette IoU in every required view of every object and creature**. Use integer intersection and union counts. Exactly 95% fails. A missing angle, a mean or a rounded number cannot pass. Refit the worst view, record what changed and repeat the full set until all pass together. Report unresolved source conflicts and unverified views.
3. Compare the textured and neutral models side by side with the artwork. Check internal landmarks, material response, uniform thickness, seams, relief and moving parts under a second light. A visible defect still requires repair. Test the final scale, contact, clearance and interaction in the scene. Silhouette overlap alone cannot certify realism.
4. Save per-view counts, the export identity, reference provenance, cameras and contact sheets. Rerun after geometry, rig, import, optimization or placement changes that affect the evidence.

## Run the Check

Use `python scripts/object_views.py plan.json`. The plan contains `kind` (`object` or `creature`), a frozen `required` list of unique view names, and a `views` object keyed by those names. Each entry specifies `reference` and `render` paths to registered binary grayscale masks of identical size. Paths are relative to the plan. Foreground is white. The command returns nonzero for missing evidence or any failure. A custom capture pipeline can call `object_views.check_views(kind, required, counts)` with an integer intersection and union pair for each view.
