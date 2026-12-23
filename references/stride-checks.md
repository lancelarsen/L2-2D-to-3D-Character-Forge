# Walk and Run Checks

A raised thigh can catch a book before the knee gets near the cloth. At the same instant the other heel can catch the cape. Test the dressed character as a whole, then remove the layers that hide each join.

## Preserve the Approved Model

Use a separate rigged copy. Save the approved face review ID, underlayer, outfits, removable parts, rest transforms, camera settings and export hashes. Keep original positions, indices, UVs, normals, colors, materials and approved weights fixed on protected parts. When adding a first binding, compare the original attributes and the evaluated bind pose separately from the new joint indices and weights. Verify active accessor references as well as bytes. An exporter can keep the old buffers and point the mesh elsewhere.

Reopen the actual delivery. Compare the uncovered face and underlayer at rest, after switching parts and after playback. Measure all matching neutral views in clay and paint with the frozen cameras and masks. Keep any previous misses visible. A gait pose needs its own matching reference. Check [mesh integrity](quality.md#check-mesh-integrity-and-hidden-surfaces) on edited surfaces and [joint lengths, sockets and visible bends](rigging.md) on the exported rig.

## Capture a Whole Stride

1. Record the clip, outfit, hairstyle, wind, player, scale, axes, duration, floor, travel and left and right contact windows. Run each gait in still air first, then repeat with supported wind directions, settings, swaps and transitions. Keep the normal stride when diagnosing an equipment collision.
2. Evaluate the sorted union of relevant channel times, the midpoint of **each** interval and the loop closure. Apply the target player's interpolation, morphs, skinning and secondary motion at the same instant. Add samples near close approaches, reversals, short contacts and fast trim. For live motion record the real solver and playback clocks. A screenshot sheet can miss a one-frame failure.
3. Check both steps at normal speed, then scrub in slow motion from front, rear, both profiles, diagonal views and below. Include loading, peak knee lift, toe release, heel recovery, flight where applicable and the first frame of the next cycle. Look for a velocity jump even if the endpoints coincide. Verify natural settling separately from loop closure and a manual reset.
4. Verify all planned contacts on the exported file and check playback in the target viewer. Record the minimum signed gap or conservative lower bound per pair, side, time, view, units, sample count and any missing coverage. Keep an overlap that still needs testing open. A clean sampled run describes only the tested intervals and configurations.

For a held staff, [check the whole swing](held-props.md#check-the-whole-swing) through both steps. Record the highest hover as well as the closest approach to the floor. Check the shaft behind the trailing foot and the bracer under the cloak.

## Clear Both Knees and Heels

Mark a surface region around each actual kneecap in the bind pose. Include the trouser shell and every triangle crossing the region boundary. Follow those same triangles after deformation. Track the visible kneecap separately with [joint landmarks](rigging.md#track-visible-joint-landmarks). A moving joint center cannot tell you whether the skin clears a boot cuff.

| Moving Part | Test Against | If It Catches |
|---|---|---|
| Each knee and raised thigh | Both boots and cuffs, opposite leg, tunic, loose panels, cape, hands, forearms, book and pouches | Preserve the stride. Refit the cut or pivot the gear from its belt loop. Check the opposite step and return swing. |
| Recovering heel, toe and boot trim | Cape body, lining, lower edge, raised trim, opposite boot and low gear | Adjust the trailing shape and lag around the heel path. Recheck the contact side in the opposite wind. |
| Hand, wrist and lower sleeve | Both legs, bracers on the opposite arm, belt gear and upper cape edge | Bring the hand in as it clears the gear. Review the elbow plane, fingers and cuff opening during the return swing. |

Start with bounding volumes around the posed triangles. A positive separation proves a lower bound. An overlap is a candidate. For a boot cuff, project **all vertices of both tested triangle sets** onto the moving shin axis. Disjoint intervals prove clearance along that direction. If the intervals overlap, use another separating direction or test the actual triangles. Check containment for closed pieces. Include collision thickness and the uncertainty of the capture. Label a capped search result as "at least" the cap. Save the worst pair and replay the surrounding frames.

Keep intended seams and the overlap of fitted trousers inside a boot outside the free-clearance inventory. Check them for coverage and sliding instead. Reject a loose front that bows or rises with a knee even if its triangles stay clear. See [hanging fabric](cloth.md#keep-hanging-fabric-clear-of-the-knees).

## Move Hair, Beard and Cape Together

- Fit the resting layers on the current supports. Pin scalp locks in head space, facial hair in jaw or head space and cape clasps in their moving attachment frames. Drive damped guides from attachment acceleration, gravity and drag. A walk in still air should move free ends. Let the beard, hair and cape respond at different rates. Carry the lining, embroidery, raised edges and wisps with their visible parent surfaces.
- Remove each anchor's rigid motion when measuring pin drift, free-end travel, strain and loop error. For a cape, track the same material points down several columns and across the hem. Test [bend and hem shape](cloth.md#measure-bending-and-hem-shape) independently. A stiff panel can swing a long way.
- For **contact**, transform both posed surfaces into one common frame, such as the chest frame. Compare the inner locks to the outermost moving layer at the same lateral position and height. Test beard against collar, chest, straps and clasps, then hair against shoulders, back, cape and trim. Reverse the depth direction at the back. Inspect folds and side crossings with triangle queries. Include the last wisps. Check [support at rest and after release](hair-contact.md) separately from penetration during lift.
- If the cape pushes through the hair, start the main bend below the supported locks and spread it across adjacent rows. Ease the load over the shoulder return to avoid a horizontal shelf. If a wisp stays rigid at the clasp, blend the loose end into its parent guide. Preserve roots, face and approved rest volume. Repeat with the cape removed and restored, each supported hairstyle and the hair and beard switches independently.

## Check What the Cape Hides

Hide the cape without changing the gait. Inspect the back of each shoulder, underarms, inner elbows, bracer mouths, wrists, waist, seat, raised thighs, boot tops and soles from diagonal views. Use a part-ID depth pass to count visible skin or linen pixels inside regions meant to stay covered. Exclude intended openings using fixed anatomical regions. Check that the protected surfaces still exist and the camera sees the region. Inspect small clusters at full resolution.

Repair the local join. Let the yoke support the back of a sleeve, blend thigh weights through a wider area at the hip, or add a facing inside an open cuff. Inspect the inside of a bent elbow and the underside of the forefoot. Subdivide long sole triangles locally if they bridge the toe pivot. Restore all layers and repeat the original failure, adjacent phases and the opposite side.

## Verify Footing and Playback

Use the [ground-space drift test](motion.md#measure-foot-drift) on each heel, flat sole and toe interval. Require less than 2% of that boot's length. Report vertical gap and penetration separately. Verify the intended double support during Walk and flight during Run from the loaded soles. Check [head follow](motion.md#check-the-walk-from-the-front) using eyes and hat as well as pelvis and shoulders. Review the arm path head-on.

Keep body, equipment, alternate hair and ground on one clock. Distinguish in-place travel from root motion, clip switching from blending, and baked response from live physics. Verify the supported controls at desktop and narrow widths. Give the knees a real close-up at the narrow width. Record whether the floor was calibrated for boots or bare feet. Recheck after any change to binding, export, optimization or playback that affects the tested surfaces.

## Run the Sample Checker

For a two-foot standing jump, [add the jump measurements](jump-checks.md#run-the-standing-jump-check) to the plan and capture below. The original plan checks only the declared moving layers and clearances. It cannot establish when the feet leave or meet the ground.

Use [stride_checks.py](../scripts/stride_checks.py) when a capture adapter can supply measurements. It checks one clip and configuration at a time. Plan every applicable pair, side, loose layer and configuration before capturing. Reconcile the reports with the inventory. The example shows a small subset. Choose clearances and movement floors for the subject, material, scale and capture precision.

```json
{
  "clip": "Run",
  "setup": "Portrait, cape on, still air",
  "keys_s": [0, 0.3, 0.76],
  "clearance_mm": {"left_cuff": 1, "right_cuff": 1, "hem_heel": 1, "hair_cape": 0, "beard_clasp": 0},
  "cloth": {
    "left_cuff": {
      "zones": {
        "edge": {"points": 150, "rest_mm": [15, 20, 25], "moving_mm": [18, 24, 30]}
      }
    },
    "right_cuff": {
      "zones": {
        "edge": {"points": 150, "rest_mm": [15, 20, 25], "moving_mm": [18, 24, 30]}
      }
    },
    "hem_heel": {"free": "The trailing hem swings past the heel"}
  },
  "layers": {
    "hair": {"pin_mm": 0.01, "travel_mm": 3, "seam_mm": 0.01},
    "beard": {"pin_mm": 0.01, "travel_mm": 3, "seam_mm": 0.01},
    "cape": {"pin_mm": 0.01, "travel_mm": 5, "seam_mm": 0.01, "bend_deg": 0.1, "hem_deg": 0.1}
  }
}
```

Use the real exported times in `keys_s`. From a Python adapter with the Forge scripts directory on the module path, call `stride_checks.sample_times(keys_s)` for the minimum schedule. Include denser samples when needed. Save a NumPy NPZ with the following fields. Use finite numbers, seconds and millimetres. Keep the same material point order throughout.

| Field | Capture |
|---|---|
| `asset_sha256`, `clip`, `setup` | Scalar strings with the SHA-256 of the measured asset and exact clip and setup labels. Record any external layers and runtime files in the delivery manifest. |
| `seconds` | Increasing times from zero through the full duration. N is the number of captured times. |
| `gap_NAME` | N signed minimum gaps or proved lower bounds for each pair in `clearance_mm`. Positive means air. Zero is acceptable only for confirmed contact when the planned minimum allows it. `separating_gap(a, b, axis)` accepts two vertex arrays with XYZ columns. It returns NaN for unresolved overlap. Refine that query before scoring. |
| `pins_NAME` | N by P by 3 offsets of P pinned points from approved anchors in attachment space. |
| `tips_NAME` | N by T by 3 local positions of T tracked free ends. Travel is the largest excursion from the first sample. Check individual locks separately if they must each move. |
| `panel_NAME` | For layers with both angular floors, use N by rows by columns by 3 local positions with at least three rows and columns, last row at the hem. |

For garments, include the [cloth measurements](#check-cloth-support) and run `python -B scripts/stride_checks.py --require-cloth model.glb plan.json samples.npz` from the Forge root. This rejects a missing cloth plan. Omit the option and `cloth` for unrelated motion checks. Exit 1 means a failed threshold. Exit 2 means missing or invalid evidence. Exit 0 covers the supplied samples only. The tool cannot infer missing pairs from the model, validate the capture method or prove continuous separation.

## Check Cloth Support

Include every garment pair in `clearance_mm` and in `cloth`, with separate names for each side. Set the [fit limits](cloth.md#measure-cloth-gaps-and-clipping) before capturing. The example above covers two supported cuffs and a free hem. Use the character's own values.

Each triple gives the maximum median, 95th percentile and peak gap in that order. For a release or landing that returns to rest, add `settled_s` beside `zones`. Choose the first sampled time when the cloth should have settled. Include at least one later sample. Rest limits apply again from that time through the end. For a continuous gait, capture the stop and recovery separately.

| Additional NPZ Field | Capture |
|---|---|
| `rest_gap_NAME` | One scalar signed minimum clearance or proven lower bound in settled still air for each cloth pair, including free pairs. Use the same threshold as the existing moving `gap_NAME` series. |
| `rest_support_NAME.ZONE` | P unsigned distances in mm from the inner cloth to the intended support at rest. P is the planned point count. |
| `support_NAME.ZONE` | N by P distances for the same points in the same order at every time in `seconds`. For example, use `support_left_cuff.edge` and `rest_support_left_cuff.edge`. |

Use names without periods for the pairs and zones. Supply at least three points per zone and enough points to resolve a narrow pocket. Keep the point map with the capture. For a free pair, explain why it hangs free and still check both clearances. Measure lift, bending and recovery separately.

Review `measurements.cloth` and the linked moving clearance for each pair. The report keeps the worst frame and time for each moving statistic and the point index of the largest gap. An out-of-limit result blocks approval even for a single frame. A plan without `cloth` leaves these checks unverified. The checker scores captured distances. Inspect the actual surfaces, correspondence, natural settling and any intervals between samples independently.

## Wizard Example

The equipped wizard used 1.12 s and 1.32 m per walk cycle, 0.76 s and 2.13 m per run cycle. Each wind configuration had 241 walk and 401 run samples including closure. Calm air and both crosswinds totaled 1,926 poses for the main clearance sweep. The separate still-air knee test found lower bounds of 23.09 mm walking and 15.37 mm running against the cuffs. Worst boot slide was 0.184% and 0.084%. A separate coverage pass used 40 phases and eight directions per gait with the cape hidden. Hair depth checks had their own sampling rates. These figures describe that export. Set new targets from the next character's anatomy, scale, equipment and motion.
