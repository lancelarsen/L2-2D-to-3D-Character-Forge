# Character Motion

Keep the approved still model and its camera study intact. Animate a separate copy so you can compare the finished character with the same artwork and Spin frames.

For layered costumes, read [Cloth in Motion](cloth.md). Preserve the same anchors, gait clock and leg clearance when adding wind or jump tracks.

For each tail, [check the moving attachment](tails.md#verify-the-moving-tail) in every clip and transition. Record separate results for the side profile, garment fit and stitched opening. Watch from below as the hem follows the tail base through leg lifts and reversals. Check that each stitch stays on the fabric. Repeat after export with the actual playback settings.

## Protect the Rig at Long Strides

Require separate [fixed-length and socket checks](rigging.md#verify-fixed-lengths) on the evaluated rig. Any stretch or compression beyond numerical precision blocks release, even if the feet stay planted.

Read [Rigging and Joint Checks](rigging.md) for the exported point test. Measure both socket offsets relative to the pelvis as well as segment lengths. When one target is too far away, solve both legs together. Compute both ankle targets first. Lower the body once by the amount the supporting legs require. During recovery let the free foot rise. Keep the pelvis, chest, gear and cloth coordinated. Recheck the lowest edge of any carried object against the floor. If a staff dips, adjust the supporting arm while preserving its grip and orientation.

A stride control changes travel per cycle. A speed control changes the clock. For a longer run, split the requested gain between modest extra pose reach and longer flight. For example, if travel is 1.5 times the original and safe reach is 1.1 times, advance the contact phase at 1.5 / 1.1 times its original rate. End support at the original toe-off phase divided by that rate. Ease through flight to arrive at the next contact on time. Verify positive playback speed and no visible pause. Derive support windows from the actual clip. A walk with overlapping contacts needs its own solve.

Sweep the whole control range, including intermediate values. Check the same phase on both sides at each setting. If endpoints pass, a guard can still cross the shaft at an intermediate toe-off angle. Look for volume loss, boot sliding, foot twist and wind-driven intersections. Test saved links, pause, seek, reverse scrubbing, blends and consecutive loops in each target player.

## Fit the Skeleton

1. Set the ground at the soles. Use meters, +Y up and +Z forward for the viewer GLB. Mark left and right from the character's perspective. Record height and the heel-to-toe length of each boot.
2. Place joint centers inside the model using front, profile and rear views. Check the pelvis, hips, knees, ankles, toe pivots, spine, shoulders, elbows, wrists and neck. Test the full bend and twist of each joint before animating.
3. Keep hard plates and held objects rigid. Use separate pivots where plates overlap. Blend weights across flexible joints, normalize them and inspect the bent surface in clay and paint. Check the inside of bends for collapse, the outside for stretching and the seams for gaps. Secure each grip to its hand. Give loose cloth and hair enough clearance to follow the motion.
4. Compare the unposed, skinned copy with the approved still at every reference camera and through a full turn. Check proportions, silhouettes, textures, handedness and contacts at close range. Measure any changes from optimization using the [same snapshot method](tools.md#measure-every-snapshot). Correct unexpected offsets or lost detail before adjusting the animation.

## Build a Complete Cycle

For Jump, [build the load, release, flight, touchdown and recovery](jump-checks.md#build-and-measure-each-phase). Follow the foot pivots through both transfers. Test the airborne trajectory and each moving layer on the same exported clock.

For Walk and Run with layers or equipment, use the [stride checks](stride-checks.md). Supply the actual key times from the delivered clip. Inspect the midpoints and both sides of the seam. Include the moving supports for hair, beard and cape and the clearance of each knee and trailing heel.

Start and end on right heel contact. A cycle can contain one or more complete strides. Record the duration in seconds and forward travel in meters for the full loop. Use in-place motion for the viewer. Keep the pelvis free to rise, settle, shift sideways and rotate while the ground travels backward. Check the passage from the last sample to the first at normal speed and in slow motion.

| Clip | What to Inspect |
| --- | --- |
| `Walk` | Follow heel contact, loading, midstance, heel lift, toe-off, swing and the next contact. Look for a brief transfer of support through both feet and natural arm counterrotation. |
| `Run` | Check landing, compression, push-off, flight and recovery. Verify that both feet leave the ground and the trailing toe clears the surface. |
| `LimpLeft` | Shorten support on the character's left leg. Check the weight transfer, unequal step timing and recovery from both sides. |
| `LimpRight` | Shorten support on the right. Preserve the original handedness, carried objects and asymmetric costume. |

Carry the same checks from Walk into every gait. Time the shift of the pelvis to the planted foot. Let the knee bend as it takes the load and straighten gradually through push-off. Keep the gaze steady while the head follows the shoulders with a slight delay. Check that the hem clears the raised knee and settles behind it. Stop playback and compare the joints, cloth and equipment with the approved rest pose.

For each clip, inspect every angle through a full turn at the key phases. Watch complete cycles from the front, back, both profiles and oblique views. Inspect the soles from below. Check knee direction, hip height, shoulder movement, balance, grip, equipment clearance and loose surfaces. Look for intersections or snaps between keys and across the loop.

For multiple strides or uneven steps, add an optional `contacts` object beside `strides` in [the motion entry](publishing.md#approve-an-animated-model). For example, `"contacts": {"Walk": [0, 0.24, 0.5, 0.76, 1]}` describes two strides. Each value is a fraction of elapsed loop time. Alternate right and left contacts in strictly increasing order from 0 to 1, including the final right contact. Set `strides.Walk` to the distance traveled over both strides. Switch gaits during each step and check that the support leg stays the same.

## Check the Walk From the Front

Watch the approved walk and the new character at normal speed and half speed. Match the rhythm of the weight transfer while preserving the new character’s proportions, posture and load. A figure carrying a staff needs a different arm swing from one carrying a shield.

1. Follow the planted foot, pelvis, shoulders and eyes through both steps. Check that the shoulders absorb the transfer and the head responds without snapping or freezing. Keep vertical bounce, lateral travel and rotation separate. Check yaw and roll timing independently of side travel.
2. Track the midpoint of the eyes or visor and a visible point on the helmet or hat. A quiet neck pivot can still tip a tall crown too far. Measure the posed mesh after export. For a steady walk, investigate eye travel near or above the full hip excursion. Also flag a locked gaze. Tune the neck and torso in small increments and preserve a little follow-through.
3. Check the [loaded arm, grip and far end](held-props.md#check-the-whole-swing). Watch for a sliding grip, a stretching forearm, a hovering tip or a tip pinned to the floor throughout a carry. For a walking stick, restrict planting to its support phase. Verify clearance against clothing and the ground.
4. Compare each stride before and after. Recheck both feet, the loop seam, chin clearance, loose clothing and attachments. Verify untouched motions against their previous tracks. Add bounds for that character only after reviewing the result in motion.

Run `python scripts/gait.py stride.npz` on each exported stride. Supply scalar `seconds` and four one-dimensional arrays named `pelvis`, `shoulders`, `gaze` and `crown`. Use lateral positions in one unit and a common frame aligned with the path of travel. Sample uniformly in elapsed time from one heel strike to the next on that foot, excluding the repeated endpoint. Use at least 32 samples, preferably 120 or more.

Compare peak-to-peak spans as fractions of pelvis travel across differently sized characters. Positive `lag_ms` means the gaze shifts sideways after the shoulders. A flat trace has no measurable lag. Inspect weak correlations and asymmetric steps visually. A lateral phase difference does not measure the delay in head rotation.

## Check Hand Clearance

For a spell, [sweep the gesture against each gait](spellcasting.md#sample-the-moving-surfaces). Test the extreme points of each symbol. For the wizard, check that the fist stays closed through the hold and opens directly into the flat-palm push.

1. Save a complete cycle of each gait before editing. Capture the user's reported view and phase. Include both limp sides at every strength, jump takeoff through recovery, opposite arm swings, reversals, transitions and the last frame back to the first.
2. Sample both hands and forearms against both thighs, knees, lower legs, hips, clothing and equipment. Include the thumb, every fingertip and claw. Evaluate actual triangles after corrective shapes, animation, skinning, stride adjustment and cloth motion. Test the base layer and each outfit, minimum, normal, intermediate and maximum controls, and still air and opposing winds. Check a normal playback loop as well as paused frames.
3. Sample at playback rate or finer, including between keys. Subdivide fast and close passes or use swept collision tests. Use bounding boxes to rule out distant pairs. For candidates, check surface intersections and containment. Measure the closest separation or penetration in model units. A hand can disappear inside a thigh even when its wrist stays clear.
4. Require zero unintended crossings per side and variant. Identify any intentional contact and keep the test active on either side of that contact. Inspect the worst phases from the front, profile and a three-quarter view. Distinguish a camera overlap from penetration by inspecting another angle and the underlying geometry.
5. Preserve the approved rhythm, planted feet, shoulder sockets, segment lengths and grip. Adjust arm swing, elbow flexion and wrist orientation smoothly around the affected phase. Repeat the same tests after export on the full model and in the optimized player. Record clip, side, settings, sample count, affected frames, worst phase and clearance before and after. Report gaps in coverage.

## Inspect Moving Layers and Joints

Follow the [textile inventory](cloth.md#find-what-holds-each-piece) through the whole clip. Verify each loose surface in still air first and compare [two directions of bending](cloth.md#measure-bending-and-hem-shape). Review both [hand gestures](hands.md#pose-for-the-task) with equipment and effects hidden and restored. Keep a steady grip where the action calls for one.

Watch a complete loop from the front and both sides. Compare the same foot and phase before and after each change. Check every step in a multi-stride clip. A good average can hide a single bad frame.

1. **Waist and attachments.** Track the visible surface of each band, buckle and clasp in a camera aligned with the pelvis. Sample points visible in the approved pose. Compare their depth with the moving garment and report the largest fraction hidden per part and the frame where it happens. Exclude intentional overlaps and allow for depth precision. Collision tests alone can miss a seam that swallows a detail. Bind the tucked edge to the belt frame and blend back to the torso above it.
2. **Knees and ankles.** Follow heel strike, loading, midstance, heel rise, toe release and recovery. Look for a leg that stays crouched or snaps straight, a thigh that never trails the hip, and a planted boot that twists. Measure a ring of skinned boot vertices around each ankle in a plane perpendicular to the local shin. Compare its area with rest through toe-off. Check the silhouette too. A ring can flatten in one direction while spreading in another.
3. **Drape.** Measure width and depth at the hip, knee and hem in calm air. Compare with the approved silhouette and the space needed by the moving legs. [Check each knee against loose fabric](cloth.md#keep-hanging-fabric-clear-of-the-knees) through Walk and Run. Reject repeated forward kicks or bulges even if no triangles intersect. Check the longest stride, intermediate wind strengths and the loop seam.
4. **Sleeves and pants.** [Check fitted clothing](cloth.md#check-the-fit-in-motion) through every clip. Match views of both arms and legs at full bend and release. Inspect raised arms and the seat from below. Retest the worst frame on both exports.

Use the exported mesh in the target player. Check authored frames and interpolate between them. Keep a failing example for each new regression test. Rerun adjacent gaits and record which views, speeds and variants remain untested.

## Vary Limp Intensity

Build a separate loop for each leg at each level. As intensity increases, shorten the time spent on the affected foot and let the other leg carry more of the load. Adjust knee flexion, step length and torso lean together. Compare adjacent levels at the same playback speed. Watch the transfer onto the stronger leg for a sudden drop or a sliding foot.

Use the [configured clip names](publishing.md#approve-an-animated-model). Measure loop distance and contact times for each take, including both default clips. Change intensity and affected leg midstride. Check that the planted foot stays in place and the upper body settles smoothly.

## Measure Foot Drift

Measure the exported, skinned sole at playback sample times, including between animation keys. Mark the planted interval for each foot. Follow the heel during heel contact, the planted sole during flat support and the ball or toe during push-off. Start a new interval when the pivot changes. Check swing and flight separately for clearance.

For an in-place clip, add `full loop distance × elapsed seconds / cycle seconds` to the contact point's forward coordinate. This puts the point in the ground's frame. For a clip that already travels in world space, use its world coordinates directly. Across a loop boundary, continue the elapsed time into the next cycle.

For each planted interval, find the largest horizontal distance from the first planted position. Divide by that boot's length and multiply by 100. Keep the maximum **below 2%** for each foot in each gait. A 25 cm boot allows less than 5 mm of drift. Report the worst value, foot, phase and sample count for each clip. Measure vertical gaps and penetration separately. Fix contact timing, placement or skin weights and repeat the check after export.

## Verify Playback After Export

For a focused local revision, preserve the existing clips and deliver the requested gaits. Record their names, units, axes, floor, travel per loop and supported variants. Apply the gallery requirements when preparing a gallery release.

For the gallery, export a GLB 2.0 file with one embedded buffer, skinned geometry, the four base clips and any configured intensity variants. Use linear translation and rotation channels. Keep textures as embedded PNGs without metadata. Use simple letters, digits and underscores for rig and mesh names. Omit extensions, generator details and custom fields. Reopen the optimized GLB, repeat the rest pose comparison and check the same gait phases, foot measurements and loop seams.

Follow [Viewer Publishing](publishing.md#approve-an-animated-model) before distributing the file. Verify the following in the offline viewer, the staged gallery and the live release when applicable.

- At desktop and narrow widths, try **Walk**, **Run** and **Limp** with both affected legs at every available intensity. For **Jump**, [review the contact events and recovery](jump-checks.md#verify-playback-and-report-coverage) across supported heights and lengths. Pause, scrub, change speed, orbit, zoom and reset. Check several loops, then reload a copied link and compare its model, leg, intensity, pose and angle.
- Switch to Spin, a detail view and another model. Confirm playback stops, static models have no gait controls and returning to the animated model works.
- Open the local viewer without a network. On the Site, check that only the approved model loads motion, the GLB and playback script come from the intended Site and the downloaded GLB matches its approved digest. Check the console for loading and rendering errors.
- Report which files, gaits, views and devices were checked, the measured drift and any remaining deviations. Separate staged results from live results.
