import { MathUtils, Quaternion, Vector3 } from "three";

export function strideOffset(clip, phase, factor, left) {
  const walk = clip?.name === "Walk";
  if (!walk && clip?.name !== "Run") return 0;
  const cycles = (clip.marks.length - 1) / 2;
  const p = MathUtils.euclideanModulo(phase * cycles - (left ? .5 : 0), 1);
  const center = walk ? .30 : .18;
  return (factor - 1) * clip.length / cycles *
    (center - p + MathUtils.smoothstep(p, walk ? .64 : .38, .98));
}

const position = bone => bone.getWorldPosition(new Vector3());
const rotation = bone => bone.getWorldQuaternion(new Quaternion());

function setRotation(bone, world) {
  bone.quaternion.copy(rotation(bone.parent).invert().multiply(world));
}

function leg(root, suffix) {
  const thigh = root.getObjectByName("Thigh" + suffix);
  const shin = thigh?.getObjectByName("Shin" + suffix);
  const foot = shin?.getObjectByName("Foot" + suffix);
  if (!foot || foot.parent !== shin || shin.parent !== thigh) return;
  const knee = thigh.children.find(child => child.name === "Knee" + suffix);

  return (offset, saved, extra) => {
    if (!offset) return;
    const hip = position(thigh), joint = position(shin), ankle = position(foot);
    const upper = joint.sub(hip), lower = ankle.clone().sub(hip).sub(upper);
    const a = upper.length(), b = lower.length();
    const axis = ankle.sub(hip);
    if (!a || !b || !axis.lengthSq()) return;
    const forward = root.getWorldDirection(new Vector3());
    const up = new Vector3(0,1,0).applyQuaternion(rotation(root));
    const target = axis.clone().addScaledVector(forward, offset * root.getWorldScale(new Vector3()).x);

    // Leave a little bend at full reach. Blend into the socket drop over
    // a narrow band so the hip velocity stays continuous at the limit.
    const reach = a + b - (.001 + .014*extra) * Math.min(a,b);
    const height = -target.dot(up);
    const horizontalSq = target.lengthSq() - height * height;
    const excess = height - Math.sqrt(Math.max(0, reach * reach - horizontalSq));
    const band = (.005 + .03*extra) * reach;
    const drop = excess >= band ? excess : Math.max(0, excess + band) ** 2 / (4 * band);
    target.addScaledVector(up, drop);
    const distance = MathUtils.clamp(target.length(), Math.abs(a-b) + .001 * Math.min(a,b), reach);
    if (!target.lengthSq()) return;

    // Swing the authored bend plane with the hip-to-ankle direction.
    axis.normalize();
    target.normalize();
    const bend = upper.clone().projectOnPlane(axis);
    if (bend.lengthSq() < 1e-12 * a * a) bend.copy(forward).projectOnPlane(axis);
    if (!bend.lengthSq()) bend.copy(up).projectOnPlane(axis);
    bend.normalize().applyQuaternion(new Quaternion().setFromUnitVectors(axis, target));
    const along = (a*a - b*b + distance*distance) / (2*distance);
    const next = target.clone().multiplyScalar(along)
      .addScaledVector(bend, Math.sqrt(Math.max(0, a*a - along*along)));
    const thighDelta = new Quaternion().setFromUnitVectors(upper.normalize(), next.clone().normalize());
    const shinDelta = new Quaternion().setFromUnitVectors(lower.normalize(), target.multiplyScalar(distance).sub(next).normalize());

    for (const bone of [thigh, shin, foot, knee]) {
      if (bone) saved.push([bone, bone.position.clone(), bone.quaternion.clone()]);
    }
    const thighWorld = rotation(thigh), shinWorld = rotation(shin), footWorld = rotation(foot);
    const kneeWorld = knee && rotation(knee);
    thigh.position.copy(thigh.parent.worldToLocal(hip.addScaledVector(up, -drop)));
    setRotation(thigh, thighWorld.premultiply(thighDelta));
    setRotation(shin, shinWorld.premultiply(shinDelta));
    setRotation(foot, footWorld);
    if (knee) {
      knee.position.copy(shin.position);
      setRotation(knee, kneeWorld.premultiply(thighDelta.slerp(shinDelta, .5)));
    }
  };
}

export function strideRig(root) {
  const right = leg(root, "_R"), left = leg(root, "_L");
  // Wizard cloth follows a joint lattice. Release the front folds over
  // the advancing knee and give the trailing heel room beneath the coat.
  const cloth = [];
  root.traverse(bone => {
    const match = /^(Front|Stole|Lining|Cape|Robe)(\d+)$/.exec(bone.name);
    if (!match) return;
    const [,part,index] = match;
    const cols = {Front:9, Stole:1, Lining:4, Cape:9, Robe:14}[part];
    const row = Math.floor(Number(index)/cols);
    const fall = 1 - MathUtils.smoothstep(row, 2, part==="Cape" ? 6 : part==="Stole" ? 6 : 5);
    const rear = part==="Robe" ? MathUtils.smoothstep(Math.min(index%14,13-index%14),1,4) : 1;
    cloth.push([bone,part==="Front" || part==="Stole",fall*rear]);
  });
  const hem = root.getObjectByName("Hem");
  const saved = [];
  function restore() {
    for (const [bone, pos, quat] of saved) {
      bone.position.copy(pos);
      bone.quaternion.copy(quat);
    }
    saved.length = 0;
  }
  return {
    available: !!right && !!left,
    restore,
    apply(rightOffset, leftOffset, change=0, runWeight=0) {
      restore();
      const amount = Math.abs(change);
      const extension = Math.max(0,(change-1)*3/7);
      right?.(rightOffset, saved, extension);
      left?.(leftOffset, saved, extension);
      if (amount) {
        for (const [bone,front,fall] of cloth) {
          saved.push([bone,bone.position.clone(),bone.quaternion.clone()]);
          bone.position.z += fall * (front ? (change>0 ? .003 : .0016)*amount : -.0042*Math.max(0,change));
        }
        const extra = Math.max(0,(amount-1)*3/7);
        if (hem && extra) {
          for (const [name,x,z] of [["Tabard",0,.00075*(1-runWeight)],["Fold",0,change>0 ? .008:.003]]) {
            const bone = root.getObjectByName(name);
            if (!bone) continue;
            saved.push([bone,bone.position.clone(),bone.quaternion.clone()]);
            bone.position.add(new Vector3(x,0,z).multiplyScalar(extra).applyQuaternion(rotation(bone.parent).invert()));
          }
        }
        const clearance = change*runWeight + 2*extra*(1-runWeight);
        if (hem && change>0 && clearance) {
          saved.push([hem,hem.position.clone(),hem.quaternion.clone()]);
          const delta = new Vector3(0,0,-.006*clearance).applyQuaternion(rotation(hem.parent).invert());
          hem.position.add(delta);
        }
      }
    }
  };
}
