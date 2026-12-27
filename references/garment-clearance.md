# Garment Clearance

Run this check automatically after fitting clothes or changing anatomy, animation, skin weights, cloth caches, detail levels or export settings. Include base underwear and permanent accessories. Use the saved model and the decoded delivery copy. Repeat with each supported outfit combination.

## Inventory and Coverage

Declare `garments` in the study. Map each independently inspectable layer to its required samples. Use actual clip names. Include every key, halfway between keys, transitions and extrema. For runtime controls include both sides, maximum reach, minimum and maximum stride, wind, jump apex, takeoff and landing. A static layer needs one rest frame. If a character really has no clothing use `{"garments":{"absent":"The bare study has no clothing or equipment."}}`.

```json
{"garments":{"wrap":{"rest":1,"Walk":197},"binding":{"rest":1,"Walk":197}}}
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

## Repair and Repeat

Compare rest, posed and unlit views to separate bad fit, influence mismatch and actual collision. Refit the complete fabric stack over the local surface. Interpolate support weights for fitted parts and preserve the freedom of loose fabric. Correct joint rotations or cloth contact for limbs moving into the garment. Preserve bone lengths, approved anatomy and layer thickness. Recheck both sides and confirm the repair at the original camera, close up and in motion.
