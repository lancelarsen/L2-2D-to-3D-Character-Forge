# Animated Effects From Release to Impact

Start with the moment that looks wrong. If the fire looks pasted on during a throw, inspect the last held frame and the first free frame in profile. If the explosion hides the hit, watch the first few frames from the target's view before adjusting particle count.

## Keep the Action Intact

- Save the approved motion and a clean replay. Fix the camera, playback times, random seed and exposure for comparisons. Hide the effect to check hand contact, the projectile silhouette and planted feet. Preserve approved body, hair, cloth and equipment tracks during an effects pass.
- Write down what drives each phase. A pouch socket can carry a prop until pickup, the palm can carry it until release, and the projectile can carry the flame after release. Sample the outgoing world transform at each handoff. Apply root travel once. Watch for a second copy in the hand or bag.
- Let aim and flight follow the attack design. For a thrown object, sample the arc including movement at release. For a straight spell, preserve its launch direction. Check that a moving caster can turn away without steering an unguided shot.

## Give the Flame a Direction

Keep the base attached to the fuel. Make the hottest region small enough to see the prop. Break the cooler tips into moving filaments. Vary their length, phase and curl. When the hand accelerates, let the tips lag, then rise again as the hand slows.

Build the wake from earlier positions along the flight path. Taper it with age. For a forward shot, project each lit trail segment's leading edge onto the local direction of travel. A positive distance ahead of the emitter can expose a backward trail even when its center is behind the projectile. Check the whole segment through turns.

For a texture that visibly snaps on repeat, scroll two samples half a cycle apart. Fade each sample to zero as its coordinates wrap. Keep displacement small at the base and move the detail toward the tips. Scrub across the wrap to check continuity.

## Stage the Hit

For live collision, sweep the projectile relative to the moving target across each time step. Include partial steps at release. Use the earliest valid contact once. Anchor a free burst there in world space. A dodge must suppress the player hit and its burst. A later wall hit can have its own response. Label a staged contact in a baked preview.

| Layer | Motion and Timing |
| --- | --- |
| Flash | Place a short flash at contact. Reduce its size or duration if it hides the direction of the hit. |
| Flame | Fan out along the contact normal, then curl upward as the initial impulse fades. Let the bright core cool before the last sparks disappear. |
| Sparks | Stagger births, speeds and lifetimes. Slow the outward spray, let gravity bend the paths and cool individual embers from yellow to orange. |
| Smoke or Dust | Let softer, broader shapes expand and thin. Check transparent edges, sorting and visibility against light and dark backgrounds. |

Borrow timing across materials selectively. Sporecap's mushroom toss pairs a fast spray of grains with a slower pollen cloud. Bolt's skull uses that initial spread, then adds buoyant flame and falling embers. Match the material to the attack. Particle counts and burn times depend on the shot.

## Compare Revisions

Change one cause at a time. For Bolt, the useful sequence was flame shape and color, motion through release, the spread at impact, then cooling. Preserve the strongest version of each phase. A brighter hit can look better in a still and hide the embers in motion. Compare the previous and revised playback side by side with the same seed, including the first moment the target becomes visible again.

## Verify the Replay

1. Compare the held pose, release, flight, first contact, peak and fade at matched times. Watch at game speed first. Use slow motion for the handoff, gaps and flicker. Check both lead sides and supported moving or airborne variants.
2. Replay a hit, a dodge and the next attack with uneven frame times. Check one hit per intended contact, no stale burst, and a clean return to the equipped pose. For a jumping throw, check support at takeoff and landing and compare sole heights at the apex and release.
3. Drive repeatable shader motion from playback time. Use elapsed time since contact for cooling. Pause, seek backward and replay the same frame. A shader using global time can keep moving while the clip is frozen.
4. Reopen the exported asset and run the target viewer or engine. Report which effects depend on live logic. For XR, check both eyes, near clipping and frame time during overlapping bursts on the target device. Identify untested views explicitly.
