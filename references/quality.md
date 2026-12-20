# Release Inspection

Run this pass on every revision, including a material-only edit. Keep reports private. Finish the existing [inspection](inspection.md) and reference measurements as well.

## Capture the Export

The sweep saves painted and clay hand close-ups at the sides and in front of the chest. Check that every digit is in frame. Add dedicated [palm, back and edge views](hands.md#review-each-hand-on-export) for each hand. The preset crops can miss a raised hand or a long reach.

Walk and Run include still-air front hem close-ups four times per step. Walk also captures the waist, boots and side drape. Supply normalized footfall times in `motion.contacts.Walk` and `motion.contacts.Run` from 0 through 1 for uneven or repeated strides. The fallback assumes two equal steps. Check framing on each rig. Recapture both versions with the same sweep script before comparing images.

For animated galleries use the staged dist directory with catalog.json. Install the runtime dependencies with `npm ci` in assets/viewer/runtime. Install Playwright separately and set PLAYWRIGHT_PATH to its absolute module directory if needed. Install Chromium with Playwright or set CHROME_CHANNEL to chrome. Use Python with Pillow and NumPy.

```sh
node scripts/sweep.cjs /path/to/dist /work/before model-id
python scripts/sweep.py /work/before/model-id --symmetry before.npz
# After the repair and export
node scripts/sweep.cjs /path/to/revised/dist /work/after model-id
python scripts/sweep.py /work/after/model-id --previous /work/before/model-id --symmetry after.npz
```

Supply additional model IDs on the same capture command. Use a fresh output folder. The local renderer uses the viewer stage, a 640-pixel square canvas and the gallery's camera scale. For static assets and other runtimes, use their native capture tools with the same applicable views. Check the actual release player separately, including any prerendered Spin.

## Check Paired Anatomy and Gear

Inventory left and right pairs before export. Record the authoritative side and any intentional differences. A staggered stance, bent knee or camera angle can hide a mismatch. Preserve the inside and outside of each foot, the big toe and the thumb when changing handedness.

1. Anchor each part to its own joint. Remove the pose using the ankle and toe direction for the shoe and the ankle and knee for the shaft. Keep the same physical units. Never rescale either half or center it on its bounding box. Check joint spacing and socket offsets separately.
2. Mirror the approved geometry, normals, material boundaries, seams and hardware. Reverse triangle winding and correct tangent handedness. Remap skin weights to the opposite joints and fit adjoining layers independently.
3. Sample the exported parts with `scripts/symmetry.py`. Store the shoe and shaft as separate pairs. For disconnected pieces use equal and opposite lateral offsets and reverse the second sample order. Check heel height, sole thickness, toe profile, cuff width, strap slope and buckle position. Report the worst local offset and mismatched labels per pair. A stable ankle cross section alone cannot establish a matching boot.
4. Compare opposite feet at equivalent heel strike, stance, toe-off and recovery from both sides. Confirm sole contact, toe clearance, cuff overlap and cloth clearance after rebaking. Preserve a deliberate limp or unequal load. Document any unsampled features.

## Verify Surface Symmetry

Identify each physical center plane before looking at apparent widths. Remove the pose and camera turn. Trace one half and wrap its reflection onto the actual surface. Test the finished composite, including underlying paint, embossed channels, border thickness, attachments and spacing between ribs. Compare a square view and two opposing oblique views with occluding gear removed. Preserve intentional heraldry, wear and handed equipment. Record each exemption and its evidence.

Use a project adapter to export a NumPy archive from the saved mesh. Include scalar string `sha256` of the GLB and a string vector `parts` naming every checked region. For each name P supply these arrays.

- `P_xyz` holds rows of corresponding surface points in the part's local coordinates, shaped rows × columns × 3. Local X is perpendicular to the mirror plane at zero. Pair the first and last columns inward, including the center column when present. Include edge and relief landmarks. Never recenter individual rows to hide drift.
- `P_tol` is a scalar geometric tolerance in those units. Set it before testing from export precision and the smallest meaningful feature.
- `P_labels` is a dense integer grid of final material or ornament classes in the same orientation. Sample equal physical positions on both halves. Exclude lighting. Inspect classification against the artwork so a blank mask cannot pass for missing detail. Test each layer separately where needed.

### Check Layer Fit On Both Sides

Test each fitted pair against the surrounding surfaces on the exported mesh. Count unwanted triangle crossings separately for each side. Check that fasteners still touch their supports. Distinguish intended overlaps from exposed intersections. After resizing a shell, inspect the lining and trim from the original camera angle and the opposite side. Repeat at maximum joint flexion and extension.

Include optional `contacts` in the NPZ as a list of unique test names. For each name, save `<name>_failures` as a nonnegative integer count. Any positive count fails the check. Use separate names for rest and motion. An empty contact report means fit is unverified.

Run `python scripts/symmetry.py samples.npz` for a quick check. The sweep also checks the model hash and writes symmetry.json. Any mismatched label or excessive position error fails. If data is missing, use `--symmetry-gap "reason"` to generate the other sheets with an explicit failed status. For a fully asymmetric design document why the test does not apply. Never treat a skipped check as proof of symmetry.

## Review Every Sheet

- Check the full turn at 15° intervals, four high and four low views at 35°, neutral lights and untextured clay. Compare the same angle across finishes. If a mark disappears in clay, check projected occluders, baked shadows, UV seams, color changes and missing trim. If it persists, check geometry, normals and intersections.
- Review the 4× detail bands and each hand. Reframe missed areas and inspect suspect regions at 8× in the player. Match reference crops to each visible component. For a figure include headwear, eyes, shoulders, elbows, hands, chest, belt, cloth layers, knees, boots, weapons, shield and cape. Include backs, soles and hidden returns. Record missing reference angles as inferred.
- Check size, placement and orientation in local coordinates across the symmetry plane. Trace each fastener, socket and strap to both supporting surfaces. Check seating, contact and believable load paths. Review equipped and disarmed views where supported.
- Review each available Walk, Run, left and right Limp and Jump sheet through contact, flight, landing and the loop seam. Inspect the sequence in motion. Run project intersection and stretch tests across frames. Check neighboring poses around each failure, especially elbows, belt, skirts and hems. Record any unavailable checks and why.

## Check the Joint Under the Surface

Require [more than 90% silhouette IoU](faces.md#check-every-matched-silhouette) in every matched angle for each face, hand and foot, in paint and clay. Continue correcting and retesting until each view and the separate local checks pass. Reopen each delivered variant before approving it.

Verify the [hand exercise](hands.md#prove-articulation) independently of the grip held during a gait. Check [all textiles](cloth.md#measure-bending-and-hem-shape) on the evaluated export. Confirm which panels were measured and which were checked visually. Frozen free hems, rigid fingers on an articulated hand and missing evidence block approval. A reduced rig needs equivalent proof from its visible surface.

Require separate [fixed-length and socket checks](rigging.md#verify-fixed-lengths) on the evaluated rig. Any stretch or compression beyond numerical precision blocks release, even if the feet stay planted.

For moving assemblies use [Rigging and Joint Checks](rigging.md). Identify a few points on each rigid surface in the saved asset, including its edges. Inspect their movement relative to the intended parent. Diagnose errors in the neutral pose separately from drift during motion. View the character undressed, fully equipped and with one layer at a time restored. Capture the first visible failure before changing weights or shrinking adjacent parts.

## Correct and Retest

Compare against the last accepted export from identical cameras. changes.json records grayscale RMSE per frame and zero-based [row, column] locations in 40-pixel tiles. Inspect every flag at native size. A mean drop above 22 gray levels or a loss of over 35% of strong local edge contrast suggests a shadow or erased ornament. These are prompts for review. An empty list cannot certify quality.

Keep a private record for each part with reference, frame IDs, observation, severity, cause, repair and retest evidence. Treat broken anatomy, penetration and detached equipment as blockers. Treat lost reference detail and visible material seams as major defects. Record minor deviations too. Preserve adjacent decoration when removing a defect. Fix the source, rebuild, recapture affected views and rerun the full regression set before release. Repeat until the evidence clears the findings or document the specific limitation and leave failed work unverified. Never publish an unresolved blocker as approved.

When a user spots a missed defect, reproduce it on the previous export. Add a general check and a passing control when the cause can recur. Keep project-specific coordinates and fixtures outside this shared skill.

## Verify Each Hand and Foot

Use the [same measurement and visual review as the face](hands.md#verify-hands-and-feet-like-faces) before rigging and on each delivered model. Include the neutral and posed views, the previously failing region and the nearest good control. Reject an incomplete, stale or failed report for either side. Preserve the previous verified export.
