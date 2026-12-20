// Play gestures and optional in-place locomotion on a shared character rig.
import { jumpPhase, remapStep, travelStage } from "./travel.js";
import {
  AdditiveBlending, AnimationMixer, CanvasTexture, DirectionalLight, HemisphereLight,
  Mesh, MeshBasicMaterial, OrthographicCamera, PlaneGeometry, PointLight, Sprite,
  SpriteMaterial, Vector3
} from "three";

export function advance(phase, dt, duration, speed, reverse) {
  if (!dt) return phase;
  const t = phase + (reverse ? -1 : 1) * dt * speed / duration;
  return t - Math.floor(t);
}

// CAL1 contains a rig digest followed by signed 0.1 mm still-air deltas,
// sampled at 24 Hz in clip and skin order, including the closing key.
export function decodeCalm(buffer, digest, clips, count) {
  if (!buffer || buffer.byteLength < 36 || new DataView(buffer).getUint32(0) !== 0x43414c31 ||
      !digest || !new Uint8Array(buffer,4,32).every((v,i) => v === digest[i])) {
    throw Error("Wrong cloth or model version");
  }
  const result = new Map();
  let offset = 36;
  for (const clip of clips) {
    const length = (Math.round(clip.duration*24)+1)*count*3;
    result.set(clip.name,new Int16Array(buffer,offset,length));
    offset += 2*length;
  }
  if (offset !== buffer.byteLength) throw Error("Cloth length mismatch");
  return result;
}

function breeze(nodes, calm) {
  // Each closed lining and its embroidery use the same eight-by-five control grid.
  const grid = nodes.map((node,i) => ({
    node, baked:node.position.clone(), row:Math.floor(i%40/5)/7, u:i%5/4,
    flap:node.name.includes("Peplum"), front:node.name.includes("Fore") ? 1 : -1,
    side:node.name.includes("Tabs") ? 0 : node.name.includes("-1") ? -1 : 1
  }));
  const x = new Float64Array(nodes.length), v = x.slice(), force = x.slice();
  let mode;
  function step(time,direction) {
    for (let i=0; i<grid.length; i++) {
      const {row:r,u,flap,side,front} = grid[i];
      if (!r) continue;
      const gust = 3.95 + 1.55*Math.sin(4.4*time-r*3+u*2+front*.8)
        + .98*Math.sin(7.1*time-r*4-u*3+side);
      let tension = x[i-5]-x[i];
      if (i%40<35) tension += x[i+5]-x[i];
      if (i%5>0) tension += x[i-1]-x[i];
      if (i%5<4) tension += x[i+1]-x[i];
      force[i] = direction*gust*r*r*(flap ? .32 : 1) + 175*tension - (flap ? 155 : 54)*x[i] - 9.8*v[i];
    }
    for (let i=0; i<x.length; i++) {
      v[i] += force[i]/120;
      x[i] += v[i]/120;
    }
  }
  return {
    restore() { for (const p of grid) p.node.position.copy(p.baked); },
    reset() {
      // stopAllAction restores bind transforms. Keep those for subsequent static views.
      for (const p of grid) p.baked.copy(p.node.position);
      mode = undefined;
    },
    apply(clip,time,dt,wind) {
      for (const p of grid) p.baked.copy(p.node.position);
      // Recreate the state on seek and camera link restoration. Never advance on a paused redraw.
      if (wind !== mode || !dt) {
        x.fill(0); v.fill(0); mode = wind; dt = .8;
      }
      if (mode === "still") {
        const values = calm?.get(clip.name);
        if (!values) return;
        const frame = Math.min(Math.floor(time*24), Math.round(clip.duration*24)-1);
        const f = time*24-frame, stride = nodes.length*3;
        for (let i=0; i<grid.length; i++) {
          const p = grid[i].node.position;
          for (let k=0; k<3; k++) {
            const j = stride*frame+i*3+k;
            p.setComponent(k, p.getComponent(k)+.0001*((1-f)*values[j]+f*values[j+stride]));
          }
        }
      } else if (mode === "left" || mode === "right") {
        for (let j=Math.ceil(dt*120)-1; j>=0; j--) step(time-j/120,mode === "left" ? -1 : 1);
        grid.forEach(({node,u,side,front,flap},i) => {
          const q = side ? u*u : 0;
          node.position.x += side*x[i]<0 ? x[i]*(1-q) : x[i];
          node.position.z += front*(.17*Math.abs(x[i]) + Math.max(0,-side*x[i])*q*.42);
          node.position.y += x[i]*x[i]*(flap ? 2 : 1.04);
        });
      }
    }
  };
}

function radial(stops) {
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 128;
  const ctx = canvas.getContext("2d"), gradient = ctx.createRadialGradient(64,64,0,64,64,64);
  for (const [pos,strength] of stops) gradient.addColorStop(pos,"rgba(255,255,255,"+strength+")");
  ctx.fillStyle = gradient;
  ctx.fillRect(0,0,128,128);
  return new CanvasTexture(canvas);
}

function studio(scene, rig) {
  for (const [color,intensity,x,y,z] of [
    [0xffe2b7,2.19,-4,6,4], [0xffcb74,3.47,2.5,3,-4], [0xafd8ff,.77,3,1.2,3]
  ]) {
    const light = new DirectionalLight(color,intensity);
    light.position.set(x,y,z);
    scene.add(light);
  }
  scene.add(new HemisphereLight(0xfff6ee,0xbca393,1.61));
  const soft = radial([[0,1],[.25,.76],[.5,.36],[.8,.07],[1,0]]);
  const shadows = [];
  for (const side of [0,-1,1]) {
    const mesh = new Mesh(new PlaneGeometry(side ? .36 : 1.53,side ? .54 : 1.07),
      new MeshBasicMaterial({color:0,map:soft,transparent:true,depthWrite:false,opacity:side ? .88 : .59}));
    mesh.rotation.x = -Math.PI/2;
    mesh.position.set(.253*side,-.001,.05*Math.abs(side));
    mesh.renderOrder = -5;
    scene.add(mesh);
    shadows.push(mesh);
  }
  const effects = rig.children.filter(o => o.name.startsWith("FX_"));
  const halo = radial([[0,.95],[.11,.75],[.29,.31],[.55,.095],[.85,.014],[1,0]]);
  function glow(node,color,size,opacity,position) {
    const sprite = new Sprite(new SpriteMaterial({color,map:halo,transparent:true,depthWrite:false,
      opacity,blending:AdditiveBlending}));
    sprite.scale.setScalar(size);
    if (position) sprite.position.set(...position);
    sprite.renderOrder = 4;
    node.add(sprite);
    return sprite;
  }
  const glints = [];
  for (const group of effects) {
    const sparks = [];
    group.traverse(o => {
      if (!o.isMesh) return;
      o.frustumCulled = false;
      if (o.material.transparent) {
        o.material.depthWrite = false;
        o.material.blending = AdditiveBlending;
      }
      if (/^FX_(Spark|Ember)\d+$/.test(o.name)) sparks.push(o);
    });
    sparks.forEach((node,i) => {
      if (i%2===0) glints.push(glow(node,0xffb13e,i%7===0 ? .164 : .083,.5));
    });
  }
  for (const [name,color] of Object.entries({Fire:0xff5b12,Water:0x239dff,Air:0xfff2d1,Earth:0xff921e})) {
    const node = rig.getObjectByName("FX_"+name);
    if (!node) continue;
    glow(node,color,.485,.98);
    glow(node,color,.231,.54,[0,0,.068]);
    glow(node,0xffd693,.236,.75,[0,0,-.032]);
  }
  const orbit = rig.getObjectByName("FX_Orbit"), floor = rig.getObjectByName("FX_Summoning");
  for (let i=0; i<48; i++) {
    const a = Math.PI*i/24;
    if (orbit) glow(orbit,0xff9c25,.248,.22,[.636*Math.cos(a),0,.536*Math.sin(a)]);
    if (floor) glow(floor,0xff971a,.359,.232,[.768*Math.cos(a),.028,.768*Math.sin(a)]);
    if (floor && i%6===0) glow(floor,0xffb63d,.244,.55,[.8*Math.cos(a),.013,.8*Math.sin(a)]);
  }
  if (floor) glow(floor,0xff9830,1.48,.37,[0,.034,0]);
  const lights = [-1,1].map(side => {
    const light = new PointLight(0xffab4b,.12,1.01,1.72);
    light.position.set(side*.43,1.10,.36);
    scene.add(light);
    return light;
  });
  const feet = ["R","L"].map(k => rig.getObjectByName(k+"_Toes"));
  return (time, visible, outfitOnly, traveling) => {
    shadows.forEach((o,i) => {
      o.visible = !outfitOnly && (i>0 || !traveling);
      const toe = feet[i-1];
      if (!toe) return;
      toe.getWorldPosition(o.position);
      o.material.opacity = .88*Math.exp(-11*Math.max(0,o.position.y-.047));
      o.position.y=.001;
    });
    for (const o of effects) o.visible = visible && !outfitOnly && o.scale.x > .001;
    glints.forEach((g,i) => g.material.opacity = .52+.23*Math.sin(4*time+2*i));
    for (const light of lights) {
      light.visible = !!(floor || orbit) && visible && !outfitOnly;
      light.position.y = floor?.visible ? .22 : 1.12;
      light.intensity = (floor?.visible ? .193 : .068)*(.83+.14*Math.sin(4*time));
    }
  };
}

export function actionStage(canvas, scene, renderer, gltf, calm, equip, stats, dispose, tracks, studioFloor) {
  const rig = gltf.scene, mixer = new AnimationMixer(rig);
  const camera = new OrthographicCamera(-1,1,1,-1,.01,24);
  const centre = new Vector3(), lights = studio(scene,rig);
  const nodes = rig.getObjectByName("Hips")?.children.filter(n=>n.name.startsWith("Weave_")) ?? [];
  const cloth = nodes.length && nodes.length%40===0 ? breeze(nodes,calm) : null;
  const travel=tracks && travelStage(scene,rig,tracks,studioFloor,nodes);
  let current, action, w, h;
  return {
    stats, dispose, hasCalm:!!calm,
    select(name,phase) {
      if (travel) {
        travel.restore();
        phase=remapStep(tracks[current?.name],tracks[name],phase);
      }
      cloth?.restore();
      mixer.stopAllAction();
      cloth?.reset();
      current = undefined;
      if (name !== "Spin") {
        current = gltf.animations.find(a=>a.name===name);
        if (!current) throw Error("Missing animation: "+name);
        action = mixer.clipAction(current).reset().play();
      }
      return phase;
    },
    draw(view,dt) {
      const width = canvas.clientWidth, height = canvas.clientHeight;
      if (!width || !height) return view.phase;
      if (width !== w || height !== h) renderer.setSize(w=width,h=height,false);
      equip(view.gear);
      let phase = view.phase;
      const moving=tracks?.[current?.name], jumping=current?.name==="Jump";
      travel?.restore();
      let step=0;
      if (current) {
        const delta = view.playing ? dt*view.speed : 0;
        step=(view.reverse ? -1 : 1)*delta/current.duration;
        phase = jumping ? jumpPhase(phase,delta,view.height) :
          advance(phase,delta,current.duration,1,view.reverse);
        cloth?.restore();
        action.time = Math.min(phase*current.duration,current.duration-1e-7);
        mixer.update(0);
        cloth?.apply(current,action.time,delta,view.breeze);
      }
      travel?.draw(current?.name,view,phase,step);
      lights(current ? action.time : 0,!!current && !moving && !view.hideFX,view.gear?.outfit==="only",moving);
      const a = view.yaw*Math.PI/180, b = view.pitch*Math.PI/180;
      const aspect = w/h;
      const span=jumping ? view.length*.5 : 0;
      const elevation=jumping ? view.height : 0;
      const vertical=moving ? 1.145+elevation*.47+(span+.24)*Math.abs(Math.sin(b)) : current ? 1.22 : 1.14;
      const horizontal=moving ? 1.14+span : current ? .99 : .68;
      const y = Math.max(vertical,horizontal/aspect)/view.zoom;
      const x = y*aspect;
      camera.left = x*(-1-2*view.x); camera.right = x*(1-2*view.x);
      camera.top = y*(1+2*view.y); camera.bottom = y*(-1+2*view.y);
      centre.set(0,moving ? .966+elevation*.47 : current ? .931 : 1.013,moving ? -.205 : 0);
      camera.position.set(-Math.cos(a)*Math.cos(b),Math.sin(b),Math.sin(a)*Math.cos(b)).multiplyScalar(5).add(centre);
      camera.lookAt(centre);
      camera.updateProjectionMatrix();
      renderer.render(scene,camera);
      return phase;
    }
  };
}
