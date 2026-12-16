import { AnimationClip, QuaternionKeyframeTrack, VectorKeyframeTrack } from "three";

// Height is the rise of the flight path above launch, in life-size metres.
// Only the airborne section is retimed. Bent knees, takeoff and recovery are
// part of the character performance, independent of the playback rate.
export function jumpFrame(phase, height, length, ground) {
  const air = Math.sqrt(8*height/9.81);
  const duration = 2*ground + air;
  const t = phase*duration;
  const f = Math.min(1, Math.max(0, (t-ground)/air));
  // Local clip keys have a symmetric takeoff and landing around the apex.
  const sample = t < ground ? t : t > ground+air ? t-air+32/60 : ground+f*32/60;
  return {duration, sample, rise:4*height*f*(1-f), travel:length*(f-.5)};
}

// JMP1 contains matched local bone poses and optional wind cages for a
// two-foot standing jump. Bind by the approved rig digest and joint order.
export function readJump(bytes, digest, root, mixer, wind) {
  const data = new DataView(bytes);
  const matches = Array.from(new Uint8Array(bytes,4,32), x=>x.toString(16).padStart(2,"0")).join("");
  const count = data.getUint32(36,true), joints = data.getUint32(40,true);
  const scale = data.getFloat32(44,true);
  let bones;
  root.traverse(o=>{if(o.isSkinnedMesh) bones ??= o.skeleton.bones;});
  if (data.getUint32(0)!==0x4a4d5031 || matches!==digest || count!==109 ||
      joints!==bones?.length || !(scale>0 && Number.isFinite(scale))) throw Error("Incompatible jump");
  const poses = new Float32Array(bytes,48,count*joints*7);
  if (!poses.every(Number.isFinite)) throw Error("Invalid jump pose");
  const times = Float32Array.from({length:count}, (_,i)=>i/60);
  const tracks = [];
  bones.forEach((bone,j)=>{
    const p = new Float32Array(count*3), q = new Float32Array(count*4);
    for (let i=0; i<count; i++) {
      const at = (i*joints+j)*7;
      p.set(poses.subarray(at,at+3),i*3);
      q.set(poses.subarray(at+3,at+7),i*4);
    }
    tracks.push(new VectorKeyframeTrack(bone.name+".position",times,p));
    tracks.push(new QuaternionKeyframeTrack(bone.name+".quaternion",times,q));
  });
  const frames = count-1, duration = frames/60;
  if (wind) {
    const positions = new Int16Array(bytes,48+poses.byteLength);
    if (positions.length !== frames*(wind.maxWind+1)*wind.stride) throw Error("Incompatible jump cloth");
    wind.clips.set("Jump",{frames,positions});
  }
  const action = mixer.clipAction(new AnimationClip("Jump",duration,tracks));
  action.paused = true;
  const sources = [{name:"Jump",duration,action}];
  const ground = 38/60;
  return {
    sources, scale,
    start() { action.reset().play(); action.paused=true; },
    stop() { action.stop(); },
    draw(view, dt) {
      const {height,length} = view;
      const {duration} = jumpFrame(0,height,length,ground);
      const phase = Math.min(1,view.phase+(view.playing ? dt*view.speed/duration : 0));
      const {sample,rise,travel} = jumpFrame(phase,height,length,ground);
      action.time = sample;
      mixer.update(0);
      root.position.set(0,rise*scale*root.scale.y,travel*scale*root.scale.z);
      return phase;
    }
  };
}
