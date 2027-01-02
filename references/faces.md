# Facial Likeness From Reference to Motion

Review each visible face independently. A whole-body score can hide a misplaced eye or a receding chin. Use the subject's anatomy, including multiple heads, offset eyes, muzzles, beaks or mechanical plates. Keep approved asymmetry. For a sealed helmet, review its visible faceplate and openings. Mark the hidden wearer unobserved.

## Establish the Portrait

Show both the styled portrait and a matching head study without hair for every full build. Reuse approved details at native resolution. Keep the head square to the camera for the front. Include a true profile, three-quarter view and rear at the same scale. Add the opposite side for asymmetrical or obscured features. Keep hair, ears and attachments in frame, then expose covered anatomy in a separate study. Record which drawing controls identity, proportions, hair, expression and equipment.

**Reusable Prompt**

> Show the same subject's head and neck in four equal panels. Rotate one neutral head in place under even studio light. Show a level square front, strict right-facing profile, 45-degree three-quarter and straight rear view. Hold scale, expression, gaze relative to the head, coloring and anatomy constant. Keep the entire silhouette, jaw and neck visible against a plain contrasting background. Use crisp, diffuse detail without bloom, camera tilt or perspective exaggeration.

**Subject Block**

> Match [approved identity and age]. Preserve [features, texture, expression, eye and pupil structure, hair or fur, ears or other appendages, markings and intentional side differences]. Keep [attachments]. Supply a separate unobstructed study of [hidden contacts]. Identify left and right from the subject's perspective.

For a focused inspection, use the available matched views and mark missing angles as inferred. Keep visual-only angles out of reference averages. A full head approval requires the four drawn views below, including for an existing model.

## Head Without Hair

Attach the approved styled 2D portrait as the identity source and generate a separate 2D construction sheet with this prompt. Recover the approved pair if it already exists. For older characters with only a styled portrait, complete this step before resuming a face sculpt.

> Draw the same [subject] without scalp or facial hair. Remove the beard, moustache, sideburns, stubble, mane, hairpieces, caps, hairline shadows, headwear, earrings and high collars. Preserve the brows, lashes, age, expression, gaze, skin tone, markings, ears and permanent features such as horns or fins. Match the first sheet’s lighting, scale and panel order. Show a level square front, true profile, 45° three-quarter and straight rear. Keep the entire skull and shoulder line in frame. Reveal the lips, chin, jaw corners, both ear roots, throat and nape where visible. Show continuous skin down the neck to the shoulders against a plain background.

Show both drawings side by side. Compare the eye line, nose, visible mouth, ears, permanent attachments and neck at the same scale. Correct the construction drawing if shared features drift. For a jaw hidden by a beard, label the new design as inferred, check that it agrees across the four views and record which drawing now governs it. Add the opposite profile or a low angle if a root is still hidden. Keep unsupported details out of measured errors. Repeat for every visible head.

If hair and skin share one sculpt, expose or reconstruct the continuous scalp, ears, lips, jaw, throat and nape. Compare those surfaces with the independent construction drawing before restoring any removable style. Where the two drawings disagree on a visible eye, nose, expression or age cue, retain the approved identity and correct the construction study. Keep the same head across style variants.

## Check the Head Drawings Against Each Other

Before sculpting, check whether one rigid head could produce the supplied views. Start with the approved art. Record the scale, pose, camera direction, origin and tracing uncertainty. Align to stable anatomy such as the crown and eye line. Keep the same neck cutoff and include the complete ears, horns and other permanent features. For level orthographic front and rear views, trace separate grayscale masks at one scale and run the following command from the Forge folder.

```sh
python scripts/head_consistency.py front.png rear.png --offset 0 0 --uncertainty 1
```

The tool mirrors the rear mask, then applies the measured pixel offset to the right and down. It keeps the full extents of both masks. Choose the uncertainty from the precision of the outlines before reading the result. The example allows one pixel on either side of each trace. Supply grayscale masks with white foreground and black background. Use the same command on a second pair of isolated outlines to locate a conflict in an appendage.

Use the project's per-view outline target. For 99% overlap, add `--min-iou 99` to the command. The default is 98%. The two opposite projections should share a silhouette. At least one view must miss by half the Jaccard distance between the masks or more. Subtract that lower bound on error from 100% to get the highest overlap the weaker view could reach. The report gives this ceiling for both the exact traces and the chosen uncertainty. Keep both values with the original masks.

Exit 1 means the drawings conflict even after the stated uncertainty. Exit 0 leaves the visual and feature checks open. Exit 2 indicates invalid input. The conservative bound counts pixels that must still disagree and divides by twice the largest possible union. This test assumes equal scale, pose and orthographic cameras. For perspective, changed expression or uncertain yaw, report the limitation and compare common landmarks instead.

When views conflict, check registration and tracing first. Show where the drawings disagree and identify which view controls each disputed feature. Preserve the approved original. For an exact match, resolve the construction drawing with the user before approving the model. Continue independent repairs and label the disputed fit provisional. Keep the same mesh and fixed cameras throughout. Never turn a horn separately for a particular camera, hide an ear, warp the reference or average away a failed view.

## Sculpt the Bare Head

1. Lock the head frame, eye line, midline, jaw hinge and neck. Register a few well-separated landmarks in every usable view. Keep a different set for validation. Record scale, camera and landmark uncertainty once. Never realign the candidate to its own features.
2. Work in clay with removable hair, ornaments and effects hidden. Block the cranium, temples, brow planes, cheek projection, jaw taper and chin. Compare the forehead-to-chin contour at both profiles. Rotate continuously through the intermediate angles.
3. Seat each eye in its socket. Fit the wet edge of both lids to the globe, including the inner corner. Keep the iris, pupil and reflection on the same optical surface. Inspect from below, above and along the temple for protruding pupils, exposed gaps and buried lids. Match the direction and amount of visible iris in each eye.
4. Trace the bridge, tip, nostril wings and underside. Shape the philtrum, lip bow, seam, corners, lower lip and chin crease in depth. Check the space between lips and nose in profile. Follow the corresponding structures on a snout, beak or mandible.
5. Keep anatomical ears, permanent features, brows and lashes in the identity comparison. [Verify the bare head](#verify-the-bare-head-before-hair) before fitting hair, jewelry or headgear in stages. Check roots, thickness, occlusion and skin contact on each side. Look for a second painted eye, brow, lip or hairline under a modeled one. A projection from the side must fade before it paints a second mouth on the cheek.
6. Judge identity and expression at play size and portrait size. In neutral and production light, compare skin tone, roughness, visible eye light and mark placement. Turn the surface to distinguish pigment from a baked shadow, stretched detail or mirrored lighting. Mirror only the intended anatomy and motif. Preserve scars and asymmetric gestures.

### Check the Jawline

Record a separate `jawline` finding for every face. Hide hair, beard and collars. Put the drawing, best approved jaw and new export side by side at the same scale. For a creature, follow its actual lower jaw, beak or equivalent contour. Preserve deliberate angles and asymmetry.

1. **Front.** Compare widths at the cheeks, jaw corners and chin. Check the taper on both sides. Preserve the approved chin length when changing width.
2. **Both Profiles.** Start just below the ear. Follow the jaw angle to the chin, then trace the underside back into the throat. Look for a second corner, shelf, notch or pinched throat. Measure the exposed underside separately from the nose, lips and chin. A side outline can miss a step underneath.
3. **Three-Quarter and Low Views.** Turn slowly through both sides. Compare the near and far jaw corners and the shadow under the chin. Check the lower cheek for a hollow or a ridge that appears only during the turn. Compare clay, unlit color and a moving light to distinguish a shape error from pigment, normals or a seam.
4. **After Changes.** Record the worst view and location. If an earlier version fit better, recover just that contour and repeat the eye, lip, cheek, chin and neck checks. Inspect the saved model again after reduction, styling and skinning. Watch head turns, jaw opening and return to neutral when available. A visible defect keeps the finding open.

Use the [profile measurements](#capture-and-measure) wherever the lower edge meets the background. Record the mean, peak and worst position for each finish. Where the jaw overlaps the neck, use held-out landmarks and review the interior transition in clay and paint. Identify obscured or inferred details. Never treat a shadow boundary as a measured silhouette.

### Inspect the Jaw and Nape in Motion

With the hair hidden, rotate from below the chin to behind each ear. Check the jaw, throat and nape in clay and paint at portrait size and at normal viewing distance. A line visible only in paint can survive a perfect vertex weld. Compare normals and material response across the boundary, then sample the texture on both sides. Inspect overlapping UV triangles, collapsed poles that cover unrelated texels, chart padding and smaller mip levels. Verify the saved mesh again after correcting the cause.

## Verify the Bare Head Before Hair

For a full build, broad refit or face reconstruction, finish this review before fitting hair or a beard. On an existing model hide the entire style, including its cap, facial hair and painted shadows. If the drawing is missing, [generate it first](#head-without-hair). A hair toggle, an older model or its render can reveal a regression. None supplies the independent 2D target.

1. Show the hair-free drawing, clay render and painted render together at equal scale in front, true profile, three-quarter and rear views. Lock the cameras and scale. Match the entire skull, ear roots, face, jaw, throat, nape and shoulder transition. Inspect eyelids, gaze, mouth, cheek volume and expression at portrait size. Reject a different-looking face even when every outline passes.
2. Use the face plan below with `"stage": "bare_head"` and `"subject": "Face"` (use the actual anatomy name). Save it as `heads/Face/plan.json`. Keep the seven face cameras and add `rear`. Register distinct source frames for `front`, one side's `_profile`, one `_three_quarter` and `rear`. Include regions, held-out landmarks and profile traces in each. Use the entire head silhouette. Explain only additional unmatched angles in `visual_only`.
3. Save a hair-free baseline in `000` and at least ten sequential head revisions starting at `001`. These are separate from the ten full-body revisions. Reopen each saved asset. Compare every attempt to the fixed 2D study, the prior attempt and the best earlier result. Use the baseline to measure change. A small change from the previous model says nothing about resemblance to the drawing.
4. Run the first command for each revision. Save `critique.json` beside its report with the report's `review_id` and specific text for `defect`, `cause`, `change`, `comparison`, `regression` and `next`. Keep rejected attempts. On the latest revision complete `face-notes.json`. For `head_base`, describe direct visual evidence from the unobstructed views. Leave any doubtful feature open.
5. Run the second command before starting hair. Require at least 98% overlap in every registered paint and clay view, all local checks and affirmative visual findings. Keep correcting after ten. If a feature is obscured or differs visibly, resolve it before proceeding. Save the returned `bare_review_id`.

```sh
python scripts/face_check.py heads/Face/plan.json heads/Face/000 heads/Face/001
python scripts/bare_head.py heads/Face
```

Fit removable hair and facial hair only after this review succeeds. If the underlying head changes, append the correction and repeat the review. A new hairstyle may reuse a verified, unchanged head.

1. Create the styled plan with the same `subject`, `"stage": "styled"` and the returned `bare_review_id`. Register the matching styled artwork, masks, visible features and contours from the same four directions. Retain the original signed camera roles. Keep the construction plan unchanged.
2. Reopen the final export. With hair and beard hidden, capture it in `heads/Face/delivery`. Repeat the first command with that directory as candidate. Review the new captures and add the approved `bare_review_id` to their `face-notes.json`. Run `python scripts/bare_head.py heads/Face --asset model.glb` with the actual export.
3. Restore the style on that export. Capture paint and clay again and [verify the delivered face](#verify-the-delivered-face). Check the roots, uncovered eye and lip positions, skull volume and ear contacts. Where the style is invisible in a direction, such as the rear of a bald character with a short beard, reuse that drawing only for the unaffected angle and record the reason in the styled plan, for example `"unchanged_style_views": {"rear": "The beard is hidden behind the neck"}`. At least one matched angle must show the style change in both paint and clay.

For a naturally hairless character with no facial hair or other covering, use one unobstructed study. Set `"naturally_hairless": true` in the bare plan before starting. Keep the same ten revisions and export review. For final verification use the bare plan, `000` and `delivery` as the three positional arguments. No duplicate styled sheet is needed.

The checker compares saved evidence. Confirm visually that the construction study depicts the same character, the captures show the intended layers, and the export still resembles the drawing.

## Check Local Profile Curvature

Record a `curvature` finding for every head. Use the drawing and the best approved mesh in a fixed frame. Inspect both profiles, front, rear, turns between them and a view over the crown. Trace forehead to brow, temples to cheeks, crown to occiput, nape and the jaw underside in separate segments. Follow the equivalent anatomy for other species. Split at designed ridges, cavities and changes of direction. Isolate the skin around attachments and check assembled joins separately. Exclude hidden sections from art scores and identify inferred surfaces.

For each uninterrupted smooth arc, choose a sample interval and neighborhood that resolve the smallest visible defect. Measure the drawing and approved mesh before setting limits. Allow for pixel quantization. Check a second, wider neighborhood for broad ripples. Inspect flat facets in raking light. Where an edge should advance continuously, check how far it retreats from its previous extreme.

Add an `arc` object to the corresponding left, right or bottom profile in the face plan. This illustrative example assumes increasing outward projection.

```json
{"radius": 3, "trend": "rising", "max_retreat": 1, "max_dent": 1, "max_turn": 18}
```

`face_check.py` samples at one reference pixel per step. Radius counts samples on **each** side. Dent is the largest inward displacement from the chord, in reference pixels. Turn is the absolute angle between adjacent chords in degrees. Left edges use decreasing X as outward. Use `falling` for a receding edge. Use `either` and omit `max_retreat` for an arc with an intentional extremum. Review both paint and clay. Missing or clipped samples fail. Local failures block approval even if average error passes.

For subpixel checks use the isolated triangle surface in model units. From the Forge scripts directory, pass increasing Y stations and an outward XZ vector. Rotate the sampling frame for crown and transverse sections. Keep the same units and station locations for both exports.

```python
from profile_curvature import compare, envelope

old = envelope(old_vertices, old_faces, stations, direction)
new = envelope(new_vertices, new_faces, stations, direction)
report = compare(stations, old, new, limits)
```

Inspect the worst station and its neighbors in clay, paint and wireframe. A switch between overlapping surfaces can mimic a crease. Resolve sampling gaps and attachment cutouts before editing. Preserve intentional features, pin approved landmarks and joins, and add edge density only where the silhouette needs it. Rerun the same traces and cross sections on the saved base and delivered rig. Record the worst values, locations, evidence and disposition of exceptions. Check nearby angles in motion.

## Check Cross-Sectional Curvature

Two sculpts can share a front outline and still widen at different depths. When matching paired curved surfaces, check where each side begins to widen, where it reaches full width and how it rolls back. For temples, cut horizontally under the attachment, at the brow arch, above the outer eye and just above the ear. For cheeks, muzzles, limbs or armor, orient the cuts to the local anatomy. Use this check during fitting and repeat it after reduction and on the final export.

1. Register the reference views, accepted model and candidate at one scale. Keep the midline, local axes, cutting planes, depth stations and cameras fixed across revisions. Strip away hair, horns, ears, gear and hidden layers that obscure the surface being tested. Keep a separate copy with those parts visible to verify the joins.
2. Use at least three adjacent slices and sample both halves independently. Plot the two profiles for each revision at the same scale. Record width at each depth, maximum width, the depth of the maximum, forward width as a fraction of the maximum, and signed curvature. Compare neighboring slices for an abrupt step, a second crest, a flat stretch or a shift that begins too early. A matched outer span or mirrored error alone cannot establish likeness.
3. Set tolerances from comparable art, an approved sculpt or a declared design hypothesis. A frontal drawing only constrains the silhouette and visible landmarks. Mark inferred depth as an estimate and check it in both three-quarter views, profile and a slow turn in clay and paint. Distinguish a rim highlight from a change in surface shape. Preserve intentional asymmetry.
4. Where the front is full too soon, adjust the forward surface locally. Keep accepted outer widths, attachment boundaries and surrounding landmarks. Repeat the same point checks in every original view. Inspect and resolve new local regressions even when the mean improves.

Use `scripts/section_curvature.py` from the Forge root for paired outer surfaces. Export one isolated surface as a NumPy archive with `np.savez("skin.npz", vertices=points, faces=triangles)`. Supply an N × 3 array in a common length unit and zero-based M × 3 triangle indices. Center the transverse X axis on zero. Y selects slices and positive Z points forward. Choose a depth range that brackets the peak with uninterrupted skin on both sides. A missing segment or a boundary peak requires review. The tool measures the outer envelope, so inspect folds and layered or overhanging parts separately.

```sh
python scripts/section_curvature.py skin.npz --levels 10 15 20 --stations -8 -4 0 4 8 12 16
```

These coordinates illustrate the command. Record the actual levels and stations with the asset. For each side, `peak_depth` spans the first and last maximum, and `front_fraction` uses the last station. Interior `curvature` samples use signed inverse circumradius in inverse length units, positive for an outward bulge. Keep station spacing fixed since small intervals can resolve mesh noise. Supply `--peak-window MIN MAX`, `--front-limit FRACTION`, `--curvature-floor MIN` or `--symmetry-limit DISTANCE` only when justified. The last limit checks paired widths at every station. The command exits 1 for flagged measurements and 2 for invalid input. Without thresholds it is a diagnostic. Save the JSON, reference assumptions, profiles and residuals with the exact mesh revision.

## Check Painted Feature Symmetry

For every bilateral face, use an untilted orthographic front capture with a neutral gaze. Project the local mesh plane into the image. Keep that axis fixed for both revisions. A bright stroke can shift while the sculpt stays centered. Compare clay, unlit base color multiplied by vertex tint, and the normal viewer. Check both three-quarter turns and profiles. Exclude intentional gaze, unilateral scars and other documented design exceptions from mirror scoring. Record their reference and inspect them for drift.

Include a `painted_symmetry` section in the face plan. Supply `<front stem>-raw.png` beside each registered front render. The face checker includes the unlit captures in the review ID and flags candidate failures. Older plans without this section do not test painted alignment. For a focused check, save just the inner object in a JSON file and run `python -B scripts/painted_symmetry.py bands.json before-raw.png after-raw.png`.

```json
{
  "painted_symmetry": {
    "axis_px": 400,
    "search_px": 14,
    "bands": {
      "bridge": [260, 320, 0, 18, 1, 6],
      "pupils": [240, 261, 70, 116, 1, 12],
      "lip bow": [380, 397, 0, 30, 1, 8]
    }
  }
}
```

Each band gives top row, exclusive bottom row, inner and exclusive outer distances from the axis, maximum absolute offset in pixels, and maximum mean absolute channel difference at the fixed axis on a 0–255 scale. Coordinates start at the left image edge. Use a pixel edge or pixel center. Set limits from the approved design and capture resolution before testing. Keep the search window inside visible skin or the intended feature. The example coordinates apply only to the example framing.

Measure brows, iris centers and eye lights, bridge, nose tip, nostrils, philtrum, lip bow, lower lip, corners and paired markings separately where present. Use multiple bands for long or curved features. The lowest mirror error estimates local displacement in half-pixel steps. Positive values point toward image right. Inspect the residual at the original axis too. Flat, ambiguous, clipped or edge-of-search results need investigation. A centered score cannot establish likeness or prove a detail survived. Check feature contrast, landmark placement and reference identity before accepting a change.

If only paint drifts, correct the responsible material layer in local surface coordinates. Preserve approved expression, pores, line weight, geometry, attachments and skin weights. Rerun the same bands after export and review protected areas at native resolution.

## Check for Defects Hidden by Averages

- Pick a small, evenly colored control patch near each complicated blend. Keep it clear of deliberate marks and silhouette edges. Inspect its worst pixel in the exported paint and set a local `max_peak` from the drawing and nearby valid skin, fur or plating. A single dark speck can disappear in the mean. If it vanishes in clay, inspect vertex colors, UV seams and any mask that excluded painted details. Where a filter has no valid color samples, fill from nearby valid material before blending.
- Check the visible area of a luminous iris in the front and each matched profile as well as the center. With the front held fixed, an overly wide profile iris can mean the socket follows the slope of the temple. Check the cornea and lid angle together before changing brightness.
- Inspect the isolated head for pinholes in tight ear folds and at the ends of surface rings. Verify boundary edges and winding on parts intended to be closed. For a mirrored attachment, compare the whole cross section and the mounting contacts on both sides.
- When a new defect appears, add a local check alongside the frozen limits. Run it against the failed export and a clean control before relying on it. Preserve the original checks.

## Capture and Measure

Freeze a baseline export, camera height, registration, framing, resolution, masks, lighting, gaze and limits. Capture the front and each side at a shallow turn (about 25°), three-quarter (45°) and profile (90°). Add the rear for both the bare and styled plans. These eight cameras each need paint and clay. Label the subject's visible side. Add underside views and sweeps as needed. Inspect every view at native resolution and check the result at play distance.

For the standard inspection, supply the [anatomy camera roles](tools.md#prepare-the-study) and complete every `face/` entry. For the close-up measurements run `scripts/face_check.py` on registered captures. The checker accepts any renderer that supplies RGBA PNGs. Use the suite's NumPy and Pillow requirements.

1. Copy [example-face.json](../assets/example-face.json) outside the skill. Set `model` to a path in each export folder. Each `cameras` value is a relative stem for `<stem>.png` and `<stem>-clay.png`. Extra camera pairs can cover attachments. Save the same filenames in each folder. The example uses one 1024 × 256 transparent strip in front, right profile, right three-quarter and rear order. Replace the sample coordinates, features and limits with measurements from the actual art. For the styled copy, replace the source and the stage and add the verified ID.
2. In `views`, include only the cameras with matching artwork. Resolve `source` from the plan's folder. All boxes use `[x, y, width, height]` from the sheet's top left. The optional `frame` places the full capture on the reference sheet in pixels, including fractional margins. It defaults to the whole sheet. Use the same registration for both exports.
3. Bound each visible feature with an integer `box` and optional `polygon` of absolute pixel pairs. Exclude openings and background. Score each eye and brow separately, nose, lips, chin, markings and other defining regions. Include a wider control. Record features that cannot be separated. The example illustrates the format, not universal limits.
4. Set each region's `max_mean` and `max_increase` in mean absolute RGB levels (0–255). Set limits from drawing uncertainty and the smallest visible defect, before revising. Optional `max_peak` guards local outliers. Shared coverage defaults to 100% and `max_lost` to zero. Document any lower `min_coverage` fraction or allowed loss along an edge. The report separates common locations, all visible samples, additions and losses. A blank region cannot pass. Optional `light` counts pixels at or above all three channel minima and limits the count difference from the drawing. Check their locations visually.
5. In `profiles`, trace a visible outer edge with `[x, y]` points at increasing rows. Choose `left` or `right` for the image edge. Use the boundary just outside the last filled pixel on the right. Give the nose, lips and chin separate traces. Here limits are in sheet pixels. Keep the edge free of hair and props in the capture. A missing or clipped scanline fails.
6. For an exposed jaw underside, add `profiles.jawline` with `"edge": "bottom"` as in the [example plan](../assets/example-face.json). Trace the boundary just below the last filled pixel in **increasing x** order. If shoulders appear below, set `stop_y` to a fixed sheet row in the clear gap above them. The checker scans each column down to that exclusive limit and reports paint and clay separately. Set `max_peak` as well as `max_mean` and `max_increase` so a single notch can fail. Keep this trace only on views with visible, independently drawn edges.
7. For a `landmarks` entry, give reference `xy` and `max_px`. Store measured or projected capture pixel centers for each export in `landmarks.json`, for example `{"front":{"lip_center":[128,165]}}`. Pixel indices start at zero. Never copy expected points into a measured file. Keep the measurement method with the plan.

```sh
python scripts/face_check.py portrait.json baseline candidate
python scripts/face_check.py portrait.json baseline candidate --verify candidate/face-notes.json
```

The first command writes `candidate/face-report.json`. Read the counts, means, p95, peaks, worst positions, landmark offsets, coverage and flags. Compare prior and best earlier captures, including the worst individual feature. Keep the unchanged baseline. On a first study, use the initial export in both positions to measure absolute errors and retain a separate copy before editing.

## Repair and Verify

For the initial `head_base` finding, compare the bare captures directly to the hair-free 2D drawings. At styled delivery, cite both bare and styled captures. Describe the ear roots and the jaw-to-neck transition in clay and paint. Include a rear view, the worst turn and anything still obscured.

Review all nine prompts in `checks`. Write `face-notes.json` with the report's `review_id` and a `checks` object keyed by every prompt ID. Each value needs a `decision` and a distinct, specific `observed` finding. Record evidence and a `resolution` for conflicts or inferred surfaces. Use `fix` for visible defects, `blocked` for missing evidence and `pass` only after visual inspection. For example, a structure finding can read `{"decision":"pass","observed":"Both clay profiles show the chin behind the lower lip. The tip falls within one reference pixel."}` when those measurements hold.

Correct each failed feature in the source, recapture the same views from the saved export and rerun the checks automatically. Preserve each failed report and the next correction. Test a nearby unaffected area and both sides for regressions. Repeat until visual and numeric checks pass or a specific missing reference or tool prevents progress. Never relax a limit to clear a revision. The verification command checks the current plan, model, art, captures and findings. A hash binds evidence but cannot prove the camera orientation or judge identity. Show a matched before-and-after sheet in paint and clay. Keep rigging on hold for an unresolved visible likeness defect.

## Check Every Matched Silhouette

Require **at least 98% silhouette IoU for the bare head**, including the hair-off delivery, **over 97% for the styled face** and **over 95% for each hand, foot and [tail](tails.md)**. Apply the limits independently to every matched angle, side, pose and delivered variant in paint and clay. Divide the foreground pixels shared with the drawing by those present in either image. Use the integer counts before rounding. Exactly 98% passes the bare head check. Exactly 97% for the styled face or 95% for a limb fails. Report every result, the weakest angle and any regressions. Judge features, surface, identity and movement separately.

1. Register every available matching angle in `views`. Record each remaining camera and its specific reason in the plan's `visual_only` map. Inspect those rotations, mark them unscored and request missing art for an angle that needs a numerical claim. Never omit a difficult match or count an inferred angle as passing.
2. Isolate the complete outline, including horns, claws and gaps between digits. Use transparent art or add `"silhouette": {"mask": "masks/profile.png"}` to the matched view. Use a white foreground on black in a grayscale PNG at the rounded frame width and height, relative to the plan. Supply a mask for opaque or padded art. Check the mask over the drawing for missed tips, shadows or painted seams mistaken for holes. Foreground starts at alpha or gray level 128.
3. If the sheet cuts off the adjoining limb, record fixed frame-relative `bounds` as an integer rectangle and a `reason` inside `silhouette`. The same rectangle applies to reference, baseline and all candidates. Keep the full visible subject and surrounding negative space. Never crop away a discrepancy. The two head plans require the entire head and neck without `bounds`.
4. Freeze the masks, poses, camera registration and baseline before correcting the mesh. A proven registration error requires a documented new series. Preserve the old measurements, derive the correction from the source landmarks and recapture the original export with the revised registration. Never fit a camera or mask to a candidate.
5. Run `face_check.py` and `face_passes.py` again on the actual exported geometry. A failing view blocks approval even if every other view is perfect. Keep revising the surface or rig and retest all angles until they clear the threshold and every local and visual check passes.

## Decide When to Stop

Use feature limits for each character. The number of attempts provides no evidence of likeness. Freeze the baseline and acceptance limits before the first correction. Use reference resolution and the smallest meaningful discrepancy to set them. Keep each eye, lid, brow, muzzle or nose, mouth, chin and identifying mark separate. Include positional limits for visible landmarks, contour and coverage checks, and local color limits. Never average away one failed feature or claim a single percentage of likeness.

1. Start with the most consequential visible defect. Save a distinct export, the change made and the matching captures in each pass folder. Recheck every registered feature from every supported angle against the original baseline. Inspect neighboring areas and both sides for regressions. Keep rejected attempts.
2. Repair each failing feature. When all numerical limits pass, inspect the actual painted and clay portraits for expression, structure and identity. Record the visual findings in that pass folder. A visible defect still needs correction. A missing observation still needs review.
3. Compare successive attempts with the command below. After two consecutive corrections without fewer open failures, check registration, occlusion, lighting and conflicting drawings. Change the method or obtain the missing view. A plateau cannot waive a failure. If genuinely blocked, document the unresolved feature and keep the last verified model.
4. Stop once every required view clears its limits, visual findings are resolved and the delivered file verifies. If further refinement is requested, preserve the approved model and compare the alternatives directly. Choose the strongest visually verified result and disclose remaining differences. A newer file can be worse.

Run the comparison in chronological order after creating each report with `face_check.py`. Include rejected attempts. The tool remeasures the saved files and rejects stale reports or identical evidence. It lists verified candidates and returns a nonzero status while the latest attempt needs work. It cannot judge visual identity or approve a delivery. Finish with [Verify the Delivered Face](#verify-the-delivered-face) on the selected export.

```sh
python scripts/face_passes.py portrait.json baseline pass1 pass2 candidate
```

## Verify the Delivered Face

Before calling a base ready for clothing, verify every visible face on the actual file. This step applies to static and animated work in every renderer. Keep the original model, artwork, camera settings, registrations and tolerances fixed. Never change thresholds to pass a candidate. Recapture both models if the test itself needs correction and preserve the earlier report.

```sh
python scripts/face_check.py portrait.json baseline candidate --verify candidate/face-notes.json --asset character.glb --bare-head heads/Face
```

Replace the example filename with the file the user will open. The command recomputes the report and compares the file's SHA-256 with the measured candidate. Record the review ID and show matching artwork, earlier and current head crops, including clay. Report each eye, brow, muzzle or nose, lip seam and chin separately. Inspect both shallow turns for painted duplicates and floating details. Check registration and iris coverage even when the full silhouette improves. A hash cannot establish visual likeness. If the review is missing or fails, label the output as a study and resolve it before clothing or rigging.

A command with `--verify` alone checks a single set of observations. For a requested diagnostic on an existing model, use `--focused "Inspect eyelid contact"` in place of `--bare-head` with the asset. Neither grants full approval for hair, clothing or rigging.

For the Godot review, put a `portrait_reviews` map in the study alongside `anatomy`. Use exactly the same face names. Resolve paths from the final capture folder. Store each candidate's verified observations in its own `face-notes.json`.

```json
{
  "portrait_reviews": {
    "Face": {
      "bare_head": "heads/Face",
      "plan": "../portrait.json",
      "baseline": "../portraits/baseline",
      "candidate": "../portraits/current"
    }
  }
}
```

The final review repeats each check against the saved asset before writing the viewer. A preview can still be inspected during construction. For another renderer, run the file verification command directly on the exported model.

When the face must remain unchanged, follow [Keep the Face Fixed](hair-contact.md#keep-the-face-fixed). Compare the protected base data and repeat matching bare and styled captures on each export. Keep a true baseline, including any missing patches. Report newly visible skin against the reference directly. A wider shot that includes edited curls can legitimately change even when the head detail stays identical.

## Preserve Likeness Through Motion

Keep the approved neutral export. Compare a skinned copy at rest before adding expression. Check both eyes at focus, left, right, up and down. Exercise each supported blink through partial closure, contact, reopening and return to neutral. Test the jaw, lips and brows separately and together. Inspect between keys for iris drift, lid gaps, lip crossings, sliding marks, detached teeth, stretching and collisions with hair or headgear. Check fixed joint lengths and each attachment in head space. Reopen the delivered rig, repeat at motion extremes and compare the recovered neutral face to the approved portrait. Report unavailable controls as untested. A static pass establishes no motion result.
