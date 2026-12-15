# L2 Multi-View to 3D

Turn front, side and back artwork into an editable Godot model with [the Codex skill](SKILL.md). Explore the [live model viewer](https://l2-model-viewer.lancel2.chatgpt.site) or jump to a [detail view](https://l2-model-viewer.lancel2.chatgpt.site/#model=warden&view=ShieldFace).

## Install in Codex

Clone this repository into the user skills directory, or use the Codex skill installer with this repository's URL. For a default installation, run the following in a shell that supports `$HOME`.

```sh
git clone https://github.com/lancelarsen/l2-multiview-to-3d.git "$HOME/.codex/skills/l2-multiview-to-3d"
cd "$HOME/.codex/skills/l2-multiview-to-3d"
python -m pip install -r requirements.txt
```

If you use a custom `CODEX_HOME`, substitute it for `$HOME/.codex`. Use Python 3.10 or newer with NumPy and Pillow, and a graphical Godot 4 installation for capture. Restart Codex to load the skill. For updates, run `git pull --ff-only` in the skill folder.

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
