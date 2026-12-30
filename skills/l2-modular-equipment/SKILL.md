---
name: l2-modular-equipment
description: Build interchangeable props, armor, shields, weapons and accessories. Fit a natural grip on a staff or other held item. Verify rigid mounts, clearance in motion and unequipped states.
---

# Modular Equipment

For every outfit, automatically run Character Forge’s `references/garment-clearance.md` procedure on the saved mesh and viewer copy. Check the entire garment against its moving supports at rest, at every key and halfway between keys. Include binding, embroidery, fasteners and openings. Block release on buried samples, missing clips, broken seams or visible gaps.


## Check Every Object and Creature

Require **strictly greater than 95% silhouette IoU at every required angle** for each object, prop and creature. Keep stricter specialist thresholds. Freeze a consistent multi-view study first. Preserve original scores when resolving contradictory art. Repeat full-set passes on the reopened export until every view and visual check passes together. Exactly 95%, missing views and averages fail. Follow Character Forge's `references/object-accuracy.md` and run `scripts/object_views.py` or its exact equivalent.

Build or reuse one complete body before fitting any outfit. Save it independently with simple undergarments or the creature’s natural covering. Keep all anatomy and skin beneath armor, robes, gloves and boots. Fit every outfit to the same proportions and, when rigged, the same skeleton. Use reversible visibility masks for covered surfaces.

Define each slot, owner, mount frame, rest transform, allowed items and empty state. Record what stays visible when an item is removed. Separate the body, costume, fasteners, removable gear and optional effects. Complete hidden surfaces before allowing removal.

Give every garment the tail passes through its own fitted cutout with a stitched hem. Keep the hem and thread with that garment during swaps. Check the underside with each layer alone and in the full outfit. When animated, the hem should flex with the tail base without snagging the next layer.

Use an empty-handed construction reference for anatomy and a separate equipment study for scale, front, edge, reverse and grip. Build detachable gear independently. Keep magical effects separate from the mesh, including the glow, trail and light spill. Verify clean empty palms, then restore the equipped pose and check contact against the action art.

## Verify the Base Before Advancing

For a full character reconstruction or broad refit, follow the Forge guide in `references/static-passes.md`. Keep baseline 000 and at least ten distinct, individually critiqued base revisions. Keep the approved underlayer. Defer outfits, props, rigging and motion until the base passes. After 010 run `scripts/static_reviews.py` against the review history and continue repairs until every required percentage and visual check passes. Verify the specialist reports on the same export. Missing evidence blocks approval. Show the base beside the art first. Label incomplete work as a diagnostic. Preserve narrower requests.

## Fit the Mount

Trace each strap as a continuous strip from anchor through hardware to its return or free end. Measure width across the surface perpendicular to the strap path at the front, side, back and buckle. Perspective can narrow the projection. Preserve a uniform physical width when specified. Account for each buckle, keeper, crossing stud and strap tail separately. Check that a hanging load reaches a supported strap, then hide the harness and inspect the skin beneath it.

For a mirrored pair, select the approved side and compare placement, depth and contact as well as shape. Verify the setting follows the host without a raised spacer. Recheck with the garment moving and the hardware rigid.

Keep sleeve and pants adjustments independent. Move each garment's seams, lining, pockets and cuffs with it. Preserve approved pieces and compare their shape and weights after each swap. Check that a raised arm clears the vest and a bent knee clears the straps and boots. Follow the fit checks in `references/cloth.md`.

Check each outfit on its own as well as over the underlayer. Keep hanging hems, belt ends and sashes clear of both knees through Walk and Run. After each swap, check that loose side panels cannot swing across a rising knee.

At a tail exit, hide the lining to confirm the outer garment has its own finished opening. Trace the underside around the full curve. Keep split panels clear and make sure toggling the outfit removes its stitching and leaves the underlying hem intact.

Build each item in local coordinates. Inspect it face-on, edge-on and from behind. Center the design on the physical surface before rotating the item into its grip. Align blade direction, palm contact, finger wrap and wrist. Place a palm effect using the hand’s moving local frame. Test the effect with the hand open and empty.

Seat paired gems in matching shallow settings, mirrored along the surface normal. Fit belts to waist contours. Hang articulated thigh plates from both top corners where appropriate. Use pivots and sliding overlaps to preserve strap lengths during motion. Keep metal plates and studs rigid. Bind sewn trim to the fabric. Verify material color under neutral light.

Check the thumb web, pad contacts and bends of each digit with the item hidden, then restored. Review the inside of the grip and the empty palm from both sides. A hovering effect needs a visible gap, while a handle needs physical contact. Keep the wrist and cuff clear. Let any loose ribbon, tassel or sash flex at its attachment and along its free length.

## Fit a Held Prop

Keep the prop independently loadable. Record the holding hand, handle cross section, grip distance from the lower tip and orientation. Mount the whole rigid assembly once on the palm or wrist. Keep the handle, head, gems and tip together. Give loose ornaments their own motion.

For a higher handhold, move the grip and any fitted wrap and bands together along the unchanged shaft. Measure the lowest tip against the actual support floor. Define both a minimum gap and a maximum height for a low carry. Let the end rise with the wearer in flight. Plant it only for an intentional support phase.

Follow the Forge guide `references/held-props.md`. Test the loaded arm as well as both ends of the prop in Walk, Run and Jump. Unequip and re-equip at the same phase to check finger poses, arm tracks, shoulder drape and shadows.

## Protect a Grip During a Spell

Keep the held item on its existing unscaled mount at the approved grip height. Save the carry before editing. Keep the staff arm outside the casting controls. Charging the other hand must leave the original staff swing and finger contact intact.

At each gait time compare the saved carry with casting off, casting on and casting cancelled. Include the loaded shoulder, elbow, wrist, every gripping digit, socket, root and both staff ends. Repeat through the trace, extended hold, push, release, recovery and charge or spell changes. Require identical transforms on the same deterministic tracks. The staff can move with the gait throughout a closed-fist hold.

Recheck the grip in wrist space and the shaft in world space. A rigid staff can still slip or move with a displaced arm. Inspect the whole sweep against the casting hand, clothing and ground. Repeat after unequip and re-equip. See `references/spellcasting.md` in Character Forge.

## Check Hair Against Equipment

For a hat, collar, cape or shoulder piece, identify the locks that need to lift, tuck or rest on the new surface. Keep the approved skull, jaw and torso fixed. Fit any equipment-specific hair arrangement to the same attachment frame. Test hair alone, beard alone, both and neither with the item on and off. Verify the original free shape returns when the item is removed. For moving hair repeat the contact and release checks in Character Forge's `references/hair-contact.md`.

## Check Gear on a Moving Belt

Follow the Forge guide `references/stride-checks.md` for Walk and Run. Check the lower corners of a book, pouch or scabbard against both raised thighs, knees, hands and sleeves. Let the object pivot from its actual hanger while the belt stays seated. Preserve the rigid cover and hardware. Test the return swing and opposite step. If the hand needs a narrower path, bring it in as it clears the gear, then check the elbow and bracer again.

For Jump, use the Forge guide `references/jump-checks.md`. Check the raised thigh and both knees during flight, then check the belt gear again at maximum landing compression and on the return swing. Refit the hanger if a corner catches. Keep the belt seated and the approved leg motion intact.

## Exercise Every State

Load the saved body alone. Equip an outfit, change to each available alternative and remove all outfit layers. Compare the restored body with its original front, profile and rear views. Look for holes, missing hair or limbs, stray trim and baked clothing shadows. Check each item, empty slots, full kit and saved presets on Spin and each supported motion. Switch equipment while moving and paused. Verify state survives camera changes and that hiding one item leaves unrelated garments intact. Check swinging props against feet, terrain and cloth. Return a slot map, compatible variants, attachment transforms and failing configurations.

## Shared Tools

For the full suite, locate `l2-2d-to-3d-character-forge` beside this installed skill or two levels above this file’s directory in the source checkout. Read `references/reference-set.md`, `references/hands.md`, `references/cloth.md`, `references/equipment.md`, `references/rigging.md` there for the detailed workflow and available tools. Resolve suite commands from that root. If installed alone, follow the steps above with the project’s own tools. State which measurements you could verify. Keep the task scoped to the requested work.

## Finish Each Character Turn

Follow the user's standing GitHub instructions, including for skill-only edits. When authorized, run the relevant checks, commit only this turn's changes, push to each owning GitHub repository and verify the remote commit before replying. Skip empty commits. Respect local-only requests and report any work left unpushed.

If the user has configured a private character source backup, follow its end-of-turn instructions too. Include new or revised originals and editable files from this turn, even outside the project checkout. Verify the private destination and the remote commit. Keep private assets out of shared skill repositories.

For temporary viewer checkouts, follow `$l2-model-viewer` before opening Site source. Use a detached worktree that shares the permanent viewer's Git history.

After verifying all required GitHub commits and backup contents, remove this turn's disposable staging files, downloads and test restores. Recheck exact paths and contents first. Preserve originals, deliverables, evidence, shared work and anything changed, unexpected or linked. If verification fails, keep the files. Confirm cleanup and report any leftovers.
