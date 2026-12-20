# Tail References and Review

## Draw One Tail From Seven Directions

Make a dedicated 2D sheet for **each tail** before shaping it. Use the approved character art to choose the scale pattern, underside, spines and tip. Mark the exact pelvic attachment, exit angle, signed bends, length along the curve, cross sections at each bend and tip direction. Preserve the same anatomical side and handedness in every drawing. Show the root in the body sheet too, both bare and through the outfit opening.

Ask the artist to rotate the orthographic camera around one unchanged pose. Include front, rear, right, left, above, below and a three-quarter view. Maintain one scale. Frame the entire exposed tail with space around it and keep every spine and gap visible where the angle permits. Distinguish the top, sides and belly. Include additional poses when they have matching references.

Archive the paintings and their provenance. Disclose any blockout or previous model used for perspective guides. Never use the candidate's own renders as its reference. Derive masks from the visible art and inspect the negative space around each spine and the tip. Document any opening plane, keep it identical for art and captures and also inspect the intact attachment.

## Check the Drawings Before Sculpting

Register opposite pairs on equal canvases, with a horizontal reflection between them. Match the opening, bend stations and tip. Run `python scripts/reference_masks.py tail front.png rear.png --opposing` and repeat for right and left, then above and below. A conflict requires corrected drawings and new registration. A feasible pair still needs visual review. Freeze the accepted art, masks, landmarks, framing, scale and cameras before comparing passes. Keep the original art and baseline when replacing a contradictory sheet.

## Verify Every Angle

Declare the tail by name in the study's `anatomy` map and in `limb_reviews`. Use seven distinct detail cameras. Set `kind` to `tail` in the [detail plan](faces.md#capture-and-measure) and provide `front`, `rear`, `right`, `left`, `above`, `below` and `three_quarter` in both `cameras` and `views`. Register every additional angle too. Leave `visual_only` empty. Supply measured landmarks, profile edges, material patches and the complete foreground for each. Never crop away the root, spines or fine tip.

Reopen every delivered mesh. Compare its isolated tail against the fixed art in paint and clay. **Each angle, pose, finish and export must exceed 95% silhouette IoU**. The exact test is `100 * intersection > 95 * union`. Equality, missing angles and a passing average with a failing view all block approval. Record every score and the weakest view. Repair the geometry and repeat the entire comparison until every view passes. If evidence conflicts, document the conflict and repair the references before resuming. Keep an unresolved result open.

Check the centerline, width and taper at the marked stations. Inspect scales, belly plates, spine roots and spacing from both sides. Look for folds, reversed faces, detached tips and abrupt shading. Inspect the attached mesh at rest, during casting, through bends, across motion loops and on landing. Check the opening, clothing, legs, ground, self-contact and return to rest. An outline score measures shape in projection. Any visible defect still needs repair.
