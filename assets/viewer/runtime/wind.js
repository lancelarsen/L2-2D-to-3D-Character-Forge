import { BufferAttribute, BufferGeometry, DoubleSide, DynamicDrawUsage, Mesh, Vector3 } from "three";

// A wind track is an optional, model-specific cache of simulated cloth cages.
// Frames are uniform over a stride. Wind samples are spaced at 1 m/s.
// WND1: magic, GLB SHA-256, padded JSON length, JSON, material coordinates,
// per-primitive vertex bindings, then signed 16-bit positions by clip and wind.
export function readWind(bytes, digest, actions) {
  const data = new DataView(bytes);
  const check = ok => { if (!ok) throw Error("Incompatible wind track"); };
  check(data.getUint32(0) === 0x574e4431);
  const id = Array.from(new Uint8Array(bytes,4,32), x => x.toString(16).padStart(2,"0")).join("");
  check(id === digest);
  const size = data.getUint32(36,true);
  const meta = JSON.parse(new TextDecoder().decode(new Uint8Array(bytes,40,size)));
  const {rows,cols,points,meshes,scale,maxWind} = meta;
  check([rows,cols,points,maxWind].every(n => Number.isSafeInteger(n) && n >= 1));
  check(rows >= 2 && cols >= 2 && scale > 0 && Number.isFinite(scale));
  let offset = 40 + size;
  const uv = new Float32Array(bytes,offset,points*2);
  check(uv.every((x,i) => x >= 0 && x <= (i % 2 ? rows : cols) - 1));
  offset += uv.byteLength;
  const bindings = meshes.map(([count,n]) => {
    check(Number.isInteger(n) && n >= 0 && n <= count);
    const records = new DataView(bytes,offset,n*12);
    offset += records.byteLength;
    return {count,n,records};
  });
  const clips = new Map(), stride = rows*cols*3;
  for (const [name,frames] of Object.entries(meta.clips)) {
    check(Number.isInteger(frames) && frames > 1);
    const positions = new Int16Array(bytes,offset,stride*frames*(maxWind+1));
    offset += positions.byteLength;
    clips.set(name,{frames,positions});
  }
  check(offset === bytes.byteLength && actions.every(a => clips.has(a.name)));
  return {rows,cols,uv,bindings,scale,maxWind,clips,stride};
}

// Project the most rearward and lateral points across every clip. This keeps
// the fit stable between steps, including while blending two different gaits.
export function windReach(track, unit) {
  const extent = Array.from({length:track.maxWind+1}, () => ({side:0,back:0}));
  for (const {positions,frames} of track.clips.values()) {
    const count = frames*track.stride;
    extent.forEach((e,i) => {
      for (let j=i*count; j<(i+1)*count; j+=3) {
        e.side = Math.max(e.side, Math.abs(positions[j]));
        e.back = Math.max(e.back, -positions[j+2]);
      }
    });
  }
  return (value, yaw) => {
    const projected = ({side,back}) => Math.abs(Math.cos(yaw))*back + Math.abs(Math.sin(yaw))*side;
    const first = Math.floor(value), t = value-first;
    const width = projected(extent[first])*(1-t) + projected(extent[Math.ceil(value)])*t;
    return width*track.scale*unit + .006;
  };
}

// Use the same action times and weights as the skeleton, even during a
// transition. Sampling is stateless so scrubbing backwards and pausing work.
export function sampleWind(track, actions, wind, cage) {
  cage.fill(0);
  const value = Math.min(track.maxWind,Math.max(0,wind));
  const lo = Math.floor(value), hi = Math.ceil(value), blend = value - lo;
  for (const {action,name,duration} of actions) {
    const weight = action.getEffectiveWeight() * track.scale;
    if (!weight) continue;
    const {frames,positions} = track.clips.get(name);
    const time = action.time / duration * frames;
    const first = Math.floor(time) % frames, next = (first+1) % frames;
    const alpha = time - Math.floor(time);
    const a = (lo*frames+first)*cage.length, b = (lo*frames+next)*cage.length;
    const step = (hi-lo)*frames*cage.length;
    const w0 = weight*(1-blend), w1 = weight*blend;
    for (let i=0; i<cage.length; i++) {
      const x = positions[a+i]*w0 + positions[a+i+step]*w1;
      const y = positions[b+i]*w0 + positions[b+i+step]*w1;
      cage[i] += x + (y-x)*alpha;
    }
  }
}

// Interpolate the cage with Catmull-Rom splines. Differentiate along the two
// cloth axes to keep embroidery, trim and lining attached as the fabric folds.
function basis(x,limit) {
  const i = Math.floor(x), t = x-i, t2 = t*t, t3 = t2*t;
  return {
    ids:[i-1,i,i+1,i+2].map(j => Math.max(0,Math.min(limit-1,j))),
    w:[-.5*t+t2-.5*t3, 1-2.5*t2+1.5*t3, .5*t+2*t2-1.5*t3, -.5*t2+.5*t3],
    d:[-.5+2*t-1.5*t2, -5*t+4.5*t2, .5+4*t-4.5*t2, -t+1.5*t2]
  };
}

function clothFrames({rows,cols,uv}) {
  const n = uv.length/2, frames = new Float32Array(n*12);
  const ids = new Uint32Array(n*16), weights = new Float32Array(n*48);
  for (let i=0; i<n; i++) {
    const u = basis(uv[2*i],cols), v = basis(uv[2*i+1],rows);
    for (let j=0; j<16; j++) {
      const x=j%4, y=j>>2, k=i*16+j;
      ids[k]=3*(v.ids[y]*cols+u.ids[x]);
      weights[k*3]=u.w[x]*v.w[y];
      weights[k*3+1]=u.d[x]*v.w[y];
      weights[k*3+2]=u.w[x]*v.d[y];
    }
  }
  const p=new Vector3(), q=new Vector3(), u=new Vector3(), v=new Vector3(), normal=new Vector3();
  return cage => {
    for (let i=0; i<n; i++) {
      p.set(0,0,0); u.set(0,0,0); v.set(0,0,0);
      for (let k=i*16; k<(i+1)*16; k++) {
        q.fromArray(cage,ids[k]);
        p.addScaledVector(q,weights[3*k]);
        u.addScaledVector(q,weights[3*k+1]);
        v.addScaledVector(q,weights[3*k+2]);
      }
      u.normalize();
      normal.crossVectors(u,v).normalize();
      v.crossVectors(normal,u);
      p.toArray(frames,i*12);
      u.toArray(frames,i*12+3);
      v.toArray(frames,i*12+6);
      normal.toArray(frames,i*12+9);
    }
    return frames;
  };
}

function splitMesh(mesh,binding,track) {
  const {count,n,records} = binding, src = mesh.geometry;
  if (count !== src.attributes.position.count || !src.index) throw Error("Wind mesh mismatch");
  if (!n) return null;
  const remap = new Int32Array(count).fill(-1), ids = new Uint32Array(n);
  const slots = new Uint32Array(n), offsets = new Float32Array(3*n);
  for (let i=0; i<n; i++) {
    const index = records.getUint32(i*12,true), slot = records.getUint16(i*12+4,true);
    if (index >= count || remap[index] !== -1 || slot >= track.uv.length/2) throw Error("Wind binding mismatch");
    remap[index]=i;
    ids[i]=index;
    slots[i]=slot*12;
    for (let j=0;j<3;j++) offsets[3*i+j]=records.getInt16(i*12+6+2*j,true)*track.scale;
  }
  const body=[], faces=[], index=src.index.array;
  for (let i=0; i<index.length; i+=3) {
    const a=index[i], b=index[i+1], c=index[i+2];
    if (remap[a]<0 && remap[b]<0 && remap[c]<0) body.push(a,b,c);
    else if (remap[a]>=0 && remap[b]>=0 && remap[c]>=0) faces.push(remap[a],remap[b],remap[c]);
    else throw Error("Wind mesh crosses a rigid triangle");
  }
  const geo=new BufferGeometry();
  geo.setIndex(faces);
  const pos=new BufferAttribute(new Float32Array(3*n),3).setUsage(DynamicDrawUsage);
  geo.setAttribute("position",pos);
  for (const key of ["uv","color"]) {
    const from=src.attributes[key];
    if (!from) continue;
    const to=new BufferAttribute(new from.array.constructor(n*from.itemSize),from.itemSize,from.normalized);
    ids.forEach((id,i)=>to.copyAt(i,from,id));
    geo.setAttribute(key,to);
  }
  const cloth=new Mesh(geo,mesh.material.clone());
  cloth.material.side=DoubleSide;
  cloth.castShadow=cloth.receiveShadow=false;
  cloth.frustumCulled=false;
  // Keep the fitted garment for the standing pose. Hide its simulated
  // copy with the source, including shadows, even while changing gait.
  const original = src.index;
  let rigid;
  return {
    attach(root) { src.setIndex(body); rigid = src.index; root.add(cloth); },
    rest() { src.setIndex(original); cloth.visible = false; },
    update(frames) {
      src.setIndex(rigid);
      cloth.visible = mesh.visible;
      if (!cloth.visible) return;
      for (let i=0; i<n; i++) {
        const k=slots[i], x=offsets[3*i], y=offsets[3*i+1], z=offsets[3*i+2];
        for (let j=0;j<3;j++) pos.array[3*i+j]=frames[k+j]+x*frames[k+j+3]+y*frames[k+j+6]+z*frames[k+j+9];
      }
      pos.needsUpdate=true;
      geo.computeVertexNormals();
    }
  };
}

export function attachWind(root, track, actions) {
  const meshes=[];
  root.traverse(o=>{if(o.isSkinnedMesh) meshes.push(o);});
  if (meshes.length !== track.bindings.length) throw Error("Wind primitive count mismatch");
  // Don't touch the original mesh until the complete cache has been validated.
  const surfaces=meshes.map((mesh,i)=>splitMesh(mesh,track.bindings[i],track)).filter(Boolean);
  const cage=new Float32Array(track.stride), framesFor=clothFrames(track);
  for (const surface of surfaces) surface.attach(root);
  const animate = (wind, sources=actions, strideClearance=0) => {
    sampleWind(track,sources,wind,cage);
    // The Warden's live cape replaces the skinned hem. Ease its lower
    // rows back on a longer run, leaving the shoulder anchors unchanged.
    if (strideClearance && root.getObjectByName("Hem")) {
      for (let row=1; row<track.rows; row++) {
        const t = row/(track.rows-1);
        for (let col=0; col<track.cols; col++)
          cage[3*(row*track.cols+col)+2] -= .006*strideClearance*t*t;
      }
    }
    const frames=framesFor(cage);
    for (const surface of surfaces) surface.update(frames);
  };
  animate.rest = () => { for (const surface of surfaces) surface.rest(); };
  return animate;
}
