# Cast With the Free Hand

At fireball release the viewer should see an open palm aimed along the shot. During charge the palm can cup the flame. Freeze both moments with the fire hidden. If the fingers still point toward the floor at launch, the charge pose has carried too far into the throw.

## Decide Which Hand Can Cast

Record anatomical left and right, forward and up, the target, the shot direction and the player's required gesture. Use the game's hand landmarks and confirmation time when available. A beam with assisted aim may use a different direction from a projectile. Keep the raw palm direction and the intended correction separate.

1. Evaluate the unmodified movement, equipment and normal hand settings at the current time. Save those poses. A held item or another active action reserves its hand. Decline a cast that needs an occupied hand unless the design explicitly transfers or stows the item.
2. Apply the gesture only to the available arm. Let it take priority over automatic run fists, idle clenches and the selected resting palm direction. Continue evaluating the underlying gait. A hand can have several active owners. Clearing one must leave the others intact.
3. Restore saved transforms before the next mixer evaluation. A constant track may skip a write. Test pausing, seeking backward, repeated seeks and interruption. On recovery, return to the current gait and hand settings, including any changes made during the cast. Do the same on cancellation and replay.

## Move From Charge to Release

| Phase | Motion | What to Inspect |
|---|---|---|
| Gather and Charge | Lift the elbow and turn the palm up. Let the fingers curl around the space beneath the effect. | Preserve a visible gap between the bright core and the pads. Inspect the fingertips and thumb web with the effect hidden. |
| Draw | Bring the arm back slightly. Roll the forearm before the forward drive. | Check the inside elbow, sleeve trim and cloak edge. Peak contact can occur here while the release frame looks clean. |
| Aim | Extend the fingers through each joint, spread them naturally and open the thumb. Bring the palm upright and face it away from the caster. | Confirm the gesture early enough to satisfy the game. Inspect the knuckles, heel of the hand and cuff opening. |
| Release | Reach through the elbow and hold the palm flat along the intended firing direction while the effect leaves. | Compare the palm normal with the first flight segment. Check the last attached frame, the exact event and the first detached frame. |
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

For a flat release, also check straightness, joint depth and aim against the art direction and the expected projectile path. Inspect the skinned hand edge-on. A landmark test cannot establish surface quality or headset recognition.

## Protect the Loaded Arm

Compare casting off, casting on and casting cancelled at the **same clip time, wind, equipment and hand settings**. For an unchanged grip, compare the opposite arm, wrist, every gripping digit, mount position and orientation, staff root, tip and crown. Require identical evaluated poses when they use the same deterministic tracks. For an exported conversion, record the measured numerical tolerance. Compare orientations as rotations because opposite quaternion signs can represent the same pose.

Also check [contact and rigidity](held-props.md) in wrist space and tip clearance in world space. A staff can keep its shape while slipping in the palm. A hand can keep its grip while its whole arm moves off the approved track. Test both. Remove and restore the prop, try to cast while the free hand is busy and verify that the former hand pose returns.

## Sample the Moving Surfaces

Vary spell time independently of locomotion time. Sweep the cast through Idle, both steps and reversals of Walk and Run, and Jump preparation, takeoff, ascent, apex, touchdown, compression and settling. Hold release fixed and sweep the gait too. Include keys, midpoints, loop seams, transitions, wind from either side and the closest frames at higher sampling density. Check each supported outfit and loadout. Follow the [stride](stride-checks.md) and [jump](jump-checks.md) procedures.

Use the final deformed surfaces, including all skins sharing the same joints, corrective shapes and cloth tracks. Check the exposed hand and thumb against the cuff, hand against body and gear, sleeve and bracer separately against cloak and trim, and the entire staff against the moving figure. Include raised knees, loose cloth, hair and beard near the action. Keep intentional hidden joins separate from exposed intersections. Resolve close bounds on triangle interiors. Check the visible core gap separately from decorative sparks and glow.

## Verify the Player

Sample the launch socket at the release time even when playback steps across it. Preserve the launch origin and outgoing direction in world space. After detachment, move the projectile independently of subsequent wrist motion. On seek, reconstruct the release at the matching gait time, including a wrapped stride. Clear stale effects on cancel or loop.

For a straight fireball, start at the casting palm and travel parallel to the character's forward direction at release. Keep the hand's initial sideways offset and height. Leave gravity, aim assistance and chest sway out of this trajectory. Align the trailing flame with the reverse flight direction. To show distance, move the review camera to a three-quarter view. Keep the same shot in every view.

Call `straight_flight` from [palm_aim.py](../scripts/palm_aim.py) with `origin`, `forward` and an ordered array of XYZ core centers starting at release. Use one coordinate system and unit throughout. Compare the maximum perpendicular error and launch offset against export precision and require positive travel at each step. Inspect a profile for drop and an overhead view for sideways drift. For a deliberately curved spell, compare the first segment with the intended aim and check the rest against its specified arc.

Compare the saved player at wide and narrow sizes with effects off and on. Inspect the front, both sides, behind the hand and the closest contact angles. Retain the asset and player hashes, gait time, spell time, settings, minima, failed pairs and sample counts. Fix the worst frame and repeat adjacent frames and the full affected sweep. Report sampled coverage and omissions. Identify which motion is embedded in the asset and which runs only in the viewer.
