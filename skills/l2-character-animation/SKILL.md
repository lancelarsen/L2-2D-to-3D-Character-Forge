---
name: l2-character-animation
description: Create, retime or repair character motion and animated visual effects. Use for Walk, Run, Limp, Jump, foot planting, gait transitions, held prop grips, free-hand gestures, standard and charged spells, projectile trails, fire, sparks and impact bursts.
---

# Character Animation

For every outfit, automatically run Character Forge’s `references/garment-clearance.md` procedure on the saved mesh and viewer copy. Check the entire garment against its moving supports at rest, at every key and halfway between keys. Include binding, embroidery, fasteners and openings. Block release on buried samples, missing clips, broken seams or visible gaps.


Use `$l2-character-anatomy` on representative frames and control extremes. Check joint centers, fixed segment lengths and local volume against the neutral model. Compare the two sides at equivalent loads. Follow the Forge guide in `references/anatomy.md`.

Start from a verified rig. Map the actual support sequence for the species or mechanism. Replace human heel strikes and alternating steps with its contact events. Identify forward, ground, scale, cycle duration, left and right contacts, toe release and total travel. Keep a clean copy of each approved clip. Adapt motion to body proportions, mass, carried equipment and personality.

For spoken performances, use `$l2-voice-acting` for the dialogue. Listen to the edited line for the word that carries the thought. Time the jaw to the actual syllables and let the gaze or gesture support that word. Avoid a head nod on every syllable. Recheck the gesture and mouth after a timing edit. In interactive scenes, test a delayed response so the character waits for the player before reacting.

Check the neutral figure and matching left and right bind lengths before recreating gestures. Use the signature pose sheet for attitude and contact. Fit the hands to props or spell sockets without changing segment lengths. Preserve the neutral bind when applying a posed reference.

## Author the Motion

Check the transitions that change support. In a pivot, plot each planted foot in world coordinates and show which foot lifts and replants as the body turns. In a recoil, watch sole height through the return to locomotion. For a forward leap, compare horizontal and vertical travel on the same timeline. Advance during ascent, through the apex and into landing unless the action calls for a hover. Check normal speed from the side before adding effects.

For a hit and recovery sequence, test the same location from opposite directions and different locations from the same direction. Check the reaction against the incoming motion. Reuse the actual scattered pose for recovery. Scrub release, impact and reattachment, then play consecutive loops. Verify optional trails, light and sound follow their owner and reset without changing the base motion.

Check the selected idle and action poses from the front, side and both rear turns. Trace shoulder, elbow and wrist together. If an elbow crowds the ribs or forces a sharp wrist angle, adjust the shoulder and elbow plane while preserving the intended hand position and segment lengths. Review relaxed fingers and the casting hand with effects off, then restore the effects. Recheck idle after adding gait clips.

For Walk, roll heel to toe, transfer weight over the stance leg, rotate pelvis and shoulders in opposition and keep lateral sway modest. Let the head follow the chest with restrained lag and a stable gaze. For Run, check support, flight, bent-knee recovery, opposite arm timing and landing under the body. A longer stride can spend more time airborne. Keep stance speed matched to ground travel and ease back into the next contact without freezing.

For Limp, specify the affected side and severity. Shorten its loaded phase and adapt trunk support without swapping the equipment.

Test both empty and equipped gestures through their transitions. Check thumb opposition, finger bends, soft pad contact and wrist continuity without glow. Keep an intentional grip steady. Validate the rig’s articulation with a separate flex exercise.

Review every loose panel through alternating knee lifts and a stop in still air. Check both sleeves, hems and trim for local bending and a free edge that changes shape. Watch each layer settle under gravity. Fitted cloth can crease with the joint.

## Animate Projectile and Impact Effects

For character VFX, read `references/animated-effects.md` in Character Forge using the location under Shared Tools. For an effects-only pass, keep the approved rig and timing fixed. Compare the same frames with effects off and on.

Follow the emitter from its socket into world space at release. Base the trail on the path already traveled. Start the burst once at confirmed contact and let its layers age independently. Check the hit, a miss, a repeat and a reset at game speed from the side and the player's view. Separate what the exported asset plays from what needs a runtime shader or controller.

## Cast With the Free Hand

Check each hand's current job. Leave the loaded arm and staff on their approved tracks. Layer the spell on the available arm after evaluating the gait. Give the spell priority over the running fist and idle clench until recovery. On completion, cancellation or interruption, restore the current underlying pose and respect any new hand assignment.

For a drawn spell, close the fist before the first mark. Drive the knuckles and the leading light along the same timed path. In both modes the wizard draws a circle for Fireball, a peak-up triangle for Ice Bolt, an open lightning-shaped Z for Lightning Bolt and a square for Wall of Force. Start the flare and the hold together on the final mark, including the last tip of the open bolt. Form the spell inside the symbol.

For the wizard, change only the time between the last mark and the start of the push. Hold the approved fist for one playback second normally or three seconds when charged. Include the flare in that time. Keep every finger and the thumb closed through push onset while the elbow draws back slightly. Continue the gait, staff swing, hair and cloth throughout the hold.

Drive the elbow forward and open the hand in one motion. Skip the palm-up windup. Extend all four fingers, separate the thumb and push with a flat palm facing away from the caster. Satisfy the game's open-hand confirmation interval before release. Keep the palm flat through follow-through, then recoil and blend back into the moving pose. Review in profile with effects hidden. Both wizard pushes take 0.42 seconds.

For charged casts, triple each linear dimension of the released effect. Keep the hand pose and launch speed unchanged. Allow room for the enlarged core along the aim line and check it against the opening fingers. Lock the launch point and forward direction for straight shots. Keep them level through the stride and aim the trail back along the same line. Inspect from the side and above. For Wall of Force, triple the side length when charged, keep the base on the ground and hold the deployed corners fixed as the hand recovers.

Shift the cast through both steps, arm reversals, takeoff, apex, landing and the loop seam. Compare the grip with casting off at matching phases. Recheck the thumb against the bracer and the sleeve trim against the cloak after every arm adjustment. Follow `references/spellcasting.md` in Character Forge.

## Pose Free Hands During a Run

For a human running gait, curl each free hand into a comfortable fist with the palm toward the torso. Roll around the forearm relative to the chest. Keep the wrist pivot and arm swing fixed. Bring spread fingers together as they curl and let the thumb settle outside the fingers. Check the thumb halfway through the transition as well as at both ends. A closed gauntlet needs only the roll.

Check each hand separately. A weapon, shield, staff, spell or other active gesture keeps control of that hand until all its actions finish. Keep the Dragonkin's approved running motion. Confirm the rig and its palm axes before enabling this behavior on another character.

Restore the original joint rotations before the mixer runs again. Use the Run blend weight, preserve manual choices and release the pose on leaving Run. Verify both sides with empty hands, one or both hands occupied and a hand switching tasks. At matched phases, compare grip, prop and wrist transforms with the setting on and off. Check hand clearance through the full stride.

## Carry a Staff

Author the loaded arm swing separately and retain the original empty-hand tracks. Keep one grip location, fixed arm lengths and a comfortable wrist bend. Adjust the elbow path and shaft pitch together. Follow `references/held-props.md` in Character Forge.

For a low carry, check the lowest point against both ends of the approved clearance range through Walk and Run. Check crouch, takeoff, free flight, touchdown, compression and recovery in Jump. Allow a smooth rise and return. A planted support needs explicit contact windows. Recheck both ends, fingers, cuff, elbow, knees, boots, equipment and cloth between keys and through the loop.

## Build and Check a Jump

Follow the Forge guide `references/jump-checks.md`. Separate vertical rise from forward travel and assign each to one motion source. Map crouch, last toe contact, apex, first touchdown, deepest landing bend and recovery. Fit the arm drive and knee lead to the character. Check the staff tip and hand effects through release and impact.

Reopen the delivered motion. Test both soles between keys, the heel and toe pivots, vertical speed through each transfer, and the hair, beard, cape and gear through recovery. For a two-foot standing loop, use the optional `jump` plan in `scripts/stride_checks.py`. Report any missing phase or contact check.

## Check Sleeve and Pants Fit in Motion

Start with the approved cut at rest. Check both sides through every available clip and transition, including idle, reaches, Walk, Run, both limps, takeoff, peak jump and landing. Scrub between keys and test stride limits. Inspect raised arms from below and lifted thighs from both sides. For gallery models, append `--fit` to the capture commands in `references/quality.md`. Follow `references/cloth.md` for the full checks.

Watch the shoulder, armpit, biceps and inside elbow for skin breaking through or a cuff slipping. Track the waistband, seat, inner thighs, knees and hems for bridging, ballooning or pinching. Folds should compress and release with the joint. Recheck hands, boots and any tail opening. Keep the approved gait and other garments fixed.

Record the worst view, side, phase and clearance. Correct the cloth locally, then replay the same frames and neighboring poses on the full export and optimized player. Compare approved garments before and after at the same scale.

## Keep Hanging Fabric Clear of the Knees

Use the Forge guide `references/stride-checks.md` for Walk and Run. Test each key, each midpoint and the loop closure on the reopened export. Track the surface around each kneecap against both boots, the opposite leg, hands, swinging book, pouches and every loose panel. Include the recovering heel against the cape. Record the closest pair, side and phase for each gait and wind setting. Investigate overlapping bounds on the actual triangles.

For each outfit, review full Walk and Run cycles from the front and both sides. Check both knees at peak lift and through the forward swing, including frames between keys and the longest supported stride. Start with wind off, then repeat with supported wind settings. Watch for side panels swinging across the front.

Reject a loose hem, sash or tabard that either knee catches, kicks forward or pushes into a bulge, even without clipping. Keep the approved stride. Shorten, secure or move the offending fabric and replay the same frames on the export and in the player. Record the side, phase and worst view. If the user requires a long front, preserve the design and check for local folding, release and settling.

## Check Hand Clearance Through Every Gait

Test both hands and forearms against both legs, hips and every clothing layer throughout Walk, Run, each Limp side and intensity, Jump and any transitions. Include palms, thumbs, fingers, claws and carried gear. Sample the exported moving surfaces after skinning, corrective shapes, stride adjustments and cloth motion. Include frames between keys, loop boundaries, control extremes, intermediate settings and wind from either side.

Require zero unintended crossings in every tested variant. Resolve possible overlaps on the actual surfaces and inspect the closest frames from the front, side and an oblique angle. Record the side, phase, settings, minimum clearance or penetration and number of affected frames. Repeat on the full model and the optimized player. Follow the hand clearance procedure in `references/motion.md`.

## Animate Each Tail

Follow the Forge guide in `references/tails.md`. Anchor the root to the pelvis or corresponding body segment. In locomotion, swing the tail from side to side with the gait. Let the middle and then the tip follow the base with increasing delay. Tune the arc to the tail's mass and the movement. Check both limp directions, jump takeoff and landing, idle and gesture recovery where present.

Measure the exported tail tip relative to the pelvis across a complete gait cycle. Record left and right extrema and the timing of reversals. Require travel to both sides unless the design calls for a constrained or asymmetric motion. Inspect the back, overhead and side views through the loop. Keep the widest section at the body, the taper smooth and any dorsal ridge centered. Repair visible seams, rolling spines, sliding scales and clipping before delivery.

Check each exported join in clay and paint at rest and throughout every clip and transition. Pause at both swing extremes, the center crossing, maximum flexion, high steps and landing. Inspect the evaluated skin and cloth between keys. Record three independent results for each tail. If no clothing crosses the root, document that in both clothing checks.

- **Root profile.** Trace the side outline from the back through the first bend, with the root exposed and dressed. Reject a hump, dip or sudden change of slope even when the width tapers correctly.
- **Garment fit.** Check the underlayer and each outfit from the side, rear and three-quarter views. Reject bunching, a bulky rim or pinching even when nothing clips. Check that the fabric settles after the tail reverses.
- **Stitched opening.** Every layer the tail passes through needs a fitted cutout stitched all the way around. Watch from behind and below as the hem flexes with the tail base. The stitches must stay on the same fabric through each swing. Sample the full band for crossings and record the results. Fix any sliding thread, gaping or sharp pull from a raised thigh.

Save the worst frame, camera, layer and motion settings. Fix the underlying shape, weights or cloth fit and repeat all three checks on the full export and optimized player before approval.

## Verify the Visible Bend

Track each kneecap and other visible hinge landmarks against their own pivots using `scripts/joint_landmarks.py` and `references/rigging.md`. Sample the evaluated skin after all solvers through support, swing, peak flexion, landing, transitions and the full control range. A sliding cap must move relative to both adjacent segments. Check the opposite crease and preserve the approved limb lengths. Repeat on the optimized playback asset.

## Verify Hair and Beard Motion

Drive each layer from the moving attachment even in still air. Compare hair and beard tips in head or jaw space and the cape hem in chest space. Check the hair against the moving cape and the beard against the moving collar and clasps. Inspect their relative motion at foot contact, lift, reversal and the loop seam.

When long locks are simulated, use `$l2-character-hair` and the Forge guide `references/hair-contact.md`. Start in still air. Save the fitted rest pose, isolate an impulse on each layer, reverse the wind and release it. Measure the return without a reset or a forced final key. Inspect independently moving tips, root drift and surface folds between samples in the delivered clips and live simulation. Test supported head turns, tilts, gait starts and stops. Label wind on a stationary body separately from character motion. A camera orbit only changes the view.

## Verify Playback

Keep playback rate independent of stride distance. Fit locked hips and fixed limb lengths before adjusting the floor. Measure each planted contact in ground space and require drift below 2% of that foot or boot length. Sample intermediate slider values, both limp sides, slow playback, pause, scrubbing, switching and the loop seam. Retest the exported player and report the worst phase, units and unresolved contacts.

## Keep Joint Distances Fixed

Never stretch or shorten a rigid segment to reach a target. Lock each adjacent joint pair to its approved bind length on both sides throughout motion. Keep hip and shoulder sockets anchored to their parents. Disable stretch IK, animated bone scaling and independent socket translation. Allow joint rotation and shared body travel. The distance from hip to ankle can change as the knee bends, but hip to knee and knee to ankle must each stay fixed. Apply the same rule to arms, feet and other rigid chains.

If a target exceeds reach, change timing, flight, joint angles or shared body position. Limit the requested reach if necessary. Check the evaluated pose after IK, blending and export across the entire stride range, including intermediate values and transitions. Block release on any length change beyond measured numerical precision or any detached socket. Report missing verification explicitly.

## Recheck Symmetry Last

Compare each side at matching points in the gait, including the stride limits. Check loaded, bent and extended poses on the saved and delivered rig. Review an intentional limp with equivalent test poses and preserve the different timing of each side. Follow the final symmetry checks in `references/quality.md`. Resolve mismatches and missing coverage before sign-off.

## Shared Tools

For the full suite, locate `l2-2d-to-3d-character-forge` beside this installed skill or two levels above this file’s directory in the source checkout. Read `references/reference-set.md`, `references/hands.md`, `references/cloth.md`, `references/motion.md`, `references/rigging.md` there for the detailed workflow and available tools. Resolve suite commands from that root. If installed alone, follow the steps above with the project’s own tools. State which measurements you could verify. Keep the task scoped to the requested work.

## Finish Each Character Turn

Follow the user's standing GitHub instructions, including for skill-only edits. When authorized, run the relevant checks, commit only this turn's changes, push to each owning GitHub repository and verify the remote commit before replying. Skip empty commits. Respect local-only requests and report any work left unpushed.

If the user has configured a private character source backup, follow its end-of-turn instructions too. Include new or revised originals and editable files from this turn, even outside the project checkout. Verify the private destination and the remote commit. Keep private assets out of shared skill repositories.

For temporary viewer checkouts, follow `$l2-model-viewer` before opening Site source. Use a detached worktree that shares the permanent viewer's Git history.

After verifying all required GitHub commits and backup contents, remove this turn's disposable staging files, downloads and test restores. Recheck exact paths and contents first. Preserve originals, deliverables, evidence, shared work and anything changed, unexpected or linked. If verification fails, keep the files. Confirm cleanup and report any leftovers.
