# Viewer Publishing

One verified capture feeds two local pages. Open `viewer.html` first for the original artwork above the current Spin. Use `review.html` for the baseline, clay, wipe and inspection measurements. Neither file needs a server. The shared Site shows the current artwork, renders and any approved art prompts. Only models with an approved motion file get playback controls.

## Link the Art Prompts

For a similar result, share one short example that works without the original images. Describe the three views and style first, then the subject as it appears in the finished sheet. Fold later corrections into the description. Label it **Three-View Example**. If the owner asks for the exact generation history, keep the original prompts and edits in order instead.

Put approved examples or original steps in `viewer-prompts.json` beside `project.godot`. Key each list by the SHA-256 of the exact original image. Include only the title and prompt text for each step. Omit chat history, local paths and private references.

```json
{
  "<lowercase SHA-256 of the artwork file>": [
    {"title": "Three-View Example", "text": "…"}
  ]
}
```

Run the gallery export again for each affected review. Check **Prompt** beside the artwork in both viewers. Switch models or sheets and confirm the text follows the artwork. The link stays hidden for unmatched images. Keep the [**Reusable Three-View Template**](turnaround.md) linked below the prompt for future sheets. Check that **Copy Prompt** copies only the prompt text.

## Approve an Animated Model

Anyone with access to the viewer can save the complete animated mesh, skeleton, textures and clips. Check the owner's explicit permission for that model and audience. Honor standing permission that covers this project and future models. Ask only when the intended release falls outside that permission. A public gallery, a previous image release or a Site binding alone does not authorize a public mesh. For a private preview, keep the viewer local and out of the publishing queue.

Build and [verify the motion](motion.md) first. Store only the optimized, self-contained GLB at the selected project path. Keep editable sources, credentials, source paths, notes, generator details, custom metadata and external resource links out of the GLB. Review the remaining rig and mesh names and inspect the texture for anything private. The viewer serves these bytes intact.

Put `viewer-motion.json` beside `project.godot`. Key each entry by the lowercase SHA-256 of the exact primary artwork file. Use the model's default ID, a regular project-relative GLB path with forward slashes and the lowercase SHA-256 of the approved GLB. For each clip, set `strides` to the distance in meters over the full loop. Replace the sample values with the actual measurements.

```json
{
  "<artwork SHA-256>": {
    "model": "traveler",
    "file": "art/motion/traveler.glb",
    "sha256": "<GLB SHA-256>",
    "strides": {"Walk": 1.25, "Run": 2.4, "LimpLeft": 0.95, "LimpRight": 0.98}
  }
}
```

For [adjustable limping](motion.md#vary-limp-intensity), add `"limpLevels": {"count": 5, "default": 3}` alongside `strides`. Use whole numbers from 2 to 9 for the count and from 1 to the count for the default. Keep `Walk` and `Run` unchanged. The default clips stay `LimpLeft` and `LimpRight`. Append the level number to each other clip, so this example adds levels 1, 2, 4 and 5 for each leg, from `LimpLeft1` through `LimpRight5`.

Give every clip its own `strides` entry. Include [heel contact times](motion.md#build-a-complete-cycle) in `contacts` for every limp clip, including the default pair. The five-level example has 12 clips and 10 required contact lists. For the original four clips, omit `limpLevels` and supply contact lists as needed.

Re-export the verified review. The exporter checks the model ID, artwork, file digest, embedded resources and clip structure. An ID override cannot transfer approval. A changed GLB needs a fresh check and an updated digest. A missing entry or a new artwork hash leaves that model on Spin and the static views. To withdraw motion, remove the entry and republish that model. Check that the old file has left the Site. This cannot recall copies people already saved.

The local viewer embeds the GLB and playback script. The hosted viewer loads `motion.js` and the model's versioned `motion.glb` on demand. Keep the bundled license. Exclude runtime sources, configuration and build tools from the Site. Follow the [playback checks](motion.md#verify-playback-after-export) offline, on the staged Site and again after deployment.

## Find the Destination

Run this from the skill checkout, using the absolute path of the Godot project that owns the model.

```sh
python -B scripts/gallery.py --project "<project>" --binding
```

If this returns `null`, keep the viewer local unless the owner requested a Site. For an existing binding, use that project ID and the owner's authorized audience. For a local-only request, add `--local-only` to `review.py --verify` and skip the Site steps. Do not reuse another user's Site, create duplicate Sites on revisions or copy credentials into a file.

## Set Up a Site

Use the installed Codex Sites skill for registration, source access and deployment. Create one static Site in its own empty folder with `dist` as the static directory. Keep the Site's audience private unless the owner requests sharing. For an existing Site, open its latest source first. Use a dedicated viewer checkout.

For continuing updates, record the owner's choice outside version control in `$CODEX_HOME/l2-2d-to-3d-character-forge/sites.json` (default `~/.codex/l2-2d-to-3d-character-forge/sites.json`). Preserve settings for other projects. The key is the resolved absolute project directory. Use the actual Site ID and audience. This example uses placeholders.

```json
{
  "/absolute/path/to/project": {
    "project_id": "<returned Site ID>",
    "after_verified_turn": true,
    "audience": "public",
    "checkout": "/absolute/path/to/site"
  }
}
```

Use `after_verified_turn` only when the owner has authorized continuing updates. Turning it off stops queueing and syncing. Registration alone grants no permission to publish. Keep a one-time deployment unbound.

## Share Git Storage for Temporary Viewer Checkouts

Keep one permanent viewer repository per Site. Set `checkout` in the binding to that repository's absolute path. You can reuse it directly when it is clean and available. For a temporary release or a concurrent edit, create a detached Git worktree **before opening Site source**. Run this once per release from Character Forge.

```sh
python -B scripts/gallery.py --project "<project>" --prepare-checkout
```

The command prints the new worktree's absolute path. Each release gets separate working files and an index. All worktrees share the permanent viewer's Git objects. For a private backup, the command checks the configured origin and starts from the local `origin/main` revision. Otherwise it uses the viewer's committed `HEAD`. It checks the committed Site ID and makes no network requests. If the binding, origin or revision is missing or mismatched, repair the permanent checkout first.

Run the Codex Sites source helper **from the printed path**. Keep the [modeling job environment](model-temp.md#start-a-job) for both checkout and packaging. Place the archive next to the worktree inside that job. Opening in an empty staging folder can create a separate `.sites-checkout` and download the entire history again. Confirm the returned `checkout_path` matches the worktree. Use the refreshed source and the same opening result through staging, packaging, deployment and backup. This applies to viewer-only changes too. Keep the permanent repository in place while any worktree depends on it.

After [backup verification](../SKILL.md#clean-up-after-backup), match this turn's path and revision against the worktree list. Verify the deployed commit is backed up. For an unused worktree, confirm it still points to its original commit. Check for local changes, including ignored files.

```sh
git -C "<permanent viewer>" worktree list --porcelain
git -C "<temporary worktree>" status --porcelain --untracked-files=all --ignored
```

If the worktree is clean, unchanged since verification and no longer in use, run `git -C "<permanent viewer>" worktree remove "<temporary worktree>"`. Confirm its path and registration are gone. Preserve active, changed, unpublished or uncertain work. Never force removal, prune other worktrees or delete shared Git objects.

## Back Up Releases to Private GitHub

When the owner requests a GitHub backup, use a dedicated private repository for the viewer. Keep its history separate from the shared skill repository. Record the owner's choice in the same local `sites.json` entry by adding `"private_github": {"repository": "OWNER/REPO", "id": 123456}`. Replace both values with the exact GitHub name and numeric repository ID. Check them with `gh api repos/OWNER/REPO --jq '[.full_name, .id, .visibility, .default_branch]'`. Use a private repository with `main` as the default branch. Keep credentials in the Git and GitHub CLI credential stores.

After **every successful production update**, including a viewer-only edit with no queued models, confirm the live catalog and get the full source commit from the deployed Sites version. Run the following completion command from Character Forge against the clean checkout for that version.

```sh
python -B scripts/gallery.py --project "<project>" --site "<checkout>" --complete --deployed-commit "<full Sites source SHA>"
```

Completion verifies the checkout, committed Site ID, GitHub identity, privacy and destination. It adds the HTTPS `origin` if absent, pushes only the deployed commit to `main` and checks the remote SHA before clearing matching receipts. A different origin, unpublished edits, diverged history or failed verification stops completion. Keep the receipts and retry the same command after resolving the issue. If a newer release has landed, verify it includes the earlier commit and back up the newer release. Never force-push or redeploy just to repair a backup.

## Offer Equipment Choices

Add an optional `gear` object beside `strides` in the approved [motion settings](../assets/viewer/runtime/README.md). Use one skinned mesh. Each entry in `parts` is a zero-based index into its glTF primitive list. Keep each removable piece on separate surfaces. Split the [cloth bindings](cloth.md) in the same order.

```json
{
  "gear": {
    "slots": [
      {
        "id": "shield",
        "label": "Shield",
        "options": [
          {"id": "kite", "label": "Kite", "parts": [1, 2]},
          {"id": "round", "label": "Round", "parts": [1, 3]},
          {"id": "none", "label": "None", "parts": []}
        ]
      }
    ],
    "disarmed": ["shield"]
  }
}
```

**Full Kit** uses the first option in each slot. **Disarmed** uses the `none` option for each listed slot and restores the others to their defaults. A `none` option can reveal a lining. Options in the same slot can share parts, such as the handle in this example. Each part belongs to at most one slot. Unlisted parts always stay visible.

Use stable lowercase IDs so saved links survive later edits. Test both presets, every option, a copied link and a switch to another model. Check the [exposed surfaces](equipment.md#decide-what-comes-off) in Spin and during motion. On models with equipment choices, Front, Profile, Back and Spin show the selected outfit. Detail captures and the still images used when WebGL is unavailable show the original kit. Other GLB readers need the same visibility rules to avoid drawing all choices together.

## Export Cloth and Jump Tracks

With the owner's approval, add a `tracks` object to the model's entry in `viewer-motion.json`. Each entry needs a project-relative file and the full lowercase SHA-256 of that file. The exporter checks the rig digest inside each track and includes the same bytes in both viewers.

```json
{
  "tracks": {
    "wind": {"file": "motion/cape.bin", "sha256": "<wind digest>"},
    "jump": {"file": "motion/jump.bin", "sha256": "<jump digest>"},
    "drape": {"file": "motion/skirt.bin", "sha256": "<drape digest>"}
  }
}
```

Only include tracks the model uses. Use `WND1` for a cloth grid, or `WNB1` for several layers driven by joints. A second grid (`drape`) needs a primary wind track and its own jump samples if the rig can jump. The primary track's jump samples go in `JMP1`. See [Cloth in Motion](cloth.md) for the attachment and playback checks.

Use `"tracks": {}` to remove hosted tracks. Omitting the field preserves legacy hosted tracks only when the approved GLB is unchanged. Rebuild and verify bindings whenever the rig, vertex order or materials change. Keep a clean copy of the original simulation so the same correction cannot accumulate on successive exports.

## Finish Each Model Turn

1. A successful final `review.py --verify` writes the viewer and queues the latest review per asset for an enabled project. Previews and failed verification never queue. Check that the viewer shows the intended subject and only artwork the owner wants shared. The export includes each complete primary source sheet, including margins and embedded metadata. Use a separate approved sheet if necessary. Supplemental detail studies, previous models, clay, editable assets, source paths and notes stay local. Only the [approved animated GLB](#approve-an-animated-model) can accompany the images.
2. After the last verification in the turn, [select the viewer checkout](#share-git-storage-for-temporary-viewer-checkouts), then use Codex Sites to open the bound Site and refresh its source. Confirm its identity and audience. Run the sync command below against the returned checkout. This stages all pending models while retaining other entries. To change the viewer itself, re-export at least one approved current review so the shared template is refreshed. Skip deployment for an unchanged, already live version.
3. Check the staged gallery at desktop and narrow widths. Verify the model picker, original artwork, Spin, detail cameras, links, zoom, pan, reset and a copied link. Package, save and deploy with Codex Sites. Wait for success and confirm the live catalog matches the staged revision. For a [private GitHub backup](#back-up-releases-to-private-github), use the completion command above with the deployed SHA. Otherwise use the completion command below. Return the live link with the selected model and the local inspection link.
4. If a tool, deployment or check fails, keep the queue, retry from the last successful step and report the exact state. Do not mark a staged export as published. For a turn with no new model, template change or pending update, keep the existing live link.

```sh
python -B scripts/gallery.py --project "<project>" --site "<checkout>" --sync
# After confirming the same catalog is live, for sites without a private GitHub backup
python -B scripts/gallery.py --project "<project>" --site "<checkout>" --complete
```

Codex Sites handles deployment. Local review and staging stay offline. Only completion with a configured private backup invokes GitHub. The viewer's access settings and the repository's privacy are independent.

## Reuse Verified Reviews

For an earlier release with its inspection folder, generate the local viewer and queue it for a configured project. Supply one or more final directories.

```sh
python -B scripts/gallery.py --project "<project>" "<final>"
```

For a one-time Site or explicit selection, stage the same release directly in an open viewer checkout.

```sh
python -B scripts/gallery.py --project "<project>" --site "<checkout>" "<final>"
```

The default model ID comes from the saved asset filename. Keep it stable and unique across the gallery. For colliding IDs, use a distinct asset filename or export each one explicitly with `--id` and, optionally, `--name`. The display title can be `Model Name | Collection`. Use `Front`, `Profile` and `Back` as camera IDs when applicable. Additional camera labels become that model's detail buttons. Supply the actual view names for asymmetric subjects. Keep Spin reserved for the turntable.

Install ImageMagick 7 on the publishing machine for smaller WebP downloads of static painted views. The exporter preserves the original source files and all 180 spin frames. For a large catalog, stage new models in smaller batches and check the hosting provider's current limits.
