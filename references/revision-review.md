# Review a Revision

## Recover the Accepted State

Read the last decision about the affected part. Record the character and variant, source sheet and option, approved model revision, requested change, protected features and stopping condition. Keep these notes with the asset. A choice of "4" refers to a particular sheet. A later request can keep its face, take the cloak from a different sheet and discard the hat. A rejected batch stays out of the next build unless the user explicitly recovers a part.

Distinguish an approved design from an approved measurement source. If an outfit drawing changes the body proportions, first compare the same rig in the base layer and in the outfit. Match camera, pose and scale. Show the two versions in rotation if requested. Keep clothing volume separate from changes to the body. Rebind and recheck the affected layers if the user selects new proportions.

## Reproduce the Complaint

1. Reopen the exact export and the reported viewing state. Reproduce the user's crop, scale, angle, layer, movement and time. Save the adjacent angles or frames. A marker in a screenshot establishes where to look. Check what is actually there before inferring the cause.
2. Isolate the layer responsible. For a changing face, freeze motion and orbit one mesh in a second renderer. Compare geometry, unlit paint and the viewer. For a doubled translucent face, show the underlying skull, translucent shell and mist separately, then in combination. Look for a second contour, hard circles, sorting changes and an abrupt change in softness at the neck. Preserve the intentional layers.
3. Compare the artwork, prior export and candidate at the same scale. For a requested two-row comparison, put the artwork above matched painted views, with clay and measurements available separately. Keep the full model visible in addition to any crop. Give the user the current result when asked, including an unfinished study.

## Protect Previous Work

For each important edit, identify the failing measurement and a neighboring feature that must survive. Keep the reference, camera, units, resolution, sample locations and thresholds fixed. Track local differences even when the aggregate improves.

| Requested Change | Measure Again | Keep Fixed |
|---|---|---|
| Round a nostril in profile | Opening height, rim curve and underside depth on each side | Front bridge, approved eyes and lip seam |
| Soften a temple | Width at several front-to-back sections and color across the transition | Brow tails, freckles and profile |
| Make the hair fall behind an ear | First supported lock, settled gap and motion after a turn | Ear rim, horn exposure and bare head |
| Make one sleeve tighter | Clearance at the elbow, wrist and cuff in motion | Approved pants and body proportions |
| Refine gill forks | Visible curvature and gaps beneath each rim | Cap placement, exposed underside and adjacent roots |

Save the baseline, the best accepted result and each proposed change separately. When the same complaint survives repeated gains, inspect the residuals before another batch. Check the drawings against each other, test the disputed feature in isolation and change the method if the same error returns. Restore the last good feature when a trial regresses it. Keep the requested pass count and stop point. Count distinct changes reviewed on the model separately from solver steps, parameter combinations and repeated captures.

For each comparable snapshot, give the original score, candidate score, change, worst location and result against the actual request. Separate silhouette, internal curves, color, texture, visibility and motion. An outline says nothing about the color of an iris. Report missing evidence, uncertain depth and conflicts against the original even after a corrected study is approved. Use [Object and Creature Accuracy](object-accuracy.md#run-the-check) for the applicable minimum.

## Verify a Local Image Edit

Keep the approved original and a filled edit mask at native resolution. Identify the visible change in concrete terms, such as removing four dark holes while preserving the belt tail, its overlap and the buckle. Save a separate candidate. Compare lossless images in the same color space.

Run `python -B scripts/protected_edit.py approved.png candidate.png allowed.png` from the Forge checkout. Supply single-frame PNG files. Use 8-bit RGB or RGBA images and a 1-bit or 8-bit grayscale mask with white editable pixels and black protected pixels. The check compares decoded RGBA values including alpha. Exit 0 requires at least one changed pixel inside and zero outside. Exit 1 reports a no-op or drift. The reported box uses an upper-left origin and excludes the right and bottom bounds. Exit 2 indicates unusable input. Inspect each requested change at full size. Removing only one of four holes can pass the location check.

## Prepare a Print Study

For a miniature, agree on final size, pose, support points and required output. Check the rear and underside for invented loops, unsupported wisps, floating armor, weak joins and fused gaps. Preserve the master. Thicken, group or support fragile details on a separate print variant when appropriate for the process. Use the requested scale and printer constraints. A useful drawing for modeling can still be unsuitable for printing.

For raised relief, keep the color regions separate and inspect a cross-section of the reopened file. Verify each raised layer contacts the base, the intended heights survived and the thinnest strokes are present in the slice preview. Distinguish concept art, exported geometry, a checked slice and a successful physical print. Keep outside services optional and respect local-only work.
