# L2 Multi-View to 3D

Turn front, side and back artwork into an editable Godot model with [the Codex skill](SKILL.md). Explore the [live model viewer](https://l2-model-viewer.lancel2.chatgpt.site) or jump to a [detail view](https://l2-model-viewer.lancel2.chatgpt.site/#model=warden&view=ShieldFace).

## Choose a Skill

Use `$l2-multiview-to-3d` to coordinate a complete build. For focused work, call a specialist directly. The original skill includes all eight workflows and the shared tools.

| Stage | Skill | Use It To |
|---|---|---|
| [Character Design](skills/l2-character-design/SKILL.md) | `$l2-character-design` | Create or correct a 2D three-view turnaround, reusable art prompt or model brief for consistent 3D references. |
| [Model Reconstruction](skills/l2-model-reconstruction/SKILL.md) | `$l2-model-reconstruction` | Build or refine a static editable 3D model from multiple drawings or photos. |
| [Character Rigging](skills/l2-character-rigging/SKILL.md) | `$l2-character-rigging` | Fit or repair skeletons, skin weights, joints, foot pivots and rigid armor on an existing character. |
| [Character Animation](skills/l2-character-animation/SKILL.md) | `$l2-character-animation` | Create, retime or repair character motion, including Walk, Run, Limp, Jump, stride controls, foot planting and gait transitions. |
| [Cloth Physics](skills/l2-cloth-physics/SKILL.md) | `$l2-cloth-physics` | Fit and simulate cloth, capes, robes, belts, sashes or layered garments. |
| [Modular Equipment](skills/l2-modular-equipment/SKILL.md) | `$l2-modular-equipment` | Build separate props, armor, shields, weapons, accessories and interchangeable loadouts with reliable mounts and unequipped states. |
| [3D Inspection](skills/l2-3d-inspection/SKILL.md) | `$l2-3d-inspection` | Audit 3D assets and animated exports for reference mismatches, symmetry, clipping, surface loss, broken joints and regressions. |
| [Model Viewer](skills/l2-model-viewer/SKILL.md) | `$l2-model-viewer` | Build or update a local 2D and 3D model viewer, camera and motion controls, review pages or a configured hosted gallery. |

## Install in Codex

Clone this repository into the user skills directory, or use the Codex skill installer with this repository's URL. For a default installation, run the following in a shell that supports `$HOME`.

```sh
git clone https://github.com/lancelarsen/l2-multiview-to-3d.git "$HOME/.codex/skills/l2-multiview-to-3d"
cd "$HOME/.codex/skills/l2-multiview-to-3d"
python -m pip install -r requirements.txt
python scripts/install_skills.py
```

If you use a custom `CODEX_HOME`, substitute it for `$HOME/.codex`. Use Python 3.10 or newer with NumPy and Pillow, and a graphical Godot 4 installation for capture. Restart Codex to load the skill. For updates, run `git pull --ff-only` in the skill folder, then rerun `python scripts/install_skills.py` and restart Codex. The installer copies the eight specialist folders beside the orchestrator. It checks for local changes before updating them.

To use a single workflow without the suite, copy its directory from `skills/` into your skills directory. Each specialist includes its own procedure. The shared scripts, viewer runtime and detailed references come with the full checkout. Character meshes, private projects and hosting credentials are unnecessary for installation.

Try `$l2-character-rigging Check my existing rig for hip separation at maximum stride` or `$l2-3d-inspection Review the exported boots and report problems without editing the mesh`.

## Verify a Rig

[Check the exported joints](references/rigging.md) with `python scripts/rig_check.py samples.json --tolerance 0.001`. Supply point tracks in their intended parent frames and use the same units for coordinates and tolerance. The linked guide includes a failing example and explains how to interpret it.

## Try It

Need the artwork first? Copy the [Three-View Turnaround Prompt](references/turnaround.md) and fill in the model brief. The [armored warrior example](references/turnaround.md#armored-warrior-example) shows how to specify matching shoulder gems while keeping the shield on one arm.

Attach a turnaround you can use and ask Codex to build a model.

> Use $l2-multiview-to-3d to model this figure in Godot. Keep the mask as a separate editable part. Check its fit in profile and show me the finished model in Spin.

Codex fits reference cameras, builds the geometry and inspects the result from the supplied angles and between them. The [example study](assets/example-study.json) illustrates how to describe cameras and landmarks for your own sheet. The [fitting guide](references/tools.md) explains the local commands.

## Explore and Share

- Open `viewer.html` to see the artwork above the rotating model. Spin starts automatically when you open the viewer or switch models, unless you prefer reduced motion. In Spin, drag with the left mouse button to rotate at any zoom level. Drag with the right button to pan, scroll to zoom, and double-click to reset. On a touchscreen, swipe to rotate or pinch to zoom, then drag to pan. Copy Link holds the chosen angle for the recipient.
- Use the private `review.html` for before-and-after comparisons, clay views, overlays and measurements.
- To share a collection, ask Codex to [set up your own Site](references/publishing.md) and specify who should see it. Hosting is optional. The owner can enable updates at the end of each verified model turn. The public viewer includes complete primary artwork sheets, so check their contents and sharing rights first.

The skill includes the viewer template and its export tools. Artwork and Godot assets in the live example stay separate from the repository.

## Run the Tests

```sh
python -B -m unittest discover -s scripts
```
