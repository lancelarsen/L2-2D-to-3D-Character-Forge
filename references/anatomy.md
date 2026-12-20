# Checking Anatomy Against the Reference

A head can be the right size and still look wrong where it meets the shoulders. Check three things separately. Do the landmarks line up? Does the surface turn between them? Does that shape survive the lighting and export?

Use [Character Anatomy](../skills/l2-character-anatomy/SKILL.md) for the review. For a focused repair, record the change and the dimensions to preserve. Follow the [full base review](static-passes.md) for a new build.

## Register the Views

Choose one body axis, floor, neutral pose and scale. Save the camera settings, landmark names, units and annotated source views. Use the same landmarks on the art and the mesh. Measure straight distances in the same plane. Keep a projected width separate from a joint distance in 3D. Never rescale a single head or limb to make it fit.

| Question | What to Record | Common Cause of a False Match |
|---|---|---|
| Is the head the intended size? | Crown to sole divided by crown to chin, then head width divided by shoulder span | Counting hair, ears, horns or heels |
| Is the neck too long or wide? | Chin to throat hollow divided by head length, neck width at matched heights, jaw width and shoulder slope | A raised chin, flexed shoulders or hair covering one edge |
| Does the shape read clearly? | Signed section depths, landmark spacing and local contrast on each side | Flat surfaces with painted highlights, or shadows across the throat |
| Do the joints bend in the right places? | Centers, distances between neighbors and surface folds through the intended range | A centered kneecap over a misplaced pivot, or a limb stretching to reach the floor |

Use the reference to set targets and allow for its resolution. An illustrated or nonhuman design can have different proportions on purpose. Record exclusions and the views that support them. Label any inferred depth. A single painting cannot establish depth in millimeters.

## Inspect Local Form

1. Take cross-sections perpendicular to the feature and repeat at the origin, midpoint and end. Measure signed relief from the feature to the chord between its neighbors. For equally spaced samples, use `center - (left + right) / 2`. Keep positive ridges and negative hollows distinct. Use the same coordinate frame, spacing and sign on both sides.
2. On an exposed humanoid neck follow both bands from behind the jaw to the inner ends of the collarbones. Sample the central hollow and the sweep of each collarbone. Inspect clay with low-angle light from both sides. Compare the painted version with shadows on and off. A diagonal cast shadow can obscure good geometry. Restore missing volume in the sculpt before adjusting light or color.
3. Use matching crops and comparable lighting for image measurements. For contrast, record the sampling windows and the luminance spread divided by the mean. Skip unusably dark windows and mark the result incomplete. Report errors by location and the worst sample alongside any average. An equal average can hide a missing band on one side.
4. Reopen the reduced export. Sample the surface at the same physical locations, even when the vertex counts differ. If reduction erased a landmark, preserve its neighborhood and repeat the test. Check for new gaps, flipped faces or abrupt color changes.
5. Compare equal loads in motion and review front, side and oblique views. Test both sides of asymmetric actions, landing and the limits of stride and pose controls. Check segment lengths and pivot tracking with the rig and symmetry tools. The anatomy report complements those tests.

## Run the Measurement Check

Keep a separate plan for each stage. Use `construction`, `pre-rig`, `post-rig` or `delivery`. Set the inventory, tolerances and motion list before measuring a candidate. Use `[]` for a static asset. A post-rig review needs at least a test pose. Save the plan with the approved reference so an export cannot silently drop a failed landmark.

This small example shows the file format. Its dimensions and tolerances belong to a fictional design. Include all relevant regions and poses in an actual review.

```json
{
  "stage": "delivery",
  "motions": ["turn"],
  "checks": {
    "stature": {"kind":"ratio","target":[720,96],"unit":"heads","tolerance":0.05,"source":"neutral front drawing"},
    "neck.L": {"kind":"relief","target":1.5,"unit":"mm","tolerance":0.3,"source":"approved sculpt section A"},
    "neck.R": {"kind":"relief","target":1.5,"unit":"mm","tolerance":0.3,"source":"approved sculpt section A"}
  }
}
```

For `ratio` supply two positive distances in matching units. For `relief`, supply either a signed depth or three evenly spaced depths as `[left, center, right]`. The checker subtracts the mean of the two outside samples from the center. Use signed numbers for `position` and `appearance`. Every tolerance is an absolute difference in the reported unit. Add separate entries for critical sections and each side. Use at least one ratio and one relief measurement. Keep the original readings and the method used to collect them.

Record the actual file's SHA-256 digest and the matching review files. Use a path relative to the measurements file for each capture or contact sheet. Add a `motion/<name>` entry for every listed action. Mark a visual failure even when the numeric error is small.

```json
{
  "sha256": "replace with the measured asset digest",
  "values": {"stature":[1500,200],"neck.L":[5,7.4,7],"neck.R":[7,7.45,5]},
  "reviews": {
    "clay": {"file":"clay.png","passed":true,"note":"Both profiles preserve the raised bands."},
    "paint": {"file":"paint.png","passed":true,"note":"The hollow stays visible under the chin."},
    "motion/turn": {"file":"turn.png","passed":true,"note":"The neck retains volume through the turn."}
  }
}
```

Run from the Forge checkout.

```sh
python scripts/anatomy.py measurements.json --plan plan.json --asset model.glb
```

Exit 0 means the recorded checks passed. Exit 1 identifies a failed measurement or visual review. Exit 2 means the evidence is missing, invalid or for a different asset. The checker records digests and evaluates supplied readings. It cannot locate a feature in artwork, authenticate the capture, or discover landmarks omitted from the plan. Verify those during review.
