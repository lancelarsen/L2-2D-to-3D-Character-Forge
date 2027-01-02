# Garment Clearance

Run this check automatically after fitting clothes or changing anatomy, animation, skin weights, cloth caches, detail levels or export settings. Include base underwear and permanent accessories. Use the saved model and the decoded delivery copy. Repeat with each supported outfit combination.

## Inventory and Coverage

Declare `garments` in the study. Each layer needs clip counts, a `fit` inventory and a [seam inventory](#verify-moving-seams). Include every key, midpoint, transition and extreme. For runtime controls include both sides, maximum reach, minimum and maximum stride, wind, jump apex, takeoff and landing. A static layer needs one rest frame. If a character has no clothing use `{"garments":{"absent":"The bare study has no clothing or equipment."}}`.

```json
{"garments":{"left facing":{
  "rest":1, "Walk":6,
  "fit":{"inner edge":{"carrier":"left front pleat","p95_mm":6,"peak_mm":8},
         "free":"The unstitched tail starts below the waist."},
  "seams":{
    "joins":{"upper edge":{"a":{"mesh":"facing","ids":[4,5,6]},
                           "b":{"mesh":"pleat","ids":[19,18,17]},"limit_mm":0.02}},
    "clips":{"Walk":{"keys":[0,0.4,1],"extra":[0.9],"loop":true,"motion":"sampled"}}
  }
}}}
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
report.setdefault("support_zones", {}).setdefault("left facing", {})["inner edge"] = zone
```

The fit and review steps require a zone plan. Review and gallery verification check each declared zone through `garment_check.inspect`. Custom pipelines call `garment_support.inspect(fit, clip_counts, zones)` directly and bind the report to the two export hashes. Save the fixed index list and time per sample. Inspect the smallest separation and the largest gap separately from both profiles and below. A single lifted corner can fail the peak limit while the median and P95 look fine.

## Verify Moving Seams

Map both sides of every join on the export. Distinguish sewn boundaries, overlapping fabric supported by another layer, decorative thread roots and intentionally free cuts. Check support gaps, body clearance and seam closure separately. A nearest point can jump to a different fold while the original stitch slides. Zero bending stiffness cannot join two detached boundaries.

1. **Find the opening.** Save the failing camera, clip, time and side. Hide mist and lining, isolate the two panels and look underneath from both rear angles. Check clay and the finished materials. A bright highlight, transparent fabric and exposed skin need different fixes.
2. **Correct the pattern.** If the slit exists at rest, check the cut and anchor placement. Weld compatible boundaries. Where material is missing, add a shaped insert. Advance one edge at a time along the two boundaries to bridge different vertex counts. Include every turn and the ends of the opening. Check both sides of the insert separately. Preserve grain, thickness, shading and the approved pieces around it.
3. **Match motion at the stitches.** Use shared simulation points or identical material constraints. For duplicate vertices copy the actual bind position, influences, normalized weights, morphs and cloth tracks. Check the decoded values after packing and optimization. Interpolate lining, embroidery and thread roots from their parent material points. Release the free fabric below the final stitch. Check independent movement in still air.
4. **Check for damage.** Reject collapsed or flipped faces and crossings with nearby panels, trim, lining, the body or the insert itself. Inspect the swept neighborhood. Exclude only the intended shared contacts from collision failures. For linear vertex motion, the three quadratic Bézier controls of each triangle’s projected signed area give a conservative lower bound. Subdivide uncertain intervals. A closed seam can still fold through a neighboring panel.
5. **Replay the failed case.** Keep the old failure and a repaired control. Compare both arms or legs from the original view, below and behind. Replay at full speed and frame by frame, with effects off and on. Record the worst pair, time, gap, views and free edge travel. Compare protected parts and tracks with the approved asset.

### Measure Each Join

Give every new layer a `seams` inventory. List each join once, on the layer that owns it. Use `{"absent":"Single uncut panel with no sewn edges."}` only when applicable. For inserts, list both joins on each side. Pair vertices in the same material order. Each consecutive pair must be a real boundary edge with exactly one opposing edge. A weld uses the same mesh and IDs on both sides and must have two opposite incident faces per edge. Repeat the first point at the end of a closed perimeter. Use separate submesh names for split boundaries. For a nonmatching stitch layout, split the paired edges at the union of the material breakpoints in the measuring adapter. Derive the added positions from the original edge endpoints at each pose.

Set `limit_mm` from the scale and export precision before fitting. Use the smallest justified tolerance for coincident stitches. Keep intentional offsets in the fitted zone checks. Check the same physical points even when the seam runs parallel to another fold. The checker measures the full 3D displacement, including slip along the surface. One loose stitch fails the join.

Supply the union of all driving keys in seconds. Include both ends of a loop in a common frame with root travel removed. Add extremes, reversals, release and settling times to `extra`. Include blends and returns to calm without a reset as separate sequences. For a static layer use `"clips": {}` and supply rest. Use these times for all checks on that layer.

```python
import garment_seams

plan = layer["seams"]
poses = {"rest": [(0, rest_vertices)]}
for clip, spec in plan["clips"].items():
    poses[clip] = [(t, final_vertices(clip, t)) for t in garment_seams.times(spec)]
# Mesh names map to triangle arrays in faces and final XYZ arrays in each pose.
evidence = garment_seams.measure(plan, faces, poses, mm_per_unit=1000)
counts = {name: len(frames) for name, frames in poses.items()}
garment_seams.inspect(plan, counts, evidence)
report.setdefault("seams", {})["left facing"] = evidence
```

Use 1000 for metres and 1 for millimetres. For large clips stream the frames and use the counts from the inventory. The review and gallery checks verify the asset, pairing, schedule, limits, per-pose peak and loop closure. Supply separate evidence for each distinct delivered mesh. A decoded viewer copy may reuse a measurement only after verifying identical geometry, motion and playback.

### Distinguish Continuous and Sampled Coverage

Use `linear` only after verifying that the **final vertex positions** are affine between the declared keys. A linear animation sampler driving joint rotations is insufficient. On a straight edge, displacement between corresponding points interpolates the endpoint displacement vectors. Their maximum length bounds the entire edge. The same argument applies across a linear time interval. Check the keys and verify the interpolated poses against the export. The midpoint check can disprove an incorrect linear assumption. It cannot prove the interpolation rule.

Use `sampled` for rotations, nonlinear skinning, procedural motion and live cloth. Replay every output frame and add probes around fast movement and near misses. Report sampled coverage unless a swept bound establishes the intervening motion too. Where a conservative relative speed bound is available, add half the interval duration times that bound to the larger endpoint gap. Subdivide any interval whose bound exceeds the tolerance. Preserve the bound and its derivation with the inspection. Never certify unseen motion from a clean rest frame or average gap.

## Repair and Repeat

If the gap is already present at rest, check cut depth, offset and attachment against the real supporting fold. If the gap grows only in motion, compare the skin weights and pose timing on each side of the seam. Refit the binding with its parent edge and verify thread roots after moving it. Keep the lower ends free below the last stitch and measure their relative travel in calm air. Keep a regression case that fails on the original floating garment and passes on the repaired one.

Compare rest, posed and unlit views to separate bad fit, influence mismatch and actual collision. Refit the complete fabric stack over the local surface. Interpolate support weights for fitted parts and preserve the freedom of loose fabric. Correct joint rotations or cloth contact for limbs moving into the garment. Preserve bone lengths, approved anatomy and layer thickness. Recheck both sides and confirm the repair at the original camera, close up and in motion.
