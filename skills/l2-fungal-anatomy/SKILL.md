---
name: l2-fungal-anatomy
description: Design, reconstruct or inspect fictional mushroom and fungal creatures in 2D or 3D. Use for cap hierarchy, fertile undersides, stipe folds, attached growths and visible spore effects in character art or saved meshes.
---

# L2 Fungal Anatomy

## Read the Organism

Trace the load path from each distinct cap through its stalk to the ground. Use the chosen artwork to distinguish primary caps from buds, satellites, detached props and surface flecks. Record the intended count and handedness. Follow one cap around the turn by its attachment and neighbors, even where its rim disappears behind another. Keep a top view for overlap order and a low view for the undersides.

At each cap, trace the apex, rim thickness, section through the stalk and the junction beneath. Match the illustrated underside. For forked gills, follow a primary ridge to its daughters in clay under grazing light. Check for folded triangles, detached strips, intersecting tips and gaps at the junction. Pores and teeth need their own depth checks. Avoid imposing gills on those designs.

## Check the Saved Geometry

- Compare raw opposing drawings at a common scale before fitting. If they disagree, mark which view controls width and which controls depth on a separate construction plate. Keep the original scores visible. A mirrored guide provides one width measurement.
- Inspect a complete turn in clay, color and unlit material. Separate raised flecks and torn edges from pigment. Follow the grain across load-bearing folds and into the face. Protect lids, pupils, lip seams and other identity features during contour fitting. Inspect the opposite diagonal for dents even when the fitted views improve.
- Check each cap for folds that pierce its own underside. A closed mesh can still cross itself. On the reopened mesh, run `proper_crossings(vertices, faces)` from the shared Forge file `scripts/fungal/crossings.py` for one indexed cap at a time. Inspect the returned face pairs in section and in clay. This test excludes adjacent faces, contact and coplanar overlap. Inspect neighboring caps and the stem separately.
- If tightly spaced gills cross, keep the rays in order from the rim to the stalk. Try shaping relief along the local growth axis where neighboring normals converge. Reseat attached scales and droplets after fitting the lip. Recheck positive volume on each drop, the underside from both diagonals and the whole silhouette in the original cameras.
- For a growth that should penetrate a closed host, extract its root sample from the reopened geometry in the same coordinates as its intended parent. Test it against that parent alone. A ray through two overlapping stems can report a false gap. In the shared Forge checkout, `scripts/fungal/anchors.py` provides `embedded(triangles, points)` for one consistently wound closed shell. Group roots by parent. For open sheets, edge contact or a root on a boundary, inspect actual section cuts and surface distances. A contained point alone says nothing about the quality of the join or movement.
- For a raised growth collar with two embedded edges, sample both edges and the crest all the way around the saved mesh. A seated center can conceal a buried rim. Use `scripts/fungal/collars.py` in the shared Forge checkout. Pass one closed host and three rows of corresponding points to `inspect_collar(triangles, rows, clearance=...)` in edge, crest, edge order. Choose clearance in model units from the precision of the export. Inspect reported angles and gaps between samples in clay. A torn or deliberately open veil needs its own coverage check.
- When an attachment ends in a closed face inside its host, a buried rim can still hide an exposed center. Extract the actual triangles closing the end, excluding the side walls that enter the host. Use `inspect_inset(host, faces, clearance=...)` from `scripts/fungal/insets.py` on one closed host at a time. Review exterior faces and unresolved pairs in section. Recheck the crest, rim, end faces and neighboring growths after a repair.
- For two growths that should stay apart, compare their complete triangle surfaces in the reopened pose. Pass the two arrays and a gap in model units to `unresolved_pairs(first, second, clearance=...)` from `scripts/fungal/spacing.py`. Inspect the flagged face pairs in section. The test is conservative. A clear result still permits a whole closed growth to be trapped inside another. Check containment on each potentially nested pair of closed shells. For buried junctions, check the entire entry ring against the intended host, including edge midpoints. A buried center alone can leave a flat end exposed.
- Separate resting droplets from released particles. Check the first emission frame against the selected surface, then check direction, timing, clearance around the eyes and the source-defined trigger. Mark behavior untested when only the resting model exists.

Use the regular face, surface and body reviews for comparable anatomy. Keep character names, fixed counts, gameplay rules and individual thresholds with the owning project.
