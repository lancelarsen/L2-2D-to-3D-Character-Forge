# Local Fitting and Review

Use these scripts to locate details in 3D, inspect the actual sculpt and compare the baked model. The agent selects landmarks and authors the sculpt. The helpers do not invent surfaces or require a service. Use Python 3 with NumPy and Pillow, and the project's graphical Godot 4 executable for rendering. For another toolchain use its equivalent cameras and comparisons.

## Prepare the Study

Copy [the example study](../assets/example-study.json) beside a three-panel `sheet.png` and edit it for the asset. It assumes three 512 by 1024 panels, front, profile and back in that order. Set the Godot asset path and replace the example landmarks and camera settings with measurements of the actual subject.

The example below shows two 512 by 1024 panels in a horizontal sheet. A feature appears 36 pixels right of center in the front view and 24 pixels left of center in profile. With these cameras the 3D point is about (0.036, 0.112, 0.024) meters.

```json
{
  "title": "Clasp Study",
  "asset": "res://art/figure.res",
  "render_scale": 2,
  "defaults": {"height": 1.024, "up": [0, 1, 0]},
  "views": [
    {"id": "Front", "source": "sheet.png", "box": [0, 0, 512, 1024],
     "direction": [0, 0, 1],
     "details": [{"name": "Clasp", "box": [250, 360, 80, 80],
                  "inspect": "Check the stone, bezel and both attachment loops."}]},
    {"id": "Profile", "source": "sheet.png", "box": [512, 0, 512, 1024],
     "direction": [1, 0, 0]},
    {"id": "Oblique", "size": [800, 1024], "direction": [1, 0.25, 1]}
  ],
  "points": {
    "Clasp": {"pixels": {"Front": [292, 400], "Profile": [232, 400]}, "tolerance_px": 2}
  }
}
```

- Source paths are relative to the study or absolute. Use an upright PNG, JPEG or WebP. A view's `box` is [left, top, width, height] in the full image. Omit it for a separate image. Regions and points use pixels within that crop from the top left, X right, Y down, regardless of render scale. An extra inspection angle takes `size` instead of a source.
- Each camera looks at `pivot` (default origin). `direction` points **from pivot toward camera**. Use the project's coordinates in meters. `up` defaults to +Y. Orthographic `height` is the world span of the whole crop vertically, including margins. Compute it from a known length parallel to the image plane times crop height divided by the length in pixels. Use different pivots for framing offsets, never to hide a local mismatch.
- For perspective, replace `height` with vertical `fov` in degrees and positive `distance` in meters. Use calibrated or estimated camera settings and record which. The scripts assume a centered pinhole camera without lens distortion. `near` and `far` may override clipping planes. `defaults` supplies common fields. Use simple letters, digits, underscores and hyphens for IDs, starting with a letter.
- Give each point its clearly visible observations, a justified `tolerance_px` and optional relative `weights` keyed by view ID. Omit hidden observations. An optional `model_xyz` projects a known model anchor into the same cameras. Its errors appear separately in the JSON. Update those coordinates when the model changes.
- Attach each additional detail drawing to the appropriate camera using its `studies` list. Each entry takes a unique `name`, a `source`, an `inspect` instruction and optional `source_box` and `view_box` rectangles. The first crops the separate drawing. The second crops that camera's view in unscaled pixels. Omit a box for the whole image. Each study gets its own artwork, paint and clay sheet. Different poses are compared visually without stretching either image to match. Use a dedicated camera if a feature is hidden, as in a close-up of the palm or knuckles.

For a character, add a top-level `anatomy` object. Map each face to seven distinct close-up cameras as shown below. Use the subject's own left and right. Register only angles with matching art. For each hand, map `palm`, `back` and `edge` to inspection IDs from three distinct cameras. Include a detail or study from at least two cameras. For each foot, map `front`, `rear`, `outer`, `inner`, `above`, `sole` and `three_quarter` to seven separate detail or study cameras. Add further IDs for contacts or alternate angles. Replace the sample IDs with actual views from your study.

```json
{
  "anatomy": {
    "Face": {
      "front": "detail/Front/Portrait",
      "left_turn": "detail/Left25/Portrait",
      "right_turn": "detail/Right25/Portrait",
      "left_three_quarter": "detail/Left45/Portrait",
      "right_three_quarter": "detail/Right45/Portrait",
      "left_profile": "detail/Left90/Portrait",
      "right_profile": "detail/Right90/Portrait"
    },
    "Left Hand": {
      "palm": "detail/LeftPalm/Pads",
      "back": "study/LeftBack/Nails",
      "edge": "view/LeftEdge"
    },
    "Right Hand": {
      "palm": "detail/RightPalm/Web",
      "back": "detail/RightBack/Knuckles",
      "edge": "view/RightEdge",
      "contact": "detail/Front/Grip"
    }
  }
}
```

The inspection plan creates nine findings per face, including the bare head with hair removed and restored, and five each per hand and foot. Use named camera roles where possible. Legacy lists named `Left Hand`, `Right Hand`, `Left Foot` and `Right Foot` also require the matching reviews. Keep one entry per side. Use `"anatomy": {}` only for objects without these features.

Add [portrait reviews](faces.md#verify-the-delivered-face) for faces and [hand and foot reviews](hands.md#verify-hands-and-feet-like-faces) for each limb. For each face, include `bare_head` pointing to its verified history. The paired face plans add `rear` to the seven inspection cameras. Give both plans the same `subject` and put the current `bare_review_id` in the styled plan and the hair-off delivery notes. The main study can use three hand cameras as shown above. Its linked measurement plan always requires all seven. For each entry in `limb_reviews`, use the exact name from `anatomy`. Paths resolve from the study directory. The following example shows two entries. Include every declared side in a real study.

```json
{
  "limb_reviews": {
    "Left Hand": {"plan": "lh.json", "baseline": "base/lh", "candidate": "final/lh"},
    "Right Foot": {"plan": "rf.json", "baseline": "base/rf", "candidate": "final/rf"}
  }
}
```

Final verification reopens every report, checks its visual findings and compares the saved model digest with the delivery file. Repeat the [hand exercise](hands.md#prove-articulation) and [fabric test](cloth.md#measure-bending-and-hem-shape) for motion.

## Measure Every Snapshot

For anatomical close-ups, use [the per-angle silhouette check](faces.md#check-every-matched-silhouette). Include every matched camera in `views` and document the others in `visual_only`. Each paint and clay silhouette must exceed 97% IoU for a face or 95% for a hand or foot. The checker saves the mask hash for external masks, both pixel counts, baseline and candidate ratios and the minimum across the candidate's matched views. A lower local tolerance cannot waive this check.

Keep the previous capture, preview and final in three sibling folders under one revision. Set an explicit world-space Spin pivot so a geometry change cannot shift the rotation axis. Freeze the camera rig, artwork, output scale and measurement rules before evaluating either version. If a new view is needed, render it on the preserved older asset too.

- On a revision, capture the last saved model to `baseline` **before editing**. For a new model, add `--draft res://path/to/sculpt.gd` to the baseline command once the first working sculpt exists. The folder named `baseline` preserves all 180 angles even for that first draft. Use a new parent folder for each revision. Capture never overwrites this baseline.
- Preview, final and verification automatically use the sibling `baseline`. To reuse a frozen capture elsewhere, pass the same `--baseline PATH` on each command. The tool checks registration and file hashes. Without a prior capture it reports current errors only. Restore the original or label missing evidence if the older asset cannot be recovered.
- [Scoring](../scripts/scores.py) first uses a specified `edge` scan. It measures absolute gaps across the same rows or columns in all images, reports excluded lines and retains the full independent coverage and tolerance check. For other regions it takes up to 512 fixed points along the artwork silhouette. For each point it finds the nearest rendered contour in the same coordinates, dividing out the supersampling scale. With a calibrated opaque backdrop, enclosed dark patches are excluded from the outer contour. Inspect actual openings, extra geometry and the original mask separately. A one-way distance can miss added shapes.
- Set `"metric": "detail"` on an internal region such as a face or emblem. The tool also falls back to detail edges when there is too little silhouette. These are distances between local contrast peaks at source scale. Lighting, paint and texture can move the peaks. Check named landmarks, visibility and clay before changing geometry.
- A separate study in a different pose cannot serve as an aligned reference. Scores use the corresponding registered main camera crop. Extra cameras and Spin use displacement of earlier edges in view or frame pixels. Spin uses up to 192 earlier edge points at each matching angle, converted using the fixed pivot and orthographic scale. Missing angles stay unscored. None of these displacements proves accuracy.

## Build a Hair Lock

Use [Character Hair](../skills/l2-character-hair/SKILL.md) to plan the layers. For solid sculpted locks, run this example from the suite root with NumPy and trimesh installed. It makes one curved lock in arbitrary local units. Replace the guide with the subject's own measurements.

```python
from scripts.hair_lock import sweep_lock

guide = [
    (0.00,  0.00, 0.00, 0.07),
    (0.10, -0.38, 0.06, 0.16),
    (-0.08, -0.82, 0.10, 0.14),
    (0.11, -1.20, 0.06, 0.10),
    (0.07, -1.43, 0.13, 0.06),
    (-0.10, -1.53, 0.15, 0.025),
    (-0.18, -1.46, 0.15, 0.006),
]
mesh = sweep_lock(guide, front=(0, 0, 1), depth=0.62, twist=0.5, phase=0.8)
mesh.export("curl.glb", include_normals=True)
```

Each point gives local X, Y, Z and positive half-width. Start inside the supporting form. Aim `front` away from the scalp, clear of the first tangent. The depth ratio flattens the section. Twist rotates the section along the curve in radians. The ridge amplitude and phase vary the shallow grooves. Use `ridge=0` for a smooth section. End with a small positive width so the cap has area.

Keep the guides in the editable source. Vary the bends, crossings and end heights of adjacent guides. Add a finer path only where it separates from its parent. Inspect each tight turn for overlap, reduce the width or ease the curve as needed and check the assembled roots. Run `python scripts/mesh_integrity.py curl.glb` on the saved example and repeat on the final assembly.

## Measure an Attachment

A good whole-body mean can conceal a sharp bend. For each visible join with matching art, put two scans in the profile camera's `details`. Keep the first on the root and first bend, the second on an adjacent section of the same edge that should stay unchanged. These example rectangles use `[x, y, width, height]` in the source crop. Choose limits from the actual scale and uncertainty before changing the mesh.

```json
[
  {"name": "Root", "box": [135, 365, 180, 150], "sample_box": [180, 405, 60, 75],
   "inspect": "Follow the profile from the opening through the first bend.",
   "edge": "left",
   "transition": {"mean_px": 2, "p95_px": 4, "peak_px": 5, "span_px": 12, "angle_deg": 16}},
  {"name": "Shaft", "box": [150, 465, 110, 100], "sample_box": [180, 480, 60, 60],
   "inspect": "Confirm the lower curve stays in place.",
   "edge": "left",
   "transition": {"mean_px": 2, "p95_px": 4, "peak_px": 5, "span_px": 12, "angle_deg": 16}}
]
```

Add a `Seat` detail to the camera facing the mounting surface and another to an oblique camera. Link the four detail IDs at the top level of the study. Use one entry per join. Each camera needs its own framing and each projection needs its own root scan.

```json
{
  "attachments": {
    "Tail": {
      "profile": "detail/Side/Root",
      "control": "detail/Side/Shaft",
      "seat": "detail/Rear/Seat",
      "oblique": "detail/Turn/Seat"
    }
  }
}
```

[Review](../scripts/review.py) scans one edge position per source row for left or right, or per column for top or bottom. Use a clear margin on both sides of the edge. Every scan needs at least `2 * span_px + 1` samples. Missing or clipped hits fail even when both images miss the same row. For a looping shape, isolate a single visible edge in each scan. Inspect the surface IDs so a neighboring object cannot supply the contour.

The [attachment check](../scripts/attachments.py) compares absolute gaps and the direction of each line joining samples `span_px` apart. This measures departure from the reference curve, including intended angles. All four errors must stay strictly below their limits. Inspect the worst row or column and the worst angle. The reported indices start at zero inside the sample box. Use a span long enough to average edge noise and short enough to resolve the first bend.

Inspect the linked paint and clay crops and record separate curve and fit observations. Confirm contact and clearance on the actual mesh. An outline alone cannot establish either. Follow [the attachment review](static-passes.md#inspect-each-attachment) for occluded parts and independent controls. Custom renderers can call `attachments.measure(reference, candidate, depth, limits)` with one-dimensional arrays of first-hit positions, scan depth and the same transition settings. Use source pixels throughout.

## Measure Visible Surfaces

For each risky overlap, choose a view that exposes the defect. Add `surface_checks` inside that view before freezing the baseline. Compare the first visible triangles at identical pixel centers across versions. Pair each seam with a nearby feature that should remain visible. Use the [inspection procedure](inspection.md#check-a-reported-defect) for validation and reporting.

For example, this camera looks at a case with the lid above the body and a small badge below the join. The numbers illustrate one calibrated crop. Choose the boxes, sample count and tolerances from the actual design.

```json
{
  "surface_checks": {
    "Lid to Case": {
      "after": "Lid", "target": "Case", "box": [46, 29, 8, 30],
      "within_px": 1, "min_hits": 7, "max_px": 2
    },
    "Badge": {"target": "Badge", "box": [49, 55, 3, 2]}
  }
}
```

- By default `target` and `after` are exact, distinct MeshInstance3D node names. Use unique names. For named ArrayMesh surfaces use `"by": "surface"`. For a merged mesh with declared `uv_x_tags`, use `"by": "part"` with the part labels. Use node or surface names unless the asset has a documented custom encoding. The legacy classifiers are specific to one mesh.
- A box is `[x, y, width, height]` from the upper left of the full camera view. Use unscaled view pixels by default. Set `"grid": "render"` for actual render pixels, including supersampling. Set `detail` to a named crop in this view to place the results there. Keep the whole box inside that crop.
- Without `after`, the tool counts the sample points where `target` is the nearest layer. A label can occupy just part of a larger box, as with an iris. Set `min_hits` to a justified minimum in that case. Otherwise every point must match.
- With `after`, start each line inside that layer. Scan inward from `edge` (`top` by default, or `bottom`, `left`, `right`). Count intervening pixels until `target` appears. The first pixel after the edge gives zero gap if it shows the target. At least `min_hits` lines (all by default) must fall within `within_px`. Every line must contain both layers and stay within `max_px`. For intentional openings, use two measured contours or physical clearance checks instead.
- Keep all named checks and rules identical for both captures. For a new angle or rule, make a fresh comparison from the preserved old asset. Never overwrite the original baseline. Look for `surfaces` in the matching view or detail in `measurements.json`. Missing layers block delivery and suppress the mean. A failed coverage or gap limit blocks verification even if the silhouette passes. Explain each checked region in the inspection notes.

[The sampler](../scripts/surfaces.gd) uses the assembled static triangle mesh. It expands the original indices in millimeters before building the ray test. At miniature scale, keep the near and far planes close enough for precision while enclosing all relevant geometry. Check the full crop for clipping. Match the ray interval, camera, pixel centers and units when comparing two methods. Use a render of actual layer IDs or a project-specific check for transparent, cutout, animated, displaced or shader-hidden layers. A ray through static triangles cannot verify those effects.

## Run the Study

Run these PowerShell examples from the Godot project root. Set the executable path if Godot is outside PATH. On other systems use the equivalent paths and shell syntax. Use a fresh output parent for each revision.

```powershell
$homeDir = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { "$HOME/.codex" }
$skill = "$homeDir/skills/l2-2d-to-3d-character-forge"
$project = (Get-Location).Path
$godot = (Get-Command godot).Source
$study = "$project/art/study.json"
python -B "$skill/scripts/fit.py" $study ./fit
# For a new model capture the first working sculpt with --draft as the baseline.
python -B "$skill/scripts/review.py" $study ./baseline --project $project --godot $godot
python -B "$skill/scripts/review.py" $study ./preview --project $project --godot $godot --draft res://tools/figure.gd
# Inspect, repair and verify the preview before baking.
python -B "$skill/scripts/review.py" $study ./final --project $project --godot $godot
```

[Fit](../scripts/fit.py) writes `study.tscn` and `rig.json`. It solves for 3D landmark positions with least squares. Inspect signed per-view offsets and the largest residual. A conflict suggests inconsistent observations, cameras or drawings. Revisit them before moving geometry. One view or nearly parallel sight lines can leave depth unresolved. Conflicting or unresolved points stay out of the scene markers. Points without tolerances are unrated. The scene uses one camera per view. Match the viewport aspect to that view.

[Review](../scripts/review.py) runs [the Godot capture](../scripts/capture.gd). Use trusted local project resources. Supply an imported triangle mesh or static 3D scene as `asset` and optionally a single `material` override. For a preview, supply a compatible sculpt script with `--draft`. The preview builds the mesh in memory and compares positions and indices with the named asset if available. It can run before that asset exists. The final review loads the actual saved resource. The project must already have imported its dependencies.

## Deliver the Interactive Comparison

Run the final `review.py` command above without `--draft` after each build or revision. Inspect `capture.json`, `measurements.json`, `inspection.html` and all numbered sheets. Follow [AI Inspection Before Human Review](inspection.md) through `--verify`. Only then give the user a direct link to the final `review.html`. This single file contains the original artwork, matching renders, measurements and Spin frames. It works offline. Keep the study, captures and inspection notes for revisions.

- Open **Changes** and check the artwork, previous model and updated model at the same scale. Use **All Snapshot Measurements** to visit every crop, including the separate studies. Verify the visible point count and the two means against `measurements.json`. Keep the measurement with any screenshot you share.
- Compare every full view and named detail with Paint, Clay and Wipe. Use Both for inspection angles without reference artwork. Shader effects and hidden layers can differ in the clay override. Run outfit and motion checks separately with the project's live materials.
- Select Spin. Drag the slider or the model and check both sides and the back using the angle thumbnails. Arrow keys move the focused slider one frame. Home and End show the identical starting frame at 0° and 360°. Verify on desktop and at narrow width. Check for clipping, wobble, changes of scale and missing parts between the drawn views.
- Godot captures 180 painted views at 2° intervals with a 1,280-pixel long edge. Drafts use 36 views at 10° intervals and 720 pixels. Spin uses a fixed orthographic camera distance, the starting view's elevation and its declared `up` axis. Only the camera and studio lights orbit. The registered reference cameras stay unchanged.
- Spin starts at `Front` or the first view. Its center is `defaults.pivot` or the combined mesh bounds center. To override these, set a top-level field such as `"spin": {"start": "Front", "pivot": [0, 0.9, 0]}` for a Y-up figure. Choose a point on the desired rotation axis near mid-height. Use a full view with the correct world up. Framing accounts for every visible mesh across the turn.

To rebuild the internal inspection from archived captures, omit both `--project` and `--godot`. The script checks saved hashes against the study, cameras, original images, registered renders and every Spin frame. Recapture with Godot if the archive lacks resource hashes or the sculpt, asset, shader or dependencies have changed. Capture follows Godot's resource dependencies and literal script bases, preloads and shader includes. Check dynamic loads, generated textures and runtime overrides separately.

## Verify the Delivered Model

Capture the preview and final with the same study. For paired `preview` and `final` folders with tagged parts, verification checks the current preview files and matches each part's triangle positions to the saved model. Check UVs, paint, normals and the active pose separately. For an intentional lower-detail runtime mesh, use a separate study and compare its renders with the approved master.

Wait for the final bake to finish before exporting. Reopen the saved asset and check the delivered copy. For byte-preserving exports add one `--package` per file to the final verification command as shown below.

```powershell
python -B "$skill/scripts/review.py" $study ./final --project $project --verify --package ./game.apk --package ./viewer.exe
```

For APK and ZIP files the tool checks a unique matching asset path at the root or under `assets/`. For an uncompressed file such as an embedded Windows pack it checks for the exact reviewed bytes. This establishes inclusion only. Check which asset the running app actually loads. For compressed, converted or remapped resources, verify the extracted or reimported model in the target engine instead. If the wrong revision ships, rebuild from the verified resource and repeat the check.

## Measure an Outline

Transparent drawings use their alpha channel. For an opaque drawing with a consistent background across each row and empty margins, a view or its defaults can set `"outline": {"row_delta": 10, "border": 12}`. For example, use a 12-pixel strip at each side to estimate each row's background. A channel difference of at least 10 marks the subject. Inspect the color overlay for background noise and lost details before relying on the numbers. Recalibrate for other artwork. Without a mask use the visual overlay and local samples.

Add an `edge` of `top`, `bottom`, `left` or `right` to a detail. Choose an isolated boundary. An optional `sample_box` narrows the scan inside the displayed crop. Default occupancy uses alpha of at least 128. For opaque art use `"threshold": ["above", 64]` for a dark background or `["below", 230]` for a light one. Calibrate against actual background pixels and inspect the mask boundary. The former tests the largest RGB channel and the latter the smallest. Set `render_threshold` separately when needed.

The scan measures the first occupied edge from that direction per column or row. It reports mean, 95th percentile and worst gap, signed worst offset in source pixels, and missing or extra samples. A positive offset means down or right. A detail's explicit threshold takes precedence over the view mask. Set `limit_px` for a maximum gap or `mean_limit_px` for a mean absolute gap. Justify the limits from the reference before sculpting. Either limit makes failed coverage, no comparable samples or an overrun block verification. Review every unrated result visually. A narrow tip can shift a scan to a completely different edge. Check the local crop and named landmarks before changing the sculpt.
