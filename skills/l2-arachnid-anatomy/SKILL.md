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

## Check the Footprint Before Sculpting

For opposite orthographic views with different crops or scales, use the same pose, coat and isolated parts on both sides. Keep the same direction up the page. Supply each projected origin in pixels from the original upper-left crop edge and the uniform millimeters per pixel. Use binary white silhouettes on black.

Run Forge’s `python -B scripts/arachnid/footprint.py pair above.png below.png --dorsal X Y MM_PER_PX --ventral X Y MM_PER_PX`. The check mirrors the underside once and measures the disagreement inside the shared crop. A conflict rules out 98% on both drawings under that registration. Check the cameras and foot placements, preserve the originals and offer a consistent turnaround for approval. A review result leaves the fit unproven. Never use the turnaround to score the model that generated it.

## Match Every Leg

Target **98–99% silhouette overlap or better** for the body and each visible walking leg in paint and clay. Show the original beside each saved-model view. Give the full figure, body and legs separate scores with left and right identified. Preserve the gaps between legs. Mark a hidden segment as occluded. Keep a lifted foreleg distinct from a planted one. A pose study cannot clear a missed view of the neutral stance.

If two legs share one drawn outline, label their combined score and show each isolated limb. For a small exposed tip, run `python -B scripts/arachnid/footprint.py margin INTERSECTION UNION` with raw pixel counts. Zero surplus means losing one overlapping pixel at fixed union would miss the target. Inspect the source crop for belly shadow, silk and occlusion. Keep the frozen trace and disclose any ambiguity.

## Check the Saved Stance

Inspect each coxa, trochanter, femur, patella, tibia, metatarsus and tarsus where present. Trace each leg into the front body. Check every claw against the sole and floor. Check webs of intersecting legs from above and below. Distinguish load-bearing contacts from silk, grooming hairs and a raised probing foot.

For a segmented static spider GLB with named nodes, run the Forge checkout’s `python -B scripts/arachnid/check.py model.glb plan.json` with NumPy, trimesh and rtree. Supply a Y-up plan in asset units. Map `legs` by L1 through L4 and R1 through R4. Each entry contains `root` (body node), `chain` (ordered mesh node names including joint inserts), `claws` (terminal node names) and `planted` (boolean). Also supply `palps` and `fangs` as two names each, `eyes` as names, `eye_count` from the source, `floor` and a positive `tolerance`. Sampled overlap is evidence of a seat, not proof of articulation. Investigate unresolved pairs in section. Inspect merged meshes manually.

### Verify the Hook Pair

A single low claw can hide a floating partner. When the drawing identifies the contacts, set `grounded_claws` on each leg to the exact list of planted claw node names or `[]` for a raised foot. Inspect each offset. Check the side, the sole and a view along the foot.

For two physically separate hooks, give the leg a `claw_axis` perpendicular to the plane between them in world coordinates. For example, use `[0, 0, 1]` for hooks separated along Z. The checker projects all vertices onto this axis. A gap larger than the floor tolerance establishes separation at rest. If it fails, inspect the reported samples and sections. Intervals can overlap on a poorly chosen axis even when the tips are separate. With shared roots, inspect the free arcs separately. Without an axis, review any sampled overlaps and keep unsampled clearance unverified.

## Inspect Coat and Motion

For a springing attack, follow the body center and each foot through compression, last contact, flight and landing in one fixed side view. Check that forward travel starts with the push. Look for an upward hop followed by level sliding. Compare the timing of abdomen lag, leg compression, rebound and hair sweep with the contact frames.

For a silk attack, distinguish the moving emitter, first impact and attached web. Follow the same leading strand through the handoff in side and player views. Test sticky points during camera movement. Check secondary impacts against those anchors, then tension, stretch, tear and recoil. If the fangs pull strands away, inspect the break and cleanup on a second replay.

- Verify the bare shell first. Sample true surface roots and comb toward each distal segment. Use a finer, sparser guard layer. Inspect the eyes, underbelly, joint flexion zones and colored ridges before and after restoring setae. Check oblique light for floating tips and gaps.
- Trace every silk strand continuously from the intended spinneret to its anchor. A resting animal may have none. Keep the thread out of body masks and contact counts.
- For motion requests, record per-leg world-space lift, plant and slip in a complete loop, turn, lunge and recovery. Test an alternating four-leg pattern as a hypothesis only. Check support, belly clearance, crossed leg paths and palp clearance at both extremes. A planted still cannot establish a working gait.
