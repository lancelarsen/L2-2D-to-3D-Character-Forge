const test = require("node:test");
const assert = require("node:assert/strict");
const plan = require("./sweep.cjs");
const closeups = (contacts, strides={Walk:1}) =>
  plan({contacts, strides}).filter(f=>["waist","boots","drape"].includes(f.group));

test("all three closeups follow every uneven step",()=>{
  const beats=[0,.13,.3,.5,.65,.8,1];
  const frames=closeups({Walk:beats});
  for(const group of ["waist","boots","drape"]){
    const phases=frames.filter(f=>f.group===group).map(f=>f.phase);
    assert.equal(phases.length,24);
    assert.deepEqual(phases.filter((_,i)=>i%4===0),beats.slice(0,-1));
    assert.ok(phases.every((p,i)=>p<1 && (!i||p>phases[i-1])));
  }
});
test("single stride fallback and missing walk",()=>{
  assert.equal(closeups().length,24);
  assert.equal(closeups(undefined,{}).length,0);
  assert.throws(()=>closeups({Walk:[0,.4,.4,1]}));
});

test("still-air front hem tracks each step independently of the profile",()=>{
  const frames=plan({strides:{Walk:1,Run:1},contacts:{Walk:[0,.4,1],Run:[0,.3,.5,.8,1]}});
  for(const [name,count] of [["Walk",8],["Run",16]]){
    const hem=frames.filter(f=>f.group==="hem"+name);
    assert.equal(hem.length,count);
    assert.ok(hem.every(f=>f.name===name && f.wind===0 && f.yaw===90 && f.zoom>1));
    assert.ok(frames.filter(f=>f.group===name).every(f=>f.wind===1));
  }
  assert.throws(()=>plan({strides:{Run:1},contacts:{Run:[0,1]}}));
});

test("both knee profiles match the front view at each Walk and Run sample",()=>{
  for(const motion of [
    {strides:{Walk:1,Run:1},contacts:{Walk:[0,.43,1],Run:[0,.27,.5,.77,1]}},
    {actions:[{clip:"Idle"}],calm:"still.bin",locomotion:{Walk:{contact:.43},Run:{contact:.47}}}
  ]){
    const frames=plan(motion);
    for(const name of ["Walk","Run"]){
      const front=frames.filter(f=>f.group==="hem"+name);
      const profiles=frames.filter(f=>f.group==="knees"+name);
      const phases=front.map(f=>f.phase);
      assert.equal(phases[4],motion.contacts?.[name][1] ?? motion.locomotion[name].contact);
      for(const yaw of [0,180]){
        assert.deepEqual(profiles.filter(f=>f.yaw===yaw).map(f=>f.phase),phases);
      }
      assert.ok(profiles.every(f=>f.name===name && f.wind===0 && f.zoom>1));
      if(motion.calm) assert.ok([...front,...profiles].every(f=>f.breeze==="still"));
    }
  }
  assert.ok(!plan({actions:[{clip:"Idle"}]}).some(f=>f.group.startsWith("knees")));
});

test("centered gestures have opposing clay and painted crops",()=>{
  for(const gear of [undefined,{disarmed:["staff"]}]){
    const frames=plan({strides:{},gear});
    const clay=frames.filter(f=>f.group==="handClay");
    assert.equal(clay.length,8);
    assert.deepEqual(new Set(clay.map(f=>f.pitch)),new Set([-18,0,18]));
    for(const f of clay){
      assert.deepEqual(f.gear,gear?{staff:"none"}:null);
      assert.ok(frames.some(g=>g.group==="hands" && !g.gear &&
        ["yaw","pitch","zoom","x","y"].every(k=>g[k]===f[k])));
    }
  }
});
