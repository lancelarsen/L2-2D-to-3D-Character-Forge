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
