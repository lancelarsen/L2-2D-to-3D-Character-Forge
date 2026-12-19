---
name: l2-character-rigging
description: Fit or repair skeletons, skin weights, joints, foot pivots and rigid armor on an existing character. Diagnose bending plates or stretching limbs.
---

# Character Rigging

Map the actual anatomy first. For digitigrade legs, extra limbs, wings or mechanical linkages, identify each pivot, load path, contact surface and permitted translation. Apply the human examples only where that structure exists. One tracked point can reveal displacement. To separate a rigid shift from bending, compare several noncollinear points and their pairwise distances.

Keep the approved rest mesh and work on a skinned copy. Inspect units, rest transforms, bind matrices and bone hierarchy. Locate paired joints in anatomical space before applying the pose. Fit hips inside the pelvis, knee axes through the leg, ankles at the malleoli and toe pivots under the ball of each foot. Mirror the complete neutral feet and boots, including thickness, soles, closure placement and pivots. Preserve outward toe rotation separately.

## Bind and Stress the Rig

Use continuous weights for skin and cloth. Bind a rigid shell, raised trim and its fasteners as one part. Limit blending to concealed overlaps. A shin plate should follow the shin all the way down to the ankle guard. Let overlapping guards articulate over the boot. Test deep bends, toe-off, twist and both sides of the stride with removable layers hidden and shown.

Lock the hip sockets in pelvis space. Solve fixed-length limbs with a stable knee direction. When a target is out of reach, adjust the shared body position or contact timing. Check that a single thigh never slides out of its socket. Preserve head follow-through, grip transforms and equipment pivots.

## Verify the Export

Sample the actual exported skin between keys. Compare socket coordinates in pelvis space, segment lengths, plate vertices in bone space, boot contacts and opposite-side pivots. Inspect front, side, rear and below for collapses and holes. Return the rig, rest transform conventions, joint map, contact landmarks and worst errors with their phases.

## Shared Tools

For the full suite, locate `l2-multiview-to-3d` beside this installed skill or two levels above this file’s directory in the source checkout. Read `references/rigging.md`, `references/motion.md` there for the detailed workflow and available tools. Resolve suite commands from that root. If installed alone, follow the steps above with the project’s own tools. State which measurements you could verify. Keep the task scoped to the requested work.
