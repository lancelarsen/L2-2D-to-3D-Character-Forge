# Outfits and Equipment

Plan for changes when the subject wears an outfit or carries equipment. Preserve the exact default look. Build swappable pieces present in the artwork and support the host's existing alternatives. A new wardrobe, inventory UI or change to the number of items the game allows is a separate design decision.

## Start With One Body

Build or reuse a complete, independently loadable character before fitting the first outfit. For humanoids, use simple opaque undergarments, bare feet and empty hands. For creatures, keep their natural covering and anatomy. Save the editable body, its materials and matching front, profile and rear renders. The base must load without any outfit files.

Fit every outfit to that same body. Preserve the face, hair, hands, feet, tail and other approved features. A hood can temporarily hide hair. Removing it must restore the original hair. Keep garment-specific shadows, embroidery, fasteners and effects on their own layers. If only dressed art exists, mark inferred areas and check the uncovered form before dressing it.

Reload the saved model. Compare the base alone, the first outfit, each available replacement and the restored base in the same pose and cameras. Check that no skin, toes or other anatomy vanished, no clothing marks remain and all hidden surfaces return. If there is only one outfit, verify that removing and reapplying it works. Repeat with motion when the model is rigged.

## Decide What Comes Off

Make a small table in the model source or its study. Identify each slot, the default piece, the mount, the surfaces it covers, any other slots it replaces, and what becomes visible when removed. Distinguish adding a ring from replacing a garment. Decide which trim, sleeves, straps, buckles, hair and pockets travel with each piece. Protect the skin, lining or base garment that must stay.

For a standalone character with no established scheme, keep the body or base garment, outfit layers and attachments as named editable components under one root. Use stable IDs. Keep each removable item replaceable without resculpting the body. Give every legal state a complete visible surface. Infer a conservative underlayer where art is silent and label it. Model the inside of exposed cuffs, collars, capes and open hems. Preserve every covered body surface in the editable master. A runtime visibility mask can temporarily hide covered areas. Recompute it from the layers still equipped after each swap.

For a fitted garment, define its seam loop and clearance against the underlying form. Keep lining, thickness and trim with the layer. Hide covered patches as needed to avoid flicker and poking through. Check what is revealed at the shoulder, waist, neck, cuff and boot when removing it. Keep permanent details off the piece that disappears.

[Fit sleeves and pants separately](cloth.md#fit-sleeves-and-pants-independently). Keep approved garments fixed during a local alteration. Verify their shape, seams and attachments when equipped alone and after refitting the complete outfit.

## Build Rigid Parts Separately

Use a separate sculpt when the drawing shows a rigid part at an angle, partly hidden, or with a design that depends on precise alignment. This also works for a permanent attachment. Keep flexible details such as embroidery on the surface that bends with them.

1. Give the part a local origin, front and up direction, and attachment points. Use the clearest views to recover its proportions. Build the shape, relief and paint together in that frame. Copying an angled drawing straight onto the face can apply the same foreshortening twice.
2. Inspect the part alone, square to its face, in clay and paint. Check landmarks against the local edges at the same height. Preserve intentional offsets and asymmetry. Label any shape inferred from hidden areas.
3. Mount the same geometry and paint as one unit. Fit its angle and position from the attachment points, edge depths and overlaps across the fixed reference views. Look behind the part to verify contact and clearance. Recheck the saved assembly through a full turn.

For example, on a tapered shield, the ruby sits high on the centerline of the broad upper section. Measure its distance to each rim at that height. Then check how far the outer rim recedes along the arm and compare the projected outline with the drawing. A shield facing the front camera can pass the ruby check and still fail the angle check.

## Fit a Handheld Item

Use [Grip, Rigidity and Ground Clearance](held-props.md) to choose the grip location and check the exported carry. Treat the far end as a measurement point during a free carry. A second driven contact is appropriate only when the action calls for support.

## Follow the Host's Mounting Rules

- Rigid item. Define the mount in the character's local coordinates. Record its pivot, axis, orientation around that axis, scale and clearance. A held object often needs two anchors, such as a grip center and ground contact, plus a facing direction. Match the replacement's local socket to the mount. Check the hand closes around every supported size.
- Deforming clothing. Share the skeleton, bind pose and matching skin weights along seams, or use the host's existing deformation method. Check shoulders, elbows and knees while moving. Leave attachments meant to stay planted out of the body animation. Leave loose edges free to move and [check knee clearance](cloth.md#keep-hanging-fabric-clear-of-the-knees) after every outfit change. Recheck [each hand’s contacts](hands.md#pose-for-the-task) after every swap.
- Portable assets. Separate named mesh nodes under a common root work without a game shader. Preserve the same origin and units across files. Verify names, skeleton bindings, sockets and actual visibility behavior in the importer. When nonuniform scaling is baked into geometry, transform normals by the inverse transpose and normalize them.
- Packed meshes. Keep one owner per triangle. Duplicate boundary vertices if ownership changes. Preserve all material, UV, custom and skin channels. Apply visibility per character, including shadow passes. Inspect the result with the project's real shader. Replacing it with clay can reveal hidden defaults. Check for baked shadows or imprints from removed parts.

## Example of a Shared Mesh

A character can combine several removable regions on one indexed surface. If the host uses a per-instance visibility mask, choose stable identifiers and test the mapping in the actual shader.

| Item | Default Geometry Hidden | Fit |
| --- | --- | --- |
| Shoulder plates | Shoulder trim | Shoulder seam |
| Mantle | Shoulder trim and cape | Shoulder seam and back clearance |
| Ring | None | Outside of the glove |

In one possible UV layout the integer part of `UV.x / 8` identifies the region. Preserve the fractional paint coordinates. Use this convention only when the model and shader already agree on it.

For a compatible indexed mesh with tags encoded in UV.x, add this top-level field to the [study](tools.md).

```json
{
  "uv_x_tags": {"stride": 8, "labels": {"0": "Body", "1": "Shoulders", "2": "Cape", "4": "Staff"}}
}
```

The capture checks that each triangle has one known owner and every named region exists. Compare `parts` in the preview and final `capture.json` files. Each hash covers the region's triangle positions in order, independent of vertex numbering. A changed hash means positions or triangle order changed. Use the labels in [visible surface checks](tools.md#measure-visible-surfaces) to test which part shows at an overlap. Check UVs, paint and in-game behavior separately. Omit this field for standard texture UVs, separate nodes or another ownership scheme.

For an animated gallery, map each choice to the surfaces it owns in the [equipment settings](publishing.md#offer-equipment-choices). Check the empty slot from both sides, including any previously hidden underlayer, handle, straps and shadows.

## Check Replacements in the First Preview

1. Save the default view at a fixed camera and pose. Equip each item through the real application path. Compare the default, equipped and replacement-hidden states. With only the replacement hidden, the expected original layer should be absent. For an additive item the underlying figure should match the baseline.
2. Inspect newly exposed surfaces from both sides and behind. Check for floating items, original pieces still present, holes, seam gaps, double surfaces, old shadows, foot or base intersections and movement drift. Probe thin intersections before merging and inspect the final triangles after baking.
3. Switch directly between alternatives, then remove the item. Confirm that the original returns and that equipping one character leaves another instance alone. If the host supports simultaneous slots, check overlaps and removal in both orders. Compute the combined hide mask from the remaining equipment so removing one piece cannot reveal a layer another still covers.
4. Repeat on the delivered asset in motion and at normal viewing distance where supported. State what was authored for future swaps, what the app currently lets the player equip, and which combinations were exercised. A prepared socket alone establishes only the mount.

Record the visual result for each allowed swap and restoration under `assembly` in the [AI inspection](inspection.md). Inspect the seam at close range on both sides of the back view and at the motion extremes. Confirm the hidden layer stays covered throughout. A toggle can work while cloth still shows through a shoulder plate. Add a regression view at any angle that exposes a defect.
