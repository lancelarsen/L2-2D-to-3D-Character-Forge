# Cast With the Free Hand

For the released projectile, trail and hit response, follow [Animated Effects From Release to Impact](animated-effects.md). Keep the approved drawing and casting gesture intact during an effects pass.

Watch the cast once with effects off. For a drawn spell, the hand alone should show which symbol the player draws, when the fist opens and where the palm pushes. Turn effects back on at the same times. The visible stroke should end at the knuckles, the completed outline should flare, and the spell should form inside it before release.

## Decide Which Hand Can Cast

Record anatomical left and right, forward and up, the target, the shot direction and the player's required gesture. Use the game's hand landmarks and confirmation time when available. A beam with assisted aim may use a different direction from a projectile. Keep the raw palm direction and the intended correction separate.

1. Evaluate the unmodified movement, equipment and normal hand settings at the current time. Save those poses. A held item or another active action reserves its hand. Decline a cast that needs an occupied hand unless the design explicitly transfers or stows the item.
2. Apply the gesture only to the available arm. Let it take priority over automatic run fists, idle clenches and the selected resting palm direction. Continue evaluating the underlying gait. A hand can have several active owners. Clearing one must leave the others intact.
3. Restore saved transforms before the next mixer evaluation. A constant track may skip a write. Test pausing, seeking backward, repeated seeks and interruption. On recovery, return to the current gait and hand settings, including any changes made during the cast. Do the same on cancellation and replay.

## Trace the Symbol With a Closed Fist

Use the approved mapping for the original wizard. For another character, confirm the gesture, stroke order and release behavior from that project's controls. Keep direct casts that skip tracing when the game calls for them.

| Spell | Draw With the Fist | When the Stroke Finishes | Flat-Palm Push |
|---|---|---|---|
| Fireball | Close a circle. | Ignite the rim, then grow the fireball inside. | Send the core straight ahead with the flame trailing back. |
| Charged Fireball | Close the same circle. | Hold the fist closed for three seconds from circle closure while the fire builds. | Release a fireball three times the usual diameter along the same straight path. |
| Ice Bolt | Close a triangle with its peak up, like a mountain. | Light the three edges, then form the crystal inside. | Launch the crystal point first along the aim line. |
| Charged Ice Bolt | Close the same triangle. | Hold the fist for three seconds as the crystal grows. | Launch a crystal three times the usual size, point first. |
| Lightning Bolt | Draw an angular Z with a sharp return and a downstroke like a lightning bolt. Leave the ends open. | Flash the zigzag, then gather arcs around its center. | Send the leader forward. Branches and flicker can move around its path. |
| Charged Lightning Bolt | Finish the zigzag at the bottom tip. | Hold the fist for three seconds from the last mark. | Triple the span and thickness of the arcs. Keep the leader on course. |
| Wall of Force | Close a square. | Illuminate the corners, then form a smaller seal inside. | Expand it into an upright square in front of the caster and hold it there. |
| Charged Wall of Force | Close the same square. | Hold the fist for three seconds as the seal grows. | Triple both the width and height of the wall. Keep its base on the ground. |

1. Close the available hand before the first mark. Hold the approved fist, including the thumb, through the last point. Record the tracing landmark and any deliberate gap between the knuckles and the light. The wizard traces with the midpoint of the middle and ring knuckles on his left hand. His right hand carries the staff.
2. Define a reachable plane in front of the casting shoulder. Let it follow the character during the stroke. Keep the drawing upright in the intended aiming frame when the camera or chest turns. Store the ordered points in this plane so running and jumping move the whole unfinished symbol together. Check orientation from the player's side as well as the facing camera.
3. Drive the arm target and visible stroke from one path and one spell clock. Reveal only the portion already drawn. Ease speed around a vertex while still hitting it. Split wide glowing strips at sharp corners to avoid folded triangles and bright spikes. Rebuild the same partial stroke on backward seek.
4. Solve to the knuckles. Include the rotated wrist-to-knuckle offset in the forearm reach, preserve both bone lengths and keep a stable elbow bend direction. Test the far corners before committing to the size and placement. If the wrist reaches a corner but the fist misses it, correct the hand offset. If the arm straightens too far, bring the plane closer or resize the symbol.
5. Trigger the flare on the final point, including the open zigzag. Begin forming the core only after the flare starts. Keep the wizard's fist closed as the spell forms inside the symbol. His player gesture goes directly from fist to forward push. Skip the palm-up windup. Inspect the transition in profile, especially during Jump.

### Check the Stroke Independently

Sample the first and last marks, each corner, the intervals between them and the fastest parts of the curve. In the drawing plane, compare against the approved shape and stroke order. Check radius around the intended center for the circle, edge order and apex for the triangle, equal sides and right angles for the square, and the open endpoints and direction changes for the bolt. Check closure only for closed paths. A wrong curve can drive both the hand and the light perfectly.

Use `trace_fist` in [spell_gesture.py](../scripts/spell_gesture.py) with matched samples in the drawing plane's 3D frame. Supply `target_mm` from the approved stroke at each time, `ink_mm` from the visible leading edge and `knuckles_mm` from the posed hand. Each is an ordered array of XYZ points. Set `offset_mm` to the declared XYZ vector from knuckles to light, in the same frame. The wizard used a 27 mm forward offset. Keep any additional separation visible in the results.

Pass the approved fist's local finger quaternions as `closed_xyzw` and the same ordered joints per sample as `fingers_xyzw`. Include the thumb, even when Auto Run Hands supplies a fist. Record the worst sample time and joint. A single curl value can hide an opening thumb.

## Move From Charge to Release

### Time the Closed Fist and the Push

The last mark starts the hold. For the wizard, count the flare and the growth of the spell inside that hold. Keep the thumb and all four fingers in the approved fist through the first instant of forward drive. The elbow can gather, the body can move and the staff can follow its carry. Start opening the hand as the arm drives forward. Go straight to the outward palm without a palm-up pose or a pause between opening and pushing.

These times apply to all four wizard spells. Use the target game's gesture and clock for a different caster.

| Event | Standard | Charged |
|---|---:|---:|
| First mark with fist closed | 0.72 s | 0.72 s |
| Last mark and start of flare | 2.34 s | 2.34 s |
| Start of push | 3.34 s | 5.34 s |
| Flat-palm release | 3.76 s | 5.76 s |
| End of playback | 5.80 s | 7.80 s |

Extend only the one-second hold to three seconds. Both pushes take 0.42 seconds. Keep the stroke, push, flight speed and recovery at their usual pace. Compare the two versions by event. For instance, 2.84 s and 3.84 s show the respective halfway points of the hold. Compare releases at 3.76 s and 5.76 s with the same gait phase and camera. Let the gait run continuously during live playback.

### Inspect the Hand in Profile

| Phase | Motion | What to Inspect |
|---|---|---|
| Hold | Keep the fingers and thumb closed. Let the elbow draw back slightly while the spell forms. | Compare all finger joints with the approved fist from the last mark through the start of the push. Check that the palm stays turned inward. |
| Push | Drive the forearm forward and begin opening the fist in the same motion. | Check the inside elbow, sleeve trim and cloak edge. Peak contact can occur here while the release frame looks clean. |
| Aim | Extend the fingers through each joint, spread them naturally and open the thumb. Bring the palm upright and face it away from the caster. | Confirm the gesture early enough to satisfy the game. Inspect the knuckles, heel of the hand and cuff opening. |
| Release | Push through the elbow with the palm flat and facing away from the caster. Keep it there through follow-through. | Check the last attached frame, the exact event and the first detached frame. Compare the palm normal with the first flight segment or the barrier's outward direction. |
| Recover | Let the arm recoil, relax the fingers and blend back into the underlying movement. | Follow the bracer past the cloak and belt. Check the first restored frame, stop and loop seam. |

Use the shoulder and elbow to place the wrist within reach. Preserve bind lengths. Solve the hand orientation in the moving parent's frame and unwrap forearm twist continuously. Share the turn through the roll joints. If the thumb base catches the cuff, vary the elbow plane, forearm elevation and rotation around the shot line. Recheck the entire sleeve path after each adjustment. Raising the forearm can clear the thumb while driving the trim into the cloak.

## Measure the Aiming Gesture

In a right-handed coordinate system, take the cross product of wrist-to-middle knuckle and little-to-index knuckle for the left palm. Reverse the sign for the right palm. Confirm the sign with a front view. Use world coordinates for the firing direction so a moving chest or a turning inspection camera cannot steer the shot.

Import `measure` from [palm_aim.py](../scripts/palm_aim.py) for each sampled pose. Pass `side` as `left` or `right`, `wrist` as an XYZ position and `fingers` as five chains in index, middle, ring, little, thumb order. Each chain contains four XYZ points from the base through the two bends to the tip. Supply `aim` and `forward` as directions in the same frame. Use the actual launch tangent for a second check. Keep all positions in one length unit.

| Measurement | Interpretation |
|---|---|
| `aim_error_deg`, `forward_dot` | Angular error from the target and alignment with the actor's forward direction. Check the direction sign as well as the angle. |
| `reach`, `straightness` | Each finger's projected reach along the hand and its straight-line span, each divided by that finger's chain length. A straight finger can still point sideways. |
| `depth` | Largest displacement of any joint or tip out of the plane through its own base parallel to the palm, in the supplied units. |
| `thumb_gap_widths` | Thumb-to-index tip gap divided by the width between the index and little knuckles. A pinch can override an otherwise open hand. |

For example, one game requires all four projected reaches to be at least 0.77. A thumb gap above 0.36 palm widths clears even an existing fingertip pinch. The forward dot product must reach 0.5 for firing. The detector needs at least 85 ms to confirm the open pose, plus frame sampling time. Read the target game's settings before applying these numbers.

For a flat release, also check straightness, joint depth and aim against the art direction and the intended push. Inspect the skinned hand edge-on. A horizontal palm under a flame can pass a finger extension check while pointing up. Confirm that the palm faces outward and the fingers point up for the wizard's push.

Check consecutive samples leading into the exact release event, then the hold and recoil. Use `confirmed_hold` in [spell_gesture.py](../scripts/spell_gesture.py) with clip-relative `times_s` ending at release, a Boolean `open_mask` combining every required gesture test per frame and the permitted interval `max_gap_s`. Keep the input clock precision. Compare the returned seconds to the game's confirmation time, allowing only timestamp rounding at equality. A failed digit, pinch, wrong direction or observation gap breaks the hold.

Check at input cadence and between animation keys. The wizard review sampled every 10 ms from 120 ms before release until 270 ms after. At that cadence, a failed observation 50 ms before release leaves at most 40 ms of confirmed hold. Check the post-release portion separately. Verify headset recognition separately.

### Check the Hold and Release Together

Use `charge_release` in [spell_gesture.py](../scripts/spell_gesture.py) after the stroke check. This measures a stationary fist even when the elbow draws back or the torso moves. For each cast, collect one continuous sequence from the exact last mark through the intended open follow-through.

1. Use clip-relative `times_s` starting at the last mark. Include the exact push onset and release. Supply their zero-based `push_index` and `release_index`. Set `max_gap_s` to the planned sampling interval. Resample a missing interval before passing the cast.
2. Supply the approved fist as `closed_xyzw` and every local digit rotation from the last mark through push onset, inclusive, as `fingers_xyzw`. Use the same rig order as `trace_fist`. The wizard uses 15 joints including all three thumb joints. Keep the wrist free to follow the arm.
3. Build `open_mask` for **all** samples from measured finger reach, thumb separation and outward palm direction using the game's thresholds. Check full flatness, aim and the absence of a palm-up windup separately. Compare the [staff hand](#protect-the-loaded-arm) at every sample, including the extended hold.

For example, with the wizard's samples starting at the last mark, the charged push and release fall at indices 300 and 342. Use measured event indices if the cadence changes. Here `palms` contains the results of `measure` for every pose and `local_digits` holds the corresponding joint rotations.

```python
from spell_gesture import charge_release

push, release = 300, 342
result = charge_release(
    times_s=times, push_index=push, release_index=release, max_gap_s=0.01,
    closed_xyzw=approved_fist, fingers_xyzw=local_digits[:push + 1],
    open_mask=[
        min(p["reach"]) >= 0.77 and p["thumb_gap_widths"] > 0.36 and p["forward_dot"] >= 0.5
        for p in palms
    ],
)
```

Check the returned measurements against the project requirements. A complete sample sequence can still contain a bad pose.

| Evidence | Required Result |
|---|---|
| `hold_s`, `push_s` | Match the approved durations separately. A late release cannot make up for a short hold. |
| `finger`, `early_open_sample` | Record the largest local rotation error, its sample time and joint name. Require the approved closed pose within tolerance and no early open sample. |
| `open_at_release`, `confirmed_s` | Require a valid outward palm at release and enough consecutive valid time immediately before it. A pinch or wrong-facing hand restarts confirmation. |
| `follow_s` | Sustain the palm through the planned follow-through. Report the first break even if the fingers reopen. |

For the wizard, 10 ms spacing gives 101 closed samples on the standard hold and 301 on the charged hold, counting both endpoints. The review allows at most 0.001° of local finger drift and flags a palm normal with an upward component above 0.70 between the final mark and release. In the last 50 ms before release through 270 ms after it, check for less than 0.01° of aim error and inspect finger straightness and depth. These are checks on the evaluated wizard rig. A different rig or input device needs its own tolerances.

## Protect the Loaded Arm

Compare casting off, casting on and casting cancelled at the **same clip time, wind, equipment and hand settings**. For an unchanged grip, compare the opposite arm, wrist, every gripping digit, mount position and orientation, staff root, tip and crown. Require identical evaluated poses when they use the same deterministic tracks. For an exported conversion, record the measured numerical tolerance. Compare orientations as rotations because opposite quaternion signs can represent the same pose.

Keep the original unscaled mount, grip height and loaded arm outside the cast controls. Save the approved carry before editing. Compare that baseline with each spell. Comparing only the new player's on and off states can miss a change shared by both.

For the wizard, evaluate the right arm at the current gait time with casting off, turn the left-hand cast on, then cancel it at that same gait time. Repeat through both hold boundaries, the middle of the extra two seconds, the push, release, recoil, charge toggle and loop. At the charged release compare with the carry at the gait time reached at 5.76 s. Comparing with the carry reached at 3.76 s can mistake normal staff swing for drift. Require zero change on identical deterministic tracks. Keep the full carry moving even when the casting fingers are still.

Use `grip_delta` in [spell_gesture.py](../scripts/spell_gesture.py) on each matched frame. Both `baseline` and `candidate` take two dictionaries. In `positions_mm`, map names to world XYZ for the shoulder, elbow, wrist, mount, root and both staff ends. In `rotations_xyzw`, include the arm, mount and prop orientations and every local finger rotation. Check the expected joint list against the rig first. The helper compares the supplied names and reports the largest position and angle errors separately.

Also check [contact and rigidity](held-props.md) in wrist space and tip clearance in world space. A staff can keep its shape while slipping in the palm. A hand can keep its grip while its whole arm moves off the approved track. Test both. Remove and restore the prop, try to cast while the free hand is busy and verify that the former hand pose returns.

## Sample the Moving Surfaces

Vary spell time independently of locomotion time. Sweep the cast through Idle, both steps and reversals of Walk and Run, and Jump preparation, takeoff, ascent, apex, touchdown, compression and settling. Hold release fixed and sweep the gait too. Include keys, midpoints, loop seams, transitions, wind from either side and the closest frames at higher sampling density. Check each supported outfit and loadout. Follow the [stride](stride-checks.md) and [jump](jump-checks.md) procedures.

Use the final deformed surfaces, including all skins sharing the same joints, corrective shapes and cloth tracks. Check the exposed hand and thumb against the cuff, hand against body and gear, sleeve and bracer separately against cloak and trim, and the entire staff against the moving figure. Include raised knees, loose cloth, hair and beard near the action. Keep intentional hidden joins separate from exposed intersections. Resolve close bounds on triangle interiors. Check the visible core gap separately from decorative sparks and glow.

Check each spell's own path. Include shoulder lift at the highest vertex, the far reach, each reversal, fist opening, maximum wrist bend, push and recoil. Sample the closest phases again after a change. Keep distances to hand vertices or simplified effect bounds labeled as estimates. For a close clearance, check the actual crystal facets or barrier surface against the posed fingers.

## Verify the Player

List each spell once. Place **Charged** between **Spell** and **Cast** and keep it available before casting. Start unchecked on a fresh visit. Save both choices in shared views and restore earlier charged links. Keep the setting when changing spells or stopping. Check the keyboard, touch, accessible label and scrub range in both modes.

Switch spells and toggle charge while paused and playing during a partial trace, charge, release, flight, barrier hold and recovery. Keep gait time, pause, equipment and hand settings. Preserve spell time for equal durations. When hold lengths differ, match progress through the hold and preserve time since the push or release. Rebuild the selected stroke and remove the previous light, particles, outline and barrier. A cast that has already launched uses its saved release pose. Hiding effects must leave both arms and the gesture unchanged.

Time the first live cast as well as scrubbing. At 0.5×, 1× and 1.25× speed, the wizard's three playback seconds take 6.0, 3.0 and 2.4 seconds of visible, unpaused time. Interpolate event crossings between presented frames and report the displayed duration separately. Keep effect lights in the scene at zero intensity when idle to avoid recompiling materials mid-cast. Keep the visible playback clock independent of the physics step limit. Pause, hide the tab, change speed and loop to check timing.

Compare each charged spell with its regular version at the same gesture phase, gait and camera angle. Check for a 3× linear size at release. Measure the fireball diameter, ice facets and active lightning branches separately from the glow. Scale the width of camera-facing ribbons along with their paths. Limit the wake to the distance already traveled.

Save the unscaled palm anchor at release. When a larger effect needs more clearance, move its center forward along the aim line while keeping the hand, grip and lateral offset unchanged. Recompute that distance from the saved anchor on every mode switch. Toggle twice and check that the original center returns exactly. Scaling the arm or repeatedly adding an offset can shift the launch or bury the effect in the fingers.

### Follow a Projectile

Sample the launch socket at the release time even when playback steps across it. Preserve the launch origin and outgoing direction in world space. After detachment, move the projectile independently of subsequent wrist motion. On seek, reconstruct the release at the matching gait time, including a wrapped stride. Clear stale effects on cancel or loop.

For the wizard's straight shots, start just beyond the casting palm and travel parallel to the character's forward direction at release. Keep the hand's initial sideways offset and height. Leave gravity, aim assistance and chest sway out of this trajectory. Measure the core or leading point separately from sparks, ice fragments and forks. Align the wake with the reverse flight direction. To show distance, move the review camera to a three-quarter view. Keep the same shot in every view.

Call `straight_flight` from [palm_aim.py](../scripts/palm_aim.py) with `origin`, `forward` and an ordered array of XYZ core centers starting at release. Use one coordinate system and unit throughout. Compare the maximum perpendicular error and launch offset against export precision and require positive travel at each step. Inspect a profile for drop and an overhead view for sideways drift. For a deliberately curved spell, compare the first segment with the intended aim and check the rest against its specified arc.

### Check a Stationary Barrier

Separate the push, expansion, settled hold and fade. Check that the wall forms ahead of the wizard and seats on the ground, even if he releases in midair. After deployment, compare all four world corners with the intended fixed square through the hold. Check center, orientation, size and bottom edge while the wrist recoils, the caster moves and the camera orbits. A fixed center alone can hide a rotating wall.

Keep the wizard's normal camera tracking and the user's zoom throughout Wall of Force. The wall can grow past the edges of a close-up. At a fixed gait time, scrub across release and toggle effects. Check that zoom and target stay unchanged, including after manual zoom. Select a wide oblique view separately for corner and ground checks.

For the wizard, compare the 2.15 m and 6.45 m squares in that same wide view. Raise the center to half the new height as the wall expands. After deployment, measure all four corners in world space, including both bottom corners at ground level.

### Review the Delivered Version

Compare the saved player at wide and narrow sizes with effects off and on. Inspect the front, both sides, behind the hand and the closest contact angles. Retain the asset and player hashes, spell, gait time, spell time, settings, minima, failed pairs and sample counts. Fix the worst frame and repeat adjacent frames and the full affected sweep. Report sampled coverage and omissions. Identify which motion is embedded in the asset and which runs only in the viewer. Keep game collision behavior and headset input tests separate from visual playback.
