# Cloth in Motion

A robe can look right in the front view and still pass through a boot on the next step. Keep the original cast. Work on a separate rig and save the same front, profile, rear, low and three-quarter views before changing the fit.

## Keep Hanging Fabric Clear of the Knees

Design for the highest step in Walk and Run. Keep the front short, fitted or tucked above the path of both knees. Longer panels can hang beside or behind the legs if they stay clear as they swing. Check both halves of a split robe. A slit down the center can leave a flap directly over each knee.

Review each outfit from the front and both sides through a full cycle, first in still air and then with supported wind. Inspect the forward swing, peak lift and release at normal and maximum stride. A knee can push the whole panel into a bow without breaking through. Shorten, secure or move the fabric and replay the same steps. Preserve the gait. Fitted trousers creasing over a bent knee are expected.

## Find What Holds Each Piece

For a tailed character, [cut and stitch the opening](tails.md#cut-and-stitch-each-opening) in every layer the tail passes through. Let the hem flex with the tail base and bind the thread to the fabric. [Inspect the entire edge](tails.md#check-the-profile-and-clothing), especially underneath, at rest, at the limits of the swing and as the cloth settles.

Inventory **every textile** in the dressed model, including any tabs, side panels, sleeves, hanging ribbons, wraps, lining, sashes and narrow decorative strips. Give each independently moving piece a name. Record material weight, fastening, free area, collision neighbors, trim, movement test and fallback. Keep the inventory with the model so an omitted panel is visible at review.

Classify each region by how it is worn. Fitted cloth follows the body and creases at flexion. Gathered cloth compresses near its fastening. Loose cloth bends, lags and settles under gravity. A stiff backing or sewn reinforcement needs a visible reason in the design. Keep rigid hardware separate. A garment can include several of these regions.

Trace each garment from its fastenings to its free edges. Mark the lining, braid, cuffs, loose ornaments and the cloth underneath. Keep the same material coordinates through every pose. A raised embroidered badge needs to follow the fold under it.

| Piece | What Holds It | What Moves |
| --- | --- | --- |
| Open cape | Two clasps and a small collar contact where the design supports them | Let the cloth sag between supports. Ease the constraint out over the next rows. Leave the sides and hem free. |
| Coat and inner robe | Shoulder seam or waist, according to the cut | Let each layer clear the one underneath. Give the outer layer more room and a later response. |
| Stole or sash | Its actual belt or clasp | Tuck or shorten the ends, or let them fall to the side clear of the knees. |
| Sleeves | Shoulder, elbow, fitted wrist or bracer | Give hanging folds room to lag. Keep fingers, cuffs and a held object together at the grip. |

Build rigid clasps on the garment surface. Look underneath for gaps and from behind for duplicate painted fasteners. Attach trim, lining and raised details to the same moving surface. A rigid band across the bottom will hold the whole hem still.

## Fit a Required Front Panel

Use this procedure only when the user or an approved design requires a long front panel. Keep its shape and check that any contact produces a local fold without catching, clipping or throwing the whole hem forward.

- Start at the belt in still air. Pin only the actual sewn span. Give the panel enough geometry down its length and across its width to form a fold between the legs. Mark the two sides, middle, lower corners and tip on a pointed hem.
- Give the left, middle and right portions independent motion with a connected cloth mesh, several linked columns of controls or a surface bake. Share tension along and across the fabric. A single chain down the middle with identical weights across each row can rotate a sculpted fold but leaves the edge rigid.
- Use each thigh, knee and adjacent plate as a separate moving contact. Check a high step on either leg. Let the fabric slide, wrinkle and settle where it brushes the leg. Driving the entire width from whichever knee is higher makes it seesaw.
- Attach both faces, stitching and embroidery at corresponding material coordinates. A gold thread follows the fold. A metal fitting keeps its own shape and follows the local surface. Avoid binding all the bottom piping to the last bone. Look from behind and below for a rigid lining or border holding the face flat.
- Watch the step, reversal and stop with wind off. Look for a change in fold depth, a delayed free edge and a return under gravity. Check that corners can move at different times. A constant wave in the texture, permanent wind or a programmed wag can mask a rigid panel.

## Make the Layers Move Together

1. Fit the body and the grip first. Measure the real sole, knee and elbow paths on the saved rig. Include a bent knee, the trailing heel, a deep landing and a twisted torso. Keep the body and carried objects as collision shapes.
2. Fit a coarse simulation mesh or joint lattice to each cut. Preserve the original folds as local offsets. Simulate gravity, inertia, bending and drag at fixed time steps. Anchor only the sewn or pinned areas. Let broad folds travel toward the hem and give the loose corners a faster response. Keep enough stiffness along the weave to prevent stretching.
3. Solve from the body out. Give the next layer the thickness of the previous one plus room for the raised trim. Check both legs separately. Share contact motion across neighboring folds so a knee cannot punch a hole between two samples. Check the outside after smoothing and skinning.
4. Start with zero wind. Let each loose piece settle under its own attachment when the body stops. Sweep the supported wind range and check a value between samples. Keep the same world direction when the camera turns.
5. Warm up looped motion until it repeats. Compare position and velocity where the last sample meets the first. For jumps, keep both feet planted during the crouch. Let the hem lag on takeoff, rise on descent and settle after the feet land. Use the same clock for the body, cloth and ground.

## Measure Bending and Hem Shape

Test each **loose** panel in the inventory under a motion that should change its shape. Use an asymmetric knee lift or a turn and stop in still air, then a wind change when supported. Include a settled start and enough frames to see the response. A still pose or taut fitted sleeve has no minimum flutter requirement. Inspect fitted cloth for bending with the joint, local compression, seam contact and retained thickness.

Export the actual deformed surface after playback, including baking, skinning, collision correction and any optional modifiers. Save a JSON object keyed by the expected panel names. Each value has shape `frames × rows × columns × 3` in XYZ coordinates. Use at least three frames, three rows and three columns. Sample a consistent grid of attached edge, body and free hem from one side to the other. Prefer more rows and columns where there are folds. Follow the same vertices or barycentric material points through time. On a pointed hem keep the actual boundary contour and distinct neighbors. Include flexible trim in a second sample if it has its own mesh.

```sh
python scripts/deformation.py cloth walk.json --expect front sleeveL sleeveR --min-degrees BEND --hem-degrees HEM
```

Use the panel names from the inventory. Replace `BEND` and `HEM` with positive angular limits in degrees. Set them before revision using a rigid control, measured capture noise and an accepted moving sample with the same cut. Group pieces with similar stiffness and test other materials separately. Keep the same sample paths, excitation and limits for retests. If a threshold has no approved control, report it as diagnostic.

The checker compares each material line to frame zero using unit edge directions after removing the best rigid rotation. It measures the RMS angular change in that line. The report gives the strongest lengthwise column and the free hem separately, with the 95th percentile over frames and the peak frame. Both must clear their limits. Translation, rotation and uniform scaling alone cannot pass. A bending strip with a frozen border fails the hem check. Test a known free fold as a positive control.

This measures whether the shape changes. Check the timing and quality visually. Sample local edge lengths against rest separately for stretch, pin drift in attachment space, clearance from each leg and alignment between trim and cloth. A shaking mesh or a torn seam can produce large angular changes. Reject those even when the motion test passes.

## Check the Delivered Result

- Inspect the bare rig in the target engine, then the enhanced viewer. Disable optional wind data and repeat. Check the neckline, knee clearance, footwear and grip in both versions.
- Watch a full turn through Walk, Run, both limp sides and each available intensity. Test transitions, slow playback, pause, reverse scrubbing and a restored link. Check jumps at the extremes of height and length. Watch at normal distance, then zoom in on the clasps, embroidered edges and cuffs.
- Record the number of frames and contact pairs sampled, worst penetration, planted-foot drift, anchor error and hem travel relative to the moving anchor. Compare the same cameras and poses. Distinguish intentional hidden overlap from visible clipping. A still turnaround cannot establish motion accuracy.
- For a game, bake the result into the rig or a compact cache. Measure frame cost with the intended number of characters on the target device before recommending a runtime solver. Keep the editable source private. Follow [Track Export](publishing.md#export-cloth-and-jump-tracks) for approved viewer copies.
