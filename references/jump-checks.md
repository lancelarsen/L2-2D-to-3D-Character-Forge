# Jump Checks

The wizard's boots touched the floor correctly at the keys. Halfway between two keys, the soles went 0.61 mm underground. Always inspect the motion the player produces between poses.

## Preserve the Character

Start with the [approved rig and layers](stride-checks.md#preserve-the-approved-model). For a motion-only change, work on a copy and append clips. Keep the face review ID, linen or other base, bind transforms, sockets, skin weights, materials, removable parts and prior actions. Verify the active mesh references as well as the original buffers after export. Compare the bare face and the dressed and undressed neutral views before playback and again after switching layers and returning to rest. Score artwork only at matching poses and cameras.

Record the intended support sequence, duration, height, travel, root motion, scale, up axis and floor under the actual footwear. Decide who supplies horizontal travel and vertical rise. Applying a baked rise again in the engine doubles it. A standing jump keeps its ground stationary. Check barefoot contact separately if supported.

## Build and Measure Each Phase

For a two-foot standing jump, use the following sequence. For a running leap, split landing, nonhuman gait or stylized flight, map its actual support windows and trajectory before measuring it.

| Phase | Motion and Checks |
| --- | --- |
| Load | Start balanced. Keep both soles planted as the hips move down and back. Let the torso lean and the arms trail. Check the shoulder seams, beard, backs of the wrists and cape hem at the bottom of the crouch. |
| Push and release | Bring the hips over the forefeet. Extend the legs with fixed segment lengths. Roll through the balls of the feet and toes. Follow the actual tread as the pivot changes. Drive the arms up with bent elbows and relaxed wrists. Check the last grounded sample and the first clear one on each foot. |
| Flight and apex | Keep both soles clear of the floor. Check the rising knee against the book and pouches and the trailing heel against the cape. A slight lead in one arm and knee can break up a stiff, mirrored pose. Keep the eyes and hat stable through the change of direction. |
| Touchdown | Record first contact separately for each foot. In a forefoot landing, let the toes accept weight before the heels come down. Keep the pelvis moving down through contact. Inspect the next few samples for a second bounce, slide or toe penetration. |
| Compression | Follow the knees through the deepest bend after contact. Check cuffs, belt gear and the opposite leg again. The lowest point can occur well after both boots have landed. Keep the hands clear as the arms balance the body. |
| Recovery | Return to the starting stance under control. Let the body stop before the loose ends finish settling. Check the tail of the clip, the join and the start of the next cycle without a reset. |

For ballistic motion, choose a vertical track that represents the intended arc. The center of mass is best when available. Use the pelvis only if authored to follow that arc. At equal launch and landing heights, airtime `T` implies launch speed `gT/2` and rise `gT²/8`. For different heights add the linear height change to the parabola. Measure rise from takeoff, crouch from ready stance and compression from touchdown. Inspect speed on both sides of release and impact using actual sample intervals. The body continues moving while a toe is already planted.

## Check the Export Between Keys

1. Reopen the final model and any separate tracks. Evaluate all active channels, skinning, corrective shapes, wind and cloth on one clock. Use the sorted union of key times, every interval midpoint, both ends, the exact events and extra samples around contact changes and close passes. Repeat after retiming, compression or baking. Use the consuming player's interpolation.
2. Measure signed floor clearance from the lowest deformed point of each whole sole, including the toe and heel. Positive means air. Report the deepest penetration and the largest gap during support separately. During flight require positive clearance on both feet at every interior sample. A small positive gap just after release can be smaller than the allowed support error.
3. Measure [horizontal slide](motion.md#measure-foot-drift) on a fixed material point or small contact patch in ground coordinates. Start a new interval when the pivot changes and again when that foot lands. Keep each interval strictly below 2% of that foot's length. Record the worst foot, interval and time. The lowest vertex can change as the shoe rolls, so following that vertex index from frame to frame can hide slide.
4. If only intermediate samples sink, add rotation and position keys locally around toe roll, release and impact. Recompute the foot target from the loaded tread and solve the leg again. Keep the floor and bone lengths fixed. If the sole itself folds, inspect weights and triangles across the toe hinge. Resample both sides of each repaired interval.

For a carried staff, [measure tip height and grip stability](held-props.md#measure-a-low-carry). Keep the tip free to rise during launch, check for an impact between touchdown and maximum compression, then verify the original carry height returns.

## Clear Both Knees and the Outfit

Use the [knee and heel inventory](stride-checks.md#clear-both-knees-and-heels). Follow the same kneecap surface patches and all crossing trouser triangles through both bends. Also check a wider region up the thigh. Check the other leg, both boot cuffs, hands, forearms, tunic, loose fronts, cape, lining, trim, book and pouches. Test both boots against the cape and its raised edges, and the full hem against the ground. Include weapons, staff tips and effects where present.

Overlapping boxes need a narrower test. Project both complete patches onto the posed shin axis for a cuff. If their intervals overlap, use another separating direction or triangle and containment tests. Report positive separating distances as lower bounds. Keep fitted trouser overlap inside boots in the coverage test. Reject loose fabric that bows forward on a knee even if it clears.

Pivot the book and pouches from their belt loops. Fix the cut, attachment or timing before reducing knee lift. Review the return swing after impact. Hide the cape and [check coverage](stride-checks.md#check-what-the-cape-hides) from front, rear, profiles, diagonals and below. Follow the torso vertically so a raised shoulder cannot leave the test area. Investigate even a one-pixel skin or linen flash. For a shoulder flash, check arm spread, sleeve support and the yoke through touchdown. Restore all layers and repeat the same frames.

## Let Hair, Beard and Cape Settle

- Start in still air. Drive separate damped guides from head, jaw and shoulder acceleration, gravity and drag. Pin the roots. Let the tips lift, trail and reverse at rates appropriate to their length and weight. Inspect takeoff, descent and the delay after touchdown. A shared rigid swing can clear every obstacle and still look wrong.
- Measure each layer's pins, tips, peak travel and time of peak after removing its attachment transform. For contact, put both moving surfaces in one common frame. Check the inner beard against chest, straps, collar and clasp, and the innermost hair against shoulders, back, cape and trim. Reverse depth direction for the back. Include wisps and use triangle checks around folds. Check [support after recovery](hair-contact.md#test-the-return-to-rest) separately from separation during flight.
- If hair cuts into the back in a crouch, check head tilt relative to the chest before changing the locks. Ease the first cape bend below the supported hair. If crouch makes the cape fly out, reduce the response to torso lean while preserving lift during descent. Keep the fastening fixed and spread the bend down the rows. Track [panel bend and hem shape](cloth.md#measure-bending-and-hem-shape) independently, including embroidery, lining and trim.
- Measure the worst residual over a declared interval **before** the end, then compare end positions and incoming and outgoing velocities. Use actual elapsed time across unequal keys. Reject a forced final pose, a floating tip or a visible snap. Check the return after a real release as well as a loop. Repeat with both wind directions, allowed hairstyles, hair and beard switches and the cape removed and restored.

## Run the Standing Jump Check

Use the [stride sample format](stride-checks.md#run-the-sample-checker) and add the following `jump` object to the same plan as the clearance pairs and loose layers. Supply both feet. These example settings describe a two-foot standing loop with a ballistic vertical track. Select tolerances from the character, intended motion and measurement precision before capture.

For garments, include the [cloth support checks](stride-checks.md#check-cloth-support) and run `python -B scripts/stride_checks.py --require-cloth model.glb plan.json samples.npz`. The checker reapplies the resting gap limits from the jump's `settled_s` through the end. If a layer settles at a different time, document the reason and specify `settled_s` for that pair.

```json
{
  "jump": {
    "takeoff_s": 0.68, "apex_s": 0.94, "touchdown_s": 1.20, "settled_s": 2.36,
    "gravity_mm_s2": 9810, "arc_error_mm": 0.1, "floor_error_mm": 0.5,
    "min_dip_mm": 100, "transfer_mm_s": 50, "settle_mm": 1, "seam_mm_s": 12,
    "feet": {
      "L": {"length_mm": 356.98, "plants_s": {
        "flat": [0, 0.556], "push": [0.556, 0.68], "roll": [1.20, 1.332], "recover": [1.332, 2.4]
      }},
      "R": {"length_mm": 356.84, "plants_s": {
        "flat": [0, 0.556], "push": [0.556, 0.68], "roll": [1.20, 1.332], "recover": [1.332, 2.4]
      }}
    }
  }
}
```

Add these finite arrays at the same N timestamps as the other measurements. Include every event and plant boundary. Use separate names for additional heel, flat or toe checks. Overlapping intervals are allowed. Cover every grounded interval through takeoff and from touchdown onward.

| Extra NPZ Field | Measurement |
| --- | --- |
| `height_mm` | N vertical positions of the declared ballistic track in millimetres. |
| `sole_L`, `sole_R` | N signed minimum floor gaps in millimetres per foot. |
| `plant_SIDE_NAME` | N by 2 ground-plane coordinates in millimetres for each named patch, such as `plant_R_push`. Only the specified window contributes to slide. |

The checker compares the sampled arc and declared peak with the calculated trajectory using `arc_error_mm`. Two equal samples can straddle a missed apex. Check `expected_apex_s` and capture that instant. The lowest points before and after flight must fall at least `min_dip_mm` below both the resting height and the corresponding contact height. The floor limit applies separately to penetration and planted lift.

`transfer_mm_s` limits the change in vertical speed estimated over the intervals on either side of contact. Choose it with the sample spacing in mind. Under constant acceleration of 9,810 mm/s², even smooth motion changes speed by about 82 mm/s over 1/120 s. Sample closer to contact before diagnosing a hitch.

From `settled_s` onward, height, layer tips and tracked panel points must stay within `settle_mm` of their initial positions. The seam velocity difference must stay within `seam_mm_s`. Reserve the layer name `height` for the vertical track. Review the replay for extra bounces and layers moving in lockstep. Passing travel thresholds alone cannot establish that their timing looks natural.

Check for `measurements.jump` in the result. A plan without the jump object leaves takeoff and landing unverified. For different support sequences, use the underlying clearance and deformation checks and verify the actual foot windows and intended path separately. Record any test that did not run.

## Verify Playback and Report Coverage

Scrub the actual player through crouch, takeoff, apex, first contact and deepest compression. Inspect the rear hair and shoulder join, beard, cuffs, belt and hem in slow motion and at normal speed. Check detail framing on desktop and narrow screens. Try supported heights, lengths, speed changes, layer swaps and transitions. Keep separate hair and cloth tracks on the same clock. Distinguish baked and live motion, and a clip switch from a blend. Recheck the exported neutral pose after playback.

Record the asset and track hashes, configuration, time, side, units, closest pair, worst sample and omissions. Report contact, coverage, depth and playback counts separately. A sampled pass applies only to those configurations. Repair the first failing layer, replay the reported frame and neighbors, then repeat affected variants before sign-off.

### Wizard Example

The 2.4 s jump rose 331.6 mm over a 0.52 s flight. Extra keys near toe roll reduced the worst sole dip from 0.61 to 0.052 mm. Worst slide was 0.0133% of boot length. The 31-pair clearance sweep covered 751 poses in each of three wind settings, or 2,253 total. The separate still-air cuff check confirmed at least 23.1 mm of separation. After a shoulder repair, 60 phases from eight angles with the cape hidden showed no exposed covered skin or linen.

The primary layer check covered 751 still-air samples. The hem, beard tips and hair tips peaked at 1.056, 1.072 and 1.176 s respectively. All three were within 0.45 mm of their starting positions 40 ms before the loop ended. These results belong to that export. Each character needs its own motion and contact measurements.
