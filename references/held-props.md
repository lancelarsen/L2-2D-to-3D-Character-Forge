# Grip, Rigidity and Ground Clearance

A staff can stay perfectly straight while it slips through the palm, clips a boot or floats half a metre above the floor. Check contact, rigid motion and clearance independently.

When the other hand casts, [compare the loaded arm with the approved carry](spellcasting.md#protect-the-loaded-arm) at the same gait phase. Include the thumb, every finger and both staff ends through the trace, closed-fist hold, push, flat-palm release and recovery. Test switching charge and cancelling in the middle of the hold. Check for both a slipping grip and a staff frozen in place while the body moves.

## Choose the Grip and the Carry

Use the approved full-length study for proportions. Register a larger detail before borrowing its surface treatment. If the drawings disagree, record the discrepancy and the chosen authority. Keep the original comparison when an intentional change moves a handle or collar.

Record the hand, handle diameter, grip center measured from the lower tip, forward direction, total length and units. Check the book, scabbard or other gear on each side. Fit the real shaft, pommel, head, stones and trim in local coordinates. Inspect front, edge and reverse. Test each rigid piece for [mesh integrity](quality.md) and keep the separate prop loadable.

Distinguish a low carry from a planted walking stick. For a low carry choose a positive gap **and a maximum height** over the same floor as the supporting foot. For a support plant, set explicit contact and release windows, then measure drift in ground space during support. Keep a single owner of motion. A floor target that also drives an already fixed wrist attachment can pull the grip apart.

### Move the Hand Higher

Measure the vertical gap from the lowest piece of the ferrule or claw. At a chosen pose, an initial estimate for the distance to move the grip up the shaft is

```text
distance = (measured gap - desired gap) / dot(up the shaft, ground normal)
```

Use unit directions. If the shaft is nearly horizontal, solve the pose first. Keep one grip location across the clips. Move the wrap and its bands together if they define the handhold. Preserve total length, shaft diameter at contact, head, tip, ornament proportions and the approved body. Fit the remaining gap by adjusting the arm and shaft angle within reach. Recheck the new path below the hand where it can swing behind the legs and into the cape.

For a human-scale staff carried just clear of flat ground, a useful starting point is 10 to 30 mm at rest, 10 to 35 mm in Walk and 15 to 55 mm in Run. Adjust for scale, speed, terrain and the requested action before testing. A narrow range still allows the tip to bob through a stride. Record the actual range and worst times.

## Close the Hand

1. Keep the empty hand, relaxed motion and original limb lengths. Inspect the [individual digit bends](hands.md#check-each-finger-in-isolation) first. A thumb tip that stays behind during opposition can still have wrist weights. Inspect each distal pad, both sides of the web and the cuff seam.
2. Seat the palm, curl the individual finger segments around the measured cross section and oppose the thumb. Vary knuckle spread and curl for the digit lengths. Inspect tip spacing and the thumb against the index from both sides. A fingertip can touch the handle while the hand still looks open.
3. Check each intended contact separately. On a human power grip, check the palm, thumb and all four finger pads. Aim for a small patch of near contact on each, typically within 1 mm at human scale. Measure the nearest surface, patch coverage and penetration independently. An isolated touching vertex or an average across digits can hide a miss. Check triangle interiors, fingertips against one another, the palm opening and the wider bands beyond the grip.
4. Prefer a local corrective shape for soft compression. Smooth pinched webs and verify normals and triangle stretch after skinning. Hide the prop while retaining the grasp to examine the curl, then unequip it to inspect the restored open palm. These are different checks.

## Keep Hard Parts Rigid

Mount the assembly once in a stable palm or wrist frame. Fix its translation, orientation and unit scale. Parent each rigid child to that assembly or give it a single rigid influence. Check every child, including gems, fittings, tip and crown. Treat tassels, ribbons, effects and garment folds separately. A nonuniformly scaled parent or blended skin weights can deform even a stationary mount.

Track surface points at the handle, both ends, the widest edges and off the shaft axis. Check their positions in the unscaled wrist frame against the approved grip. Independently compare distances across the assembly to their bind values. A rigid translation changes the first measurement. A bend, shear or scale change also changes distances. Use a precision limit calibrated to the export, such as 0.01 mm for a well-conditioned metre-scale rig. Check fixed bone lengths, wrist continuity and reach separately with [rig checks](rigging.md#verify-fixed-lengths).

## Check the Whole Swing

- Replace the empty arm swing with a loaded carry. Preserve the underlying walk, foot contacts and body. Follow through the elbow and wrist. Adjust the grip location, pitch or elbow path if the target is unreachable. Stretching the forearm, translating the whole character or changing the floor hides the problem.
- Check the entire swept shaft and both ends against the face, hair, beard, torso, other hand, belt gear, knees, shins, boots, sleeves and moving cape. Also check the new hand, elbow, cuff and bracer paths against each of those layers. A clear shaft can still drive a cuff through the cloak. Keep the intended pad contact local. Check for hovering cloth after making room for the arm.
- In [Walk and Run](stride-checks.md), cover both steps, highest knees, reversals, closest passes, transitions and loop seams. In [Jump](jump-checks.md), check crouch, push, toe release, flight, apex, first touchdown, deepest compression and recovery. Allow the tip to rise with the hand through takeoff and return smoothly after landing. Check for a strike during compression and an unnaturally pinned tip in flight.
- Reopen the shipped asset. Evaluate skinning, corrective shapes and secondary motion at the union of channel keys and every midpoint. Subdivide fast passes and use swept tests when intersample travel can exhaust the margin. Test supported speeds, blends, wind directions and equipment states. A positive conservative separation proves clearance for that sample. Refine overlapping bounds against moving triangles before declaring a collision. Report untested intervals and variants.
- Review synchronized full-body, inner grip, back of hand, head and ground-level views. Compare front, rear, both profiles and obliques. Separate screen overlap from 3D contact. Toggle the item paused and moving. Restore the original arm tracks, fingers, garment drape, visibility, shadows and effects. Re-equip at the same phase and verify the same socket. Repeat after each repair.

## Measure a Low Carry

Import `measure` from `scripts/carry_check.py` alongside the Forge scripts. Supply one evaluated clip and loadout per call. Use the same world frame and millimetres throughout. Keep the export hash, phase definitions, settings, thresholds and source of each sample with the result.

| Input | Evidence |
|---|---|
| `keys_s`, `times_s` | Sorted union of channel keys starting at zero and the actual sample times, including every key and midpoint. |
| `wrist_world` | One rigid 4 by 4 wrist-to-world matrix per time with translation in the last column. |
| `bind_mm`, `points_mm` | Approved wrist-local XYZ points and matching evaluated world XYZ points per time. Use at least four noncoplanar points across the hard parts. Sample actual surfaces independently of the expected transform. |
| `pad_gaps_mm`, `clearances_mm` | Two maps of surface names to one signed gap per time. Include each intended pad and each forbidden pair. Negative means penetration. Verify the inventory and whole-hand clearance separately. |
| `floor_mm`, `low_mask`, `low_band_mm` | Signed lowest-tip gaps, a Boolean mask for low carry and the minimum and maximum for that phase. Keep all samples in the floor-strike check. |
| `flight_mask`, `minimum_lift_mm` | For Jump, declare the flight samples and required rise above the highest low-carry sample. Include low carry before and after flight. |
| `pad_limit_mm`, `rigid_limit_mm`, `clearance_mm` | Largest permitted pad gap, precision limit on drift and deformation, and minimum clearance for forbidden pairs. |

Inspect the reported worst samples and seconds. Check rest separately. A passing sample report covers only the supplied points, pairs and phases. Keep the mesh, contact area, visual and playback checks.
