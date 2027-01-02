# Cloth in Motion

## Use Zero Stiffness for Fabric

Follow the [zero stiffness default](../skills/l2-cloth-physics/SKILL.md#start-every-fabric-with-zero-stiffness) for every fabric layer. Record zero bend and zero shape recovery for the solver, guide lattice, lining and trim. Inspect effective forces as well as slider values. A hidden tether to the fitted mesh can hold a panel rigid even at zero bend. Preserve length with constraints and let weight load the seams. Use mass, drag and contact to distinguish cloth types.

Check at the seam, a quarter of the way down, the middle and the tips. In calm air, displace a loose fold and release it, then accelerate and stop its support. Compare the exported trajectories of neighboring strips and their trim. Investigate rigid movement, a motionless upper region or a spring back to the pattern. Distinguish a fully settled garment from an idle loop driven by continued support motion.

A robe can look right in the front view and still pass through a boot on the next step. Keep the original cast. Work on a separate rig and save the same front, profile, rear, low and three-quarter views before changing the fit.

## Fit Sleeves and Pants Independently

Use the approved outfit drawing to decide how much room to leave between the fabric and the body. Tailors call that room *ease*. Mark where the cloth follows the limb, where it hangs free and where it gathers. A fitted sleeve and relaxed pants can belong to the same outfit. Preserve intentional volume, asymmetry and the user's last approved fit.

1. Match the body and outfit sheets at the same pose and scale. Trace the front, both profiles where available and back. Mark the seams, folds and the top and bottom of each cuff. Label hidden edges as inferred.
2. Measure both limbs at the same distances along each segment. Cut a cross section perpendicular to the limb and record the garment width and depth over the body and any layers underneath. Compare the corresponding visible widths in each matched drawing. Record the target, measured difference and units for each view. Check the smallest gap around the section too. A correct width can hide a pinched inner seam.
3. Change the cut locally. Blend each adjustment into the next section. Keep the approved body, rig and other garments fixed. Compare before and after at the same camera, pose and scale. Verify protected parts on each export using their geometry and skin weights, or matching mesh hashes when the layout is unchanged.

| Garment | Where to Measure | What to Shape |
|---|---|---|
| Sleeves | Shoulder cap, biceps, inner elbow, forearm and just above each cuff where covered | Follow the arm taper. Remove excess puff at the biceps and above the roll separately. Leave room under the arm and inside the elbow. Keep the cuff seated with its rolled thickness, lining and stitching intact. |
| Pants | Waist, seat, crotch, upper and lower thigh, knee, calf and hem where covered | Keep the waistband seated and follow each leg separately. Leave room to sit and lift a thigh. For a trim cut, soften the contour with short folds at the knee or above the hem. Keep pockets, seams and straps aligned with the fabric. |

For example, the Dragonkin Alchemist needed a little more room from thigh to knee with the hem still snug. Once those pants were approved, the sleeves needed more taper above the rolled cuffs than at the biceps. Use each new drawing to set the proportions. A single scale factor for the whole outfit would change both decisions.

### Check the Fit in Motion

Check the underlayer, each garment and the full outfit on the animated body. Compare left and right at equivalent bends. Watch from the front, rear, both sides and below the arms. Inspect between keys, at transitions and across the loop. Include the actual clips, stride limits and supported cloth settings.

- **Sleeves.** Raise, reach, swing and bend each arm. Watch the armpit, back of the shoulder, biceps and inner elbow through the deepest bend and release. Check that the roll stays attached without sliding or opening. Look for brief flashes of skin or scales, especially with both arms raised in a jump.
- **Pants.** Watch the seat, inner thighs, knees and cuffs through a high step, longest stride, bent landing and recovery. Look for a stretched bridge between the legs, a sagging seat, ballooning knees, disappearing folds or a hem slipping through a boot. Recheck hand clearance and any stitched tail opening.

Fitted cloth should compress at the bend and relax on extension. Check the actual moving surfaces and inspect the worst frame in the player. Distinguish exposed skin at an open cuff from skin breaking through cloth. Repair local clearance, weights or folds and replay the failed frame and its neighbors. Preserve the approved gait. Repeat on the full export and the optimized model. Save the side, clip, phase, settings, minimum clearance or penetration and matched views. [Capture paired sleeve and pants views](quality.md#capture-the-export) when using the gallery.

## Measure Cloth Gaps and Clipping

Run the [moving seam check](garment-clearance.md#verify-moving-seams) on the same export. A sleeve can clear the body and sit close to the shoulder while a slit still opens behind it. Pair the material edges and check the entire join through motion.

A cloak can clear the arm everywhere and still hover above the sleeve. On the wizard, the median gap along the inside shoulder edge was 74.8 mm. After the cloth settled around the sleeve, the same 150 points per side measured 10.01 mm at rest. Those figures describe one cut at one scale.

Before fitting, mark the attachment lines, supported areas, designed openings and free panels on each side. Name the actual support under each area. A cloak may rest on a sleeve, raised trim or a strap. Measure over the dressed surface. Set the minimum clearance and the allowed spread of gaps in millimetres from the approved drawing, material thickness, ease and measurement precision. Give the clasp, shoulder edge and elbow separate limits when they need different room.

| Check | What to Measure | What Needs Attention |
|---|---|---|
| Clipping | Find the minimum signed clearance across each pair of posed surfaces, including lining, piping and raised details. Include free panels, neighboring equipment and folds that can cross. | Negative means penetration. Accept zero only at verified contact where allowed. A positive lower bound can establish clearance. Refine overlapping bounds with triangle tests before deciding. |
| Excess Space | Sample the inner face across each supported patch and along its edge. Use the same evenly spaced material points in every pose. Measure to the intended outer surface. Record the median, 95th percentile and peak for each patch in each pose. | A whole patch can float, a strip can lift or a single corner can peel away. Keep the worst pose for each statistic. Never pool sides, zones or frames. |
| Seams and Free Edges | Track matching points along sewn joins for opening and sliding. Follow loose fabric through lift and return. | Keep intentional openings and hidden joins within the approved cut. Leave free hems room to swing. Check for catching, persistent flare, detached trim and failure to settle. |

Use point-to-triangle distances on the facing support, or refine a dense sample of that surface. The nearest sampled support point gives an **upper bound** on the gap. If it exceeds the limit, refine the measurement and inspect the area. A clearance lower bound cannot establish a snug fit. An unsigned distance cannot rule out clipping. Exclude unrelated nearby surfaces and flag missing support instead of dropping those points.

1. **Rest.** Turn off wind and let gravity settle the outfit. Reopen the saved rest pose. Check both measurements before animation. Include the underside, inside edge and opposite shoulder. A convincing front outline can hide open space.
2. **Movement.** Repeat both measurements on the same clock after skinning, interpolation and cloth motion. Use every key, midpoint and loop seam. Include high reaches, deep bends, knee lift, takeoff, landing, transitions and wind reversals. Sample more densely around fast movement or near a limit. Allow documented lift during motion and check the return to resting limits after the force stops, without resetting the cloth.
3. **Repair.** Pin only real fastenings. Let gravity, fabric tension and local collisions shape the rest. Blend adjustments into the clasp and elbow. Carry the lining, braid and embroidery on the same material coordinates. Preserve the body, gait and free hem. Recheck the worst frames, their neighbors and the full sequence on each delivered mesh.

For animation use the [cloth measurements in the sample checker](stride-checks.md#check-cloth-support). Keep rest and motion results separate. A static inspection covers rest only.

## Keep Hanging Fabric Clear of the Knees

Use the [knee and heel checks](stride-checks.md#clear-both-knees-and-heels) with the full outfit and the [coverage check](stride-checks.md#check-what-the-cape-hides) with the cape hidden. Include lining and raised trim in the measured surfaces.

Design for the highest step in Walk and Run. Keep the front short, fitted or tucked above the path of both knees. Longer panels can hang beside or behind the legs if they stay clear as they swing. Check both halves of a split robe. A slit down the center can leave a flap directly over each knee.

Review each outfit from the front and both sides through a full cycle, first in still air and then with supported wind. Inspect the forward swing, peak lift and release at normal and maximum stride. A knee can push the whole panel into a bow without breaking through. Shorten, secure or move the fabric and replay the same steps. Preserve the gait. Fitted trousers creasing over a bent knee are expected.

## Find What Holds Each Piece

For a tailed character, [cut and stitch the opening](tails.md#cut-and-stitch-each-opening) in every layer the tail passes through. Let the hem flex with the tail base and bind the thread to the fabric. [Inspect the entire edge](tails.md#check-the-profile-and-clothing), especially underneath, at rest, at the limits of the swing and as the cloth settles.

Inventory **every textile** in the dressed model, including any tabs, side panels, sleeves, hanging ribbons, wraps, lining, sashes and narrow decorative strips. Give each independently moving piece a name. Record material weight, fastening, free area, collision neighbors, trim, movement test and fallback. Keep the inventory with the model so an omitted panel is visible at review.

Classify each region by how it is worn. Fitted cloth follows the body and creases at flexion. Gathered cloth compresses near its fastening. Loose cloth bends, lags and settles under gravity. Treat sewn reinforcement as an attached layer, with the same zero stiffness default. Keep rigid hardware separate. A garment can include several of these regions.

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
2. Fit a coarse simulation mesh or joint lattice to each cut. Use the fitted folds as initial conditions. Simulate gravity, inertia and drag at fixed time steps. Anchor only the sewn or pinned areas. Let broad folds travel toward the hem and give the loose corners a faster response. Constrain stretch along the weave without fixing the angles between adjacent faces.
3. Solve from the body out. Give the next layer the thickness of the previous one plus room for the raised trim. Check both legs separately. Share contact motion across neighboring folds so a knee cannot punch a hole between two samples. Check the outside after smoothing and skinning.
4. Start with zero wind. Let each loose piece settle under its own attachment when the body stops. Sweep the supported wind range and check a value between samples. Keep the same world direction when the camera turns.
5. Warm up looped motion until it repeats. Compare position and velocity where the last sample meets the first. For a standing jump, keep both feet planted during the crouch. [Check the cape and its trim](jump-checks.md#let-hair-beard-and-cape-settle) as the hem lags on takeoff, rises on descent and settles after the feet land. Use the same clock for the body, cloth and ground.

## Apply the Solver to Locks

Check [how the upper cape and hanging locks move together](stride-checks.md#move-hair-beard-and-cape-together) under gait acceleration. Repeat with the cape removed if that is a supported configuration.

For hair and beards use [Character Hair](../skills/l2-character-hair/SKILL.md#hair-physics). Transfer fixed time steps, wind, damping and collision handling to individual curved guides. Fit the [resting drape](hair-contact.md) on the current support first. Keep roots seated and preserve the bend of each curl. Measure movement of the visible locks relative to the head or jaw. Repeat the resting and released measurements after any change to the support garment.

## Measure Bending and Hem Shape

Test each **loose** panel in the inventory under a motion that should change its shape. Use an asymmetric knee lift or a turn and stop in still air, then a wind change when supported. Include a settled start and enough frames to see the response. A still pose or taut fitted sleeve has no minimum flutter requirement. Inspect fitted cloth for bending with the joint, local compression, seam contact and retained thickness.

Export the actual deformed surface after playback, including baking, skinning, collision correction and any optional modifiers. Save a JSON object keyed by the expected panel names. Each value has shape `frames × rows × columns × 3` in XYZ coordinates. Use at least three frames, three rows and three columns. Sample a consistent grid of attached edge, body and free hem from one side to the other. Prefer more rows and columns where there are folds. Follow the same vertices or barycentric material points through time. On a pointed hem keep the actual boundary contour and distinct neighbors. Include flexible trim in a second sample if it has its own mesh.

```sh
python scripts/deformation.py cloth walk.json --expect front sleeveL sleeveR --min-degrees BEND --hem-degrees HEM
```

Use the panel names from the inventory. Replace `BEND` and `HEM` with positive angular limits in degrees. Set them before revision using a rigid control, measured capture noise and an accepted moving sample with the same cut. These angles measure visible changes in shape. They are independent of the zero stiffness setting. Group pieces with similar cut and weight and test other materials separately. Keep the same sample paths, excitation and limits for retests. If a threshold has no approved control, report it as diagnostic.

The checker compares each material line to frame zero using unit edge directions after removing the best rigid rotation. It measures the RMS angular change in that line. The report gives the strongest lengthwise column and the free hem separately, with the 95th percentile over frames and the peak frame. Both must clear their limits. Translation, rotation and uniform scaling alone cannot pass. A bending strip with a frozen border fails the hem check. Test a known free fold as a positive control.

This measures whether the shape changes. Check the timing and quality visually. Sample local edge lengths against rest separately for stretch, pin drift in attachment space, clearance from each leg and alignment between trim and cloth. A shaking mesh or a torn seam can produce large angular changes. Reject those even when the motion test passes.

## Check the Delivered Result

- Inspect the bare rig in the target engine, then the enhanced viewer. Disable optional wind data and repeat. Check the neckline, knee clearance, footwear and grip in both versions.
- Watch a full turn through Walk, Run, both limp sides and each available intensity. Test transitions, slow playback, pause, reverse scrubbing and a restored link. Check jumps at the extremes of height and length. Watch at normal distance, then zoom in on the clasps, embroidered edges and cuffs.
- Record the number of frames and contact pairs sampled, worst penetration, planted-foot drift, anchor error and hem travel relative to the moving anchor. Compare the same cameras and poses. Distinguish intentional hidden overlap from visible clipping. A still turnaround cannot establish motion accuracy.
- For a game, bake the result into the rig or a compact cache. Measure frame cost with the intended number of characters on the target device before recommending a runtime solver. Keep the editable source private. Follow [Track Export](publishing.md#export-cloth-and-jump-tracks) for approved viewer copies.
