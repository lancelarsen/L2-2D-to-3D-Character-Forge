# Release Inspection

Run this pass on every revision, including a material-only edit. Keep reports private. Finish the existing [inspection](inspection.md) and reference measurements as well.

## Capture the Export

For animated galleries use the staged dist directory with catalog.json. Install the runtime dependencies with `npm ci` in assets/viewer/runtime. Install Playwright separately and set PLAYWRIGHT_PATH to its absolute module directory if needed. Install Chromium with Playwright or set CHROME_CHANNEL to chrome. Use Python with Pillow and NumPy.

```sh
node scripts/sweep.cjs /path/to/dist /work/before model-id
python scripts/sweep.py /work/before/model-id
# After the repair and export
node scripts/sweep.cjs /path/to/revised/dist /work/after model-id
python scripts/sweep.py /work/after/model-id --previous /work/before/model-id
```

Supply additional model IDs on the same capture command. Use a fresh output folder. The local renderer uses the viewer stage, a 640-pixel square canvas and the gallery's camera scale. For static assets and other runtimes, use their native capture tools with the same applicable views. Check the actual release player separately, including any prerendered Spin.

## Review Every Sheet

- Check the full turn at 15° intervals, four high and four low views at 35°, neutral lights and untextured clay. Compare the same angle across finishes. If a mark disappears in clay, check projected occluders, baked shadows, UV seams, color changes and missing trim. If it persists, check geometry, normals and intersections.
- Review the 4× detail bands and each hand. Reframe missed areas and inspect suspect regions at 8× in the player. Match reference crops to each visible component. For a figure include headwear, eyes, shoulders, elbows, hands, chest, belt, cloth layers, knees, boots, weapons, shield and cape. Include backs, soles and hidden returns. Record missing reference angles as inferred.
- Check size, placement and orientation in local coordinates across the symmetry plane. Trace each fastener, socket and strap to both supporting surfaces. Check seating, contact and believable load paths. Review equipped and disarmed views where supported.
- Review each available Walk, Run, left and right Limp and Jump sheet through contact, flight, landing and the loop seam. Inspect the sequence in motion. Run project intersection and stretch tests across frames. Check neighboring poses around each failure, especially elbows, belt, skirts and hems. Record any unavailable checks and why.

## Correct and Retest

Compare against the last accepted export from identical cameras. changes.json records grayscale RMSE per frame and zero-based [row, column] locations in 40-pixel tiles. Inspect every flag at native size. A mean drop above 22 gray levels or a loss of over 35% of strong local edge contrast suggests a shadow or erased ornament. These are prompts for review. An empty list cannot certify quality.

Keep a private record for each part with reference, frame IDs, observation, severity, cause, repair and retest evidence. Treat broken anatomy, penetration and detached equipment as blockers. Treat lost reference detail and visible material seams as major defects. Record minor deviations too. Preserve adjacent decoration when removing a defect. Fix the source, rebuild, recapture affected views and rerun the full regression set before release. Repeat until the evidence clears the findings or document the specific limitation and leave failed work unverified. Never publish an unresolved blocker as approved.

When a user spots a missed defect, reproduce it on the previous export. Add a general check and a passing control when the cause can recur. Keep project-specific coordinates and fixtures outside this shared skill.
