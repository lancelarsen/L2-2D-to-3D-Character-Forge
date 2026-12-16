# Cloth in Motion

A robe can look right in the front view and still pass through a boot on the next step. Keep the original cast. Work on a separate rig and save the same front, profile, rear, low and three-quarter views before changing the fit.

## Find What Holds Each Piece

Trace each garment from its fastenings to its free edges. Mark the lining, braid, cuffs, loose ornaments and the cloth underneath. Keep the same material coordinates through every pose. A raised embroidered badge needs to follow the fold under it.

| Piece | What Holds It | What Moves |
| --- | --- | --- |
| Open cape | Two clasps and a small collar contact where the design supports them | Let the cloth sag between supports. Ease the constraint out over the next rows. Leave the sides and hem free. |
| Coat and inner robe | Shoulder seam or waist, according to the cut | Let each layer clear the one underneath. Give the outer layer more room and a later response. |
| Front stole or sash | Its actual belt or clasp | Center it under the mount in still air. Let the nearer knee push it aside, then let it fall back. |
| Sleeves | Shoulder, elbow, fitted wrist or bracer | Give hanging folds room to lag. Keep fingers, cuffs and a held object together at the grip. |

Build rigid clasps on the garment surface. Look underneath for gaps and from behind for duplicate painted fasteners. Attach trim, lining and raised details to the same moving surface. A rigid band across the bottom will hold the whole hem still.

## Make the Layers Move Together

1. Fit the body and the grip first. Measure the real sole, knee and elbow paths on the saved rig. Include a bent knee, the trailing heel, a deep landing and a twisted torso. Keep the body and carried objects as collision shapes.
2. Fit a coarse simulation mesh or joint lattice to each cut. Preserve the original folds as local offsets. Simulate gravity, inertia, bending and drag at fixed time steps. Anchor only the sewn or pinned areas. Let broad folds travel toward the hem and give the loose corners a faster response. Keep enough stiffness along the weave to prevent stretching.
3. Solve from the body out. Give the next layer the thickness of the previous one plus room for the raised trim. Check both legs separately. Share contact motion across neighboring folds so a knee cannot punch a hole between two samples. Check the outside after smoothing and skinning.
4. Start with zero wind. Movement through still air can lift the back, but the front panel should settle under its own attachment when the body stops. Sweep the supported wind range and check a value between samples. Keep the same world direction when the camera turns.
5. Warm up looped motion until it repeats. Compare position and velocity where the last sample meets the first. For jumps, keep both feet planted during the crouch. Let the hem lag on takeoff, rise on descent and settle after the feet land. Use the same clock for the body, cloth and ground.

## Check the Delivered Result

- Inspect the bare rig in the target engine, then the enhanced viewer. Disable optional wind data and repeat. Both versions need a seated neckline, covered knees, visible shoes and an intact grip.
- Watch a full turn through Walk, Run, both limp sides and each available intensity. Test transitions, slow playback, pause, reverse scrubbing and a restored link. Check jumps at the extremes of height and length. Watch at normal distance, then zoom in on the clasps, embroidered edges and cuffs.
- Record the number of frames and contact pairs sampled, worst penetration, planted-foot drift, anchor error and hem travel relative to the moving anchor. Compare the same cameras and poses. Distinguish intentional hidden overlap from visible clipping. A still turnaround cannot establish motion accuracy.
- For a game, bake the result into the rig or a compact cache. Measure frame cost with the intended number of characters on the target device before recommending a runtime solver. Keep the editable source private. Follow [Track Export](publishing.md#export-cloth-and-jump-tracks) for approved viewer copies.
