---
name: l2-2d-to-3d-character-forge
description: Coordinate a multi-view 2D-to-3D character or creature build or revision across design, reconstruction, anatomy, hair, rigging, animation, voice acting, cloth, equipment, inspection and viewer delivery. Use for end-to-end work or requests spanning several stages.
---

# L2 2D to 3D Character Forge

Before creating temporary files, [start a modeling job](references/model-temp.md#start-a-job). Use its folder for rendering, tools, viewer staging and backup retries. Keep source assets and deliverables in the owning project.

## Resume From the User's Last Decision

Start with the requested character, variant, source study and last accepted export. A thread can contain several characters. Follow the latest correction for each feature. Keep the approved front while repairing the profile, for example. A selected outfit can supply new proportions only when the user chose it for that purpose. Treat a request to see progress as a request to show the current model and its open issues.

For a correction, use [Review a Revision](references/revision-review.md). Reproduce the defect before changing the asset. Show the same view of the artwork, previous result and candidate. For object and creature masks, [set the requested minimum and protect approved views](references/object-accuracy.md#run-the-check). Respect a stop point, a pause and a request to work on just one feature. A published revision can still have an open accuracy goal.

For miniature or relief printing, confirm the requested output and use [Prepare a Print Study](references/revision-review.md#prepare-a-print-study). Keep simulation and viewer work scoped to requests for those outputs.

## Build Without Shadows

Keep construction art, turntables, paint, clay, rig previews and before/after comparisons shadow-free. Disable shadow casting and receiving, ambient occlusion and floor shadows. Check exposed skin in motion against its unlit color. Reject moving dark bands or baked lighting stains. Follow [Shadow-Free Review](references/skin.md#shadow-free-review) before handing off a model.

## Check Clothing Automatically

Inventory garments even on a lightly dressed base. Run [Garment Clearance](references/garment-clearance.md) after any body, outfit, weight, motion or export change. Include seams, trim and both sides of every attachment. Verify the saved model and viewer copy at rest and throughout motion. Stop on any unresolved contact or missing evidence.

## Check Every Object and Creature

Require **strictly greater than 95% silhouette IoU at every required angle** for each object, prop and creature. Keep stricter specialist thresholds. Freeze a consistent multi-view study first. Preserve original scores when resolving contradictory art. Repeat full-set passes on the reopened export until every view and visual check passes together. Exactly 95%, missing views and averages fail. Follow [Object and Creature Accuracy](references/object-accuracy.md) and run `scripts/object_views.py` or its exact equivalent.

## Restart a Rejected Head

If a user requests a fresh sculpt, preserve the rejected export as a benchmark. Start a separate lineage from an anatomical base and record its provenance. Transfer only explicitly protected features. Freeze the front and profile masters, camera scale and feature measurements before fitting. Keep derived construction guides separate from independent painted evidence.

Prioritize the rejected angle in each iteration and compare the approved angle and protected features alongside it. Complete at least ten distinct reviewed geometry changes on the new lineage. Repeat until each requested view passes its own target and the clay passes visual review. Hold paint and hair until then. A passing automated report cannot overrule a visible defect.

## Match the Bare Head First

**The approved hair-free 2D study sets the identity.** When a user flags a head mismatch, make likeness the first priority. Put the artwork beside the uncovered sculpt at the same scale, [check that the drawings agree](references/faces.md#check-the-head-drawings-against-each-other) and isolate the head review from the body. Even a perfect outline score leaves the eyes, expression and facial planes to verify.

For a full build, broad refit or face reconstruction, [match the bare head first](references/faces.md#verify-the-bare-head-before-hair). Use the approved styled portrait to generate or recover a **separate 2D study without hair or beard**. Do this for older characters too. Resolve any identity drift between the drawings before sculpting.

Compare the uncovered 3D head to the hair-free drawing through at least ten dedicated revisions. Require **at least 98% silhouette overlap on each of the four drawn views in both paint and clay**, all local checks and a visual likeness review. Then fit hair and facial hair and compare the result with the styled portrait. A prior render can only show what changed. Keep focused checks scoped and label them diagnostic.

Give the [jawline](references/faces.md#check-the-jawline) its own finding on every face. Recheck the approved contour after edits to nearby features, skin, hair or rigging. A small step under the chin can escape a whole-head score.

Require a separate [local curvature review](references/faces.md#check-local-profile-curvature) on every bare head. Check both sides, oblique turns and the crown again after proportion changes, simplification and export. A good width or overlap score can hide a dent.

## Verify the Base Before Advancing

For a full character reconstruction or broad refit, follow the Forge guide in `references/static-passes.md`. Keep baseline 000 and at least ten distinct, individually critiqued base revisions. Keep the approved underlayer. Defer outfits, props, rigging and motion until the base passes. After 010 run `scripts/static_reviews.py` against the review history and continue repairs until every required percentage and visual check passes. Verify the specialist reports on the same export. Missing evidence blocks approval. Show the base beside the art first. Label incomplete work as a diagnostic. Preserve narrower requests.

For every bilateral face, [check painted feature symmetry](references/faces.md#check-painted-feature-symmetry) on the reopened export, including after local color corrections. Measure unlit paint against the mesh center even if geometry and silhouette checks pass.

## Inspect Skin Automatically

Trace skin color continuously across connected regions, especially the scalp, nape and both shoulders. Verify the slopes on each side of every join even when the colors agree at the seam.

Run [Character Skin](skills/l2-character-skin/SKILL.md) on every character with exposed or covered skin, including creatures. Inventory the materials during reconstruction. Repeat on the exported base, after hair, outfits or rig changes, and on each delivered variant. Inspect a full turn and matched motion close-ups. Follow the [automatic scan and verification](references/skin.md). A standalone or custom export needs equivalent captures and review before delivery.

## Choose the Work

For animals and nonhuman creatures, apply [Animal Anatomy](skills/l2-animal-anatomy/SKILL.md) with the other specialists. Check the muzzle, ear roots, paws, tail and coat against the species and approved art. For spiders and other arachnids, use [Arachnid Anatomy](skills/l2-arachnid-anatomy/SKILL.md) to distinguish the walking legs from the mouthparts and check the saved stance.

For mushroom creatures, use [Fungal Anatomy](skills/l2-fungal-anatomy/SKILL.md) to trace the cap hierarchy, inspect gill forks and check each growth against its own host.

For broad requests for new 2D character images, follow [Character Design](skills/l2-character-design/SKILL.md#choose-the-scope-and-check-delivery) through the [complete nine-part inventory](references/reference-set.md#account-for-all-nine-roles). Verify actual files and views. Include the minimal linen construction sheet, separate hands and feet, the styled portrait and a [matching study without hair](references/faces.md#head-without-hair). A fresh start keeps the approved identity and explicit design choices while excluding the rejected batch. Respect narrower requests.

For character or creature design interviews, start with [Character Design](skills/l2-character-design/SKILL.md). Automatically show eight numbered image variations for each open visual choice before asking one question in chat. Carry the selected design into the next round.

Start from the latest approved asset. Identify the requested deliverable and read only the linked specialist instructions needed for it. Each link works in this checkout even if the specialist is not installed separately. Apply the instructions directly. Use separate agents only when authorized. Keep the existing engine and coordinate conventions unless a change is requested.

| Stage | Skill | Use It To |
|---|---|---|
| [Character Design](skills/l2-character-design/SKILL.md) | `$l2-character-design` | Create or correct a 2D three-view turnaround, reusable art prompt or model brief for consistent 3D references. |
| [Model Reconstruction](skills/l2-model-reconstruction/SKILL.md) | `$l2-model-reconstruction` | Build or refine a static editable 3D model from multiple drawings or photos. |
| [Character Anatomy](skills/l2-character-anatomy/SKILL.md) | `$l2-character-anatomy` | Check body proportions, joint centers and surface detail against the reference and the exported model. |
| [Character Hair](skills/l2-character-hair/SKILL.md) | `$l2-character-hair` | Sculpt, swap, simulate and compare hair, beards and manes. Check the roots, resting drape and recovery after motion. |
| [Character Skin](skills/l2-character-skin/SKILL.md) | `$l2-character-skin` | Check skin color, seams, unwanted shadows and protected markings in a full turn and in motion. |
| [Character Rigging](skills/l2-character-rigging/SKILL.md) | `$l2-character-rigging` | Fit or repair skeletons, skin weights, joints, foot pivots and rigid armor on an existing character. |
| [Character Animation](skills/l2-character-animation/SKILL.md) | `$l2-character-animation` | Create, retime or repair character motion, including Walk, Run, Limp, Jump, stride controls, foot planting, gait transitions and [animated effects](references/animated-effects.md) from release through impact. |
| [Voice Acting](skills/l2-voice-acting/SKILL.md) | `$l2-voice-acting` | Cast a voice or direct an approved speaker. Shape emotion, intonation and pacing around the player's actions. |
| [Cloth Physics](skills/l2-cloth-physics/SKILL.md) | `$l2-cloth-physics` | Fit and simulate cloth, capes, robes, belts, sashes or layered garments. |
| [Modular Equipment](skills/l2-modular-equipment/SKILL.md) | `$l2-modular-equipment` | Build interchangeable props, armor, shields, weapons and accessories. Fit a natural grip on a staff or other held item. Verify rigid mounts, clearance in motion and unequipped states. |
| [3D Inspection](skills/l2-3d-inspection/SKILL.md) | `$l2-3d-inspection` | Audit 3D assets and animated exports for reference mismatches, symmetry, clipping, surface loss, broken joints and regressions. |
| [Model Viewer](skills/l2-model-viewer/SKILL.md) | `$l2-model-viewer` | Build or update a local 2D and 3D model viewer, camera and motion controls, review pages or a configured hosted gallery. |

Use [Character Anatomy](skills/l2-character-anatomy/SKILL.md) to set proportions during construction, check surface landmarks before rigging, inspect deformations after rigging and repeat the checks on the delivered model. Keep a [measurement plan and evidence](references/anatomy.md) for the same export. For a local repair, verify the affected region and the features that must stay fixed.

For visible hair, beards or manes, use [Character Hair](skills/l2-character-hair/SKILL.md) from reference review through export. Preserve the verified bare head. Review the anatomy in the approved underlayer, then fit the style as removable parts. Test bare, hair alone, beard alone and both. Check [contact at rest](references/hair-contact.md) before clothing. Use [cloth physics](skills/l2-character-hair/SKILL.md#hair-physics) by default for every 3D hairstyle, beard and mane, including removable layers and head studies. Verify gravity, support around both ears, a light breeze, movement and recovery on the delivered model. Keep stills as review copies. An explicit still-only request takes precedence.

For a held prop, follow [Grip, Rigidity and Ground Clearance](references/held-props.md). Fit the actual handhold and check the loaded arm and the far end through the requested motion. Verify the empty hand returns.

For a spell or other one-handed action, follow [Cast With the Free Hand](references/spellcasting.md). For [drawn spells](references/spellcasting.md#trace-the-symbol-with-a-closed-fist), match the closed fist to the stroke, flare the finished outline and form the spell inside. [Time the charge](references/spellcasting.md#time-the-closed-fist-and-the-push) from the last mark to the start of the push. The wizard holds his fist closed for three seconds when charged, then opens directly into a flat outward push.

[Check both hands](references/spellcasting.md#check-the-hold-and-release-together) through each standard and charged cast. Verify every digit through the hold, a sustained open palm at release and the [original staff grip](references/spellcasting.md#protect-the-loaded-arm) at matched gait times. Inspect the hand, cuff and cloak through the whole action, including releases between frames. Check flying spells and stationary barriers separately.

Keep the current stage open when the user says to pass it before moving on. Correct and remeasure the weakest view with protected features alongside it. A successful local repair, supporting contact or a documented drawing conflict cannot clear a failed reference limit. Report the raw failure and hold dependent work until it is resolved or the user changes the requirement.

For dialogue, use [Voice Acting](skills/l2-voice-acting/SKILL.md). Reuse the approved voice and check emotion, pacing and pronunciation by ear. For a voice-only request, deliver the audio without changing the rig or publishing a viewer.

For a prompt, stop after design. For a static asset, start at reconstruction, inspect and deliver. For a gait repair on a supplied rig, inspect the failing frame first, then check rigging and animation. Only revisit cloth or equipment affected by the change. Skip unavailable or irrelevant stages and identify concrete blockers.

Use the subjectâ€™s actual anatomy or mechanical structure. Apply the human examples to corresponding features only. Ask which deliverable is wanted only when that choice changes what you must build.

## Choose the Right Reference

Before any multiview fit, require the [drawing alignment review](references/view-alignment.md). Check the source views against one another before creating geometry. The 3D artist independently verifies the saved evidence and the physical landmarks. Resolve discrepancies first.

[Fit sleeves and pants independently](references/cloth.md#fit-sleeves-and-pants-independently) against the approved outfit drawing. Match the taper, room for movement and cuff placement on both sides. If the pants are approved and the sleeves need work, keep the pants fixed. Verify the protected garment and [recheck the fit in motion](references/cloth.md#check-the-fit-in-motion) on each delivered model.

For new outfits, [keep hanging fabric clear of both knees](references/cloth.md#keep-hanging-fabric-clear-of-the-knees) through Walk and Run. Apply this to every concept and outfit swap. Favor a short or fitted front with longer cloth at the sides or back.

For a full design, follow the [character reference set](references/reference-set.md). Keep the approved hero image for identity. Always create or reuse a separate three-view A-pose sheet in minimal, fitted, opaque clothing for each humanoid build. Keep hands empty and remove accessories and effects. Match the front, right profile and rear cameras, scale and pose on a separate sheet for each outfit. Keep separate studies for equipment, effects and signature poses.

For every full build, create or reuse two separate, high-resolution 2D references before modeling. Save a dedicated hand sheet and a dedicated foot sheet with the neutral body study. A full-body crop, action pose, glove or boot study cannot replace either sheet. Adapt to the species and record any genuinely absent structures. See [Hand and Foot Sheets](references/reference-set.md#hand-and-foot-sheets) for the required views and checks.

For tails, wings, horns and other projecting parts, include the fixed pose instructions in the [turnaround prompt](references/turnaround.md#fixed-instructions). [Check the root, bends and tip](references/turnaround.md#check-the-sheet-before-modeling) across views before using the sheet for geometry.

Fully model and verify the base body first, including surfaces hidden by clothing. Save it as a reusable asset with no armor, robes, boots or props. Keep the approved face, hair, hands, feet and other anatomy when changing class or clothing. [Fit and remove each outfit](references/equipment.md#start-with-one-body) on that same body and verify that the original three views return. Check the bare head, ears and neck before fitting hair. Save each hairstyle separately, then remove and refit it on the same head before delivery. Keep the eight-choice interview for open design decisions only. Reuse settled choices.

For a humanoid, default to a relaxed A-pose with arms about 35 degrees from downward vertical, fingers apart and flat parallel feet. Use a required T-pose or the creature's own neutral stance when appropriate. Verify the unposed figure before fitting the kit and recreating the action pose. For a 2D-only request, save and review the requested art and prompts, then stop.

## Carry Evidence Between Stages

Keep a project record of the chosen design, species, neutral layers, signature poses and approved details. Preserve the actual image or crop with each choice. Separate options reserved for a future character from the current build. Use corrected names in the brief and keep existing asset IDs and shared links stable.

Build the complete body in its setting-appropriate undergarments first. Confirm the face, each hand and foot, and each tail against their own consistent studies before covering them. For a reported mismatch, reproduce the user's angle, layer and animation phase. Inspect neighboring anatomy and the underside even when all silhouette scores pass. After an outfit change, verify the underlayer alone, the outfit alone and the full stack on the same moving body.

Keep one project record of the source art, scale, axes, handedness, pose, approved asymmetries, part IDs, mount frames, joint names, contacts, asset versions and output paths. Pass along unresolved issues and the camera, phase and settings that reproduce them. Rebuild dependent tracks and rerun the affected checks after each change. Preserve approved details and unrelated assets. Review-only work ends with findings. For a model delivery, continue through final inspection and the configured viewer workflow.

For a new reference sheet, use the [Three-View Turnaround Prompt](references/turnaround.md). Keep the camera instructions fixed and fill in the model brief. If the user asks only for a prompt, return the assembled prompt and stop there. For existing artwork, check the actual viewing angles before taking measurements.

For 3D work, treat a short request with a turnaround as a request to build, inspect and correct the model before showing it to the user. You are the first visual reviewer. Complete the [AI inspection](references/inspection.md) yourself on both the preview and the saved result. Use a local editable Godot sculpt, reference paint and offline mesh bake by default. Keep one consistent subject and pose in all cameras. A character can have several independently replaceable parts.

Follow the user's explicit target, format and scope. Work in the intended project when it is identifiable. Otherwise build a standalone Godot asset with its source and dependencies. Ask only for a blocking input, such as missing artwork or a design choice that changes the subject. Keep generation local. Publish only the artwork, current renders and optional [art prompts](references/publishing.md#link-the-art-prompts) approved for the destination. A downloadable animated model requires [explicit owner permission](references/publishing.md#approve-an-animated-model).

## Finish Each Character Turn

Apply the user's standing GitHub instructions across all character threads, including individual revisions and skill-only work. When authorized, finish each changed turn before replying.

1. Identify the repository and branch that own each change. Keep character assets in their project. Edit reusable skill sources in the Forge checkout and run `python -B scripts/install_skills.py` after changing a specialist.
2. Run the relevant checks. Review the staged diff and include only this turn's files or hunks. Preserve work from other threads. Exclude secrets, private studies and temporary review files.
3. Commit the completed changes, push to the configured GitHub branch and verify the remote contains the commit. Skip empty commits. Report the commit link or any specific blocker and work still local.

Follow the user's current scope and any local-only request. A Site deployment and a GitHub push have separate destinations and permissions. Verify each requested delivery independently.

### Preserve Character Sources

When the user has configured a private character source backup, run it at the end of each character turn. Review the files created or revised in this turn, including work in art generators, modeling folders and ignored build directories. Include original images, prompts, reference sheets, editable meshes, materials, rigs, layers, animation clips, cloth tracks and the scripts that produced them. Register new workspaces with the user's backup command.

Verify the private destination before sending files and confirm the resulting commit on GitHub. Honor local-only requests, keep credentials and conversations out, and skip empty commits. Report any source files left local. Keep character assets out of the shared skills repository.

### Clean Up After Backup

1. [Record the disposable files](references/model-temp.md#record-the-disposable-files) and finished viewer worktrees before backup. Protect originals, working files, approved evidence, deliverables and anything another thread uses, even inside an ignored folder.
2. Before cleanup, verify every required commit on GitHub, including any viewer release backup. Compare the source inventory and checksums with the files selected for backup. Verify any release archives and finish any required restore checks. If a backup is incomplete or unverified, keep the temporary files and report the gap.
3. Recheck the exact resolved paths and contents against the recorded inventory immediately before removal. Skip changed or unexpected files and paths that cross links, junctions or other reparse points. Remove only unchanged disposable files from this turn and their empty folders. Never sweep a workspace or shared cache.
4. [Run cleanup after verification](references/model-temp.md#clean-up-after-verification), including in the success path of a deferred backup. Confirm removal. For large cleanups, measure free space before and after. Report the measured change and any paths left behind with the reason.

## Check the Viewer Destination

For temporary viewer checkouts, [share the viewer's Git storage](references/publishing.md#share-git-storage-for-temporary-viewer-checkouts). Run `python -B scripts/gallery.py --project "<project>" --prepare-checkout` before opening Site source. Use the returned detached worktree for this release and remove it with Git after backup verification. Keep the permanent checkout and other threads' worktrees intact.

When the Site binding includes `private_github`, [back up every production release](references/publishing.md#back-up-releases-to-private-github) with the exact deployed source SHA. Include direct viewer updates with an empty model queue. Verify the private remote before reporting completion.

Read [Viewer Publishing](references/publishing.md) when creating a viewer or running a model turn. Use the project folder containing `project.godot` for the binding lookup. On every turn that produces a verified model or changes the configured viewer, finish the update to the same Site before replying. Keep unconfigured projects local unless the user requests hosting. Never use another project's Site by default.

## Read the Whole Design First

1. Inspect the original sheet at native resolution and every supplied detail study. Label the subject's left and right, the near side in profile, support plane, orientation, units, and any known size. Keep the originals intact. Use crop coordinates to separate views. Preserve tiny tips, trailing cloth, and gaps between parts.
2. Identify the source for each feature. A corrected palm study can govern thumb placement while the full drawing governs the wrist and pose. Track conflicting views, mirrored details and hidden surfaces. Preserve intentional asymmetry. Do not let enhancement, generated guesses or convenient symmetry redesign the subject.
3. Record visible parts, counts, handedness, seams, text, colors, symbols and attachment points by region. Include the back and both sides. For each distinctive feature capture its best view, expected outline or location, how to build it, and how to check it. Give small identity details the same priority as the overall silhouette.
4. For clothing or equipment, read [Outfits and Equipment](references/equipment.md) now. Plan the underlying surfaces, removable boundaries, shared anchors and allowed combinations before building the body.
5. Translate this inventory into the study before sculpting. Account for every supplied angle, detail reference, distinctive region and previous user correction. Add named close-ups and extra cameras for details that are small, occluded or risky. Include profile depth, both sides, rear, contact points and gaps. Preserve these checks through revisions.

## Match Paired Parts in 3D

When a design has a natural center plane, assume corresponding parts on either side are mirror counterparts unless the brief or clear evidence shows an intentional difference. Give them the same physical dimensions and mirror their attachment points in the unposed design. Preserve handedness, deliberate offsets, one-sided equipment and differences in pose.

[Compare each pair of bind lengths](references/rigging.md#compare-paired-bind-lengths) before motion. Two limbs can each retain a different fixed length throughout a clip. Verify both bilateral agreement and frame-to-frame stability.

[Track visible joint landmarks](references/rigging.md#track-visible-joint-landmarks) on the exported skin. Both knees can match each other while both kneecaps sit above the bending joints. Check each side against its own pivot in the bind pose and through motion. Include the report in the release sweep.

Include paired anatomy and everything fitted to it. Check feet, toes, ankles, legs, hands and arms alongside boots, gloves, cuffs and guards. When the user approves one side, use it as the master. [Check each pair in its own joint frames](references/quality.md#check-paired-anatomy-and-gear) before judging an asymmetric pose.

Apply the same rule inside each component. Mirror the relief, engraved strokes, border widths, material boundaries and repeating motifs around the physical centerline. Check the center rib itself. A mirrored overlay can hide an asymmetric base texture or uneven surface spacing. [Test the exported surface](references/quality.md#verify-surface-symmetry) independently of the screenshot and previous version. Both sides can clip in exactly the same way. Check the fit of each layer separately, including the lining under a narrowed shell.

An angled view can make one shoulder gem look smaller. Build both stones and their settings from one set of dimensions. Fit each mount to its shoulder and let the camera, tilt and occlusion explain the apparent difference. [Measure the pair](references/sculpt.md#check-paired-parts) in the preview and saved model. Never shrink one side just to match its width in pixels.

## Measure Every Comparison Snapshot

Make the [registered comparison](references/tools.md#measure-every-snapshot) the default for every asset. Before editing, freeze the previous model in a separate `baseline` folder. For a new model, use the first working sculpt and label it as a preview. Keep identical cameras, source scale, poses, crop boundaries and sample rules for both versions. Reuse the original baseline through the entire repair cycle.

- Show **Reference Artwork Â· Previous Model Â· Updated Model**. For every full view, detail and study crop give the measure, previous and current mean absolute error in source pixels, point count, percentage improvement or regression, and largest remaining miss. Describe the residual in plain language when sharing a snapshot. Include the 95th percentile and location in the comparison. Use the actual numbers from `measurements.json`.
- Prefer a named silhouette scan for critical contours. Label internal edge estimates separately. Keep reference disagreement, model error and movement distinct. For angles without matching art, including Spin, report same-angle change only. If a baseline or usable evidence is missing, state that and show only supported measurements. Never invent a gain, reuse the exampleâ€™s numbers, or treat improvement as overall accuracy.
- Where parts overlap, [check which surface shows](references/tools.md#measure-visible-surfaces) from the revealing angles. Measure gaps along the join and protect a nearby feature that must stay visible. Include these checks even if the silhouette is stationary. Distinguish gaps in the render from errors against the drawing.
- Investigate each regression, missed edge and outlier against the images. Correct the cause, repeat the same measurements and record the outcome. Keep adverse results visible. Passing numbers alone cannot approve a model.

## Verify Every Tail

For each tail, create a [dedicated, consistent seven-view reference set](references/tails.md) before modeling. Freeze the root, pose, signed bends, scale and tip. Verify opposing pairs. Keep repairing and recapturing until **every matched angle exceeds 95% silhouette IoU** in paint and clay on each delivered model. Include each tail in the static plan and detail reviews.

Build the broadest section at the body, taper smoothly toward the tip and keep any dorsal ridge centered along the bends. [Blend the attachment](references/tails.md#blend-the-attachment) so the skin and its surface pattern flow through the join. Preserve intentional exceptions in the approved anatomy.

Give every garment the tail passes through a [fitted cutout with a stitched hem](references/tails.md#cut-and-stitch-each-opening), starting with the undergarments. Match the opening to the tail base and carry the stitching all the way around, including underneath.

Check the [root profile, garment fit and stitched opening](references/tails.md#check-the-profile-and-clothing) separately. Trace a smooth side profile from the body through the first bend, free of unintended humps or dips. Keep the fabric flat around the opening without bunching or a bulky rim. Repeat [in motion](references/tails.md#verify-the-moving-tail). The hem should flex with the tail base and the stitches should stay attached to the fabric through each swing. Repair visible defects even when taper, clearance and silhouette scores pass.

## Give the Face and Each Hand a Separate Review

For every visible face, follow [Facial Likeness From Reference to Motion](references/faces.md). Capture the seven face angles plus rear in paint and clay. Run `scripts/bare_head.py` before styling and record the returned `bare_review_id` in the styled plan. Reopen the saved export and verify both states with `scripts/face_check.py` using `--verify`, `--asset` and `--bare-head`. Resolve every failure before the first outfit or rig.

[Refine each face until it passes](references/faces.md#decide-when-to-stop). Set local accuracy limits from the artwork before sculpting. Repeat targeted corrections until all views clear the limits and visual review confirms identity. If two attempts fail to reduce the outstanding issues, check registration and change the approach. Keep the strongest verified revision. A pass count cannot establish accuracy.

Before calling a character complete, fitting its first outfit or starting a rig, [verify each visible face on the delivered file](references/faces.md#verify-the-delivered-face). This applies to custom renderers and standalone GLBs too. Show matched portrait crops from the artwork, previous export and new export in paint and clay. Report the worst feature, regressions and anything the art cannot establish. Missing evidence or failed checks leave the model in review.

Use [Hands from Reference to Motion](references/hands.md) for every hand. Build the empty hand in isolation and approve the wrist, cupped palm, thumb web, joint shapes and fingertip pads in clay before fitting gloves, gear or effects. Check the two sides separately in the intended gestures. For an articulated hand, exercise the individual bends and thumb opposition on the saved rig.

[Check each finger in isolation](references/hands.md#check-each-finger-in-isolation). Measure thickness across the joints and between them in neutral and in action. Overlap can hide a collapsed finger even when every whole-hand silhouette passes. A pinch blocks delivery.

Compare opposing drawings of the same pose on one landmark-registered canvas. Use `scripts/reference_masks.py --opposing` and the controlling reference guidance in `references/quality.md`. Preserve originals, masks, registration and raw discrepancies. Follow the user's chosen close-ups for shape, even when the stance must change. Keep wrist and ankle placement, proportions and ground contact under review. See `references/hands.md` for conflicting poses. Never shift individual parts in a capture to clear a failed score.

Require **at most 2% silhouette error for the bare head, under 3% for the styled face and under 5% for each other part**. **Target 98–99% silhouette overlap or better for the body and each visible leg** in every matched view, for humans and creatures. Report the target separately from the minimum acceptance limit. Aim for 2% error on the styled face and 3% on hair, beard, each hand, each foot and every individual finger and toe. Check every matched angle, side and pose separately in paint and clay. Never average away a failure. Measure individual digits with gaps intact. Inspect skin for mottling, seams and baked shadows from above, below and both sides. Resolve visual defects, likeness, digit separation and ground contact before clothing or rigging.

Use the [per-angle silhouette check](references/faces.md#check-every-matched-silhouette) on each delivered model. Report the weakest angle and every individual score. Keep correcting and retesting until all angles and local checks pass. Document unmatched views as visual only.

[Verify each hand and foot independently](references/hands.md#verify-hands-and-feet-like-faces) to the same standard as the face. Require seven fixed views per part in paint and clay, local profile, landmark and color limits, visual findings, pass history and verification against the exact delivery file. Include the intended gesture and the loaded foot. Repeat after skinning, animation, outfit changes and optimization. Keep the asset in review if any required part lacks evidence or fails.

On characters, make the [face, hands and feet](references/inspection.md#face-and-hand-checks) the first detail pass after blocking the pose and the last detail pass before delivery. Include an `anatomy` entry for every visible face, hand and foot in the study. Inspect native-resolution close-ups, opposing angles and a turn through each profile. Match the likeness, expression and gaze, the anatomy and gesture of individual fingers, and the contact with every held item. Look under headwear at both temples. Trace the roots into the inner rim and check the eyes, brows and ears. Fix the surface and pose before painting wrinkles, hair and nails. Keep findings separate for each side and part. Do this in the preview and again on the saved asset.

## Fit Once and Sculpt in Parts

Use [the sculpting method](references/sculpt.md) for construction and [the local tools](references/tools.md) for calibrated cameras, named 3D points, quick previews and comparisons. Save the study beside the editable source. Use it again for revisions.

- Match cameras to the artwork. Register an orthographic sheet by common landmarks, scale and ground plane. Match perspective photos with separate cameras. Mark which measurements come from the source and which are estimates. Fit corresponding visible points in 3D. Resolve inconsistent marks before chasing shape errors. Keep cameras fixed for comparisons.
- Build editable, named components around shared dimensions. Fit the head, stance, limb lengths, silhouette and depth from several views before refining them. Keep the full assembly available for checking occlusion and contacts.
- When a rigid item's angle hides its true shape or skews a marking, [build the item separately](references/equipment.md#build-rigid-parts-separately). Check it face-on in its own coordinates, then fit that same part to the subject. If it looks right alone, check the mount before changing the design.
- Address the difficult joins early. Inspect the face, both hands, closed grips, layered hems, shoulder and collar fit, straps, books, boots and support points when present. Check analogous small features on props, creatures and products. Use close inspection angles even where the main views look convincing.
- Model every feature that changes the outline, parallax, gaps, contact or cast shadow. Match the drawing's surface detail using stable texture coordinates, material boundaries and painted or traced motifs. Preserve the number, direction and placement of markings across folds. Inspect geometry in plain clay, then inspect the finish in neutral and project lighting.

## Review the Standing Model Before Motion

For full builds and broad refits, use [at least ten critical revisions after the baseline](references/static-passes.md). Start with the first complete model. Carry each defect into the next revision. Continue until each view and critical feature passes its own predeclared limits and visual review. After two stalled attempts, revisit the registration and repair method. Save a front, profile and back sheet for every iteration with the same cameras. Test open seams, physical crossings and hidden details separately. Compare against the drawing and the best prior result in each view. Report remaining differences before adding motion. Respect narrower requests and explicit pass counts.

Check [each attachment from the root through the first bend](references/static-passes.md#inspect-each-attachment). Include tails, wings, horns, ears, straps and other projecting parts. Freeze a close profile, a neighboring good section and two other angles. Measure local shape and direction separately from overall fit. An unresolved attachment blocks motion and delivery even if the whole silhouette passes.

## Catch Errors Before the Final Bake

Run one coordinated review of the full geometry with inexpensive shading. Use the same topology, part ownership and mounts planned for delivery. With the procedural sculpt API, call `sculpt()` then `bake(0)` in memory for this preview. Keep previews separate from the runtime resource. See [preview and comparison commands](references/tools.md).

- Compare the actual mesh with **every** reference from matching cameras, and inspect oblique views between them. Review matched close-ups and the actual play distance. A painted line cannot substitute for a missing edge or an open gap.
- Measure high-risk details in source pixels or real units. Check orientation, counts, local contours, contacts, clearances and intersections. Exercise each allowed swap and restoration. Use tolerances justified by the source and scale. Record sample coverage, largest misses and unresolved details. Keep reference disagreement separate from model error.
- Turn a user-marked defect into a repeatable [local check](references/inspection.md#check-a-reported-defect) in the subject's study. Reproduce it on the old model, repair the shared geometry and test the same patch and its neighbors in the preview and saved model. Keep the user's preferred part even when another version scored closer to the outline.
- Collect discrepancies across all views. Correct common causes first, then fix related parts together. Protect accepted geometry, UVs, paint, poses and mounts. Review the affected regions and their neighbors, then rescan the assembly. Continue within the same request. Avoid restarting the whole sculpt or asking the user to spot each defect.
- If a visible feature still differs, correct it where the references allow. For irreconcilable views, keep one physically coherent solution, name the governing view and show the remaining difference. Mark hidden areas as inferred. Do not report an exact match for an unresolved feature.

## Inspect Every Comparison and Correct the Model

Run [the AI inspection](references/inspection.md) as part of conversion. Use the image viewer to actually examine every numbered sheet from `review.py`. Compare artwork, Paint, Clay and Wipe for every full view and named detail, inspect both finishes on extra angles and inspect **every Spin frame** in order. Open original pixels for small details, questionable areas and transitions. Review the model between views, even when the outline measurements pass.

Record view-specific findings in `inspection/notes.json`. Fix visible errors in the editable model, rerender, and check the whole set again, including prior defects and adjacent parts. Never hand the first pass to the user as a list of things for them to find. Run `review.py --verify` as described in the inspection guide. Pending checks, repairable defects, stale evidence and failed limits block handoff. Keep working until they are resolved. If genuinely blocked, identify what remains and withhold approval.

## Bake and Verify the Saved Model

Run `python scripts/mesh_integrity.py model.glb` from the suite on every saved export. Require a watertight mesh, zero open edges, zero degenerate triangles and consistent face winding for every solid. Check the close-up in paint and clay with covering parts hidden and restored. A closed mesh can still have a spike. Fit each visible contour only to the part that creates it. See `references/quality.md` in the suite.

After the geometry and swaps pass, bake the changed model at final quality. Reuse the project's settings. Choose density and texture resolution according to the smallest real features, close-up distance and runtime budget. Keep a detailed editable master if a lighter runtime copy is needed.

Reopen the saved resource in the target engine. Repeat the full AI inspection on fresh final captures, outfit changes and relevant motion checks. Confirm scale, axes, pivot, shading, UVs, texture resolution, normals, part tags and attachment behavior survived export. Inspect both detail and normal viewing distances. When delivering a build, [check the exported asset](references/tools.md#verify-the-delivered-model) against the reviewed resource. Report desktop and device evidence separately.

Deliver the editable sculpt, reference mapping, runtime model, required materials, and a visual comparison. Include dimensions, mesh statistics, supported swaps, checks performed, deviations and inferred areas. Prefer a native Godot scene or mesh plus dependencies for custom shaders. When a portable model is needed, supply a GLB with compatible materials and named parts and verify its import. Keep the creation source available for the next revision.

For a dark mark, mottling or a suspected gap, [separate skin color from shape](references/quality.md#separate-skin-color-from-shape). Check shaded paint, unlit color and clay at the reported angle. Verify the surface owner before moving any vertices.

## Rig and Verify Character Motion

For Jump, follow the [jump checks](references/jump-checks.md) from crouch through recovery. Preserve the approved face, underlayer and previous clips. Test the exported soles at takeoff and touchdown, both knees during flight and compression, and the hair, beard and cape through settling. Record the checks for each supported configuration.

For Walk and Run on an approved character, [test the moving layers together](references/stride-checks.md). Keep the face and underlayer fixed. Sample both knees, trailing heels, swinging gear, hair, beard and cape on the delivered rig at keys and between them. Check coverage with the cape hidden, then restore the full outfit and check contact again. Repair the first failing layer and repeat the same phases across affected variants. Record which tests ran on the saved asset and in the viewer.

Treat fixed joint distances as a release requirement for every rig and motion change. Never stretch or compress rigid segments or slide their sockets to achieve extra reach. Verify [bind lengths and socket attachments](references/rigging.md#verify-fixed-lengths) after all runtime modifiers, including at maximum stride. Withhold approval if either check fails or is missing.

After skinning, [recheck facial likeness](references/faces.md#preserve-likeness-through-motion) at rest, through supported expressions, blinks and gaze changes and on return to neutral.

Before skinning, [inventory every textile](references/cloth.md#find-what-holds-each-piece). Fitted cloth flexes with its wearer. Check gravity, contact, lag and recovery for each loose panel. Review both knee lifts from the front and both sides in Walk and Run. Revise any cut that the knees push forward, even if nothing clips. [Measure both the lengthwise bend and the free hem](references/cloth.md#measure-bending-and-hem-shape). Reject rigid rows, locked borders and decorations that slide over the folds.

For animated characters, follow [Character Motion](references/motion.md). Verify the bare rig and any enhanced cloth playback separately. Preserve the approved rest pose and build a separate skinned copy. Inspect every angle through each gait, including the loop seam. [Measure the gaze and headwear](references/motion.md#check-the-walk-from-the-front) through each stride. [Inspect moving layers and joints](references/motion.md#inspect-moving-layers-and-joints) at every step. Measure both planted feet against the moving ground. Keep drift below 2% of each boot's length. Recheck the exported file in the target player before sharing it. Keep static models on the existing Spin workflow.

## Inspect Every Revision

Run the mandatory [release inspection](references/quality.md) before delivery. Use the capture and regression scripts for animated galleries. Compare components with the artwork and previous export, correct defects and repeat the review. Record omissions explicitly.

## Deliver the Viewer and Local Comparison

For every new model and revision, open the verified `viewer.html` on Spin with the full original artwork above it. Check the standard views, model details, zoom, pan and reset. Keep the [offline comparison](references/tools.md#deliver-the-interactive-comparison) in `review.html` for inspection. Share the current viewer first and link the local comparison separately. Summarize what you found, fixed and checked again, with any irreconcilable reference differences or hidden details you inferred.

- Show every reference beside its matching render. Include Changes, the snapshot measurements, Paint, Clay, Wipe, registered detail close-ups and the model's mesh counts. Label extra inspection angles separately from supplied artwork.
- Include **Spin** with a 0Â° to 360Â° slider. Render a full turn of the same painted geometry at a fixed scale and pivot. Keep the whole model visible, including equipment. Return to the exact starting image at 360Â°.
- Open the finished page offline. Check the comparisons, detail controls and rotation at desktop and narrow widths. Inspect the quarter turns and the angles between them. Correct capture or framing issues and regenerate the page after any model changes. Report any remaining gaps.

Finish the [publishing steps](references/publishing.md#finish-each-model-turn) for an enabled Site after the final local review. Verify the deployed model link. If a check or deployment fails, preserve the last good viewer, report what remains local and give the specific blocker.

## Recheck Symmetry Last

Before sign-off, [verify every required pair twice](references/quality.md#recheck-symmetry-before-delivery). Reopen the finished export after optimization, then repeat on the actual delivered asset. Compare the complete mirrored surfaces, paint, normals and skin weights at rest and under matching loads. Review both sides in motion. Preserve documented asymmetry. Any change invalidates the affected checks. Missing evidence or an unexplained difference blocks approval.
