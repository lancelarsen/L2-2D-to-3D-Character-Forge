// Capture actual animated gallery assets locally. Never publish review artifacts.
const fs = require("node:fs"), path = require("node:path"), assert = require("node:assert/strict");
const {createRequire} = require("node:module");
const {createHash} = require("node:crypto");
const [root, out, ...args] = process.argv.slice(2);
const ids = args.filter(arg=>arg!=="--fit");
const digest = bytes => createHash("sha256").update(bytes).digest("hex");
function stepPhases(m,name) {
  const beats=m.contacts?.[name] ?? [0,m.locomotion?.[name]?.contact ?? .5,1];
  assert(beats.length>=3 && beats[0]===0 && beats.at(-1)===1 &&
    beats.every((t,i)=>Number.isFinite(t) && (!i || t>beats[i-1])));
  return beats.slice(1).flatMap((end,i)=>[0,.25,.5,.75].map(f=>beats[i]+f*(end-beats[i])));
}
function plan(m,{fit=false}={}) {
  const frames = [];
  function add(group, yaw, pitch=0, zoom=1, x=0, y=0, name="Spin", phase=0, gear=null, wind=1) {
    const frame = {group,yaw,pitch,zoom,x,y,name,phase,gear,wind};
    // Action rigs use a separate still-air track instead of the numeric wind control.
    if(m.actions?.length) frame.breeze = wind===0 && m.calm ? "still" : "clip";
    frames.push(frame);
  }
  for(let i=0;i<24;i++) add("turn",90-i*15);
  for(const pitch of [-35,35]) for(let i=0;i<4;i++) add("tilt",90-i*90,pitch);
  for(const mode of ["neutral","clay"]) for(let i=0;i<4;i++) add(mode,90-i*90);
  for(const yaw of [90,0,180,270]) {
    for(const y of [1.28,.65,0,-.65,-1.28]) add("detail",yaw,0,4,0,y);
  }
  const bare=m.gear?.disarmed?.length ? Object.fromEntries(m.gear.disarmed.map(id=>[id,'none'])) : null;
  for(const x of [-.48,.48]) for(const y of [.5,0]){
    add("hands",90,0,4,x,y);
    add("handClay",90,0,4,x,y,"Spin",0,bare);
  }
  // Cupped or casting hands can both sit between the two outer crops.
  for(const height of [.52,1.34]) for(const pitch of [-18,18]){
    // Offset the crop for a gesture held in front of the chest as the camera tilts.
    const y=height-.24*Math.sign(pitch);
    add("hands",90,pitch,6,0,y);
    add("handClay",90,pitch,6,0,y,"Spin",0,bare);
  }
  if(bare) for(let i=0;i<4;i++) add("disarmed",90-i*90,0,1,0,0,"Spin",0,bare);
  for(const name of ["Walk","Run","LimpLeft","LimpRight","Jump"]) {
    const gait=m.locomotion?.[name];
    if(!gait && !(name==="Jump" ? m.jump : Object.hasOwn(m.strides ?? {},name))) continue;
    for(const yaw of [0,120]) for(let i=0;i<=8;i++) add(name,yaw,0,1,0,0,name,i/8);
    // Match the front and both profiles so a knee pushing cloth forward is visible.
    if(name==="Walk" || name==="Run"){
      for(const phase of stepPhases(m,name)){
        add("hem"+name,90,0,gait ? 2.25 : 3,0,gait ? -.29 : -.42,name,phase,null,0);
        const lead = gait ? .26 : .12;
        add("knees"+name,0,0,2,-lead,-.3,name,phase,null,0);
        add("knees"+name,180,0,2,lead,-.3,name,phase,null,0);
        if(name==="Walk"){
          add("waist",90,0,4,0,.12,name,phase);
          add("boots",0,0,3,0,-.98,name,phase);
          add("drape",180,0,2,0,-.38,name,phase);
        }
      }
    }
    if(bare) for(const phase of [.25,.75]) add(name,45,0,1,0,0,name,phase,bare);
  }
  if(fit){
    // Append paired rows without renumbering the standard inspection views.
    const clips = new Map([["Spin",[0]]]);
    for(const {clip,pose} of m.actions ?? []){
      if(clip) clips.set(clip,[...new Set([0,.25,.5,.75,pose ?? 0])].sort((a,b)=>a-b));
    }
    for(const name of Object.keys({...m.strides,...m.locomotion})){
      if(name!=="Jump") clips.set(name,stepPhases(m,name));
    }
    if(m.jump || m.locomotion?.Jump) clips.set("Jump",[0,.2,1/3,5/12,.5,7/12,2/3,.8,1]);
    let index=0;
    for(const [name,phases] of clips){
      // Use numeric sheet IDs. Clip names can contain path separators.
      const id=String(index++).padStart(2,"0"), leap=name==="Jump";
      const moving=!!m.locomotion?.[name];
      for(const phase of phases) for(const yaw of [90,0,180,270]){
        const side=yaw===0 ? -1 : yaw===180 ? 1 : 0;
        // Follow the action rig's travel during the middle third of the standard jump.
        const t=leap && moving ? Math.max(0,Math.min(1,phase*3-1)) : .5;
        const x=side*((moving ? .15 : 0)+.65*(t-.5));
        const rise=leap && moving ? .26*(4*t*(1-t)-.5) : 0;
        const zoom=leap ? (moving ? 2.15 : 1.5) : 1.9;
        add("sleeves-"+id,yaw,0,zoom,x,rise+.21,name,phase,null,0);
        add("pants-"+id,yaw,0,zoom,x,rise-.21,name,phase,null,0);
      }
    }
  }
  return frames;
}
async function capture(){
  assert(ids.length,"Pass a gallery dist path, fresh output directory and model IDs");
  const req=createRequire(path.resolve(__dirname,"../assets/viewer/runtime/package.json"));
  const {chromium}=req(process.env.PLAYWRIGHT_PATH || "playwright");
  const bundle=req("esbuild").buildSync({stdin:{resolveDir:path.resolve(__dirname,"../assets/viewer/runtime"),
    contents:`
      import {Scene,MeshStandardMaterial} from "three";
      import {create} from "./stage.js";
      const clay=new MeshStandardMaterial({color:0xaaaaaa,roughness:.9});
      Scene.prototype.onBeforeRender=function(renderer,scene,camera){
        if(!camera.isOrthographicCamera || !window.mode) return;
        if(window.mode==="clay") this.overrideMaterial=clay;
        this.resetLights=this.children.filter(c=>c.isLight).map(light=>{
          const color=light.color.clone();
          light.color.set(0xffffff);
          return ()=>light.color.copy(color);
        });
      };
      Scene.prototype.onAfterRender=function(){
        if(this.resetLights){
          this.overrideMaterial=null;
          this.resetLights.forEach(reset=>reset());
          delete this.resetLights;
        }
      };
      window.create=create;
    `},bundle:true,write:false}).outputFiles[0].text;
  const models=JSON.parse(fs.readFileSync(path.join(root,"catalog.json"))).models;
  const browser=await chromium.launch({channel:process.env.CHROME_CHANNEL || undefined});
  try {
    for(const id of ids){
      assert(/^[\w-]+$/.test(id));
      const model=models.find(m=>m.id===id);
      assert(model?.motion,"Use the static inspection workflow for unrigged assets");
      const dir=path.join(out,id);
      fs.mkdirSync(out,{recursive:true});
      fs.mkdirSync(dir);
      const p=await browser.newPage();
      const errors=[],files={};
      p.on("pageerror",e=>errors.push(e.message));
      p.on("console",m=>{if(/unavailable|ERROR:/.test(m.text())) errors.push(m.text())});
      await p.route("**/*",async route=>{
        const url=new URL(route.request().url());
        if(url.origin!=="https://review.invalid") return route.abort();
        if(url.pathname==="/") return route.fulfill({contentType:"text/html",body:'<canvas width="640" height="640"></canvas>'});
        const file=path.resolve(root,"."+decodeURIComponent(url.pathname));
        if(!file.startsWith(path.resolve(root)+path.sep)||!fs.existsSync(file)) return route.abort();
        const body=fs.readFileSync(file);
        files[url.pathname]=digest(body);
        await route.fulfill({body});
      });
      await p.goto("https://review.invalid/");
      await p.addScriptTag({content:bundle});
      await p.evaluate(async motion=>{
        window.stage=await window.create(document.querySelector("canvas"),motion,new AbortController().signal);
        if(motion.jump&&!stage.canJump) throw Error("Jump unavailable");
      },model.motion);
      const frames=plan(model.motion,{fit:args.includes("--fit")});
      for(const [i,f] of frames.entries()){
        const data=await p.evaluate(f=>{
          window.mode=f.group==="handClay"?"clay":["neutral","clay"].includes(f.group)?f.group:null;
          if(window.last!==f.name) stage.select(f.name,0,false);
          window.last=f.name;
          stage.draw({...f,height:.4,length:1,stride:1,speed:1,playing:false},0);
          return document.querySelector("canvas").toDataURL();
        },f);
        const bytes=Buffer.from(data.split(",")[1],"base64");
        f.file=String(i).padStart(3,"0")+".png";
        f.sha=digest(bytes);
        fs.writeFileSync(path.join(dir,f.file),bytes);
      }
      assert.deepEqual(errors,[]);
      for(const group of new Set(frames.map(f=>f.group))){
        const rows=frames.filter(f=>f.group===group);
        assert(new Set(rows.map(f=>f.sha)).size>=4,group+" stalled");
      }
      for(const group of ["neutral","clay"]) assert.notEqual(frames.find(f=>f.group===group).sha,frames[0].sha);
      fs.writeFileSync(path.join(dir,"frames.json"),JSON.stringify({files,frames},null,2));
      console.log(id,frames.length,"captures awaiting review");
      await p.close();
    }
  } finally {await browser.close()}
}
if(require.main===module) capture().catch(e=>{console.error(e);process.exitCode=1});
module.exports=plan;
