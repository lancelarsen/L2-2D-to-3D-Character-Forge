---
name: l2-3d-inspection
description: Audit 3D assets and animated exports for reference mismatches, symmetry, clipping, surface loss, broken joints and regressions.
---

# 3D Inspection

Freeze the approved reference, prior export, cameras, units and lighting. Respect review-only requests. Otherwise repair defects in their editable source and recapture the same evidence. Distinguish measured failures, visual judgments and hidden surfaces inferred from other views.

## Inspect the Surface

Compare every comparable reference in paint and clay. Report per-view silhouette and landmark errors and identify the worst region. Inspect a full rotation, intermediate angles, underside and close-ups. Compare local mirrored shapes in neutral pose, including boots, soles, buckles, armor decoration, engraving, insets and attachment positions. Mask intentional asymmetry explicitly. Inspect normals, seams, UVs, material IDs, flicker, dark projection artifacts and lost detail.

## Inspect Motion

Check both sides through a full cycle, transitions, frame boundaries, intermediate control values and loop seams. Include the fastest and slowest settings. Inspect both the bare rig and dressed character. Measure socket drift in pelvis space, plate deformation in bone space, contact slide in ground space and actual intersections on the deformed mesh. Distinguish a designed hidden overlap from a visible crossing. Check waist occlusion, head follow, staff clearance, knee centers, ankle silhouettes, grips and cloth layering.

## Report

Record asset version, view, phase, controls, expected behavior, observed error, tolerance and before/after evidence. Repeat affected and neighboring tests on the reopened export and target player. Flag every untested case. A clean sample set covers only the poses checked.

## Shared Tools

For the full suite, locate `l2-multiview-to-3d` beside this installed skill or two levels above this file’s directory in the source checkout. Read `references/quality.md`, `references/inspection.md`, `references/rigging.md`, `references/tools.md` there for the detailed workflow and available tools. Resolve suite commands from that root. If installed alone, follow the steps above with the project’s own tools. State which measurements you could verify. Keep the task scoped to the requested work.
