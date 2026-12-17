# Movement Runtime

The static viewer loads `../motion.js` when someone selects Walk, Run, Limp or Jump. The same bundle runs inside the standalone gallery. No installation, network service, or CDN is needed to open that file.

## Rebuild the Bundle

Use Node.js 22 or newer. Run these commands from `assets/viewer/runtime`.

```sh
npm ci --ignore-scripts
npm run build
npm test
```

Commit the rebuilt `../motion.js` alongside any source changes. The bundle includes the [Three.js license](THREE-LICENSE.txt). The gallery exporter stages the bundle only for a catalog with motion and leaves the runtime directory out of the site.

## Stride Length

Walk and Run share a stride multiplier from 50% to 150% in 1% steps. Speed controls playback timing independently. The default 100% uses the original animation. Give each leg a Thigh, Shin and Foot chain with matching _R and _L suffixes. For multi-stride clips supply every alternating heel contact so the runtime can count strides. Verify ankle height and orientation, knee tracking, planted foot travel and garment clearance at both endpoints.

## Check Playback

Each model can supply a self-contained GLB through `motion.src` and the distance in metres per full cycle through `motion.strides`. The four standard keys match the animation names `Walk`, `Run`, `LimpLeft`, and `LimpRight`. The studio camera fits a miniature about 0.15 metres tall, with its feet at ground level, +Y up, and +Z forward. Soft foot shadows follow the optional Foot_L, Foot_R, Toe_L, and Toe_R nodes.

To offer **Limp Intensity**, add `motion.limpLevels` with an integer `count` from 2 through 9 and an integer `default` from 1 through `count`. The default uses `LimpLeft` and `LimpRight`. For every other level append its number to each name. For example, level 2 uses `LimpLeft2` and `LimpRight2` when the default is 3. Supply each clip's distance in `motion.strides` and alternating heel contacts in `motion.contacts`, keyed by its exact name.

## Cloth and Jump Data

Use [the export settings](../../../references/publishing.md#export-cloth-and-jump-tracks) for approved tracks. All numeric fields use little-endian byte order. Each track starts with its four ASCII format bytes and the 32 raw SHA-256 bytes of its GLB.

- `WND1` replaces selected triangles with a simulated cloth surface. See [wind.js](wind.js) for the grid, UV samples and per-primitive bindings. Use a second `WND1` file for a separate drape.
- `WNB1` drives several layers through a single skin. Store the byte length of the UTF-8 JSON header as a 32-bit unsigned integer. Pad the JSON with spaces to a multiple of four bytes and count that padding. Include `bones` (ordered joint indices), `scale` (meters per integer unit), `maxWind` (whole meters per second), and `clips` (gait name to sample count in payload order). Write signed 16-bit local XYZ translations in clip, wind, frame and joint order. Sample whole wind speeds from zero through the maximum. Omit the repeated closing pose. Match the GLB's zero-wind motion so the skin works without this file.
- `JMP1` contains 109 joint poses for a two-foot jump. See [jump.js](jump.js) for the clock and launch height. Follow the joint poses with 108 primary cloth samples per wind speed in the same format as the corresponding wind track. If a secondary drape is present, put its jump samples in its own clip table.

The player interpolates between wind values and adjacent samples after evaluating the skeleton. The same time and blend weights drive the cloth when switching gaits. Test a repeated paused frame, a reverse scrub, the loop seam, the highest wind speed and a missing track. A link with `view=limp&leg=right&intensity=2` restores that level on the right leg.

Check the hosted and standalone viewers at desktop and phone widths. Confirm Spin starts as usual, switch gaits midway through a stride, and inspect both limping legs. Test orbit, pan, zoom, speed, pause, and scrubbing. Reopen a copied link to a paused pose and check the framing. Switch back to a still view, then select a model without motion. On a browser without WebGL 2, verify the still views and Spin remain available.
