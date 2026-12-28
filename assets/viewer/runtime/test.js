import { inspectionSurface } from "./lighting.js";

test("inspection keeps painted skin stable and other materials intact", () => {
  const skin = { name: "paint" }, metal = { name: "metal" };
  const part = { material: [skin, metal], castShadow: true, receiveShadow: true };
  inspectionSurface(part, ["paint"]);
  assert.equal(part.castShadow, false);
  assert.equal(part.receiveShadow, false);
  assert.equal(metal.onBeforeCompile, undefined);
  const shader = { fragmentShader: "#include <opaque_fragment>" };
  skin.onBeforeCompile(shader);
  assert.match(shader.fragmentShader, /^outgoingLight = diffuseColor\.rgb .*\n#include <opaque_fragment>$/);
  assert.throws(() => skin.onBeforeCompile({ fragmentShader: "" }), /Unsupported/);
  const other = { material: metal, castShadow: true, receiveShadow: true };
  inspectionSurface(other);
  assert.equal(other.castShadow || other.receiveShadow, false);
  assert.equal(metal.onBeforeCompile, undefined);
});

test("studio previews keep shadow maps and fake contact shadows off", () => {
  for (const file of ["stage.js", "wind.js", "actions.js"]) {
    const source = readFileSync(new URL(file, import.meta.url), "utf8");
    assert.doesNotMatch(source, /(?:castShadow|receiveShadow|shadowMap\.enabled)\s*=\s*true|ShadowMaterial/);
  }
});

import assert from "node:assert/strict";
import { advance, decodeCalm } from "./actions.js";
import { test } from "node:test";
import { readFileSync } from "node:fs";
import { Script } from "node:vm";
import { AnimationClip, AnimationMixer, NumberKeyframeTrack, Object3D } from "three";
import { strideOffset, strideRig } from "./stride-length.js";
import { Stride, poseFactor, runPhase, transfer } from "./animation.js";
import { create, fitGear } from "./stage.js";
import { jumpFrame } from "./jump.js";
import { readWind, sampleWind } from "./wind.js";
import { readBoneWind, attachBoneWind } from "./bone-wind.js";
import { jumpPhase, remapStep } from "./travel.js";
import { runHands } from "./run-hands.js";

function handRig(gauntlet=false) {
  function joint(parent, name, x=0,y=0,z=0) {
    const node=new Object3D();
    node.name=name;
    node.position.set(x,y,z);
    parent.add(node);
    return node;
  }
  const root=new Object3D(), chest=joint(root,"Chest");
  for (const side of ["L","R"]) {
    const sign=side==="L" ? 1 : -1;
    const forearm=joint(chest,"Forearm_"+side,sign*.2,0,0);
    const wrist=joint(forearm,"Hand_"+side,0,-.2,0);
    wrist.rotation.y=.5*sign;
    if (gauntlet) joint(wrist,"Grip_"+side,0,0,.1);
    else for (const [index,digit] of ["Thumb","Index","Middle","Ring","Little"].entries()) {
      let parent=wrist;
      for (let i=1; i<=3; i++) parent=joint(parent,digit+i+"_"+side,0,-.02,i===1 ? .01*(2-index) : 0);
    }
  }
  const pose=side=>{
    const values=[];
    root.traverse(node=>{if (node.name.endsWith("_"+side)) values.push(...node.quaternion.toArray());});
    return values;
  };
  return {root,pose};
}

test("free hands turn inward only with Run weight and restore the exact track samples",()=>{
  const {root,pose}=handRig(), hands=runHands(root,"shadowmancer");
  const left=pose("L"), right=pose("R");
  hands.apply({},0);
  assert.deepEqual(pose("L"),left);
  hands.apply({},1);
  const closed=pose("L");
  assert.notDeepEqual(closed,left);
  for (const side of ["L","R"]) {
    const wrist=root.getObjectByName("Hand_"+side);
    assert.ok(Math.abs(wrist.quaternion.w-1)<1e-9);
    assert.ok(Math.abs(root.getObjectByName("Middle2_"+side).quaternion.z)>.6);
  }
  hands.restore();
  assert.deepEqual(pose("L"),left);
  assert.deepEqual(pose("R"),right);
  for (const weight of [.1,.5,.9,1]) {
    hands.apply({busyHands:{R:"cast"}},weight);
    assert.deepEqual(pose("R"),right);
    assert.notDeepEqual(pose("L"),left);
    hands.restore();
    assert.deepEqual(pose("L"),left);
  }
  hands.apply({runHands:false},1);
  assert.deepEqual(pose("L"),left);
  assert.deepEqual(pose("R"),right);
  assert.equal(hands.available({busyHands:{R:"carry",L:"cast"}}),false);
  hands.apply({busyHands:{L:"cast"}},1);
  assert.deepEqual(pose("L"),left);
  assert.notDeepEqual(pose("R"),right);
  hands.restore();
  hands.apply({},1);
  assert.deepEqual(pose("L"),closed);
});

test("relaxed preserves animated curl, open releases it and unknown rigs keep their native gait",()=>{
  const {root}=handRig();
  for (const id of ["dragonkin","dragonborn","enchantress","wizard","other"]) assert.equal(runHands(root,id),null);
  const index=root.getObjectByName("Index1_L");
  index.rotation.z=-.31;
  const original=index.quaternion.clone(), hands=runHands(root,"shadowmancer");
  hands.apply({runStyle:"relaxed"},1);
  assert.ok(index.quaternion.equals(original));
  hands.restore();
  hands.apply({runStyle:"open"},1);
  assert.equal(index.quaternion.w,1);
  hands.restore();
  assert.ok(index.quaternion.equals(original));
  for (const side of ["L","R"]) root.getObjectByName("Thumb2_"+side).removeFromParent();
  assert.equal(runHands(root,"shadowmancer"),null);
});

test("each empty gauntlet is eligible separately and missing equipment data protects both grips",()=>{
  const {root,pose}=handRig(true), hands=runHands(root,"warden");
  assert.equal(hands.articulated,false);
  assert.equal(hands.available({}),false);
  const before={L:pose("L"),R:pose("R")};
  for (const shield of ["kite","none"]) for (const weapon of ["sun","none"]) {
    const view={gear:{shield,weapon}};
    assert.equal(hands.available(view),shield==="none" || weapon==="none");
    hands.apply(view,1);
    for (const [side,item] of [["L",shield],["R",weapon]]) {
      if (item==="none") assert.notDeepEqual(pose(side),before[side]);
      else assert.deepEqual(pose(side),before[side]);
    }
    hands.restore();
    assert.deepEqual(pose("L"),before.L);
    assert.deepEqual(pose("R"),before.R);
  }
});

test("jump duration follows the selected height and replay starts from a stable endpoint", () => {
  for (const height of [.1, .25, .3065625, .4, .6]) {
    const air = Math.sqrt(8*height/9.81);
    const apex = jumpPhase(0, .5+air/2, height);
    assert.ok(Math.abs(apex-.5)<1e-12);
    assert.equal(jumpPhase(apex, .5+air/2, height), 1);
    assert.equal(jumpPhase(1, 0, height), 1);
    assert.equal(jumpPhase(1, .016, height), 1);
    assert.equal(jumpPhase(.25, 0, height), .25);
  }
});

test("changing limp side and severity keeps the pose on the same step", () => {
  const a={stride:.7, contact:.65}, b={stride:1, contact:.44};
  assert.equal(remapStep(a,b,0), 0);
  assert.equal(remapStep(a,b,a.contact), b.contact);
  for (const p of [.1,.45,.65,.75,.95,1]) {
    const t=remapStep(a,b,p);
    assert.ok(Math.abs(remapStep(b,a,t)-p)<1e-12);
    assert.equal(remapStep(a,undefined,p),p);
  }
});

test("equipment keeps shared fittings, the base and the original surface counts", () => {
  const gear = {slots:[
    {id:"left", options:[{id:"a",parts:[1,2]}, {id:"b",parts:[2,3]}, {id:"none",parts:[]}]},
    {id:"cloth", options:[{id:"full",parts:[4]}, {id:"none",parts:[5]}]}
  ]};
  const surfaces = Array.from({length:6}, () => ({visible:true,
    geometry:{attributes:{position:{count:4}},index:{count:6}}}));
  const stats = {};
  const equip = fitGear(surfaces, gear, stats);
  const check = (selection, shown) => {
    equip(selection);
    assert.deepEqual(surfaces.flatMap((s,i) => s.visible ? [i] : []), shown);
    assert.deepEqual(stats, {vertices:4*shown.length, triangles:2*shown.length});
  };
  check(undefined, [0,1,2,4]);
  surfaces[4].geometry.index.count = 0; // dynamic garment moved to its own geometry
  check({left:"b"}, [0,2,3,4]);
  check({left:"none",cloth:"none"}, [0,5]);
  check({left:"unknown"}, [0,1,2,4]);
});

test("joint cloth blends wind, wraps phases and stays fixed on repeated draws", () => {
  let meta=JSON.stringify({scale:.001,bones:[1],maxWind:1,clips:{Walk:2}});
  meta=meta.padEnd(Math.ceil(meta.length/4)*4);
  const bytes=new ArrayBuffer(40+meta.length+24), view=new DataView(bytes);
  view.setUint32(0,0x574e4231);
  view.setUint32(36,meta.length,true);
  new Uint8Array(bytes,40,meta.length).set(new TextEncoder().encode(meta));
  new Int16Array(bytes,40+meta.length).set([0,0,0,20,0,0,0,0,40,20,0,40]);
  const actions=[{name:"Walk",duration:1,action:{time:.75,getEffectiveWeight:()=>1}}];
  const digest="00".repeat(32), bones=[new Object3D(),new Object3D()];
  assert.throws(()=>readBoneWind(bytes,"11".repeat(32),actions));
  const track=readBoneWind(bytes,digest,actions);
  const update=attachBoneWind({traverse:f=>f({isSkinnedMesh:true,skeleton:{bones}})},track,actions);
  update(.5);
  const p=bones[1].position.clone();
  assert.ok(Math.abs(p.x-.01)<1e-6 && Math.abs(p.z-.02)<1e-6);
  update(.5);
  assert.ok(bones[1].position.equals(p));
  assert.equal(bones[0].position.length(),0);
});

const strides = { Walk:.07, Run:.11, LimpLeft:.05, LimpRight:.05 };
const near = (a, b) => assert.ok(Math.abs(a-b) < 1e-6, a + " vs " + b);

test("only extended Run strides change pose scale and timing", () => {
  for (let percent=50; percent<=150; percent++) {
    const stride = percent/100;
    for (const name of ["Walk","LimpLeft","LimpRight","Idle","run"])
      assert.equal(poseFactor(name,stride),stride);
    if (stride > 1) continue;
    assert.equal(poseFactor("Run",stride),stride);
    for (const phase of [0,.18,.36,.43,.5,.82,.98,1.2])
      assert.equal(runPhase(phase,stride),phase);
  }
});

test("Run matches floor speed through stance and eases continuously into each half-cycle", () => {
  for (let percent=100; percent<=150; percent++) {
    const stride = percent/100, factor = poseFactor("Run",stride);
    near(factor,1+.20*(stride-1));
    const release = .36*factor/stride;
    for (const start of [0,.5,1]) {
      const at = u => runPhase(start+u,stride)-start;
      near(at(0),0);
      near(at(release),.36);
      near(at(.5),.5);
      for (const join of [release,.5]) {
        near(at(join-1e-8),at(join));
        near(at(join+1e-8),at(join));
      }
      let previous = at(0);
      for (const [from,to] of [[0,release],[release,.5]]) {
        const step = (to-from)/500;
        for (let i=1; i<=500; i++) {
          const u = from+i*step, current = at(u);
          const speed = (current-previous)/step;
          if (from === 0) near(speed*factor,stride);
          assert.ok(speed > .39 && speed <= stride/factor+1e-6, `${percent}% at ${start+u}`);
          near(current,runPhase(u,stride));
          previous = current;
        }
      }
    }
  }
});
function character(contacts, lengths = strides) {
  const obj = new Object3D();
  const clips = Object.keys(lengths).map((name, i) => {
    const duration = i === 1 ? .75 : 1;
    return new AnimationClip(name, duration, [
      new NumberKeyframeTrack(".position[y]", [0,duration], [i,i+1])
    ]);
  });
  return {obj, cycle:new Stride(new AnimationMixer(obj), clips, lengths, contacts)};
}

test("Stride changes travel, preserves cadence and cancels floor travel through stance", () => {
  for (const name of ["Walk","Run","LimpLeft"]) for (const factor of [.5,.85,1,1.15,1.5]) {
    const {cycle} = character({Walk:[0,.163,.33,.5,.668,.838,1]});
    cycle.select(name,0,false);
    const clip = cycle.current;
    near(cycle.pose(0,1,true,.25*clip.duration,factor),.25);
    near(cycle.distance,.25*clip.length*(name==="LimpLeft" ? 1 : factor));
    if (name==="LimpLeft") { near(strideOffset(clip,.2,factor,true),0); continue; }
    for (const left of [true,false]) {
      const n=(clip.marks.length-1)/2;
      const start=(left?.5:0)/n, end=start+(name==="Walk"?.61:.36)/n;
      near(strideOffset(clip,end,factor,left)-strideOffset(clip,start,factor,left),
        -(end-start)*clip.length*(factor-1));
      near(strideOffset(clip,0,factor,left),strideOffset(clip,1,factor,left));
    }
  }
});

test("Leg adjustment preserves boot angle, ankle height and paused pose", () => {
  const root = new Object3D();
  root.scale.setScalar(1.2);
  let foot;
  for (const side of ["_R","_L"]) {
    let parent=root;
    for (const [bone,y,z] of [["Thigh",.06,0],["Shin",-.025,.009],["Foot",-.025,-.01]]) {
      const node=new Object3D();
      node.name=bone+side;
      node.position.set(0,y,z);
      parent.add(node);
      parent=node;
    }
    foot=parent;
  }
  const rig=strideRig(root);
  root.updateMatrixWorld();
  const rest=foot.matrixWorld.clone();
  for(let i=0;i<3;i++){
    rig.apply(-.003,.003);
    root.updateMatrixWorld();
    const moved=rest.clone();
    moved.elements[14]+=.0036;
    foot.matrixWorld.elements.forEach((v,j)=>near(v,moved.elements[j]));
  }
  rig.restore();
  root.updateMatrixWorld();
  assert.deepEqual(foot.matrixWorld,rest);
});

test("Unreachable strides lower the body without separating either hip", () => {
  const root = new Object3D(), pelvis = new Object3D();
  root.add(pelvis);
  for (const side of ["_R","_L"]) {
    let parent = pelvis;
    for (const [bone,y,z] of [["Thigh",.06,0],["Shin",-.025,.004],["Foot",-.025,-.004]]) {
      const node=new Object3D();
      node.name=bone+side;
      node.position.set(0,y,z);
      parent.add(node);
      parent=node;
    }
  }
  const rig=strideRig(root);
  for (const [right,left] of [[-.02,.005],[.005,-.02]]) {
    rig.apply(right,left,1,1,right<0 ? 0 : .5);
    assert.ok(root.position.y < 0);
    for (const side of ["_R","_L"]) {
      const thigh=root.getObjectByName("Thigh"+side);
      near(thigh.position.y,.06);
      const foot=root.getObjectByName("Foot"+side);
      const p=foot.getWorldPosition(foot.position.clone());
      near(p.y,.01);
      near(p.z,side==="_R"?right:left);
    }
  }
  rig.restore();
  near(root.position.y,0);
});

test("Boot contact survives gait and affected-leg changes", () => {
  near(transfer(.5,"Walk","LimpLeft"), .575);
  near(transfer(.575,"LimpLeft","LimpRight"), .425);
  for (const a of Object.keys(strides)) {
    for (const b of Object.keys(strides)) {
      for (const t of [0,.125,.72,1]) near(transfer(transfer(t,a,b),b,a), t);
    }
  }
});

test("Floor travel follows speed through loops and reverses with the scrubber", () => {
  const {obj,cycle} = character();
  cycle.select("Run", .95, false);
  const t = cycle.pose(.95, 1.5, true, .05);
  near(t, .05);
  near(obj.position.y, 1.05);
  near(cycle.distance, 1.05 * strides.Run);
  cycle.pose(.025, .5, false, .2);
  near(cycle.distance, 1.025 * strides.Run);
  near(obj.position.y, 1.025);
});

test("A second gait change midway through a fade keeps the actual pose", () => {
  const {obj,cycle} = character();
  cycle.select("Walk", .4, false);
  cycle.pose(.4, 1, false, 0);
  cycle.select("Run", .4, true);
  const phase = cycle.pose(.4, 1, true, .09);
  near(obj.position.y, phase + .5);
  const newPhase = cycle.select("LimpRight", phase, true);
  cycle.pose(newPhase, 1, true, 0);
  near(obj.position.y, phase + .5);
  cycle.pose(newPhase, 1, false, 0);
  near(obj.position.y, 3 + newPhase);
});

test("Longer clips keep the correct foot, stride and floor across a fade", () => {
  const marks = [0,.16,.33,.5,.67,.84,1];
  for (const [i, t] of marks.slice(0,-1).entries()) {
    const {cycle, obj} = character({Walk:marks});
    cycle.select("Walk", t, false);
    cycle.pose(t, 1, false, 0);
    const phase = cycle.select("LimpLeft", t, true);
    near(phase, i % 2 ? .575 : 0);
    cycle.pose(phase, 1, true, 0);
    near(obj.position.y,t);
    near(cycle.select("Walk",phase,true), t);
  }
  const {cycle} = character({Walk:marks});
  cycle.select("Walk", .95, false);
  cycle.pose(.95,1,false,0);
  near(cycle.pose(.95,1,true,.10),.05);
  near(cycle.distance,1.05*strides.Walk);
  cycle.pose(.82,1,false,0);
  near(cycle.distance,1.82*strides.Walk);
  const pos = cycle.select("Run",.82,true);
  const distance = cycle.distance;
  cycle.pose(pos,1,true,.09);
  // During the blend the walk crosses the .84 contact, where the next
  // half-stride has a different duration. Integrate both floor distances.
  const walkEnd = .84 + (pos + .12 - .5) * .16 / .5;
  near(cycle.distance - distance, .5*((walkEnd - .82)*strides.Walk + .12*strides.Run));
});

test("Intensity preserves the supporting foot, scrub position and ground travel", () => {
  for (const leg of ["LimpLeft","LimpRight"]) {
    const strong = leg+"5";
    const usual = leg === "LimpLeft" ? .27 : .23;
    const strike = leg === "LimpLeft" ? .31 : .19;
    const {cycle} = character({
      [leg]:[0,usual,.5,.5+usual,1],
      [strong]:[0,strike,.5,.5+strike,1]
    }, {...strides, [strong]:.035});
    for (const pos of [.5+usual, .5+usual/2, 1]) {
      cycle.select(leg, pos, false);
      cycle.pose(pos, 1, false, 0);
      const floor = cycle.distance;
      const mapped = cycle.select(strong, pos, false);
      near(mapped, pos === 1 ? 1 : .5+(pos-.5)*strike/usual);
      near(cycle.pose(mapped, .75, false, .1), mapped);
      near(cycle.distance, floor);
      near(cycle.select(leg, mapped, false), pos);
    }
  }
});

test("Quick intensity changes blend from the current pose and continue the floor", () => {
  const {cycle,obj} = character({
    LimpRight1:[0,.48,1], LimpRight:[0,.42,1], LimpRight9:[0,.34,1]
  }, {...strides, LimpRight1:.061, LimpRight9:.033});
  cycle.select("LimpRight1", .48, false);
  cycle.pose(.48, 1, false, 0);
  const atHeel = cycle.select("LimpRight", .48, true);
  near(atHeel,.42);
  const moving = cycle.pose(atHeel, .75, true, .06);
  const height = obj.position.y, distance = cycle.distance;
  const phase = cycle.select("LimpRight9", moving, true);
  cycle.pose(phase, .75, true, 0);
  near(obj.position.y, height);
  near(cycle.distance, distance);
  near(cycle.pose(phase, .75, true, .2), phase+.15);
  near(cycle.distance, distance+.033*.15);
});

test("Numbered variants require contact data and a single level digit between 1 and 9", () => {
  for (const name of ["LimpLeft1", "LimpRight9"]) {
    assert.throws(() => character({}, {...strides, [name]:.05}), /contacts/);
  }
  for (const name of ["LimpLeft0", "LimpRight10", "Run2"]) {
    assert.throws(() => character({[name]:[0,.5,1]}, {...strides, [name]:.05}), /clip/);
  }
});

test("Reject ambiguous contact timelines", () => {
  for (const marks of [[0,1],[0,.3,.7,1],[0,.2,.2,.4,1],[0,NaN,1]]) {
    assert.throws(() => character({Walk:marks}), /contacts/);
  }
});

test("Jump contacts, peak and travel match the sliders at every height", () => {
  const ground = 38/60;
  for (let cm=10; cm<=60; cm+=5) {
    for (let dm=0; dm<=20; dm++) {
      const h=cm/100, length=dm/10;
      const at=p=>jumpFrame(p,h,length,ground);
      const {duration}=at(0);
      const launch=at(ground/duration), apex=at(.5), landing=at(1-ground/duration);
      near(launch.rise,0);
      near(landing.rise,0);
      near(apex.rise,h);
      near(apex.travel,0);
      near(landing.travel-launch.travel,length);
      near(launch.sample,38/60);
      near(apex.sample,54/60);
      near(landing.sample,70/60);
      near(at(1).sample,108/60);
      near(duration-2*ground,2*Math.sqrt(2*h/9.81));
    }
  }
});

test("Wind samples follow phase, speed selection and gait weights, including the loop seam", () => {
  const track = {scale:1, maxWind:1, clips:new Map([
    ["Walk", {frames:2, positions:[0,4,8,12]}],
    ["Run", {frames:2, positions:[16,20,24,28]}]
  ])};
  const action = (name,time,weight=1) => ({name,duration:2,action:{time,getEffectiveWeight:()=>weight}});
  const cage = new Float32Array(1);
  for (const [time,wind,height] of [[0,0,0],[.5,.25,4],[1.5,1,10],[2,1,8],[2,0,0],[1,2,12]]) {
    sampleWind(track,[action("Walk",time)],wind,cage);
    near(cage[0],height);
  }
  sampleWind(track,[action("Walk",0,.25),action("Run",0,.75)],.5,cage);
  near(cage[0],16);
});

test("Wind decoding rejects another rig, truncated data and missing gaits", () => {
  const meta = JSON.stringify({rows:2,cols:2,points:1,meshes:[],maxWind:1,scale:.01,clips:{Walk:2}});
  const header = new TextEncoder().encode(meta.padEnd(Math.ceil(meta.length/4)*4));
  const bytes = new ArrayBuffer(40+header.length+8+2*2*12*2);
  const view = new DataView(bytes);
  view.setUint32(0,0x574e4431);
  view.setUint32(36,header.length,true);
  new Uint8Array(bytes,40,header.length).set(header);
  const digest = "0".repeat(64);
  assert.equal(readWind(bytes,digest,[{name:"Walk"}]).maxWind,1);
  assert.throws(()=>readWind(bytes,"1".repeat(64),[]));
  assert.throws(()=>readWind(bytes.slice(0,-2),digest,[]));
  assert.throws(()=>readWind(bytes,digest,[{name:"Run"}]));
});

test("Missing WebGL reports an actionable fallback before downloading a GLB", async () => {
  await assert.rejects(create({getContext:()=>null}, {}, null), /WebGL 2.*Spin/);
});

test("The same licensed classic script can be embedded in the offline gallery", () => {
  const text = readFileSync("../motion.js", "utf8");
  assert.doesNotMatch(text, /<\/script/i);
  assert.ok(text.includes(readFileSync("THREE-LICENSE.txt", "utf8").trim()));
  const result = new Script(text + "\nModelMotion").runInNewContext({TextDecoder,TextEncoder});
  assert.equal(typeof result.create,"function");
});

test("stationary clips loop in either direction and hold on pause", () => {
  assert.equal(advance(.875,.5,2,1,false),.125);
  assert.equal(advance(.125,.5,2,1,true),.875);
  assert.equal(advance(.25,.5,2,1.5,false),.625);
  assert.equal(advance(1,0,2,1,true),1);
});

test("still air requires the matching GLB, clips and panel count", () => {
  const data = new ArrayBuffer(36+6*5), digest = new Uint8Array(32).fill(14);
  new Uint8Array(data).set([67,65,76,49,...digest]);
  const clips = [{name:"Idle",duration:1/24},{name:"Cast",duration:2/24}];
  new Int16Array(data,36)[6] = -127;
  const map = decodeCalm(data,digest,clips,1);
  assert.equal(map.get("Idle").length,6);
  assert.equal(map.get("Cast")[0],-127);
  assert.throws(()=>decodeCalm(data,new Uint8Array(32),clips,1));
  assert.throws(()=>decodeCalm(data,digest,clips,2));
  assert.throws(()=>decodeCalm(data,digest,clips.slice(1),1));
  assert.throws(()=>decodeCalm(data.slice(0,-1),digest,clips,1));
});
