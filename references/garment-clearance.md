# Garment Clearance

Run this check automatically after fitting clothes or changing anatomy, animation, skin weights, cloth caches, detail levels or export settings. Include base underwear and permanent accessories. Use the saved model and the decoded delivery copy. Repeat with each supported outfit combination.

## Inventory and Coverage

Declare `garments` in the study. Each layer needs clip counts and a `fit` inventory. Include every key, midpoint, transition and extreme. For runtime controls include both sides, maximum reach, minimum and maximum stride, wind, jump apex, takeoff and landing. A static layer needs one rest frame. If a character has no clothing use `{"garments":{"absent":"The bare study has no clothing or equipment."}}`.

```json
{"garments":{"left facing":{"rest":1,"Walk":197,"fit":{"inner seam":{"carrier":"left front pleat","p95_mm":6,"peak_mm":8},"free":"The unstitched tail starts below the waist."}}}}
```

Identify the surfaces under each layer. Include skin behind straps, trim and thread, the tail opening, moving arms and thighs. Test against other clothing in physical layer order. Keep the inward-facing underside of thick fabric in the test. If export merges parts, preserve their face ranges or test the complete combined piece and inspect each region individually.

## Measure the Export

The project adapter provides finite XYZ points and outward-wound triangle indices in one coordinate system. Use the actual skinned vertices. Reuse a hierarchy only with the same topology. For each layer and pose, use the following pattern with the Forge scripts directory on the import path.

```python
from garment_surface import Surface
from garment_check import measure, summarize

surface = Surface(rest_body, body_faces)
rows = [measure(surface, body, garment, garment_faces) for body, garment in clip]
report["layers"][layer][clip_name] = summarize(rows)
```

Write the report as `garment-results.json` alongside `rig.json`. Include `asset_sha` from the file that produced the poses. Use a separate `rest` entry. The checker refits triangle bounds for every pose and tests vertices, edge midpoints and triangle centers. For large animation sets, use dense checks at rest, extrema, worst contacts and regular intervals, with `dense=False` allowed on intervening poses to test all vertices. Review and gallery verification reject missing or stale evidence, missing poses and nonpositive clearance. Inspect the largest offsets for floating trim.

Signed nearest-surface tests assume a consistently oriented carrier. Samples can miss thin crossings or contacts between frames. For folds, openings, grazing contacts and overlapping body parts, inspect isolated shells from both sides, subdivide near contacts and check triangle intersections or swept collision when needed. Use layer visibility checks separately. Record the worst frame, location and observed result in the inspection.

## Check Fitted Zones

The example shows one zone. Inventory each side, each edge, the panel between them, and attached trim separately. Set limits from the intended thickness, ease, scale and supporting cut before comparing candidates. The example limits describe one embroidered facing. They are not defaults. Reserve `free` for deliberately unsupported areas and describe the release point. Keep checks on the attached part, roots and transition. Free hems still require collision checks.

Use the immediately underlying layer in the intended region. A nearby arm or opposite fold can hide lift. Freeze material indices in the original pose. Refit the carrier triangles at each pose, sample signed distances in millimeters, and check winding, open boundaries and the closest triangle visually. Include edge midpoints and face centers near folds and use paired seam points to detect sliding. Use the same pose counts as the clearance report.

```python
import garment_support

# surface covers just the intended support patch, coordinates here are metres.
zone = {"carrier": "left front pleat", "poses": {}}
for clip, frames in poses.items():
    zone["poses"][clip] = [
        garment_support.sample(1000 * surface.contact(carrier, cloth[indices])[0])
        for carrier, cloth in frames
    ]
report.setdefault("support_zones", {}).setdefault("left facing", {})["inner seam"] = zone
```

The fit and review steps require a zone plan. Review and gallery verification check each declared zone through `garment_check.inspect`. Custom pipelines call `garment_support.inspect(fit, clip_counts, zones)` directly and bind the report to the two export hashes. Save the fixed index list and time per sample. Inspect the smallest separation and the largest gap separately from both profiles and below. A single lifted corner can fail the peak limit while the median and P95 look fine.

## Repair and Repeat

If the gap is already present at rest, check cut depth, offset and attachment against the real supporting fold. If the gap grows only in motion, compare the skin weights and pose timing on each side of the seam. Refit the binding with its parent edge and verify thread roots after moving it. Keep the lower ends free below the last stitch and measure their relative travel in calm air. Keep a regression case that fails on the original floating garment and passes on the repaired one.

Compare rest, posed and unlit views to separate bad fit, influence mismatch and actual collision. Refit the complete fabric stack over the local surface. Interpolate support weights for fitted parts and preserve the freedom of loose fabric. Correct joint rotations or cloth contact for limbs moving into the garment. Preserve bone lengths, approved anatomy and layer thickness. Recheck both sides and confirm the repair at the original camera, close up and in motion.
