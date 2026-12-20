# Hands from Reference to Motion

A hand can have five separate digits, a clean silhouette and constant bone lengths while looking like five bent cords on a ball. Review the shape, the gesture and the movement separately on **each hand**. Keep them in the first sculpt review and the last export review. Fix the underlying form while the fingers are still easy to edit.

## Establish the Shape

For a humanoid, work from a relaxed, empty hand. Identify the subject’s side, palm direction, thumb side and the finger that carries any ring. Use the [hand study prompt](reference-set.md#reusable-prompts-for-supporting-sheets) if the full figure hides these details. Compare palm, back and edge views at the same scale. Add a view down the fingertips to resolve the palm arch. Judge an unusual hand against the approved anatomy. Preserve deliberate digit counts, claws, webbing, prostheses and asymmetry.

Record wrist width and thickness, palm length and breadth, thumb base, knuckle centers, web depths, joint centers and fingertips. Compare each digit’s length and widths at the base, middle and pad. Measure real lengths in a neutral local frame. A foreshortened finger in the action art gives a projected length only. Mark inferred depth and missing landmarks. Keep a separate silhouette trace so a good joint fit cannot hide an oversized palm or undersized pads.

## Sculpt One Neutral Hand First

1. **Wrist and palm.** Carry the forearm into a narrower wrist and a broad, gently cupped palm. Shape the heel, thumb mound, little-finger pad and shallow hollow between them. Preserve a flatter back with a knuckle ridge. Inspect the side thickness with the cuff hidden. Remove the seam where a wrist tube enters a palm primitive.
2. **Thumb.** Start the thumb low on the thumb side of the palm. Build the mound into the palm and leave a curved web to the index finger. Show a distinct base, bend and broad pad. Check that the pad can turn toward the fingertips. A fifth parallel tube, a spur added halfway down the index or a buried thumb fails.
3. **Fingers.** Stagger the knuckles across an arc. Shape each root, web, three segments and intervening bends. Match the reference’s length progression, splay and relaxed curl. Vary the cross section along each digit. Keep small planes over the knuckles and fullness under the segments. Look for a natural narrowing toward the little finger. Reject comb spacing, identical hooks, creases cut through the joint or a cylindrical profile from root to tip.
4. **Tips.** Round the pads and flatten the nail side. Seat each nail on the last segment with a visible bed where the reference shows it. Check that the pad projects past the nail bed and the nail faces away from the palm. Preserve intentional long nails separately from the shape of the fingertip.
5. **Continuous skin.** Join the webs, thumb base and palm in the actual surface. Place enough loops around bends for the inside to fold and the outside to keep its volume. Inspect for buried roots, visible caps, holes, sharp shading changes or clipping. Gloves need thickness, seams and ease at the knuckles. Give overlapping gauntlet plates separate rigid pivots over the bending glove.

Stop here for a clay review. Read the palm, back, both edges and fingertip silhouette without paint, jewelry, props, glow or a distracting background. Correct the master, then reflect it in a neutral wrist frame for the counterpart. Fix winding, tangents, joint axes and weights. Check thumb side and nail direction again. Pose the two hands independently.

## Pose for the Task

- **Rest and reach.** Keep a continuous wrist line. Relax the digits by different amounts. Check their spacing in depth as well as across the image.
- **Holding an object.** Fit the handle diameter and wrist position first. Wrap the fingers around the actual cross section and bring the thumb across. Inspect the inner grip with the item hidden, then show the item and check contact at the pads. Fix either floating pads or penetration. Try the smallest and largest supported handles.
- **Casting or presenting.** Pose the empty hands around a temporary volume. Distinguish supporting from hovering. Open the thumb web, offset the fingertips and aim the two palms at the intended point. Remove the volume, inspect both gestures, then restore the effect. Keep hovering clearance through wrist movement. Check that the light, rings and trails do not conceal an error.
- **Release.** Inspect halfway to the next pose. Allow fingers to uncurl and clear the prop, the other hand, cuffs, loose cloth and the body. Keep rings seated on the intended segment.

## Prove Articulation

On an articulated humanoid master, place pivots through the volume of the digits. For each finger, flex the knuckle (MCP), middle joint (PIP) and end joint (DIP). For the thumb, provide a mobile base (CMC) with opposition, then the MCP and IP bends. Blend across the palm arch and thumb mound while keeping adjacent digits independent. Preserve [fixed segment lengths](rigging.md#verify-fixed-lengths). A single control may drive several joints if the skin actually bends at the right places.

Run a short isolated exercise on both sides. Start relaxed, spread, curl into a loose fist, touch the thumb pad to the index and then little finger, grip, release and return. Include the signature pose, both with and without the prop or effect. Check pad contact and joint direction in clay at the extremes and halfway between. Reject backwards bends, fingers moving as one block, web collapse, unintended crossings and twisting at the cuff.

For the numerical check, export one JSON object keyed by the hand names in the inventory. Each value is an array of frames, each containing 21 XYZ triples in one unscaled physical coordinate system. Track the evaluated joint centers and fixed tip landmarks through the exercise. Record the mapping and units. Use the same axes and order in every frame.

| Indices | Landmarks in Order |
| --- | --- |
| 0 | Wrist center |
| 1–4 | Thumb CMC, MCP, IP, tip |
| 5–8 | Index MCP, PIP, DIP, tip |
| 9–12 | Middle MCP, PIP, DIP, tip |
| 13–16 | Ring MCP, PIP, DIP, tip |
| 17–20 | Little MCP, PIP, DIP, tip |

```sh
python scripts/deformation.py hands exercise.json --expect left right --min-degrees ANGLE --tolerance EPS
```

Replace `ANGLE` with the smallest required bend in degrees above measured jitter for this exercise. Use measured positional precision in capture units for `EPS`. Start at the approved neutral pose. The tool removes wrist rotation with a palm frame and checks the 95th percentile change from frame zero at each joint and maximum segment drift in every frame. It reports the peak frames. A rigid wrist turn or a whole finger rotating at its base cannot satisfy the inner joint checks. Confirm that a locked finger fails and a known articulated example passes with the same settings.

Use this on a deliberate flex test. A hand may hold a steady grip for an entire walk. For a static sculpture inspect the actual visible form. For a different digit layout, adapt the landmark map and test to the design. On a simplified or baked export, compare the evaluated surface to the approved master at the same poses. Record any missing proof. Joint motion alone cannot verify shape, correct bend direction or opposition.

## Review Each Hand on Export

Use [named camera views](tools.md#prepare-the-study) for each hand. Save matching clay and painted evidence in neutral and in the intended pose. Keep the wrist, whole thumb and all fingertips in frame. Add low and high obliques for foreshortened gestures. Review the palm, thumb, individual digits, tips and contact in separate findings. Compare landmark errors, silhouette, open gaps and intended contacts per compatible view. Never average the two hands into a single score.

Inspect the saved mesh again at normal play distance and at the highest supported zoom, with any reduced detail or compression enabled. Repair a failed shape or gesture in the editable master. Repeat the same views and exercise before approving.
