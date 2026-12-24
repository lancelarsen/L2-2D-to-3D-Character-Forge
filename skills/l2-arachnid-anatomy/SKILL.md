---
name: l2-arachnid-anatomy
description: Reconstruct or review spiders and other arachnids in Character Forge. Use for walking leg chains, palps, chelicerae, eye banks, setae, spinnerets or spider foot contact in 2D studies and saved 3D assets.
---

# L2 Arachnid Anatomy

Use with Animal Anatomy and Forge’s head, surface and static reviews. Match the illustrated species. Apply spider-specific checks only to structures the animal has.

## Register the Body

- Register the eye bank, sternum, pedicel, abdomen, ground and fore and hind reach in the same neutral pose. Use dorsal and ventral drawings to resolve the roots. Trace four walking legs per side on a spider, front to rear. Count the short pedipalps and paired chelicerae separately. A missing tip in profile may sit behind another leg. Record the occlusion.
- Check the upper shell and the entire jaw projection separately. Opposed orthographic outlines must include the same hanging fangs and palps. If a rear drawing omits them, keep the raw error and explain the controlling drawing in a separate construction guide. Never count the corrected projection as independent evidence.
- Match the actual eyes by side and row. Do not infer the count from the number of legs. Check the small lateral eyes at grazing angles. Look for a hidden lens, a gap behind the rim or an eye interrupting another socket. Follow both fang arcs to the tips in profile and inspect the clearance to the palps.

## Match Every Leg

Target **98–99% silhouette overlap or better** for the body and each visible walking leg in paint and clay. Show the original beside each saved-model view. Give the full figure, body and legs separate scores with left and right identified. Preserve the gaps between legs. Mark a hidden segment as occluded. Keep a lifted foreleg distinct from a planted one. A pose study cannot clear a missed view of the neutral stance.

## Check the Saved Stance

Inspect each coxa, trochanter, femur, patella, tibia, metatarsus and tarsus where present. Trace each leg into the front body. Check every claw against the sole and floor. Check webs of intersecting legs from above and below. Distinguish load-bearing contacts from silk, grooming hairs and a raised probing foot.

For a segmented static spider GLB with named nodes, run the Forge checkout’s `python -B scripts/arachnid/check.py model.glb plan.json` with NumPy, trimesh and rtree. Supply a Y-up plan in asset units. Map `legs` by L1 through L4 and R1 through R4. Each entry contains `root` (body node), `chain` (ordered mesh node names including joint inserts), `claws` (terminal node names) and `planted` (boolean). Also supply `palps` and `fangs` as two names each, `eyes` as names, `eye_count` from the source, `floor` and a positive `tolerance`. Sampled overlap is evidence of a seat, not proof of articulation. Investigate unresolved pairs in section. Inspect merged meshes manually.

## Inspect Coat and Motion

- Verify the bare shell first. Sample true surface roots and comb toward each distal segment. Use a finer, sparser guard layer. Inspect the eyes, underbelly, joint flexion zones and colored ridges before and after restoring setae. Check oblique light for floating tips and gaps.
- Trace every silk strand continuously from the intended spinneret to its anchor. A resting animal may have none. Keep the thread out of body masks and contact counts.
- For motion requests, record per-leg world-space lift, plant and slip in a complete loop, turn, lunge and recovery. Test an alternating four-leg pattern as a hypothesis only. Check support, belly clearance, crossed leg paths and palp clearance at both extremes. A planted still cannot establish a working gait.
