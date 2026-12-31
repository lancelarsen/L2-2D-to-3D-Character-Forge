---
name: l2-model-viewer
description: Build or update a local 2D and 3D model viewer, camera and motion controls, review pages or a configured hosted gallery.
---

# Model Viewer

Start each release with the Character Forge procedure in `references/model-temp.md`. Use one job folder for temporary viewer worktrees, browser tests and Sites packaging. Include the archive and finished worktree in the reviewed cleanup after all required backups pass, even when a retry finishes the backup later.

For every outfit, automatically run Character Forge’s `references/garment-clearance.md` procedure on the saved mesh and viewer copy. Check the entire garment against its moving supports at rest, at every key and halfway between keys. Include binding, embroidery, fasteners and openings. Block release on buried samples, missing clips, broken seams or visible gaps.


For character updates, repeat `$l2-character-anatomy` on the actual viewer export before publication. Compare matched stills and animated close-ups with the source, especially across reduction, lighting and material changes. Follow the Forge guide in `references/anatomy.md`.

Inspect the host viewer and its project binding. Preserve the existing audience and unrelated models. Default to local delivery when no destination is configured. Keep editable sources, secrets and working captures out of public output. A browser can download any model it renders. Confirm authorization covers that asset and destination before publishing.

Associate a reference with its pose and layer state. Keep construction, detail and action studies distinct. Preserve the current model's approved primary image when generating new 2D studies. Compare only like poses and equipment states. Rebind the primary artwork when its matching model is ready or when specifically requested.

## Build Without Shadows

Keep intentional effects independently switchable. For a translucent character, test the underlying structure, surface and moving mist alone and together against light and dark backgrounds. Inspect for doubled features and changes in draw order during orbit. For a glow, follow the emitting part through departure, return and reset. Disable the effect for color and shape measurements.

Keep the gallery, saved spins and live movement free of cast, self and contact shadows. Disable shadow maps, floor blobs and ambient occlusion. For painted skin, use stable diffuse color when a moving light or reflection changes the apparent pigment. Recheck a fixed patch in the delivered viewer during orbit, playback and paused scrubbing.

## Verify the Base Before Advancing

For a full character reconstruction or broad refit, follow the Forge guide in `references/static-passes.md`. Keep baseline 000 and at least ten distinct, individually critiqued base revisions. Keep the approved underlayer. Defer outfits, props, rigging and motion until the base passes. After 010 run `scripts/static_reviews.py` against the review history and continue repairs until every required percentage and visual check passes. Verify the specialist reports on the same export. Missing evidence blocks approval. Show the base beside the art first. Label incomplete work as a diagnostic. Preserve narrower requests.

## Present the Current Model

Distinguish continuous 3D orbit from a captured Spin. For free rotation or a reported jump between angles, load the same exported geometry and materials throughout. Pause motion and move only the camera through the problem angle in small increments, forward and back. Check frame selection, level of detail, visibility switches, texture filtering and transparency before changing the sculpt. Label an image sequence as sampled views and keep it available for comparison. Never present interpolated stills as continuous geometry.

For a close-up request, restore the actual head or part bounds for that variant. Test a direct link on a narrow screen and verify that reset returns to the whole figure. For an attack, compare the player view with a fixed side view at the same phase and speed. Hold framing through release so a camera move cannot disguise range, sliding or a pause.

For a reported defect, save a direct link with the character, layer, camera, zoom, clip and paused phase. Reopen the same view before and after the repair. Include the reverse angle or underside when a limb or garment hides the join. Check the downloaded model against the inspected revision, then play through the surrounding motion.

When publishing the reference set, show the hair-free head study beside the other artwork choices. Pair it with a matching model detail or a hairstyle visibility control. Keep the approved hairstyle on by default. Verify the shared link restores the requested study and view.

Place a selector above the original artwork and the current model beneath it. Link the art prompt beside the image when approved. Keep older versions on a separate review page. Start Spin automatically for a new visit and honor shared camera or playback state. Group common views above model-specific details. Provide left-drag orbit, right-drag pan, wheel zoom, reset, pause and accessible keyboard controls. Check narrow and desktop layouts.

Show controls only for supported features. Use a steady side view for locomotion with a moving floor. Keep playback rate independent of stride length. Preserve equipment, effect and cloth settings during camera changes. Verify pause, seek, loop, gait switching, link restoration and loading failures. Check fallback playback without live physics.

## Review Hair and Beard Variants

Pair each arrangement with its own art. Keep separate hair and beard controls when the asset supports them. Include the caps, lining, wisps and facial hair, even when skinned nodes are outside their original groups. Test all four combinations on each style. The uncovered face must match across styles. Restore both layers and compare the original frame after changing camera, style, paint and clay.

Keep the normal Spin entry for the gallery. For a focused drape comparison, open a steady side view in still air at a scale that shows the nape, chest, back and tips. Distinguish live wind, saved clip playback, camera rotation and immediate reset. Check natural settling after switching to still air without resetting. Verify embedded geometry, alternate layer data and clip times against the actual delivery. Test desktop and narrow layouts in the browser. Report separate physical device evidence where available.

## Inspect Walk and Run

For movement reviews, follow `references/stride-checks.md` in Character Forge. Use the exported clip clock for the wearer, removable hair, beard, gear, cape and ground. Keep the support leg and phase when switching compatible gaits. Distinguish switching from blending. Verify pause, scrubbing and slow motion at a knee lift and a heel recovery. Check a portrait and both knees from either side with all supported layers on and off.

Size close-ups from the camera's visible width and height. Check that the narrow knee view actually enlarges the joint. Confirm that detail cameras follow the moving target, full body restores framing and rest restores the approved neutral layers.

Show **Auto Run Hands** during Run when a free hand can use it. Start checked with **Inward Fists** selected. For articulated hands, offer **Relaxed Inward** and **Open Inward** in **Running Arm Style**. On a closed gauntlet, expose only the inward turn. Hide the control when both hands are busy and keep the Dragonkin's run unchanged.

Turning the checkbox off restores the user's hand settings or the original clip. Test a paused frame, a live gait change, switching equipment on either side and a return to Run. Check that a copied link restores the style in viewers that support saved poses. Compare desktop and narrow layouts with the existing movement controls.

## Review a Held Prop

Use one playback time for the full figure, both sides of the grasp and the far end. For a low carry, keep the floor visible in the tip view with enough room for the jump. Measure from the lowest fitting to the same floor the feet use. Check the head and tip stay in frame as the camera turns. Verify that unequipping restores the open hand, arm swing and drape, clears the prop shadow and exits unavailable close-ups. Re-equip at the same phase. See `references/held-props.md` in Character Forge.

## Review a Spell

List each spell once in the Spell selector. When spells share a charged mode, place a Charged checkbox between the selector and Cast. Start unchecked unless a saved view specifies a charged cast. Keep the setting when switching spells or stopping a cast. Verify that saved links restore both controls and that keyboard and touch users can change either one independently.

Use the existing playback and hand controls. Let the reviewer pause or scrub through the fist trace, flare, charge, palm push and recovery. Hiding effects must preserve the gesture. Keep the staff visible in a comparison view. Disable casting when the required hand is occupied. Preserve hand settings on return.

Change spells and toggle Charged while playing and paused. Keep gait time, the loaded arm and the staff grip unchanged. Preserve the fraction of the hold completed, then elapsed time since push or release. Toggle twice at a paused frame and verify the original pose, effect size and center return. Rebuild the stroke and clear the previous effect and lights.

Check the first live cast as well as the scrubber. Time the closed fist from the last mark to push onset, including the flare. At normal speed the wizard holds for three seconds when charged. Verify a direct flat-palm push at every speed. Compare standard and charged releases at matched gait, pose and camera. Keep the extra clearance for the larger effect separate from the hand's release point.

For both versions of Wall of Force, preserve the user's zoom and camera target through expansion, hold and fade. Let the wall extend beyond a close-up. Use the same manually selected wide view to compare the full barriers.

Test a slow frame that crosses release, a direct seek past it, repeat seeks, loop, cancel, gait change and unequip. Compare the emitted path and restored poses at matching times. Verify close-ups, controls and saved views on wide and narrow screens. Record whether playback depends on viewer code or travels with the exported model. See `references/spellcasting.md` in Character Forge.

## Inspect a Jump

Use the Forge guide `references/jump-checks.md`. Pause at crouch, takeoff, apex, touchdown and deepest landing compression. Scrub across each contact and the loop seam. Follow the head, beard and knees through the full height change at wide and narrow widths. Keep the hat and trailing cape in the full view. Verify the floor stays still for a standing jump and that the player applies vertical rise only once.

## Release

Run `$l2-character-skin` on each delivered skin-bearing model, including reduced web copies. Verify the saved skin evidence and review the same angles on the actual viewer in paint and motion. Check for stale compressed frames.

Use one permanent Git repository for the viewer. Before opening Site source for a temporary release, run `python -B scripts/gallery.py --project "<project>" --prepare-checkout` from Character Forge. Open the printed worktree in Codex Sites and reuse it for this release. This shares Git history across threads while keeping edits separate. Follow "Share Git Storage for Temporary Viewer Checkouts" in `references/publishing.md`. After backup verification, remove only this turn's clean, finished worktree with `git worktree remove`. Never force removal.

Check the saved viewer at high zoom. Inspect both hands with effects and equipment hidden where supported, then restore them. In Walk and Run, turn off wind and watch both knees from the front and both sides through a full stride. Flag hanging fabric that catches or bows forward with each step. Check that loose pieces, lining and trim flex. Confirm the fallback preserves visible folds and a complete grip.

Reopen the actual local viewer and compare it with the verified export. Check the rig, garment and jump tracks belong to the same revision. Reject stale bindings. For an authorized deployment, verify the target, stage only approved files, publish and reopen the live model link. Confirm asset hashes and interaction on the hosted version before clearing the pending update. Report the local path and deployment status separately.

For a Site configured with `private_github`, complete every verified production update with `scripts/gallery.py --project "<project>" --site "<checkout>" --complete --deployed-commit "<full Sites source SHA>"` from Character Forge. This includes viewer-only edits. Follow `references/publishing.md` to verify the private backup and preserve pending work if the push fails.

## Keep Joint Distances Fixed

Never stretch or shorten a rigid segment to reach a target. Lock each adjacent joint pair to its approved bind length on both sides throughout motion. Keep hip and shoulder sockets anchored to their parents. Disable stretch IK, animated bone scaling and independent socket translation. Allow joint rotation and shared body travel. The distance from hip to ankle can change as the knee bends, but hip to knee and knee to ankle must each stay fixed. Apply the same rule to arms, feet and other rigid chains.

If a target exceeds reach, change timing, flight, joint angles or shared body position. Limit the requested reach if necessary. Check the evaluated pose after IK, blending and export across the entire stride range, including intermediate values and transitions. Block release on any length change beyond measured numerical precision or any detached socket. Report missing verification explicitly.

## Recheck Symmetry Last

Verify the model hash from the actual viewer against the inspected export. Repeat the paired close-ups and matched poses at the destination. If the build changes the asset, regenerate the evidence from the delivered copy. Follow the final symmetry checks in `references/quality.md`. Resolve mismatches and missing coverage before sign-off.

## Shared Tools

For the full suite, locate `l2-2d-to-3d-character-forge` beside this installed skill or two levels above this file’s directory in the source checkout. Read `references/reference-set.md`, `references/publishing.md`, `references/hands.md`, `references/cloth.md`, `references/tools.md`, `references/quality.md` there for the detailed workflow and available tools. Resolve suite commands from that root. If installed alone, follow the steps above with the project’s own tools. State which measurements you could verify. Keep the task scoped to the requested work.

## Finish Each Character Turn

Follow the user's standing GitHub instructions, including for skill-only edits. When authorized, run the relevant checks, commit only this turn's changes, push to each owning GitHub repository and verify the remote commit before replying. Skip empty commits. Respect local-only requests and report any work left unpushed.

If the user has configured a private character source backup, follow its end-of-turn instructions too. Include new or revised originals and editable files from this turn, even outside the project checkout. Verify the private destination and the remote commit. Keep private assets out of shared skill repositories.

After verifying all required GitHub commits and backup contents, remove this turn's disposable staging files, downloads and test restores. Recheck exact paths and contents first. Preserve originals, deliverables, evidence, shared work and anything changed, unexpected or linked. If verification fails, keep the files. Confirm cleanup and report any leftovers.
