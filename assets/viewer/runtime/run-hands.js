import { MathUtils, Quaternion, Vector3 } from "three";

// Only bind rigs whose palm axes, digit chains and hand occupancy have been
// reviewed. A cast or carry always takes priority over the locomotion layer.
const digits = {
  Index: [71,86,48], Middle: [69,88,47], Ring: [66,90,49], Little: [61,89,51],
  Thumb: [[19,-12,7],[24,-4,-7],[24,-2,0]]
};
// The open hand splays the fingers. Bring them together as they close.
const converge = {Index:-17, Middle:0, Ring:15, Little:33};
function curlTargets(bone, sign) {
  const joints = [];
  for (const [name, angles] of Object.entries(digits)) {
    let parent = bone("Hand");
    for (const [i, degrees] of angles.entries()) {
      const node = bone(name+(i+1));
      if (!node || node.parent !== parent) return null;
      const [x,y,z] = name==="Thumb" ? degrees : [0,0,-degrees];
      const axis = new Vector3(x,sign*y,sign*z);
      const angle = MathUtils.degToRad(axis.length());
      const closed = new Quaternion().setFromAxisAngle(axis.normalize(),angle);
      if (i===0 && converge[name]) {
        closed.premultiply(new Quaternion().setFromAxisAngle(new Vector3(0,1,0),MathUtils.degToRad(sign*converge[name])));
      }
      joints.push({node, saved:new Quaternion(), closed,
        thumb:name==="Thumb", base:name==="Thumb" && i===0});
      parent = node;
    }
  }
  return joints;
}

const open = new Quaternion(), zAxis = new Vector3(0,0,1);
function bindHand(root, chest, side, gauntlet) {
  const sign = side==="L" ? 1 : -1;
  const bone = name => root.getObjectByName(name+"_"+side);
  const wrist = bone("Hand"), forearm = bone("Forearm");
  if (!wrist || !forearm || wrist.parent !== forearm || !wrist.position.lengthSq()) return null;
  const joints = gauntlet ? [] : curlTargets(bone,sign);
  if (!joints || (gauntlet && !bone("Grip"))) return null;
  const axis = wrist.position.clone().normalize();
  const inward = new Vector3(-sign,0,0);
  const palm = gauntlet ? inward.clone().projectOnPlane(bone("Grip").position.clone().normalize())
    : bone("Middle1").position.clone().cross(bone("Index1").position.clone().sub(bone("Little1").position)).multiplyScalar(sign);
  if (!palm.lengthSq()) return null;
  palm.normalize();
  const a = new Vector3(), b = new Vector3(), cross = new Vector3();
  const saved = new Quaternion(), q = new Quaternion(), turn = new Quaternion();
  let applied = false;
  return {
    free(view) {
      if (view.busyHands?.[side]) return false;
      return !gauntlet || view.gear?.[side==="L" ? "shield" : "weapon"]==="none";
    },
    restore() {
      if (!applied) return;
      wrist.quaternion.copy(saved);
      for (const j of joints) j.node.quaternion.copy(j.saved);
      applied = false;
    },
    apply(weight, style) {
      saved.copy(wrist.quaternion);
      applied = true;
      // Roll around the actual forearm without bending the wrist or moving its pivot.
      a.copy(palm).applyQuaternion(saved);
      b.copy(inward).applyQuaternion(chest.getWorldQuaternion(q)).applyQuaternion(forearm.getWorldQuaternion(q).invert());
      const angle = Math.atan2(axis.dot(cross.crossVectors(a,b)), a.dot(b)-axis.dot(a)*axis.dot(b));
      wrist.quaternion.premultiply(turn.setFromAxisAngle(axis,angle*weight));
      for (const j of joints) {
        const rotation = j.node.quaternion;
        j.saved.copy(rotation);
        if (style==="open") rotation.slerp(open,weight);
        else if (style!=="relaxed") {
          // Keep the thumb clear while the other four fingers curl underneath.
          const t = j.thumb ? MathUtils.clamp((weight-.68)/.32,0,1) : Math.min(1,weight/.87);
          rotation.slerp(j.closed,t);
          if (j.base) rotation.premultiply(turn.setFromAxisAngle(zAxis,-sign*.49*Math.sin(Math.PI*weight)));
        }
      }
    }
  };
}

export function runHands(root, modelId) {
  const gauntlet = modelId==="warden";
  if (!gauntlet && modelId!=="shadowmancer") return null;
  const chest = root.getObjectByName("Chest");
  if (!chest) return null;
  const hands = ["L","R"].map(side=>bindHand(root,chest,side,gauntlet)).filter(Boolean);
  if (!hands.length) return null;
  return {
    articulated:!gauntlet,
    available(view) { return hands.some(hand=>hand.free(view)); },
    restore() { for (const hand of hands) hand.restore(); },
    apply(view,weight) {
      if (view.runHands===false || !(weight>0)) return;
      for (const hand of hands) if (hand.free(view)) hand.apply(weight,view.runStyle);
    }
  };
}
