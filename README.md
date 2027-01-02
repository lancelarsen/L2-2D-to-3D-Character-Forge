# L2 2D to 3D Character Forge

Turn 2D artwork into fully rigged, animated, game-ready characters and creatures.

Start with a drawing or make a three-view sheet. The [Character Forge orchestrator](SKILL.md) coordinates specialist skills to build an editable model, fit a skeleton, animate it, direct dialogue and check the exported result. The examples below use Godot and a browser viewer.

[Create Your First 2D Image](#create-your-first-2d-image) · [Install in Codex](#install-in-codex) · [Choose a Skill](#choose-a-skill)

## Watch the Characters Move

| [Wizard](https://2d3d.ailabs.com/#model=wizard&view=spin) | [Warden](https://2d3d.ailabs.com/#model=warden&view=spin) |
|:---:|:---:|
| [![Wizard walking, running, limping and jumping with a staff and a glowing palm](media/wizard.webp)](https://2d3d.ailabs.com/#model=wizard&view=run) | [![Warden demonstrating four gaits and switching weapons and shields](media/warden.webp)](https://2d3d.ailabs.com/#model=warden&view=run) |
| [Open the Wizard](https://2d3d.ailabs.com/#model=wizard&view=walk) · [15-Second MP4](https://github.com/lancelarsen/L2-2D-to-3D-Character-Forge/raw/refs/heads/main/media/wizard.mp4) | [Open the Warden](https://2d3d.ailabs.com/#model=warden&view=walk) · [15-Second MP4](https://github.com/lancelarsen/L2-2D-to-3D-Character-Forge/raw/refs/heads/main/media/warden.mp4) |

Both clips show **Walk, Run, Limp and Jump**. Watch the Wizard’s robe clear his boots, then follow the light in his palm. The Warden trades a halberd and kite shield for a storm staff and round shield, tries a sun staff and finishes disarmed.

Open either viewer to rotate the model, slow the motion or change the stride. Try [the Warden running at half speed](https://2d3d.ailabs.com/#model=warden&view=run&speed=0.5&stride=1.5) or [the Wizard jumping](https://2d3d.ailabs.com/#model=wizard&view=jump). Use **Prompt** beside the artwork to see the art instructions.

## Create Your First 2D Image

For a full build, start with a [character reference set](references/reference-set.md). Choose the hero image for identity. Make the first construction sheet with empty hands, bare feet and simple fitted undergarments. For creatures, show the natural body without removable equipment. Show clothing and armor, equipment and effects, and signature poses on separate sheets.

For every full build, create or reuse two separate, high-resolution 2D references before modeling. Save a dedicated hand sheet and a dedicated foot sheet with the neutral body study. A full-body crop, action pose, glove or boot study cannot replace either sheet. Adapt to the species and record any genuinely absent structures. See [Hand and Foot Sheets](references/reference-set.md#hand-and-foot-sheets) for the required views and checks.

Start in an image generator such as ChatGPT Images. Attach any design or style references you have permission to use. Paste the camera instructions below, then add **one** subject brief. The camera instructions stay the same for every model.

### Camera Instructions

```text
Create one landscape 2D reference sheet for 3D modeling. Show exactly three full-body views of the same subject in equal columns. Left to right, show a straight front view, a strict side profile facing right and a straight back view.

Use level orthographic cameras at 0, 90 and 180 degrees. In front, face the camera squarely with no turn or tilt. Keep paired shoulders and hips equally distant from the camera. Rotate the camera around the same fixed pose. Match the scale, ground line and landmark heights across all views.

If the design includes a tail, wings, horns or other projecting parts, freeze each one from root to tip as the camera moves. Keep every bend, twist and attachment in the same place relative to the body. A tail curving toward the character's right appears on the viewer's left from the front and on the viewer's right from behind. Keep the same distance from the body centerline and the same height above the ground at each bend. Let the body hide parts naturally. Never swing a tail aside to make it visible.

Keep every extremity and accessory in frame with space between views. Match paired features in physical size and placement. Keep gear on the same anatomical side at its natural angle. Use a plain charcoal background, soft studio light and crisp detail. No text or extra panels.
```

### Character Brief

```text
Show an elderly wizard as a finely painted tabletop miniature. Keep his long silver beard. Show him barefoot in plain, opaque linen undershorts with no outer clothing or accessories. Use a relaxed A-pose with both arms about 35 degrees from downward vertical, soft elbows, straight wrists, empty hands and slightly spread fingers. Plant both feet flat and parallel at shoulder width. Leave his shoulders, waist, knees and ankles visible.
```

For the wizard’s outfit sheet, attach the finished base sheet and use the same camera instructions.

```text
Dress this same wizard in violet robes with gold stars, a belt, flat boots and a crooked hat with a centered amethyst. Match the face, beard, stance and limb proportions of the base sheet. Keep his hands empty. Save the staff, spellbook and palm light for a separate study.
```

### Monster Brief

```text
Show a four-legged basalt drake as a finely painted tabletop miniature. Give it paired copper horns, a broad chest, folded wings and a long tapered tail. Leave a chip in the left horn only. Stand on all four feet. Keep the wings folded against the ribs and the tail low. Allow enough space for the complete side silhouette.
```

### Check the Result

Trace each projecting part from its root through every bend to the tip. Align the front and rear views on the body centerline and flip the rear view horizontally. Visible landmarks should overlap at the same scale. Check their heights and depth in profile. If a landmark is hidden, use a separate detail view. Correct any conflicting pose before modeling and keep the same pose on every outfit sheet.

[Hands and feet](references/hands.md#verify-hands-and-feet-like-faces) use the same accuracy checks as faces. Each side needs its own seven paint and clay views, measured local limits, correction history and visual review of the delivered file.

For every visible face, generate [two matching head studies](references/faces.md#head-without-hair). Use the approved portrait for identity and draw the same head without hair or beard. [Verify the bare sculpt first](references/faces.md#verify-the-bare-head-before-hair) through at least ten separate revisions. Compare all four drawings with both paint and clay. Require at least 98% overlap in each comparison, local feature checks and a visual likeness review. Then fit the style and [verify both states on the final export](references/faces.md#verify-the-delivered-face). The [sample plan](assets/example-face.json) includes seven face cameras plus the rear.

For a humanoid, save [close-ups of the empty hands](references/hands.md) before adding props or effects. The grip or spell gets its own study. Trace [each piece of cloth](references/cloth.md) from its fastening to its edge. For new outfits, [keep loose fabric clear of both knees](references/cloth.md#keep-hanging-fabric-clear-of-the-knees) when walking and running. Show both sleeves and the edges of any loose panels. The rig checks later test finger bends and fabric folds independently.

[Fit sleeves and pants independently](references/cloth.md#fit-sleeves-and-pants-independently). If the pants look right and the sleeves need a closer fit, keep the pants fixed. Compare the cuffs, elbow folds and knee room in the drawing and in motion. The [gallery review](references/quality.md#capture-the-export) accepts `--fit` to capture both garments at matching angles and phases.

This earlier [equipped example from the Warden viewer](https://2d3d.ailabs.com/#model=warden&view=front) shows the finished pose. For new construction sheets leave the hands empty and the torso visible.

[![Warden reference sheet showing front, profile and back views](https://2d3d.ailabs.com/models/warden/art-0.png?v=cc955389e4c85a49)](https://2d3d.ailabs.com/#model=warden&view=front)

Check the front view for an accidental three-quarter turn. Trace one distinctive feature across the row. The drake’s chipped horn should stay on its anatomical left. A shield can appear narrower from an angle without changing size. For a hard-to-read item, request a separate face-on study. Fix camera or pose drift before modeling.

Save the full-resolution sheet and prompt. Attach the image in Codex after installation and use this request.

> Use $l2-2d-to-3d-character-forge to build and save the complete editable body first. Fit each outfit as removable layers on that same body. Check the three views, preserve the deliberate asymmetries and show me the rotating model before rigging.

For a fill-in brief and a detailed warrior example, keep the [Reusable Three-View Template](references/turnaround.md) handy.

## Check the Model Before Animation

Save the body on its own before fitting the first outfit. [Remove and restore each outfit](references/equipment.md#start-with-one-body) in the saved model. Compare the result with the original body from the front, side and back. A robe can hide a missing leg until someone changes clothes.

A full build gets [at least ten critical revisions after the baseline](references/static-passes.md), starting with the first complete model. [Check each attachment](references/static-passes.md#inspect-each-attachment) through the first bend. Continue until the full views, local contours and physical fit pass. Each revision gets a front, profile and back sheet, a critique and a targeted repair. Compare any two passes to see which one best matches each view. The [layer visibility check](scripts/layer_check.py) measures how much of a detail disappears behind a neighboring part.

Finish with a [symmetry check on the exported and delivered models](references/quality.md#recheck-symmetry-before-delivery). Compare paired parts at rest and under matching loads, including the full surface, shading and joint weights.

The [skin check](references/skin.md) runs automatically during model review. Compare lit color, unlit color, clay and the skin mask before and after a repair. The gallery rechecks the same evidence before publishing.

## Choose a Skill

Use `$l2-2d-to-3d-character-forge` to coordinate a complete build. For focused work, call a specialist directly. The orchestrator includes the specialist workflows and the shared tools.

| Stage | Skill | Use It To |
|---|---|---|
| [Character Design](skills/l2-character-design/SKILL.md) | `$l2-character-design` | Create or correct a 2D three-view turnaround, reusable art prompt or model brief for consistent 3D references. |
| [Model Reconstruction](skills/l2-model-reconstruction/SKILL.md) | `$l2-model-reconstruction` | Build or refine a static editable 3D model from multiple drawings or photos. |
| [Character Anatomy](skills/l2-character-anatomy/SKILL.md) | `$l2-character-anatomy` | Check body proportions, joint centers and surface detail against the reference and the exported model. |
| [Character Hair](skills/l2-character-hair/SKILL.md) | `$l2-character-hair` | Sculpt or compare hair, beards and manes, including attachment, flow, layering and tips in clay and paint. |
| [Character Skin](skills/l2-character-skin/SKILL.md) | `$l2-character-skin` | Check skin color, seams, unwanted shadows and protected markings in a full turn and in motion. |
| [Character Rigging](skills/l2-character-rigging/SKILL.md) | `$l2-character-rigging` | Fit or repair skeletons, skin weights, joints, foot pivots and rigid armor on an existing character. |
| [Character Animation](skills/l2-character-animation/SKILL.md) | `$l2-character-animation` | Create, retime or repair character motion, including Walk, Run, Limp, Jump, stride controls, foot planting, gait transitions and [animated effects](references/animated-effects.md) from release through impact. |
| [Voice Acting](skills/l2-voice-acting/SKILL.md) | `$l2-voice-acting` | Cast a voice or direct an approved speaker. Shape emotion, intonation and pacing around the player's actions. |
| [Cloth Physics](skills/l2-cloth-physics/SKILL.md) | `$l2-cloth-physics` | Fit and simulate cloth, capes, robes, belts, sashes or layered garments. |
| [Modular Equipment](skills/l2-modular-equipment/SKILL.md) | `$l2-modular-equipment` | Build interchangeable props, armor, shields, weapons and accessories. Fit a natural grip on a staff or other held item. Verify rigid mounts, clearance in motion and unequipped states. |
| [3D Inspection](skills/l2-3d-inspection/SKILL.md) | `$l2-3d-inspection` | Audit 3D assets and animated exports for reference mismatches, symmetry, clipping, surface loss, broken joints and regressions. |
| [Model Viewer](skills/l2-model-viewer/SKILL.md) | `$l2-model-viewer` | Build or update a local 2D and 3D model viewer, camera and motion controls, review pages or a configured hosted gallery. |

## Install in Codex

Clone this repository into the user skills directory. The local folder name must match the orchestrator ID. For a default installation, run the following in a shell that supports `$HOME`.

```sh
git clone https://github.com/lancelarsen/L2-2D-to-3D-Character-Forge.git "$HOME/.codex/skills/l2-2d-to-3d-character-forge"
cd "$HOME/.codex/skills/l2-2d-to-3d-character-forge"
python -m pip install -r requirements.txt
python scripts/install_skills.py
```

If you use a custom `CODEX_HOME`, substitute it for `$HOME/.codex`. Use Python 3.10 or newer with NumPy, Pillow and trimesh, and a graphical Godot 4 installation for capture. Restart Codex to load the skill. For updates, run `git pull --ff-only` in the skill folder, then rerun `python scripts/install_skills.py` and restart Codex. The installer copies the specialist folders beside the orchestrator. It checks for local changes before updating them.

To use a single workflow without the suite, copy its directory from `skills/` into your skills directory. Each specialist includes its own procedure. The shared scripts, viewer runtime and detailed references come with the full checkout. Character meshes, private projects and hosting credentials are unnecessary for installation.

Try `$l2-character-anatomy Check the head and neck proportions and show where definition was lost in the export`, `$l2-character-hair Compare the beard and curls on both saved versions in paint and clay`, `$l2-character-rigging Check my existing rig for hip separation at maximum stride` or `$l2-3d-inspection Review the exported boots and report problems without editing the mesh`.

### Upgrade an Existing Installation

If you installed the earlier Forge or Multi-View to 3D skill, keep any local changes. Rename the existing checkout folder to `l2-2d-to-3d-character-forge` in your skills directory. If you configured publishing, rename its matching preferences folder under `CODEX_HOME` as well. Preserve `sites.json` and pending reviews. If both folders already exist, reconcile them before you continue.

Run these commands inside the renamed checkout, then restart Codex. Existing specialist names stay the same.

```sh
git remote set-url origin https://github.com/lancelarsen/L2-2D-to-3D-Character-Forge.git
git pull --ff-only
python scripts/install_skills.py
```

## GitHub for Character Work

To apply a standing GitHub workflow across character threads, record it in your Codex or project instructions. [Character Forge](SKILL.md#finish-each-character-turn) and each specialist follow that authorization for every turn with changes. They check the work, commit only the relevant changes, push to the owning repository and verify the remote commit. Viewer publishing stays separate.

## Verify a Rig

First [compare the neutral left and right segments](references/rigging.md#compare-paired-bind-lengths). Then [check the exported joints](references/rigging.md) with `python scripts/rig_check.py samples.json --tolerance 0.001`. Supply point tracks in their intended parent frames and use the same units for coordinates and tolerance. The linked guide includes a failing example and explains how to interpret it.

[Check visible joint landmarks](references/rigging.md#track-visible-joint-landmarks) on the moving skin with `python scripts/joint_landmarks.py samples.json`. A kneecap can sit too high on both legs or move rigidly with the thigh even when every bone length passes. The [release sweep](references/quality.md#capture-the-export) checks the measurements against the captured model and motion files.

## Try It

Need the artwork first? Copy the [Three-View Turnaround Prompt](references/turnaround.md) and fill in the model brief. The [armored warrior example](references/turnaround.md#armored-warrior-example) shows how to specify matching shoulder gems while keeping the shield on one arm.

Attach a turnaround you can use and ask Codex to build a model.

> Use $l2-2d-to-3d-character-forge to model this figure in Godot. Keep the mask as a separate editable part. Check its fit in profile and show me the finished model in Spin.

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
