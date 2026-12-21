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

## Blend the Attachment

Draw and build the thickest section where the tail grows out of the body. Taper smoothly toward the tip. Measure sections perpendicular to the local centerline at the attachment, just outside the garment, through each bend and near the tip. Check for a pinch followed by a bulge. Preserve features such as a club, fin or tuft when the approved design calls for them. Record the underlying shape separately from the ornament.

Carry each dorsal ridge down the middle of the upper surface. Follow the local curve as it turns. Check the roots and tips of individual spines from behind, above and both sides. Preserve the distinction between the top, flanks and belly. A centered row should stay centered when the tail uncoils.

Inspect the intact join in close-up with outer layers hidden and with each outfit fitted. Compare clay and paint under grazing light. Smooth the contour and the bend across several rows of vertices. Check coincident vertices on both sides of every material and UV boundary, including duplicate copies. Match their motion through skin weights and corrective shapes. Blend normals, tangents, color and roughness. Continue the direction, spacing and alignment of scales, fur or markings through the root. A closed mesh can still show a dark ring or a change in texture.

Measure width and depth at the body, at the garment edge and at closely spaced sections through the first bend. Compare them with the shaft beyond it. Start at the attachment so a narrow opening cannot hide a pinch. Repeat at both swing extremes and the center crossing.

## Cut and Stitch Each Opening

Trace the tail through the complete stack from skin to outer fabric. Cut each garment at its own exit plane. A robe with split panels can use a fitted insert around the root while the panels hang free below it. Keep the insert and its trim with the robe. Hide the underlayer to confirm the outfit closes around the tail on its own, then restore the underlayer and check that lining and stitches stay inside.

Start with the undergarments. In each layer the tail passes through, cut a smooth, rounded opening to fit the cross section and angle of the tail at that layer. Leave room for the full swing without exposing a gap. Keep the broad root intact. A tail poking through solid fabric or a painted circle leaves the garment unfinished.

Turn the edge under or bind it with a narrow strip. Sew a complete line of visible stitches around the opening, including the underside. Match the thread, spacing and finish to the garment's other seams. Keep the hem and thread with their garment when swapping outfits. Check the finished edge with the tail temporarily hidden, then restore it to judge the fit.

Let the opening flex with the tail base. Blend that motion into the surrounding cloth toward the pelvis and legs. Keep the thread attached to the same points on the hem through skinning, corrective shapes and cloth simulation. If a lifted thigh pulls the lower edge into a point, adjust the local weights or constraints. Preserve the tail's swing and the garment's natural drape.

## Check the Profile and Clothing

Record three separate observations for **each tail** on the reopened export. Each requires a `pass` in the tail review and the corresponding inspection. If no garment crosses a tail, describe the exposed root and confirm which layers clear it in the two clothing checks.

1. **Root profile (`root_profile`).** In true side view, trace the exposed outline from the back across the attachment and through the first bend. Repeat with each layer fitted. Follow the approved curve and its direction through the join. Reject an unintended hump, hollow, step or kink. Preserve the character's natural curvature and any intentional crest.
2. **Garment fit (`garment_fit`).** Compare the exposed root, the base layer, each garment and the assembled outfit from the side, rear and three-quarter views. Check the full opening for fabric gathered into a lump, a bulky rim, pinching, gaping or clipping. Refit the opening and spread tension across nearby fabric while preserving the waistband and intended folds.
3. **Stitched opening (`stitched_opening`).** Inspect the cut edge in clay and trace the stitches in paint from behind and below. Save close-ups of the full perimeter, lifting or hiding outer layers as needed. Reject raw or jagged edges, missing sections of stitching, floating thread and stitches that slide across the fabric. For animated exports, record how the opening follows the tail base through the most demanding pose in each garment.

When the user marks a contour, match the camera, pose, phase and scale using unchanged landmarks. State which edge of the mark you used. [Measure the local profile](tools.md#measure-an-attachment) against the guide and include an adjacent section that should stay unchanged. Record the peak deviation and its location. Set tolerances from the reference resolution and line thickness. Keep matching before and after close-ups. Fix the underlying shape with the layers hidden, then refit the clothes and repeat all three checks.

## Verify the Moving Tail

Anchor the base to the pelvis or corresponding body segment. Drive the swing from the gait and let changes travel outward. Keep the base steady relative to the body and let the tip reverse later. Adapt the arc and delay to the tail's length, weight and speed. Check the loaded and unloaded steps of a limp separately. Let a jump carry the tail through takeoff, flight, landing and recovery. Give idle and gestures appropriate settling motion.

For each repeating gait, sample a complete cycle on the exported skin, including both strides and the loop boundary. Track the signed lateral position of the tip relative to the pelvis and the direction of travel. Record both extremes and the timing of turns at the base, middle and tip. Require the tip to travel to both sides. Whole-body drift, a rigid sweep and a tip moving entirely on one side can all look like sway in profile. Document intentional asymmetry or a constrained pose from the brief.

Replay each delivered clip from behind, above, below and in profile. Pause at opposite swing extremes, the center crossing, maximum flexion, high steps and landing. Repeat [all three checks](#check-the-profile-and-clothing) on the moving skin and clothing after simulation, including frames between keys, transitions and the loop seam.

Follow the lower hem through a reversal and watch the fabric settle. Sample the sewn band against the moving tail around the full opening. Check for skin poking through, stitches slipping or stretching apart, and cloth dragged by a thigh or the tail tip. Record the sample count, any crossings and the worst view, clip, phase, layer and settings. Recheck the taper, centered ridge, embedded spine roots, legs, ground and self-contact. Repeat after optimization. Any visible defect blocks approval regardless of the silhouette score.
