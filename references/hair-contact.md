# Hair and Beard Contact

Use this check for locks that should rest on the scalp, around either ear, on the nape, or against a body or garment. Follow each side from the root past the ear to the neck. Check the longest unsupported span at rest and after movement, as well as intersections. Keep both ears visible where the drawing shows them. A short curl, a designed arch, a gap between locks and a free end can all be correct. Decide which surfaces should bear weight before fitting. Include the state of the clothes, head, gravity and wind in every comparison.

## Keep the Face Fixed

1. Keep the [verified bare head](faces.md#verify-the-bare-head-before-hair), its review ID and a baseline of the actual export. Save the body, brows and scalp separately from the hair cap, lining, roots and visible strands. Group the moustache and its support with the beard unless the design requires a separate switch.
2. Register each approved arrangement to the same eyes, ears and jaw. Compare the head detail and full lengths separately. Trace the body-facing edge, outer crests, free ends and intentional gaps on both profiles before editing. A hat can supply the technique for the exposed locks while hiding the part and crown.
3. Preserve protected positions, indices, normals, colors, materials, transforms and weights. On a lossless path compare the unchanged buffers or decoded attributes. If packing changes, compare corresponding surfaces at fixed tolerances and repeat the captures in the target renderer. A changed whole-file hash is expected when hair changes.
4. Verify bare, hair alone, beard alone and both on every delivered style. Inspect the temples, ears, mouth, jaw, nape, upper back and chest between switches. Remove hidden lining, caps and baked shadows with their layer. Compare registered bare captures and protected detail crops separately from wider views that include edited curls.

### Wizard Style Decision

The original wizard in the purple hat supplied the technique of sweeping, flattening and tapering individual locks. The hat hid the crown. The approved hatless art supplied that shape. The portrait and linen front hair masks differed by 20.09% after registration. Preserve **Portrait** and **Linen** as different arrangements on the same face. Pair each with its own drawing when comparing, and keep the hairless study available for checking identity. For another character, check first whether the difference comes from pose, wind, clothing or a drawing error.

## Fit the Hanging Sections

Start from the neutral body with wind off. Keep the scalp, jaw, chest and back fixed. Cut sections through the upper, middle and lower fall of the hair and beard. Trace each inner lock, visible outer curl and lining. A dark strip can be open space, the underlayer, a painted shadow or an interpenetrating tip. Use [surface IDs and unlit color](quality.md#separate-skin-color-from-shape) to distinguish them.

Fit the rest curves under gravity with tension, bending resistance and the supporting surface as a one-sided constraint. Correct penetrating cheek or jaw tips locally before bringing the other locks closer. Move the inner locks to the support, ease the displacement toward the outer crests and let the last bend lift where the body falls away. Keep the cross-section full. Check that the visible curls follow the lining. Recoloring a dark gap or adding a hidden contact strip cannot fix floating locks.

Inspect from both sides, rear turns and below. Keep the covered torso on its approved surface. If a collar, cape or hat changes the support, fit against the new outer surface. Remove it and check that the original rest shape returns.

## Measure Support and Penetration Separately

Measure the delivered surfaces in a common frame. For an upright torso sample both surfaces at the same lateral position and height. Record signed separation along the front-to-back axis with positive values for air and negative values for penetration. Reverse the axis for the back. Do not subtract unrelated depth extrema at different lateral positions. For folds or overhangs use local surface sections or triangle queries. Confirm the closest and most ambiguous samples against the triangles. Label the measurement direction, resolution and uncertainty.

For each layer, save the nearest gap on every row, the fraction of rows supported and the projected area within the contact distance in each band. Include gaps between bands in the sweep. Count penetration anywhere in the tested hanging section, including during lift. Exclude buried roots by anatomy before testing. Inspect the longest unsupported span and the visible locks. One touching vertex, a low average or zero collisions can coexist with a floating mass.

### Reuse the Grid Check

For a regular square grid, run `python -B scripts/hair_contact.py model.glb plan.json gaps.npz` from Character Forge once per layer and style. Freeze the plan before fitting. Use aligned floating-point arrays in millimetres with rows increasing in height. Each cell contains the signed separation at that location. Use NaN only outside actual surface overlap. Missing rows count against coverage. Retain the full hanging region, including free ends.

The following example uses the wizard's back measurements. Choose bands, thickness and thresholds for the subject. The wizard's beard used bands at 1340 to 1375, 1400 to 1430 and 1470 to 1500 mm. A useful starting clearance on a life-size human is 1 to 3 mm at intended supports.

```json
{
  "scope": "motion",
  "origin_mm": 1280,
  "step_mm": 0.5,
  "bands_mm": [[1340, 1380], [1400, 1435], [1480, 1510]],
  "max_gap_mm": 3,
  "min_coverage_percent": 60,
  "min_patch_mm2": 50,
  "states": {"rest": "rest", "gust": "moving", "released": "released"}
}
```

For a static sculpt, set `"scope": "static"` and `"states": {"rest": "rest"}`. Save just the asset hash and the rest grid. This checks the fit only. Leave motion and recovery unverified.

For motion, sample the real bind pose, a lifted frame and natural recovery on the same export. Save the grids from the capture code. For example, with NumPy as `np`, a model path `asset` and the three sampled arrays in scope, use the following.

```python
import hashlib
np.savez("gaps.npz", asset_sha256=hashlib.sha256(asset.read_bytes()).hexdigest(),
         rest=rest, gust=gust, released=released)
```

Include additional named moving and released states for independent disturbances. The checker tests penetration in every state. At rest and after release it also tests median clearance, row coverage and patch area. Exit 1 indicates a failed measurement and exit 2 indicates invalid evidence. Exit 0 still needs inspection of intervals, exposed surfaces and motion. The checker consumes sampled grids. It cannot establish how the grids were captured, prove continuous collision freedom or verify a reset-free return.

## Check the Moving Support

For Jump, [follow the locks through landing](jump-checks.md#let-hair-beard-and-cape-settle). Test temporary lift, contact with the moving cape and chest, then the return to the fitted shape.

For Walk and Run, use [stride checks](stride-checks.md#move-hair-beard-and-cape-together) in addition to the rest and recovery grids. Recompute the contact surface after posing each garment at the same instant as the hair. Check each styled variant and clothing combination against its own support. A stationary wind test leaves gait contact unverified.

## Test the Return to Rest

Use the [hair physics procedure](../skills/l2-character-hair/SKILL.md#simulate-the-locks) and [cloth constraints](cloth.md#make-the-layers-move-together). Pin the roots in the moving attachment frame. Let the lining, ridges and wisps follow each lock. Near a steep shoulder use a smooth distance field for weights and allow for lateral travel. Audit the skinned triangles at peaks, reversals and between keys. Short, stable guide segments can still pull nearby surface vertices in opposite directions.

Record rest, lift, reversal, release and settled samples from the exported animation and each live path. Compare the same bands after release without resetting or snapping the last key to rest. Measure root drift, guide length error, local surface strain, folds, tip separation, peak travel, final residual and settling time. Define settling as the first time after the disturbance when every tested point stays within the declared tolerance for the rest of the sample. Report the capture interval and time after release. Preserve the motionless control. Test layer changes during playback and return to the original pose.

For the stationary wizard, the solver ran at 120 Hz, the clips at 30 keys per second and the moving-vertex checks at 60 Hz. The settling threshold was 0.05 mm. At a height of 1,350 mm the portrait back gap fell from 23.36 to 1.83 mm and the chest gap from 4.35 to 2.06 mm. A gust lifted them to 21.40 and 10.81 mm. After live release they returned to the fitted values. These measurements describe a stationary torso. Repeat the test for head turns, walking or clothing if the delivered model supports them.

## Report a Drawing Conflict

Keep the raw result for every view, variant and layer. If the user prioritizes a natural drape over a drawn gap, show the reference and the previous and revised exports from identical cameras. Use the saved inner edge to locate the new errors. Compare the outer contour, free ends and unaffected close-ups separately. Keep the original union and all prior misses when estimating the effect of new errors outside the contact area. Do not redraw a mask, shrink a crop or change the camera to pass.

For the wizard the full hair profile errors reached 11.002% for Portrait and 9.769% for Linen after contact was restored. More than 97% of new misses lay on the body-facing edge. The measured support and recovery passed. Both full side errors still exceeded the strict 5% limit. Report the exception, why it occurred and which requirement remains open. When the user requires a numerical pass before clothing, keep clothing on hold until the conflict is resolved.
