# Rigging and Joint Checks

## Separate Shape From Motion

Name bones by function in the project adapter. Record the actor's local forward axis, up axis, unit scale, bind pose and rest orientation. Resolve handedness on the actor before comparing screen positions. Match left and right geometry after undoing the pose and reflecting one side. Inspect the toe box, heel, sole thickness, strap height and buckle center in foot space. Normalize the pivot locations as well as the visible geometry. A turned-out foot can require a different bind rotation.

Preserve separate regions for the shin, sliding ankle guards, boot, sole and toe. Align the upper rim under the knee, seat the shaft inside the guard and give the guard room over leather. Keep metal ribs and engraving with the rigid plate. Keep toe influences off the cuff. Inspect the assembled bent pose before narrowing a leg to avoid a collision. Measure the minimum shaft width against the approved shape.

## Test the Hands and Fabric

Run the [hand exercise](hands.md#prove-articulation) on both sides. A perfectly rigid cast can hold every bone length and still fail to bend. Verify the webbing, pad contacts and crease shapes on the evaluated skin. For each loose garment, test [lengthwise bending and hem shape](cloth.md#measure-bending-and-hem-shape) before extending the motion library.

## Check the Exported Skin

For Jump, [measure the soles between keys](jump-checks.md#check-the-export-between-keys) before editing the boot. First isolate whether the gap appears in the tread itself, in the contact target or only during interpolation.

For a new binding on approved geometry, [compare the protected model](stride-checks.md#preserve-the-approved-model) and test [the moving knee and boot](stride-checks.md#clear-both-knees-and-heels). Inspect the sole from below through toe-off. Look for a long triangle fan bridging two differently weighted regions. Add local subdivisions to the tread while preserving its outline, normals, material and winding. Recheck paired weights, toe clearance and the visible underside.

Sample the engine or exported player after modifiers, inverse binds and skinning. Include the first pose as a known good baseline. Record unrounded coordinates. Transform the sample point by the inverse of the reference bone's current world matrix. With column vectors this is `inverse(parent_world) @ point_world`. Check nonuniform scale separately. A scaled reference frame can hide stretching.

- Track each hip center in pelvis space, even if the thigh and shin lengths are constant.
- Track the knee in thigh space and the ankle in shin space. Compare segment lengths and joint axes with the bind skeleton. Keep the knee cap centered through deep flexion.
- Sample several noncollinear visible plate vertices in shin space, including points mistakenly weighted entirely to the foot. Exclude the sliding guard and concealed flexible return. Apply the same check to bracers, elbow cups and shoulder mounts.
- Check soles in ground coordinates during contact. Include ground displacement when running in place. Inspect both ankles at push-off, landing and the frame between keys with greatest measured drift.

## Compare Paired Bind Lengths

Before skinning, measure each adjacent joint distance on the neutral skeleton in one physical coordinate frame. Repeat on export after resolving parent transforms and unit scale. Compare matching upper arms and forearms separately, then thighs, shins, feet, toes, hands and other paired chains. Check socket position, orientation and reflected shape independently. Preserve documented anatomical differences. A pose, foreshortening or an item on one side cannot justify different bind lengths.

For example, save `{"arm_L":0.30,"arm_R":0.30,"fore_L":0.25,"fore_R":0.25}` as `bind.json` and `{"upper arm":["arm_L","arm_R"],"forearm":["fore_L","fore_R"]}` as `pairs.json`. Map anatomical left first. Run from the suite root.

```sh
python -B scripts/rig_check.py bind.json --pairs pairs.json --tolerance 0.000001
```

Choose an absolute tolerance from measured numerical precision in the same units. The report gives each difference and the shortfall as a percentage of the longer segment. Review every unchecked name against the inventory. Missing, repeated or mismatched required pairs block approval. Only singletons and documented exceptions should remain unchecked. A pass covers the declared pairs only. A short upper arm and a long forearm can produce the right total reach. Repair the neutral landmarks, refit the mesh and rerun both the symmetry and motion checks.

## Track Visible Joint Landmarks

Two identical knees can both bend below the visible kneecaps. Check each knee against its own hinge, even if symmetry and fixed lengths pass. Apply the same test to other visible hinges with a known surface landmark. Identify the actual joint in the species or design before assigning its limits. Keep an ankle, hock, elbow point and rigid armor plate distinct from a sliding kneecap.

1. Freeze an inventory of sides and joints before sampling. From the approved construction views and a bare clay profile, mark the surface relief, opposite crease and the intended pivot. Record the expected offset and uncertainty along each axis in physical units. Allow the normal depth in front of the bone. Use multiple views to separate painted accents from volume. Record inferred depth explicitly.
2. In the export adapter, mark a small stable patch on the visible feature using vertex IDs or barycentric coordinates. Track the same patch on the evaluated mesh after skinning, correctives and runtime IK. Use its centroid for `surface`. Reidentify the physical feature after a topology change. Deriving the patch from the nearest point to the pivot or from a helper bone can hide the defect.
3. Capture the bind pose, straight support, loaded bend, passing foot, swing, deepest flexion, landings, both sides and intermediate frames. Sweep the actual controls and transitions. Use one world frame for all positions and directions. Overlay the hinge and surface independently in matched front, profile and oblique views. Inspect the back of the knee, calf clearance and the change in silhouette. Repeat on the optimized file, checking for skinny or inverted triangles at maximum flexion.
4. If the hinge and limb proportions are correct, refit the relief, paint and nearby cross sections. Blend weights or use a corrective or a bend-following helper for the front of the joint. Spread compression across the rear crease. If the hinge itself is wrong, correct the neutral rig, rebind and verify lengths and foot contacts again. Keep all approved rigid lengths constant during motion.

Save the samples as JSON. This small synthetic example checks a single hinge through a 90-degree bend. Replace its coordinates and limits with measurements for the current asset. Include every applicable side in both `required` and `joints`.

```json
{
  "units": "mm",
  "frames": ["Bind", "Flex"],
  "required": ["hinge"],
  "joints": {
    "hinge": {
      "proximal": [[0, 40, 0], [0, 40, 0]],
      "pivot": [[0, 0, 0], [0, 0, 0]],
      "distal": [[0, -40, 0], [0, 0, -40]],
      "lateral": [[1, 0, 0], [1, 0, 0]],
      "surface": [[0, 0, 10], [0, -7.071, 7.071]],
      "target": [0, 0, 10],
      "tolerance": [1, 1, 1],
      "min_bend_degrees": 45,
      "min_slide": 2
    }
  }
}
```

Run `python scripts/joint_landmarks.py samples.json` from the suite root. For a knee, `proximal`, `pivot` and `distal` are hip, knee and ankle centers. Supply an evaluated side direction in `lateral` with consistent handedness. The axial direction bisects the two segment directions toward the hip. The tool projects the side direction perpendicular to that axis. Depth follows the cross product of side and axial directions. Choose the side sign so positive depth points forward. Use the same convention for both sides.

Set `target` and `tolerance` in axial, lateral, depth order. Use a single expected offset or one per frame for a known sliding path. Choose these independently of the export under test. `min_bend_degrees` requires a range of flexion. `min_slide` checks how much the patch travels along each neighboring segment in its own frame. Set a positive minimum above sampling noise for an articulating cap. Use zero only for a documented fixed feature. These are model-specific limits.

A failure identifies the side, worst frame on each axis, bend coverage and movement relative to each segment. Inspect the worst frames even on a pass. A partial inventory, missing evidence or a visible fold still blocks approval. For the [release sweep](quality.md#capture-the-export), also record the sampled source hashes.

## Verify Fixed Lengths

Record each rigid segment’s length from the approved bind skeleton before animation. Sample every adjacent pair on both sides in the same unscaled world units after the final runtime solve. Subtract the start joint position from the end joint position for each frame. Remove only fixed scene placement and unit conversion. Normalizing vectors or dividing by animated scale would conceal stretching.

Run `python scripts/rig_check.py vectors.json --lengths bind.json --tolerance 0.000001`. For example, use `{"thigh_R":0.4}` in `bind.json` and `{"thigh_R":[[0,-0.4,0],[0,0,0.4],[0,0,0.41]]}` in `vectors.json`. Rotation passes. Frame 2 fails by 0.01 m. Use an independently measured precision tolerance in the same units as the bind lengths. Never use the foot-slide allowance as a length tolerance.

Repeat the socket check below separately. A constant segment length can hide a disconnected hip. Test every supported stride setting when discrete, with dense sampling near contact and reach limits. Include blends, changes while moving, loop seams, takeoff and landing. Record the worst pair, side, phase and controls. Recheck source and shipped playback after repairs. Missing or failing checks block approval.

## Run the Point Check

Export one JSON object with a named array of XYZ samples for each point. Include at least two frames. Each channel must have the same frame count. Retain a mapping from zero-based frame numbers to clip, time, camera and control settings. This example uses meters.

```json
{
  "right socket in pelvis": [[0.08,0,0],[0.08,-0.003,0]],
  "plate tip in shin": [[0,0.1,0],[0,0.1,0]]
}
```

Run `python scripts/rig_check.py samples.json --tolerance 0.001` from the suite root. Expect exit 1 and a 0.003 m error at frame 1 for the socket. Exit 0 means all sampled points stayed within tolerance, and 2 indicates invalid input. Choose a tolerance appropriate to the asset scale and export precision. Run separate batches when tolerances differ. The script measures changes from frame zero. Verify constant placement errors independently against the approved shape.

## Correct and Recheck

Fix the parent, pivot or influence region that caused the error. Check the opposite side, even when only one side was reported. Retest the saved asset, alternate equipment, all supported gaits and the longest reach. Verify visible intersections using deformed surfaces and inspect the result with the actual camera and materials. A clean rigid-point test alone cannot establish clearance.
