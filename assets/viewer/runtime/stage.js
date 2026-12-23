import {
  AnimationMixer, CanvasTexture, DirectionalLight, HemisphereLight, LoadingManager,
  Mesh, MeshBasicMaterial, OrthographicCamera, PCFShadowMap, PlaneGeometry,
  PMREMGenerator, RepeatWrapping, Scene, ShadowMaterial, SRGBColorSpace,
  Vector3, WebGLRenderer, Box3, Group, SphereGeometry, Sprite, SpriteMaterial,
  AdditiveBlending, BufferGeometry, BufferAttribute, Line, LineBasicMaterial, MeshMatcapMaterial
} from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { readBoneWind, attachBoneWind } from "./bone-wind.js";
import { readJump } from "./jump.js";
import { poseFactor } from "./animation.js";
import { strideRig, strideOffset } from "./stride-length.js";
import { Stride } from "./animation.js";
import { runHands } from "./run-hands.js";
import { attachWind, readWind, windReach } from "./wind.js";
import { actionStage, decodeCalm } from "./actions.js";

// Distances are metres. Character up is +Y, forward +Z and right -X.
const centre = new Vector3(0, .074, 0);
function setView(camera, {yaw, pitch, x, y, zoom, wind, height, length}, aspect, reach, jumpScale) {
  // Fit the whole wind envelope on narrow screens, independent of stride phase.
  const a = yaw * Math.PI / 180, b = pitch * Math.PI / 180;
  const run = jumpScale ? length*jumpScale/2 : 0;
  const rise = jumpScale ? height*jumpScale/2 : 0;
  const width = Math.max((.086 + rise + run*Math.abs(Math.sin(b))) * aspect, .073 + run*Math.abs(Math.cos(a)));
  const extra = reach ? Math.max(0, reach(wind, a) + run*Math.abs(Math.cos(a)) - width) / 2 : 0;
  const shift = -Math.sign(Math.cos(a)) * extra;
  const w = (width + extra) / zoom, h = w / aspect;
  camera.left = shift + w * (-1 - 2*x);
  camera.right = shift + w * (1 - 2*x);
  camera.top = rise*Math.cos(b) + h * (1 + 2*y);
  camera.bottom = rise*Math.cos(b) + h * (-1 + 2*y);
  camera.updateProjectionMatrix();
  camera.position.set(-Math.cos(a) * Math.cos(b), Math.sin(b), Math.sin(a) * Math.cos(b))
    .multiplyScalar(.32).add(centre);
  camera.lookAt(centre);
}

function lightStudio(scene, renderer) {
  const key = new DirectionalLight(0xffeddb, 2.15);
  key.position.set(-.21, .46, .27);
  key.castShadow = true;
  key.shadow.mapSize.set(1024, 1024);
  key.shadow.radius = 4;
  Object.assign(key.shadow.camera, {near:.1, far:1, top:.16, bottom:-.16, left:-.16, right:.16});
  key.shadow.camera.updateProjectionMatrix();
  key.shadow.bias = -.00018;
  key.shadow.normalBias = .00022;
  const rim = new DirectionalLight(0xebedff, 1.45);
  rim.position.set(.21, .19, -.25);
  scene.add(new HemisphereLight(0xfff7f0, 0xa39bb9, 1.25), key, rim);
  // Broad reflections give steel edges definition even on the unlit side.
  if (!renderer.extensions.has("EXT_color_buffer_float")) return;
  const room = new RoomEnvironment();
  const probe = new PMREMGenerator(renderer);
  try {
    const env = probe.fromScene(room, .06);
    scene.environment = env.texture;
    scene.environmentIntensity = .38;
    return env;
  } finally {
    room.dispose();
    probe.dispose();
  }
}

function texture(size, paint) {
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = size;
  const ctx = canvas.getContext("2d");
  paint(ctx, size);
  return new CanvasTexture(canvas);
}

function studioFloor(scene, rig) {
  const geometry = new PlaneGeometry(1, 1).rotateX(-Math.PI/2);
  function patch(material, width, height) {
    const mesh = new Mesh(geometry, material);
    mesh.scale.set(width, 1, width);
    mesh.position.y = height;
    scene.add(mesh);
    return mesh;
  }
  const soft = texture(128, ctx => {
    const gradient = ctx.createRadialGradient(64,64,0,64,64,64);
    gradient.addColorStop(0, "#fff");
    gradient.addColorStop(.3, "#b8b8b8");
    gradient.addColorStop(.68, "#353535");
    gradient.addColorStop(1, "#000");
    ctx.fillStyle = gradient;
    ctx.fillRect(0,0,128,128);
  });
  // A repeatable, subdued slate grain gives the eye a ground-speed cue.
  const grain = texture(512, (ctx, size) => {
    let seed = 127;
    const random = () => (seed = Math.imul(seed, 16807) >>> 0) / 4294967296;
    ctx.fillStyle = "#464048";
    ctx.fillRect(0,0,size,size);
    for (let i = 0; i < 3800; i++) {
      ctx.fillStyle = i % 3 ? "#a590851e" : "#120e184a";
      ctx.fillRect(random()*size, random()*size, random()*10, random()*5);
    }
    for (let y = 0; y < size; y += 128) {
      ctx.fillStyle = "#211d25ac";
      ctx.fillRect(0,y,size,2);
      ctx.fillStyle = "#baa08a33";
      ctx.fillRect(0,y+2,size,1);
    }
  });
  const tile = .20;
  grain.colorSpace = SRGBColorSpace;
  grain.wrapS = grain.wrapT = RepeatWrapping;
  grain.repeat.set(2, 2);
  const floor = patch(new MeshBasicMaterial({
    map:grain, alphaMap:soft, transparent:true, depthWrite:false, opacity:.83
  }), tile*2, -.0002);
  floor.renderOrder = -3;
  const cast = patch(new ShadowMaterial({
    color:0x09070b, transparent:true, opacity:.36, depthWrite:false
  }), .32, -.0001);
  cast.receiveShadow = true;
  cast.renderOrder = -2;
  const feet = ["L","R"].map(side => {
    const foot = rig.getObjectByName("Foot_" + side);
    const toe = rig.getObjectByName("Toe_" + side);
    const shade = patch(new MeshBasicMaterial({
      color:0x09070b, alphaMap:soft, transparent:true, depthWrite:false
    }), .026, 0);
    shade.renderOrder = -1;
    shade.visible = !!foot;
    return {foot, toe, shade, a:new Vector3(), b:new Vector3()};
  });
  const marks = [-1,1].map(() => {
    const mark = patch(new MeshBasicMaterial({
      color:0xedc98b, transparent:true, opacity:.55, depthWrite:false
    }), .043, -.00005);
    mark.scale.z = .0015;
    return mark;
  });
  return (distance, span=0) => {
    marks.forEach((mark,i) => {
      mark.visible = span > 0;
      mark.position.z = (i-.5)*span;
    });
    // V increases toward -Z on this plane, so a negative offset carries
    // the pattern under the planted boot, opposite the direction of travel.
    grain.offset.y = -(distance % tile) / tile;
    for (const {foot, toe, shade, a, b} of feet) {
      if (!foot) continue;
      foot.getWorldPosition(a);
      if (toe) toe.getWorldPosition(b);
      else { b.copy(a); b.z += .012; }
      const lift = Math.max(0, Math.min(a.y-.0115, b.y-.004));
      shade.position.set((a.x+b.x)/2, 0, (a.z+b.z)/2);
      shade.rotation.y = Math.atan2(b.x-a.x, b.z-a.z);
      shade.scale.set(.025+lift, 1, .043+lift);
      shade.material.opacity = .86*Math.exp(-lift*120);
    }
  };
}

function wizardOrb(rig) {
  const grip = rig.getObjectByName("Grip_L");
  if (!grip?.isBone || !rig.getObjectByName("Wizard") || !rig.getObjectByName("Crown")?.isBone) return;

  // Offset from the wrist in bind-pose millimetres: outward, up, forward.
  const offset = new Vector3(.722, 8.248, 4.521);
  const orb = new Group();
  orb.position.copy(offset).multiplyScalar(.001);
  orb.scale.setScalar(.001);
  grip.add(orb);
  const rest = orb.position.clone();
  const up = new Vector3(0,1,0).applyQuaternion(orb.quaternion).multiplyScalar(orb.scale.y);
  const sphere = new SphereGeometry(1, 32, 20);
  const ice = texture(128, (ctx, size) => {
    const r = size/2;
    const gradient = ctx.createRadialGradient(r,r,0,r,r,r);
    gradient.addColorStop(0, "#ffffff");
    gradient.addColorStop(.55, "#baffff");
    gradient.addColorStop(.9, "#12cbff");
    gradient.addColorStop(1, "#86ffff");
    ctx.fillStyle = gradient;
    ctx.fillRect(0,0,size,size);
  });
  ice.colorSpace = SRGBColorSpace;
  const core = new Mesh(sphere, new MeshMatcapMaterial({matcap:ice}));
  core.scale.setScalar(4.3);
  orb.add(core);

  const glow = texture(128, (ctx, size) => {
    const r = size/2;
    const gradient = ctx.createRadialGradient(r,r,0,r,r,r);
    gradient.addColorStop(0, "white");
    gradient.addColorStop(.28, "rgba(255,255,255,.48)");
    gradient.addColorStop(.65, "rgba(255,255,255,.09)");
    gradient.addColorStop(1, "rgba(255,255,255,0)");
    ctx.fillStyle = gradient;
    ctx.fillRect(0,0,size,size);
  });
  const halo = new Sprite(new SpriteMaterial({
    map:glow, color:0x39cfff, blending:AdditiveBlending, depthWrite:false
  }));
  // A clay inspection must preserve the transparent edge of the sprite.
  halo.material.allowOverride = false;
  halo.scale.setScalar(24);
  orb.add(halo);

  const arcs = Array.from({length:4}, (_, i) => {
    const points = new BufferAttribute(new Float32Array(33*3), 3);
    const arc = new Line(new BufferGeometry().setAttribute("position", points),
      new LineBasicMaterial({color:0xb688ff, transparent:true, depthWrite:false}));
    arc.frustumCulled = false;
    arc.rotation.set(i*1.7, i*2.4, i);
    orb.add(arc);
    return arc;
  });
  const mote = new SphereGeometry(1, 6, 4);
  const sparks = Array.from({length:12}, (_, i) => {
    const spark = new Mesh(mote, new MeshBasicMaterial({color:i%2 ? 0xdcbaff : 0x88ffff}));
    orb.add(spark);
    return spark;
  });
  let t = 0;
  return dt => {
    t += dt;
    orb.position.copy(rest).addScaledVector(up, .48*Math.sin(3*t));
    halo.material.opacity = .84 + .15*Math.sin(5*t);
    arcs.forEach((arc, i) => {
      const phase = t*(2+i*.4) + i*7;
      arc.material.opacity = .65 + .32*Math.sin(phase*5);
      const points = arc.geometry.attributes.position;
      for (let j=0; j<points.count; j++) {
        const u = j/(points.count-1), a = phase + u*2.6;
        const bow = Math.sin(Math.PI*u);
        const ripple = .32*Math.sin(j*2.3+phase*9) + .21*Math.sin(j*5.7-phase*6);
        const r = 4.1 + bow*(1.8+ripple);
        points.setXYZ(j, r*Math.cos(a), r*Math.sin(a), bow*(Math.sin(a*3)+ripple));
      }
      points.needsUpdate = true;
    });
    sparks.forEach((spark, i) => {
      const u = (t*.65+i/12)%1, a = i*2.4+t;
      const r = 5 + 3*u;
      spark.position.set(r*Math.cos(a), 12*u-4, r*Math.sin(a));
      spark.scale.setScalar(.24*Math.sin(Math.PI*u));
    });
  };
}

function release(scene) {
  const resources = new Set();
  scene.traverse(node => {
    if (node.skeleton) resources.add(node.skeleton);
    if (node.shadow) resources.add(node.shadow);
    if (node.geometry) resources.add(node.geometry);
    for (const mat of [].concat(node.material || [])) {
      resources.add(mat);
      for (const value of Object.values(mat)) if (value?.isTexture) resources.add(value);
    }
  });
  for (const res of resources) {
    if (res.isTexture) res.image?.close?.();
    res.dispose();
  }
}

async function download(src, signal) {
  const response = await fetch(src, {signal});
  if (!response.ok) throw new Error("Movement file unavailable");
  return response.arrayBuffer();
}

// The manifest addresses skinned primitives in glTF order. An option may
// reuse a component of its sibling (for example a shared handle).
export function fitGear(meshes, gear, stats) {
  if (!gear) return () => {};
  const counts = meshes.map(({geometry:g}) => [g.attributes.position.count,
    (g.index?.count ?? g.attributes.position.count)/3]);
  const parts = gear.slots.map(slot => new Set(slot.options.flatMap(option => option.parts)));
  let previous;
  return (selected = null) => {
    if (previous === selected) return;
    previous = selected;
    gear.slots.forEach((slot, i) => {
      const option = slot.options.find(o => o.id === selected?.[slot.id]) ?? slot.options[0];
      for (const index of parts[i]) meshes[index].visible = option.parts.includes(index);
    });
    stats.vertices = stats.triangles = 0;
    meshes.forEach((mesh, i) => {
      if (!mesh.visible) return;
      stats.vertices += counts[i][0];
      stats.triangles += counts[i][1];
    });
  };
}

export async function create(canvas, motion, signal) {
  const gl = canvas.getContext("webgl2", {alpha:true, antialias:true});
  if (!gl) throw new Error("Movement needs WebGL 2. Spin and the still views are available.");
  const scene = new Scene();
  let renderer, env;
  function dispose() {
    release(scene);
    env?.dispose();
    renderer?.dispose();
    gl.getExtension("WEBGL_lose_context")?.loseContext();
  }
  try {
    const jumpFile = motion.jump && download(motion.jump, signal).catch(() => null);
    const windFile = motion.wind && download(motion.wind, signal).catch(() => null);
    const calmFile = motion.calm && download(motion.calm, signal).catch(() => null);
    const drapeFile = motion.wind && motion.drape && download(motion.drape, signal).catch(() => null);
    const bytes = await download(motion.src, signal);
    signal.throwIfAborted();
    // A gallery GLB must be self-contained even when the viewer is offline.
    const manager = new LoadingManager();
    manager.setURLModifier(url => {
      if (!/^(data:|blob:)/.test(url)) throw new Error("External model resource");
      return url;
    });
    const gltf = await new GLTFLoader(manager).parseAsync(bytes, "");
    scene.add(gltf.scene);
    signal.throwIfAborted();
    // Fit other characters to this studio without changing their authored
    // stride-to-height ratio. The rig and belt share one scale factor.
    gltf.scene.updateMatrixWorld(true);
    const stats = {vertices:0, triangles:0}, meshes = [];
    gltf.scene.traverse(obj => {
      if (!obj.isMesh) return;
      if (obj.isSkinnedMesh) meshes.push(obj);
      const count = obj.geometry.attributes.position.count;
      stats.vertices += count;
      stats.triangles += (obj.geometry.index?.count ?? count) / 3;
      obj.castShadow = true;
      obj.receiveShadow = true;
      // A rest-pose bounding sphere can reject a raised foot at high zoom.
      obj.frustumCulled = false;
    });
    const equip = fitGear(meshes, motion.gear, stats);
    // Frame the original kit once. A taller optional hat or staff must
    // not shrink the original character or recenter a paused close-up.
    equip();
    if (motion.actions?.length) {
      let calm;
      if (calmFile) {
        try {
          const digest = new Uint8Array(await crypto.subtle.digest("SHA-256", bytes));
          const count = gltf.scene.getObjectByName("Hips").children.filter(n=>n.name.startsWith("Weave_")).length;
          calm = decodeCalm(await calmFile, digest, gltf.animations, count);
        } catch (error) {
          if (!signal.aborted) console.warn("Still air unavailable",error);
        }
        signal.throwIfAborted();
      }
      renderer = new WebGLRenderer({canvas, context:gl, alpha:true, antialias:true});
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.7));
      return actionStage(canvas, scene, renderer, gltf, calm, equip, stats, dispose, motion.locomotion, studioFloor);
    }
    const mixer = new AnimationMixer(gltf.scene);
    const cycle = new Stride(mixer, gltf.animations, motion.strides, motion.contacts);
    const box = new Box3();
    if (motion.gear) {
      for (const mesh of meshes) if (mesh.visible) box.expandByObject(mesh);
    } else box.setFromObject(gltf.scene);
    const extent = box.getSize(new Vector3());
    const unit = .141 / Math.max(extent.y, extent.x * 1.1, extent.z * 1.1);
    if (!Number.isFinite(unit) || unit <= 0) throw new Error("Invalid model size");
    const hands = runHands(gltf.scene, motion.modelId);
    const orb = wizardOrb(gltf.scene);
    gltf.scene.scale.multiplyScalar(unit);
    const legs = strideRig(gltf.scene);
    let spinning = false;
    let wind, drape, maxWind, reach, track, digest, jump, jumping = false;
    if (windFile || jumpFile) {
      try {
        const hash = new Uint8Array(await crypto.subtle.digest("SHA-256", bytes));
        digest = Array.from(hash, x => x.toString(16).padStart(2,"0")).join("");
      } catch (error) {
        if (!signal.aborted) console.warn("Rig verification unavailable", error);
      }
    }
    if (windFile && digest) {
      try {
        const bytes = await windFile;
        const bones = new DataView(bytes).getUint32(0) === 0x574e4231;
        track = (bones ? readBoneWind : readWind)(bytes, digest, cycle.actions);
        wind = (bones ? attachBoneWind : attachWind)(gltf.scene, track, cycle.actions);
        maxWind = track.maxWind;
        reach = windReach(track, unit);
      } catch (error) {
        // The original skin remains playable if a supplemental track is unavailable.
        if (!signal.aborted) console.warn("Wind unavailable", error);
      }
      signal.throwIfAborted();
    }
    if (jumpFile && digest) {
      try {
        jump = readJump(await jumpFile, digest, gltf.scene, mixer, wind && track);
      } catch (error) {
        if (!signal.aborted) console.warn("Jump unavailable", error);
      }
      signal.throwIfAborted();
    }
    // A second garment can use its own cage and bindings while sharing the
    // wind control, pose weights and retimed jump clock with the main cloth.
    if (drapeFile && wind) {
      try {
        const sources = jump ? cycle.actions.concat(jump.sources) : cycle.actions;
        const garment = readWind(await drapeFile, digest, sources);
        if (garment.maxWind !== maxWind) throw Error("Incompatible drape wind range");
        drape = attachWind(gltf.scene, garment, cycle.actions);
      } catch (error) {
        if (!signal.aborted) console.warn("Drape unavailable", error);
      }
      signal.throwIfAborted();
    }
    renderer = new WebGLRenderer({canvas, context:gl, alpha:true, antialias:true});
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = PCFShadowMap;
    env = lightStudio(scene, renderer);
    const floor = studioFloor(scene, gltf.scene);
    const camera = new OrthographicCamera(-1,1,1,-1,.001,.9);
    let w = 0, h = 0;
    return {
      stats, maxWind, canJump:!!jump, hands,
      select(name, phase, blend) {
        hands?.restore();
        legs.restore();
        spinning = name === "Spin";
        if (spinning) {
          if (jumping) jump.stop();
          jumping = false;
          cycle.current = undefined;
          cycle.origin = 0;
          for (const clip of cycle.actions) clip.action.setEffectiveWeight(0);
          mixer.update(0);
          gltf.scene.position.set(0,0,0);
          return phase;
        }
        if (name === "Jump") {
          for (const clip of cycle.actions) clip.action.setEffectiveWeight(0);
          jump.start();
          jumping = true;
          return phase;
        }
        if (jumping) {
          jump.stop();
          gltf.scene.position.set(0,0,0);
          jumping = false;
          cycle.current = undefined;
          cycle.origin = 0;
          phase = 0;
        }
        return cycle.select(name, phase, blend);
      },
      draw(view, dt) {
        const width = canvas.clientWidth, height = canvas.clientHeight;
        if (!width || !height) return view.phase;
        if (w !== width || h !== height) renderer.setSize(w=width, h=height, false);
        const scale = jumping ? jump.scale*unit : 0;
        equip(view.gear);
        setView(camera, view, w/h, spinning ? null : reach, scale);
        orb?.(view.playing ? dt : 0);
        if (spinning) {
          wind?.rest?.();
          drape?.rest?.();
          floor(0,0);
          renderer.render(scene, camera);
          return view.phase;
        }
        hands?.restore();
        legs.restore();
        const factor = legs.available ? view.stride ?? 1 : 1;
        const phase = jumping ? jump.draw(view, dt) : cycle.pose(view.phase, view.speed, view.playing, dt, factor);
        const sources = jumping ? jump.sources : undefined;
        const runWeight = jumping ? 0 : cycle.actions.find(c=>c.name==="Run")?.action.getEffectiveWeight() ?? 0;
        const runFactor = poseFactor("Run",factor);
        const change = (factor-1)/.15;
        const runChange = (runFactor-1)/.15;
        const walkWeight = jumping ? 0 : cycle.actions.find(c=>c.name==="Walk")?.action.getEffectiveWeight() ?? 0;
        wind?.(view.wind, sources, Math.max(0,runChange)*runWeight + Math.max(0,change-1)*6/7*walkWeight);
        drape?.(view.wind, sources);
        if (!jumping && factor !== 1) {
          let right = 0, left = 0, runPhase = 0;
          for (const clip of cycle.actions) {
            const weight = clip.action.getEffectiveWeight();
            if (!weight) continue;
            const t = clip.action.time / clip.duration;
            const scale = poseFactor(clip.name,factor);
            if (clip.name === "Run") runPhase = t;
            right += weight * strideOffset(clip,t,scale,false);
            left += weight * strideOffset(clip,t,scale,true);
          }
          legs.apply(right,left,change*walkWeight+runChange*runWeight,runWeight,runPhase);
        }
        hands?.apply(view,runWeight);
        floor(jumping ? 0 : cycle.distance*unit, jumping ? scale*view.length : 0);
        renderer.render(scene, camera);
        return phase;
      },
      dispose
    };
  } catch (error) {
    dispose();
    throw error;
  }
}
