# Character Motion

Keep the approved still model and its camera study intact. Animate a separate copy so you can compare the finished character with the same artwork and Spin frames.

For layered costumes, read [Cloth in Motion](cloth.md). Preserve the same anchors, gait clock and leg clearance when adding wind or jump tracks.

## Fit the Skeleton

1. Set the ground at the soles. Use meters, +Y up and +Z forward for the viewer GLB. Mark left and right from the character's perspective. Record height and the heel-to-toe length of each boot.
2. Place joint centers inside the model using front, profile and rear views. Check the pelvis, hips, knees, ankles, toe pivots, spine, shoulders, elbows, wrists and neck. Test the full bend and twist of each joint before animating.
3. Keep hard plates and held objects rigid. Use separate pivots where plates overlap. Blend weights across flexible joints, normalize them and inspect the bent surface in clay and paint. Check the inside of bends for collapse, the outside for stretching and the seams for gaps. Secure each grip to its hand. Give loose cloth and hair enough clearance to follow the motion.
4. Compare the unposed, skinned copy with the approved still at every reference camera and through a full turn. Check proportions, silhouettes, textures, handedness and contacts at close range. Measure any changes from optimization using the [same snapshot method](tools.md#measure-every-snapshot). Correct unexpected offsets or lost detail before adjusting the animation.

## Build a Complete Cycle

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

## Vary Limp Intensity

Build a separate loop for each leg at each level. As intensity increases, shorten the time spent on the affected foot and let the other leg carry more of the load. Adjust knee flexion, step length and torso lean together. Compare adjacent levels at the same playback speed. Watch the transfer onto the stronger leg for a sudden drop or a sliding foot.

Use the [configured clip names](publishing.md#approve-an-animated-model). Measure loop distance and contact times for each take, including both default clips. Change intensity and affected leg midstride. Check that the planted foot stays in place and the upper body settles smoothly.

## Measure Foot Drift

Measure the exported, skinned sole at playback sample times, including between animation keys. Mark the planted interval for each foot. Follow the heel during heel contact, the planted sole during flat support and the ball or toe during push-off. Start a new interval when the pivot changes. Check swing and flight separately for clearance.

For an in-place clip, add `full loop distance × elapsed seconds / cycle seconds` to the contact point's forward coordinate. This puts the point in the ground's frame. For a clip that already travels in world space, use its world coordinates directly. Across a loop boundary, continue the elapsed time into the next cycle.

For each planted interval, find the largest horizontal distance from the first planted position. Divide by that boot's length and multiply by 100. Keep the maximum **below 2%** for each foot in each gait. A 25 cm boot allows less than 5 mm of drift. Report the worst value, foot, phase and sample count for each clip. Measure vertical gaps and penetration separately. Fix contact timing, placement or skin weights and repeat the check after export.

## Verify Playback After Export

Export a GLB 2.0 file with one embedded buffer, skinned geometry, the four base clips and any configured intensity variants. Use linear translation and rotation channels. Keep textures as embedded PNGs without metadata. Use simple letters, digits and underscores for rig and mesh names. Omit extensions, generator details and custom fields. Reopen the optimized GLB, repeat the rest pose comparison and check the same gait phases, foot measurements and loop seams.

Follow [Viewer Publishing](publishing.md#approve-an-animated-model) before distributing the file. Verify the following in the offline viewer, the staged gallery and the live release when applicable.

- At desktop and narrow widths, try **Walk**, **Run** and **Limp** with both affected legs at every available intensity. Pause, scrub, change speed, orbit, zoom and reset. Check several loops, then reload a copied link and compare its model, leg, intensity, pose and angle.
- Switch to Spin, a detail view and another model. Confirm playback stops, static models have no gait controls and returning to the animated model works.
- Open the local viewer without a network. On the Site, check that only the approved model loads motion, the GLB and playback script come from the intended Site and the downloaded GLB matches its approved digest. Check the console for loading and rendering errors.
- Report which files, gaits, views and devices were checked, the measured drift and any remaining deviations. Separate staged results from live results.
