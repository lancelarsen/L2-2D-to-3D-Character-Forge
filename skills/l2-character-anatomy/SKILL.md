---
name: l2-character-anatomy
description: Measure and repair character or creature proportions, surface anatomy and joint placement from reference art through animated export. Use for head size, neck length or definition, collarbones, torso or limb ratios, joint centers, symmetry and lost or distorted anatomical detail.
---

# Character Anatomy

For full builds, broad refits and face reconstructions, generate or recover a matching 2D study without hair or beard. Compare the bare 3D head directly with the square front, true profile, three-quarter and rear drawings. Keep brows, lashes, ears, horns and intentional asymmetry. Check the eye line, nose, mouth, chin and jaw locally. Inspect the nape and throat for gaps, seams or a circular ledge. Require visual likeness and at least 98% overlap in paint and clay per angle. Follow Character Forge’s `references/faces.md` and verify ten or more dedicated revisions with `scripts/bare_head.py` before fitting hair. Keep focused checks scoped.

Start with the approved reference and the actual saved model. For a review, explain and show what differs before suggesting a repair. Respect a review-only request. For a repair, save the original and lock every approved feature outside the requested region.

## Measure the Build

1. Identify the species, age, build, stylization, rest pose and intended asymmetries. Use the subject's own proportions. Keep a deliberate large head, long limbs or extra joints. Label inferred or obscured landmarks and say what would resolve them.
2. Match front, profile and back at one scale with the same floor, pose and camera. Correct rotation and perspective before comparing sides. Use undressed geometry or isolated parts to locate the skull crown, jaw, shoulder ends, pelvis and soles. Exclude hair, horns, clothing, footwear and pedestals from stature. Keep the visible silhouette as a separate measurement.
3. Compare stature in head lengths, head width to shoulder span, chin to throat hollow in head lengths, neck width to jaw width, shoulder to pelvis, upper to lower limb segments and hand and foot lengths. Measure corresponding landmarks on both sides. For creatures choose the equivalent load-bearing chain and body axis. Compare profile depths and front widths separately. Mark incompatible views as unmeasured.
4. Check the shape within the outline. In matched paint and neutral clay, light from both sides and inspect front, both three-quarters and profile. Trace paired landmarks from origin through the crest to the insertion. Sample depth across and along each feature. A symmetric blank area still fails if a reference feature disappears. Check the exported surface again after reduction.

## Check a Loaded Hand

Preserve the neutral hand. Seat the palm against the actual handle, stagger the finger curls and oppose the thumb. Check the thumb web, tip spacing, knuckle arcs and the opening through the fist. Inspect from both sides with the item hidden and restored. Measure contact patches on each intended pad and look for crossings between fingers. Several pads can touch a shaft while the grasp still looks loose. Follow `references/held-props.md` in Character Forge.

## Check the Casting Hand

Watch the bare hand draw the symbol with the effects hidden. Compare the thumb and each finger joint with the approved closed fist at the first mark, every turn and the final point. Check knuckle alignment, the thumb outside the folded fingers and the wrist through the turn. Look for fingers opening early or a thumb disappearing into the palm.

Compare the closed fist through the hold with the flat palm during the push. Inspect the palm plane, thumb web and each knuckle through the fingertip from the front and edge with the glow hidden. Keep natural finger spacing and wrist thickness. A straight fingertip path can hide a kink at the middle joint. If the heel of the hand hits the cuff, adjust the elbow and forearm together and check the shoulder drape again. See `references/spellcasting.md` in Character Forge.

## Examine the Region in Question

When the face looks short or wide, compare crown to chin and cheek width against the same full-body reference first. Then register the pupils and measure the vertical intervals to nose base, mouth seam and chin, plus widths at temples, cheeks and jaw. Show the signed differences. Lengthening the chin alone can leave the nose and mouth too high. Preserve the eye line and recheck the neck and shoulders when the head goes back on.

For an ear repair, distinguish the free rim from the attachment. Trace the upper join, groove behind the ear and lower root on both sides. If reusing an earlier ear, register only that part against the current skull. Check the blend in front, back and grazing views before accepting the donor shape.

For curved paired anatomy, compare registered sections at adjacent levels. Measure the forward taper, depth of the widest point and curvature on each side. Use “Check Cross-Sectional Curvature” in the Forge guide `references/faces.md` and its `scripts/section_curvature.py` helper. Distinguish an inferred contour from a measured reference.

Check local curvature separately along both bare head profiles, turns, crown and nape. Follow “Check Local Profile Curvature” in `references/faces.md`. Split traces at intentional breaks. Repeat after changing proportions or mesh density.

For a muscular torso, check both profiles and a low three-quarter view in clay. Follow the paired pectorals from the sternum to the upper arms. Check the lower edges, armpits and transition into the deltoids for isolated bulges. Judge the rear silhouette with and without clothing. Separate pelvic depth from fabric thickness and the volume of a tail root before changing any of them.

- **Uncovered head.** Compare the matched styled and hair-free studies. Check the skull profile, both ear roots relative to the eyes and jaw, the curve under the chin and the nape into the shoulders. Check from below if the jaw hides the throat. Mark any inferred contours.

- **Head and neck.** Separate skull size from hair volume, jaw projection from neck length and shoulder slope from head position. On a humanoid trace the two bands from behind the ears toward the inner collarbones. Look for a central hollow, distinct clavicle ends, the outward sweep to each shoulder and a gradual transition at the nape. Match the strength of those forms to the design. Compare the under-chin shadow with and without direct shadows.
- **Nape and shoulder blades.** With hair and gear hidden, compare the rear view and both rear three-quarter views. If the reference shows them, trace the paired forms beside the spine, the shallow groove between them, the small rise at the base of the neck and the sweep over each shoulder blade. In clay, move the light from one side to the other. The highlights should move with the light while the forms stay in place. Check the same areas in paint at matched scale, then restore straps and collars and check their fit. Record which depths you inferred from shading.
- **Trunk and attachments.** Follow the rib cage, waist, pelvis and shoulder blades in profile. Inspect the roots of tails, wings and extra limbs with the outer layers hidden. Check volume and a continuous transition at the attachment.
- **Limbs.** Put the elbow, wrist, knee, ankle and toe pivots inside the corresponding anatomy. Find the kneecap and back crease separately. Compare calf peaks, Achilles taper, heel placement, arches and the wrist to palm transition. Reflect corresponding sections in joint-local space at rest and under matching loads. Preserve handedness and the inside and outside of each foot.

## Check Uncovered Surfaces

Hide the hair, beard and other coverings independently. Trace the skin from the nape into the back and from the jaw to the chest. A contour beyond the shoulder may belong to a lock. Compare depth, part IDs and cross-sections to the approved bare body before adjusting anatomy. A closed shell can still have a spike or a deeply pinched crease. Use the skin checks in Character Forge's `references/quality.md` for mottling or apparent slits.

When the user selects hand and foot detail sheets, use the compatible close-ups for neutral shape and the full figure for scale and placement. Correct the stance at the joints where allowed. Check the toe gaps from above and below, finger webs edge-on and the wrist and ankle joins through a turn. See "Resolve a Conflicting Stance" in `references/hands.md`.

## Check Again as the Model Changes

- **During construction** record landmark positions, ratio targets, uncertainty, acceptable ranges and the reference views before editing. Lock the approved face, hands and other identity features.
- **Before rigging** inspect the neutral base in matched views and close-ups. Resolve failed dimensions, missing relief, abrupt joins and unplanned asymmetry before fitting outer layers.
- **After rigging** compare bind and neutral export with the accepted base. Test extremes, contacts, passing poses and landings. Rotate joints with fixed segment lengths. Never lengthen a limb to reach a target. Adjust the reach, trajectory or timing. Check that each bend stays at its landmark and preserves volume.
- **Before delivery** reopen the exact optimized asset. Repeat the same measurements, paint, clay and symmetry checks. For motion inspect each supported gait and control extremes, including both sides of asymmetric actions. Compare the two sides at equivalent loads, often half a cycle apart. Trace losses to the first stage where they occur and rerun affected checks after repairs.

Keep measurements, review evidence and the exact asset digest together. Use the Forge guide in `references/anatomy.md` and run `python scripts/anatomy.py measurements.json --plan plan.json --asset model.glb` from the suite. A missing check, a critical local failure or a visual mismatch stays open even when the averages pass. Report the largest error, its location and any unverified view. Follow the suite's symmetry, face, hand, foot and rig checks as applicable.

The suite is `l2-2d-to-3d-character-forge` beside the installed skill or two levels above this directory in the source checkout.

## Finish Each Character Turn

Follow the user's standing GitHub instructions, including for skill-only edits. When authorized, run the relevant checks, commit only this turn's changes, push to each owning GitHub repository and verify the remote commit before replying. Skip empty commits. Respect local-only requests and report any work left unpushed.

If the user has configured a private character source backup, follow its end-of-turn instructions too. Include new or revised originals and editable files from this turn, even outside the project checkout. Verify the private destination and the remote commit. Keep private assets out of shared skill repositories.

For temporary viewer checkouts, follow `$l2-model-viewer` before opening Site source. Use a detached worktree that shares the permanent viewer's Git history.

After verifying all required GitHub commits and backup contents, remove this turn's disposable staging files, downloads and test restores. Recheck exact paths and contents first. Preserve originals, deliverables, evidence, shared work and anything changed, unexpected or linked. If verification fails, keep the files. Confirm cleanup and report any leftovers.
