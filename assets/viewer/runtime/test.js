import assert from "node:assert/strict";
import { test } from "node:test";
import { readFileSync } from "node:fs";
import { Script } from "node:vm";
import { AnimationClip, AnimationMixer, NumberKeyframeTrack, Object3D } from "three";
import { Stride, transfer } from "./animation.js";
import { create } from "./stage.js";

const strides = { Walk:.07, Run:.11, LimpLeft:.05, LimpRight:.05 };
const near = (a, b) => assert.ok(Math.abs(a-b) < 1e-6, a + " vs " + b);
function character() {
  const obj = new Object3D();
  const clips = Object.keys(strides).map((name, i) => {
    const duration = i === 1 ? .75 : 1;
    return new AnimationClip(name, duration, [
      new NumberKeyframeTrack(".position[y]", [0,duration], [i,i+1])
    ]);
  });
  return {obj, cycle:new Stride(new AnimationMixer(obj), clips, strides)};
}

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
