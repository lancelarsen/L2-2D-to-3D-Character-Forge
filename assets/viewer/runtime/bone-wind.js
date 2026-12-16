import { sampleWind } from "./wind.js";

// WNB1 samples absolute local joint translations. Write them after the
// animation mixer so repeated paused frames can never accumulate offsets.
export function readBoneWind(bytes, digest, actions) {
  const data = new DataView(bytes);
  const check = ok => { if (!ok) throw Error("Incompatible joint wind track"); };
  check(data.getUint32(0) === 0x574e4231);
  const hash = Array.from(new Uint8Array(bytes,4,32), b=>b.toString(16).padStart(2,"0")).join("");
  check(hash === digest);
  const size = data.getUint32(36,true);
  const meta = JSON.parse(new TextDecoder().decode(new Uint8Array(bytes,40,size)));
  const {bones,maxWind,scale} = meta;
  check(Array.isArray(bones) && bones.length > 0 && new Set(bones).size === bones.length);
  check(bones.every(n => Number.isSafeInteger(n) && n >= 0));
  check(Number.isInteger(maxWind) && maxWind > 0 && scale > 0 && Number.isFinite(scale));
  const clips = new Map(), stride = bones.length*3;
  let offset = 40 + size;
  for (const [name,frames] of Object.entries(meta.clips)) {
    check(Number.isInteger(frames) && frames > 1);
    const positions = new Int16Array(bytes,offset,stride*frames*(maxWind+1));
    offset += positions.byteLength;
    clips.set(name,{frames,positions});
  }
  check(offset === bytes.byteLength && actions.every(a => clips.has(a.name)));
  return {bones,maxWind,scale,stride,clips};
}

export function attachBoneWind(root, track, actions) {
  let joints;
  root.traverse(o => { if (o.isSkinnedMesh) joints ??= o.skeleton.bones; });
  const driven = track.bones.map(id=>joints[id]);
  if (driven.some(j=>!j)) throw Error("Wind joint missing");
  const cage = new Float32Array(track.stride);
  return (speed,sources=actions) => {
    sampleWind(track,sources,speed,cage);
    for (let i=0; i<driven.length; i++) driven[i].position.fromArray(cage,i*3);
  };
}
