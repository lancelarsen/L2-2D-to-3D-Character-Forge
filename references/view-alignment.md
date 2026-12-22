# Compare the Drawings Before Modeling

Run this review **after image generation and before any new geometry, fitting or UV work**. Repeat for every revised multiview master. The design artist owns the first pass. The modeler checks the marks independently on the actual images before accepting the handoff. Existing single pictures, free poses and perspectives can inform style. Mark their depth as inferred and keep them out of exact orthographic scores.

## Establish One Coordinate System

1. Freeze the exact sheets, intended pose, equipment state, handedness and scale. Use level front, strict profile and back. Exclude cast shadows. Compare the unclothed construction landmarks with the outfit before using outer cloth as evidence of body dimensions. Measure crown, ground and fixed landmarks on the same subject. Allow uniform scaling of an entire separately framed drawing with a documented physical ruler. Save raw sizes and transforms. Never stretch, warp or shift a limb to pass.
2. Overlay horizontal guides and record source pixels for the same points in each view. Check eyes, chin, shoulder sockets, elbow, wrist, fingertips, pelvis, knee and ankle where visible. Add both ends of clasps, seam paths, sleeve and boot openings, belt, hem, drape, gear attachments and important pattern landmarks. Cover the upper, middle and lower regions. Name the character's own side. Record hidden points explicitly. Compare heights across **every pair**, including rear versus profile. Compare lateral offsets and widths only between opposing views, after reflecting once. Profile gives depth. Never compare a front width to a profile depth.
3. Check counts, opening direction, overlap order, part ownership, exposed skin and asymmetry by eye. Trace one physically possible piece from pin to free edge around the rotation. Compare each critical local mask as well as the whole figure with [the existing mask checks](quality.md#check-reference-consistency-before-modeling). Use the stricter face, hand, digit and tail rules when applicable.
4. Use the following default screening tolerances for ordinary outfit sheets. Flag over 1% of front subject height for scale, shared baseline, matched height or lateral position. Flag opposing span differences over 5% of the larger span, allowing two pixels for tracing. Counts must match exactly for the same visible set. Keep opposing outline disagreement below the part's single-view limit as a conservative early review trigger. A miss calls for reconciliation. Only the half-disagreement bound can prove the pair incompatible at that limit. These tests do not certify 3D accuracy.
5. For a conflict inspect the first and worst marks. Remeasure transcription errors. Regenerate a wrong drawing or produce a separate, marked construction drawing with explicit controlling views for minor drafting discrepancies. Preserve the raw measurements, reasons and corrected targets together. A corrected target never converts the rejected original into a pass. Recheck the full set. Stop only the affected fitting while a conflict is unresolved.

## When to Add a Three-Quarter View

Use a three-quarter drawing when the main views leave two plausible shapes or hide a critical transition, such as a collar under hair, an arm inside a cloak, a diagonal clasp or the return of a fold. Choose the side that exposes the ambiguity, normally 45° or 135°. Keep the orthographic scale, lighting and pose. Record angle and side. Verify attachment order and landmark heights against the primaries. A newly invented intermediate angle cannot settle conflicting masters. Use it as an independent visual check unless its projection is calibrated. If the main views already resolve the cut, inspect both oblique renders in 3D and skip extra image generation.

## Run and Repeat the Check

Save a JSON manifest beside the source images. Coordinates use pixels from the top left. Use the same physical scale in all files. Give each panel a distinct horizontal interval on its sheet. Center each foreground mask on the chosen axis on an equal, floor-registered black canvas. Save masks in grayscale with white foreground. For opposite profiles add the optional `opposite` panel and both profile masks. Supply comparable spans from the measured masks.

```json
{
  "views": {
    "front": {"image":"sheet.png","bounds":[0,400],"center":200,"top":20,"floor":920,"mask":"front.png"},
    "profile": {"image":"sheet.png","bounds":[400,800],"center":600,"top":20,"floor":920,"mask":"profile.png"},
    "rear": {"image":"sheet.png","bounds":[800,1200],"center":1000,"top":20,"floor":920,"mask":"rear.png"}
  },
  "landmarks": {
    "right shoulder": {"front":[120,184],"profile":[605,185],"rear":[1080,184]},
    "right cuff": {"front":[65,435],"profile":[617,436],"rear":[1135,434]},
    "right heel": {"front":[156,915],"profile":[555,915],"rear":[1044,916]}
  },
  "widths": {"shoulder seam":{"front":160,"rear":161}},
  "counts": {"right cuff studs":{"front":3,"profile":3,"rear":"covered by cloak"}},
  "review": {
    "camera":"The profile faces right and both soles share the baseline.",
    "pose":"Both thumbs point out in front. Palms face away in back.",
    "handedness":"Book on left hip.",
    "layers":"Cuff sits outside sleeve. Back panel covers belt.",
    "oblique":"Profile resolves the opening. Inspect the 45 degree render."
  }
}
```

Overlay each mask boundary on the unmodified art before scoring. Zoom in on bright hair, fine fingers, shadows between boots, folds and spaces between layers. Verify the sign and extent of discrepancies against the pixels in the art. If extraction drops highlights or includes floor shadow, document the cause and recheck all panels with the same source-based rule. Keep the original masks and results. Never use a render to decide which pixels belong to a drawing. Supply every mask used for 3D measurement, including a lone profile. Its hash is checked even when there is no opposite view.

Run from Character Forge. Use a new receipt for each revision.

```sh
python -B scripts/view_alignment.py design/alignment.json --save design/measured.json
python -B scripts/view_alignment.py design/alignment.json --verify design/measured.json
```

The first command records hashes, raw values, pairwise residuals, occlusions and issues. It exits nonzero for conflicts. The second rejects changed evidence, including a replaced image with the same name. It checks reproducibility. The 3D artist must also inspect the marked drawings, independently pick critical locations and reject wrong masks, implausible anatomy or mismatched correspondence. Freeze the accepted guide, then compare the first rough model and final export in each locked camera separately. Keep drawing disagreement and per-view render error separate.
