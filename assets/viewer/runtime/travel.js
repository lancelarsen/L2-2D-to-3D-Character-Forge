// The stationary and moving clips use the same metre-scale, +Z-facing rig.
import { Group, Quaternion, Vector3 } from "three";

const clamp = x => Math.min(1,Math.max(0,x));
const smooth = x => x*x*(3-2*x);

export function remapStep(from,to,p) {
  // Keep the same support leg while changing the affected side or intensity.
  if (!from?.stride || !to?.stride) return p;
  return p < from.contact ? p*to.contact/from.contact :
    to.contact+(p-from.contact)*(1-to.contact)/(1-from.contact);
}

export function jumpPhase(p,dt,height) {
  if (!dt) return p;
  const air = Math.sqrt(8*height/9.81);
  const elapsed = p<1/3 ? p*1.5 : p<2/3 ? .5+(3*p-1)*air : .5+air+(p-2/3)*1.5;
  const t = elapsed+dt;
  if (t>=1+air-1e-10) return 1;
  return clamp(t<.5 ? t/1.5 : t<.5+air ? (1+(t-.5)/air)/3 : 2/3+(t-.5-air)/1.5);
}

function adjustStep(spec,p,left,scale) {
  const u = (1+p-(left ? spec.contact : 0))%1;
  const support = left ? spec.left : spec.right;
  const recovery = clamp((u-support)/(1-support));
  return (scale-1)*spec.stride*(support*.5-u+smooth(recovery));
}

const position = bone => bone.getWorldPosition(new Vector3());
const worldRotation = bone => bone.getWorldQuaternion(new Quaternion());
function turn(bone,origin,tip,goal) {
  const a = tip.clone().sub(origin).normalize();
  const b = goal.clone().sub(origin).normalize();
  const rotation = new Quaternion().setFromUnitVectors(a,b).multiply(worldRotation(bone));
  bone.quaternion.copy(worldRotation(bone.parent).invert().multiply(rotation));
}

// Only change local rotations. If a longer step needs more reach, lower the shared
// pelvis before solving either knee. Keep toe roll and ankle orientation in world space.
export function strideAdjuster(rig) {
  const root = rig.getObjectByName("Root");
  const legs = ["R","L"].map(side => {
    const bone = key => rig.getObjectByName(side+"_"+key);
    const thigh=bone("Thigh"), shin=bone("Shin"), foot=bone("Ankle");
    const a=shin.position.length(), b=foot.position.length();
    return {thigh,shin,foot,a,b};
  });
  const saved = legs.flatMap(l=>[l.thigh,l.shin,l.foot]).map(b=>[b,b.quaternion.clone()]);
  const origin=new Vector3();
  let changed=false;
  function restore() {
    if (!changed) return;
    root.position.copy(origin);
    for (const [b,q] of saved) b.quaternion.copy(q);
    changed=false;
  }
  function apply(spec,phase,scale) {
    if (!spec?.stride || scale===1) return;
    changed=true;
    origin.copy(root.position);
    for (const [b,q] of saved) q.copy(b.quaternion);
    let drop=0;
    legs.forEach((l,i)=>{
      const hip=position(l.thigh), target=position(l.foot);
      l.rotation=worldRotation(l.foot);
      target.z+=adjustStep(spec,phase,i===1,scale);
      l.target=target;
      const reach=l.a+l.b-.002;
      const h=Math.sqrt(Math.max(0,reach**2-(target.x-hip.x)**2-(target.z-hip.z)**2));
      drop=Math.max(drop,hip.y-target.y-h);
    });
    root.position.y-=drop;
    const deltas=[];
    for (const l of legs) {
      const {thigh,shin,foot,target,a,b}=l;
      const hip=position(thigh), old=position(shin);
      const axis=target.clone().sub(hip), d=axis.length();
      axis.normalize();
      const proj=(d*d+a*a-b*b)/(2*d);
      // Match the forward knee poles from the source gait, even at full reach.
      const pole=new Vector3(l===legs[0] ? -.095 : .095,0,1);
      pole.addScaledVector(axis,-pole.dot(axis)).normalize();
      const knee=hip.clone().addScaledVector(axis,proj)
        .addScaledVector(pole,Math.sqrt(Math.max(0,a*a-proj*proj)));
      turn(thigh,hip,old,knee);
      turn(shin,knee,position(foot),target);
      foot.quaternion.copy(worldRotation(shin).invert().multiply(l.rotation));
      deltas.push(knee.sub(old).applyQuaternion(worldRotation(thigh.parent).invert()));
    }
    return deltas;
  }
  return {restore,apply};
}

export function travelStage(scene,rig,tracks,studioFloor,nodes) {
  const studio=new Group();
  const unit=14;
  studio.scale.setScalar(unit);
  scene.add(studio);
  const floor=studioFloor(studio,rig);
  const legs=strideAdjuster(rig);
  const panels=nodes.map((node,i)=>({
    node, row:(i%40-i%5)/35, left:node.name.includes("Tabs") ? i%5/4 :
      node.name.includes("-1") ? 0 : 1, front:node.name.includes("Fore") ? 1 : -1,
    flap:node.name.includes("Peplum")
  }));
  let distance=0;
  return {
    tracks,
    restore() {
      rig.position.z=rig.position.y=0;
      legs.restore();
    },
    draw(name,view,phase,advance) {
      const spec=tracks[name];
      studio.visible=!!spec && view.gear?.outfit!=="only";
      if (!spec) return;
      const leap=name==="Jump";
      if (leap) {
        const t=clamp(phase*3-1);
        rig.position.y=(view.height-.3065625)*4*t*(1-t);
        rig.position.z=view.length*(t-.5);
      }
      const factor=name==="Walk" || name==="Run" ? view.stride : 1;
      const shifts=legs.apply(spec,phase,factor);
      if (shifts) for (const {node,row,left,front,flap} of panels) {
        if (!row || flap) continue;
        const z=shifts[0].z*(1-left)+shifts[1].z*left;
        const y=shifts[0].y*(1-left)+shifts[1].y*left;
        node.position.z+=z*row*Math.min(1,.35+Math.max(0,front*z)*6);
        node.position.y+=Math.max(0,y)*row*.84;
      }
      distance+=advance*spec.stride*factor;
      floor(distance/unit,leap ? view.length/unit : 0);
    }
  };
}
