# Skin Inspection

## Shadow-Free Review

Keep shadows off from the first sketch through the live rig. Check the actual light, renderer and mesh settings. Disable shadow maps, casting, receiving, contact and floor shadows, ambient occlusion and any screen-space darkening. Use broad, even light for clay. Keep painted skin stable under motion. If changing normals, reflections or effects still create traveling bands, inspect the skin with a constant diffuse response that preserves its texture and vertex colors.

1. Render the same camera, scale, pose and lighting on both revisions. Keep the approved 2D art first. Preserve historical evidence and label any earlier lighting shown for diagnosis.
2. Pause at matched phases in each gait. Orbit the paused model, then fix the camera and play a full cycle. Watch the forehead, horn roots, ears, throat, shoulders, hands, limb crossings and layer edges. Check new poses with attachments switched on and off.
3. Compare suspicious areas to unlit color, clay and part masks. A mark in the unlit pass belongs to pigment, texture projection or vertex color. Check it against the art before changing it. A moving band confined to paint calls for a lighting or material fix. An edge in clay or the mask calls for a geometry check.
4. Reject any projected shadow or traveling patch. Repeat on the exported rig, turntable, detail captures and hosted viewer. Record the settings and worst frame. Keep dramatic lighting in a separate presentation only when requested.

## Automatic Review

Fit, capture and review the model as usual. The Godot capture detects skin by node, mesh or material name. For other names, put a regular expression in the study, for example `"skin": {"pattern": "(?i)(hide|palm|scales)"}`. It selects the surfaces to inspect. Review the white mask in each sheet. Include every visible skin surface, even when the character has one material for several parts. For a character with no exposed skin, document why with `"skin": {"absent": "The sealed mechanical shell has no biological surfaces."}`. Inspect removable pieces separately on the base.

The capture saves a complete 15° turn and eight raised or lowered views. `review.py` scans the paint, unlit color, clay and mask in `skin/`, records `skin-results.json` and adds mandatory sheets to the inspection plan. For each sheet, document the observed areas and how you resolved potential defects. Check full-size frames, including any areas missed by the peaks. A missing pass, changed image, stale export or unresolved finding blocks verification. The gallery checks the evidence again when reopening the review.

## Color Transitions Across Joins

At fixed exposure, trace unlit RGB along the center and two flanking paths through adjacent regions. For example, follow the scalp through the nape to the upper back and across both shoulders. Extend each path beyond the seam and beyond the ends of any markings. Compare the same paths in the art, previous export and candidate. Look for a step, a sudden shift in hue or a bright or dark band where the reference changes gradually. Check other joins such as wrists, ankles and tail roots the same way.

The automatic `transition` signal compares each smoothed RGB sample to the midpoint of samples on opposite sides along both image axes at two distances. It flags deviations of at least 10 levels in any channel on a 0 to 255 scale. It skips strips that cross a mask boundary. A gradual linear change cancels. An abrupt change in slope can register even when colors agree exactly at the weld.

Inspect beyond the strongest peaks. Check raw color against clay and paint to distinguish pigment changes from geometry or lighting. Protect deliberate patterns and inspect the adjacent skin separately. Record the same regions before and after. Blend only the affected base pigment, preserve natural form and verify the rear, side and oblique views during rotation and movement.

## Other Renderers

For a custom renderer or a rigged web copy, render the same four PNGs against transparency. Mark visible skin white on black. Use a separate optional white-on-black `protect` mask for intentional patterns that you also inspect visually. Keep the same camera and pose across passes. Frame each study tightly enough to show skin at every angle. Make separate studies for the body, the uncovered head and other close-ups. Custom shaders must supply actual unlit output.

Run `python scripts/skin_check.py captures --asset character.glb`. Repeat with `--verify` to check for changes after the review. Store the following fields in `captures/plan.json`. Replace the placeholders and include each yaw from 0° to 345° every 15° at pitch 0°, then 0°, 90°, 180° and 270° at both −35° and +35°. Add any intermediate angles. All file digests are SHA-256 of the exact bytes.

```json
{
  "asset_sha": "<export digest>",
  "frames": [
    {
      "yaw": 0, "pitch": 0,
      "paint": ["front.png", "<digest>"],
      "raw": ["front-unlit.png", "<digest>"],
      "clay": ["front-clay.png", "<digest>"],
      "mask": ["front-skin.png", "<digest>"]
    }
  ]
}
```

## Interpret the Measurements

At each angle, compare narrow and broad neighborhoods inside the mask. The scan excludes a two-pixel boundary and normalizes the blur over visible samples. It reports the 95th percentile, affected pixel count and up to four separated peaks per signal. Each peak lists x, y from the top left and local contrast in 8-bit levels. Review dark unlit values (`color`), color shifts (`cast`), form or normal changes (`clay`) and additional darkening under light (`light`). The review thresholds of 12, 10, 14 and 12 levels are starting points. Fine seams, broad gradients and contact shadows need direct visual comparison too.

Compare both sides of material boundaries in close-up. Measure the median brightness step across the join on matched samples, then compare the same step in clay. For a broad patch, compare the 90th minus 10th percentile of brightness inside a fixed box before and after repair, with clean neighboring skin as a control. Preserve real local variation. Compare against the drawing and intentional markings before deciding to edit.

A successful scan verifies evidence and produces review candidates. Only inspection can distinguish a copied shadow from a birthmark. Record all decisions and repeat the [surface check](quality.md#separate-skin-color-from-shape) after editing.
