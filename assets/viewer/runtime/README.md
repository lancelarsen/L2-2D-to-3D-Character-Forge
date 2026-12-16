# Movement Runtime

The static viewer loads `../motion.js` when someone selects Walk, Run, or Limp. The same bundle runs inside the standalone gallery. No installation, network service, or CDN is needed to open that file.

## Rebuild the Bundle

Use Node.js 22 or newer. Run these commands from `assets/viewer/runtime`.

```sh
npm ci --ignore-scripts
npm run build
npm test
```

Commit the rebuilt `../motion.js` alongside any source changes. The bundle includes the [Three.js license](THREE-LICENSE.txt). The gallery exporter stages the bundle only for a catalog with motion and leaves the runtime directory out of the site.

## Check Playback

Each model can supply a self-contained GLB through `motion.src` and the distance in metres per full cycle through `motion.strides`. The four keys match the animation names `Walk`, `Run`, `LimpLeft`, and `LimpRight`. The studio camera fits a miniature about 0.15 metres tall, with its feet at ground level, +Y up, and +Z forward. Soft foot shadows follow the optional Foot_L, Foot_R, Toe_L, and Toe_R nodes.

Check the hosted and standalone viewers at desktop and phone widths. Confirm Spin starts as usual, switch gaits midway through a stride, and inspect both limping legs. Test orbit, pan, zoom, speed, pause, and scrubbing. Reopen a copied link to a paused pose and check the framing. Switch back to a still view, then select a model without motion. On a browser without WebGL 2, verify the still views and Spin remain available.
