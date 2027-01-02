---
name: l2-cloth-physics
description: Fit and simulate sleeves, pants, capes, robes, belts, sashes or layered garments. Repair gaps, floating layers and clipping. Verify that sewn edges stay closed through motion and wind.
---

# Cloth Physics

## Start Every Fabric With Zero Stiffness

Default to **zero fabric stiffness** for every garment, including heavy cloth, sheer layers, lining, trim and embroidery. Set bending, crease recovery, rest-pose springs and shape matching to zero throughout the free fabric. Check inherited presets, guide chains and the exported motion for hidden restoring forces. Only use a stiffer fabric when the user explicitly requests it.

Keep seams attached and preserve fabric length with distance constraints. Let gravity, mass, inertia, drag, contact and friction distinguish the materials. Keep buckles, armor and other rigid parts separate. Hair uses its own curl settings.

Test with the wind off. Release an offset fold, move the support and stop it. Watch the whole drop from seam to tip. Check for a frozen upper section, a rigid border or a snap back to the original cut. Free layers should lag independently and settle. When a floating character needs continuous drift, drive it from the hover or another declared force. Record the actual settings and verify motion on the exported vertices.

## Catch Floating Cloth Automatically

Run Character Forge’s `references/garment-clearance.md` procedure on the saved mesh and decoded viewer copy. Measure clipping and excessive separation independently. For each layer declare its fitted zones, actual underlying surfaces, P95 and peak gap limits in millimeters, and where any free portion begins. Check both sides, both edges, the field between them, binding, fringe and embroidery. Use the same material points at rest, every key, every midpoint and motion extremes. Block release on missing coverage, buried samples, broken seams, excessive gaps or visible lift.

When a sash or facing sticks out, isolate it with the layer it should touch. Inspect the side and reverse oblique at rest. Check the pattern offset, stitch placement and skin weights before changing stiffness. A zero-stiffness strip can still float if its upper guides hold it away from its carrier. Fit it over the actual folds, transfer the carrier’s motion at stitched points, and blend back to independent guides below the last stitch. Carry binding and loose thread roots with their edge. Recheck the exact failing camera and confirm the free ends still move relative to each other with the wind off.

## Keep Sewn Edges Closed Through Motion

Trace every sewn edge on both sides of the saved garment. Mark where each seam ends and the fabric hangs free. A close support surface can hide an open seam. Run the paired edge check in Character Forge’s `references/garment-clearance.md` with `scripts/garment_seams.py` alongside the support and collision checks. Include every layer in the seam inventory, even when it has no sewn edges.

Check the cut at rest under the shoulder and from behind. If cloth is missing, match the actual open boundaries. Weld matching edges or sew in a shaped insert that follows every edge on both panels. Transfer the exact local motion at each stitch, including lining and trim roots. Keep the approved neighboring pieces and free lengths independent. Leave bending stiffness at zero.

Track the same material pairs at rest, every key, midpoint, extreme, transition and loop wrap in each delivered clip. Include calm air, wind reversals and settling. Reject a single open or sliding stitch. For nonlinear playback refine between samples and state the coverage. Replay both sides in the original failing view, low rear views and clay, with effects hidden and restored. Keep the failed case as a regression test.

## Fit the Garment to the Character

For every 3D hairstyle, beard and mane, follow [Character Hair](../l2-character-hair/SKILL.md#hair-physics). Apply gravity, inertia, wind and collision constraints to the locks. Check scalp and ear contact before clothing. Replay Walk, Run and Jump with moving supports and verify natural settling in calm air.

For multiview garments, complete the drawing review in Character Forge’s `references/view-alignment.md` before fitting cloth. Follow each seam from clasp to hem in all visible projections. Compare cuff axes, underlayer coverage and hem heights. Resolve a conflicting cut on the drawings before simulation.

Record the rest drape with wind off. Trace the fastening points, free edges, lining, trim and layer order. Fit the inner clothing against the body before solving the outer layers. Give each independently moving panel its own constraints.

Compare the fitted construction layer with the fully dressed view. Use separate garment studies to identify lining, folds, free edges and sewn or pinned attachments. Validate the still drape before posing. Never infer a wider body or different limb length from a flared garment.

Fit sleeves and pants independently using the approved drawing. Check width, depth and clearance along each limb, especially above a rolled cuff and around the thigh and knee. Adjust the taper locally. Keep approved pieces fixed. Preserve cuff thickness and let folds compress at a bend and relax on extension. Check armpits, elbows, seat and inner thighs at peak flexion in every clip on both exports. Follow the fitting procedure in `references/cloth.md`.

Cut a fitted opening in every layer the tail passes through. Turn or bind the edge and stitch the full perimeter. Let the hem flex with the tail base and distribute tension into nearby fabric. Keep the stitches attached to the same cloth points through simulation. Preserve the waistband, other hems and intended folds.

Compare the exposed root, underlayer and each outfit in profile, rear, low and three-quarter views. Check both swing extremes, the center crossing, high steps, landing and settling on the exported model. Watch underneath for a thigh pulling the hem into a point. Reject bunching, pinching, gaps, clipping or slipping thread even if the side profile looks clean.

## Use Cloth Physics for Hair

For long hair and beards, pair this skill with `$l2-character-hair`. Start with the verified hanging shape. Use short guide chains or narrow strips with fixed roots, gravity, bending resistance and damping. Preserve the curl paths and let neighboring tips lag independently. Check the actual skinned locks against the chest, back and shoulders. Test support at rest, separation during motion and natural recovery as distinct checks. Use the measured procedure in Character Forge's `references/hair-contact.md`.

When a collar, cape, robe or hat changes the contact surface, repeat the fit with the item on and off. Check the new resting shape, wind reversal, motion extremes and return to calm. Preserve the original uncovered body and rest pose.

## Account for Every Textile

At a layered tail opening, inspect the undergarments, trousers, robe and any hanging panel separately and together. Trace which pieces enclose the tail and which part around it. Keep the fitted opening secure while the loose panels still move. Watch from below for exposed lining, a panel cutting across the tail or trim that separates at high steps. Check wind on and off where supported.

List every piece from the inner layers out. Fitted cloth folds at bends. Free panels respond to local contact, gravity and inertia. Include front and back tabs, both sleeves, split skirts, ribbons, linings and embroidery. Keep genuine hardware rigid. A well-simulated cape cannot establish how a hanging sash moves.

Keep loose cloth clear of both knees through Walk and Run. Shorten or secure front panels and place longer fabric at the sides or back. Check both profiles at full stride. If the knees push a panel forward or catch its trim, correct the cut before tuning the solver.

For a required long front, constrain the sewn edge and let the cloth fold locally and settle after contact. Give both corners and the center independent motion connected by fabric tension. Reject identical weights across every row or a whole hem fixed to one bone. Let the braid follow the folds.

## Drape and Movement

If a cape stays tucked inward, isolate the bare panel in still air. Display the pin weights, rest shape, collision surface and free edge. Release unintended restraints before adjusting mass or drag. Compare the inner gap, lower flare and recovery after a step. Restore lining, embroidery and rigid fasteners one at a time to find what locks the fold.

For layered or torn robes, trace each outer tip back past the next layer to the collar and underarm. Inspect from behind and below for crossings higher than the visible tear. Vary split depth and spacing from the approved art. Test the cloth with translucent effects hidden, then check the combined edges in motion. Identify a static drape as such.

Start a shoulder cape with the actual clasps and a center attachment if supported by its design. Leave the rest free. Fit a robe close through the waist and thighs with local clearance around the moving leg. Avoid an inflated circular collision volume. Keep belt ends clear of the raised knee. Check each side panel against the trailing heel and adjacent plates.

Use a coarse simulation mesh, joint lattice or baked tracks according to the target device. Keep stretching low. Keep bending resistance at zero from the first free row through the hem. Bind lining, embroidery and trim to the local folds. Keep rigid fasteners seated. Check the visible surface after interpolation, including the reverse side.

## Check Gaps and Clipping at Rest and in Motion

Mark the seams, supported areas and free edges on each side. Name the surface that carries each area, such as the sleeve under a shoulder wrap. Set local limits in millimetres from the approved fit, thickness and room needed to move. Let gravity settle the cloth over the dressed body. Ease it around fasteners and bends, keep trim and lining on the same folds and leave loose hems free to swing.

Check the saved surfaces twice at each pose. Measure the smallest signed clearance for clipping. Over each supported area, measure the median, 95th percentile and largest gap from fixed points on the inside of the cloth to its support. One close point can hide a large air pocket. Check sewn edges for opening and slip. Test free panels for collisions, excessive lift and recovery.

Start at settled rest with wind off. Repeat both checks at keys, midpoints, extremes, transitions, loop seams and after motion or wind stops without a reset. Refine the sampling around close calls. Repair the local fit and repeat both checks on the export. Follow "Measure Cloth Gaps and Clipping" in `references/cloth.md` and use `scripts/stride_checks.py --require-cloth` for animated garments.

## Fit Cloth Around a Loaded Arm

Check the inner cloak, lining and piping against the elbow, cuff and bracer even when a held staff clears every layer. A higher grip changes the sweep beneath the hand. Test the trailing shaft against the billowing hem during strides, crouch and landing. Adjust the arm path first. If the shoulder edge must gather, move its trim with it, retain the clasp and free hem, check for new air pockets and restore the original drape on removal. See `references/held-props.md` in Character Forge.

For a spell in the free hand, sweep each symbol separately. Check the cuff against the thumb during fist opening and the bracer and sleeve trim separately against the cloak at high corners, reversals, push and recoil. Vary spell time against both steps, Jump and crosswinds. Keep the loaded arm and staff on their approved tracks while adjusting the free elbow. See `references/spellcasting.md` in Character Forge.

## Check the Cape Through a Stride

Use `references/stride-checks.md` in Character Forge. Start with the fitted hair, collar and shoulder attachments. Spread the bend over several rows below the locks. Inspect the upper cape in profile for a shelf and the free hem from behind for a rigid edge. Measure pin drift and hem travel relative to the chest. Check the moving cloth, lining, trim and embroidery against hair tips, arms, both knees and each recovering heel at keys and midpoints.

Hide the cape and inspect exposed shoulder seams, inner elbows, wrists, waistband and raised thighs from diagonal views. Restore the cape and test the full stack in still air and each supported wind direction. Keep the approved gait and body fixed while repairing the clothing.

For Jump, follow `references/jump-checks.md` in Character Forge. Watch for excess flare during crouch, delayed lift on descent and a hem that catches a trailing heel or hits the floor after impact. Measure the lowest point of every trim layer. Check that the cape bends below the hair and settles through the loop join without a reset.

## Review

Use `scripts/deformation.py cloth` to check each loose piece in the saved animation. Sample at least three rows of three surface points from attachment to hem. Compare changes down the panel and across the hem after removing rigid motion. Test a simple swing and a locked border as failing controls. In still air, watch knee lift, release and settling independently of the wind effect.

Compare still air, several wind speeds and direction changes. Scrub contact, toe-off, flight, landing, turns and transitions. Look for intermittent waist gaps, pin stretching, leg breakthrough, persistent sideways bias and inflated hems. Recheck the same frames after repairs. Measure frame cost with the expected character count and supply a fallback when needed. Report attachment locations, solver settings, collision pairs and unverified performance.

## Shared Tools

For the full suite, locate `l2-2d-to-3d-character-forge` beside this installed skill or two levels above this file’s directory in the source checkout. Read `references/reference-set.md`, `references/cloth.md`, `references/motion.md` there for the detailed workflow and available tools. Resolve suite commands from that root. If installed alone, follow the steps above with the project’s own tools. State which measurements you could verify. Keep the task scoped to the requested work.

## Finish Each Character Turn

Follow the user's standing GitHub instructions, including for skill-only edits. When authorized, run the relevant checks, commit only this turn's changes, push to each owning GitHub repository and verify the remote commit before replying. Skip empty commits. Respect local-only requests and report any work left unpushed.

If the user has configured a private character source backup, follow its end-of-turn instructions too. Include new or revised originals and editable files from this turn, even outside the project checkout. Verify the private destination and the remote commit. Keep private assets out of shared skill repositories.

For temporary viewer checkouts, follow `$l2-model-viewer` before opening Site source. Use a detached worktree that shares the permanent viewer's Git history.

After verifying all required GitHub commits and backup contents, remove this turn's disposable staging files, downloads and test restores. Recheck exact paths and contents first. Preserve originals, deliverables, evidence, shared work and anything changed, unexpected or linked. If verification fails, keep the files. Confirm cleanup and report any leftovers.
