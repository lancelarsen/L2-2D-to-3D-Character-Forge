"use strict";
const $ = s => document.querySelector(s);
const art = $("#art"), display = $("#display"), range = $("#angle"), picker = $("#model");
const prompts = $("#prompts"), promptLink = $("#artPrompt");
const state = {models: [], current: null, view: "spin", page: 0, angle: 0};
let timer, messageTimer, pending = 0;
let motion, runtime;
const homePitch = 6;
const gaitNames = {spin:"Spin", walk:"Walk", run:"Run", limp:"Limp", jump:"Jump"};
const actionFor = (id=state.view) => state.current?.motion?.actions?.find(a=>a.id===id);
const clipLabel = id => actionFor(id)?.label ?? gaitNames[id];
const actionPitch = 11.5;
const speed = $("#speed"), stride = $("#stride"), intensity = $("#intensity");
const hasStride = () => state.view === "walk" || state.view === "run";
const wind = $("#wind");
const isSpin = () => state.view === "spin";
const standardAngles = new Map([["front",0],["profile",90],["side",90],["back",180],["rear",180]]);
const fixedView = () => !!motion && standardAngles.has(state.view.toLowerCase());
const captureOnly = new WeakSet();
const bound = (v, min, max) => Math.max(min, Math.min(max, Number(v) || 0));
function message(t, persist = false) {
  clearTimeout(messageTimer);
  $("#message").hidden = !t;
  $("#message").textContent = t;
  if (!persist) messageTimer = setTimeout(() => $("#message").hidden = true, 2600);
}
function icon(btn, name, label) {
  btn.title = label;
  btn.setAttribute("aria-label", label);
  btn.innerHTML = '<svg aria-hidden="true"><use href="#' + name + '"/></svg>';
}
function button(parent, label, action) {
  const el = document.createElement("button");
  el.textContent = label;
  el.onclick = action;
  parent.append(el);
  return el;
}

const wait = ms => new Promise(resolve => setTimeout(resolve, ms));
async function retry(operation) {
  for(let attempt=0;;attempt++) {
    try {return await operation(attempt);}
    catch(error) {
      if(attempt>=4) throw error;
      await wait(250*2**attempt);
    }
  }
}
function assetUrl(src,attempt) {
  return attempt && !window.gallery && !src.startsWith("blob:")
    ? src+(src.includes("?")?"&":"?")+"retry="+attempt : src;
}
function recoverImage(img) {
  let attempts=0;
  img.addEventListener("load",()=>attempts=0);
  img.addEventListener("error", async ()=>{
    const url=img.getAttribute("src");
    if(!url || window.gallery || attempts>=4) {message("Image unavailable. Reload to try again.");return;}
    const next=++attempts;
    await wait(250*2**(next-1));
    if (url===img.getAttribute("src")) img.src=assetUrl(url.split("&retry=")[0],next);
  });
}
function createPanel(root, prefix) {
  const area = root.querySelector(".viewport"), img = area.querySelector("img");
  const tools = root.querySelector(".tools"), isModel = root === display;
  const touches = new Map();
  const moving = () => isModel && !!motion;
  const canOrbit = () => moving() && !fixedView();
  const originalLabel = area.getAttribute("aria-label");
  let z = 1, x = 0, y = 0, last, pinch, panMode = false;
  const add = (sym, label, run) => {
    const b = button(tools, "", run);
    icon(b, sym, label);
    return b;
  };
  const minus = add("minus", "Zoom Out", () => zoom(z / 1.3));
  const reset = button(tools, "100%", () => fit());
  reset.className = "reset";
  reset.title = "Reset Zoom and Pan";
  reset.setAttribute("aria-label", reset.title);
  const plus = add("plus", "Zoom In", () => zoom(z * 1.3));
  const hand = add("hand", "Pan", () => { if (!moving()) stop(); panMode = !panMode; update(); });
  const full = add("expand", "Expand", () => expand());
  full.className = "expand";
  function expand() {
    const active = root.classList.toggle("full");
    for (const child of [$("header"), $("aside"), isModel ? art : display]) child.inert = active;
    icon(full, active ? "close" : "expand", active ? "Close Expanded View" : "Expand");
    full.focus({preventScroll: true});
    update();
  }
  function fit(sync = true) {
    z = 1; x = y = 0; panMode = false;
    if (moving()) {
      if (canOrbit()) { motion.yaw = actionFor() ? 90 : 0; motion.pitch = actionFor() ? actionPitch : homePitch; }
      if (sync && isSpin()) spinAngle(0);
    }
    update(sync);
  }
  function update(sync = true) {
    const w = area.clientWidth, h = area.clientHeight;
    if (!w || !h) return;
    const ratio = moving() ? .82 : img.naturalWidth / img.naturalHeight || w/h;
    // Keep part of the actual image inside the panel even for narrow objects.
    const limitX = Math.max(0, (1 + Math.min(1, ratio*h/w) * z)/2 - .15);
    const limitY = Math.max(0, (1 + Math.min(1, w/h/ratio) * z)/2 - .15);
    x = bound(x, -limitX, limitX); y = bound(y, -limitY, limitY);
    img.style.transform = "translate(" + x*100 + "%," + y*100 + "%) scale(" + z + ")";
    reset.textContent = Math.round(z*100) + "%";
    minus.disabled = z <= 1;
    plus.disabled = z >= 8;
    hand.hidden = !isModel || (!isSpin() && !canOrbit());
    area.classList.toggle("scrollable", !canOrbit() && z === 1 && !panMode && !root.classList.contains("full"));
    hand.setAttribute("aria-pressed", panMode);
    if (isModel) {
      const spin = isSpin();
      const touch = matchMedia("(pointer:coarse)").matches;
      $("#hint").textContent = touch ? (spin && !panMode && z === 1
        ? "Swipe to spin · Pinch to zoom" : "Pinch to zoom · Drag to pan") : spin && !panMode
        ? "Left-drag to rotate · Right-drag to pan · Scroll to zoom"
        : "Drag to pan · Scroll to zoom · Double-click to fit";
    }
    if (moving()) {
      Object.assign(motion, {zoom:z, x, y});
      requestDraw();
    }
    if (canOrbit()) {
      reset.title = "Reset Camera";
      area.setAttribute("aria-label", "Moving model. Drag or use arrow keys to orbit. Right-drag or Shift-drag to pan. Scroll to zoom.");
      $("#hint").textContent = matchMedia("(pointer:coarse)").matches
        ? (panMode ? "Drag to pan · Pinch to zoom" : "Drag to orbit · Two fingers to pan or zoom")
        : (panMode ? "Drag to pan · Scroll to zoom · Double-click to reset"
          : "Left-drag to orbit · Right-drag to pan · Scroll to zoom");
    } else {
      reset.title = "Reset Zoom and Pan";
      area.setAttribute("aria-label", originalLabel);
    }
    reset.setAttribute("aria-label", reset.title);
    if (sync) syncURL();
  }
  function zoom(value, a = 0, b = 0) {
    const next = bound(value, 1, 8);
    x = a - (a-x)*next/z;
    y = b - (b-y)*next/z;
    z = next;
    if (!moving() && z === 1) x = y = 0;
    update();
  }
  function point(e) {
    const rect = area.getBoundingClientRect();
    return {x: (e.clientX-rect.left)/rect.width-.5, y: (e.clientY-rect.top)/rect.height-.5};
  }
  function distance() {
    const [a,b] = touches.values();
    return Math.max(1, Math.hypot((a.x-b.x)*area.clientWidth, (a.y-b.y)*area.clientHeight));
  }
  area.onwheel = e => {
    if (z === 1 && e.deltaY > 0 && !root.classList.contains("full")) return;
    if (e.ctrlKey && !root.classList.contains("full") && e.deltaMode !== 0) return;
    e.preventDefault();
    const p = point(e);
    zoom(z*Math.exp(-bound(e.deltaY*(e.deltaMode ? 16 : 1),-240,240)*.0018), p.x,p.y);
  };
  area.ondblclick = () => fit();
  area.oncontextmenu = e => e.preventDefault();
  area.onpointerdown = e => {
    if (isModel && !moving()) stop();
    area.setPointerCapture(e.pointerId);
    const p = point(e);
    touches.set(e.pointerId,p);
    if (touches.size === 2) pinch = distance();
    const touchPan = e.pointerType === "touch" && z > 1;
    const pan = !isModel || (!canOrbit() && (!isSpin() || touchPan)) || panMode || e.shiftKey || e.button > 0;
    last = {...p, pan, angle: state.angle};
  };
  area.onpointermove = e => {
    if (!touches.has(e.pointerId)) return;
    const p = point(e);
    const previous = touches.get(e.pointerId);
    touches.set(e.pointerId,p);
    if (touches.size >= 2) {
      const [a,b] = touches.values(), d = distance();
      if (moving()) {
        x += (p.x-previous.x)/2;
        y += (p.y-previous.y)/2;
      }
      zoom(z*d/pinch,(a.x+b.x)/2,(a.y+b.y)/2);
      pinch = d;
    } else if (last.pan) {
      x += p.x-last.x; y += p.y-last.y;
      last = {...p,pan:true};
      update();
    } else {
      if (moving()) {
        orbit((last.x-p.x)*Math.min(440,area.clientWidth*.57),(p.y-last.y)*170);
        last = p;
        return;
      }
      const degrees = (p.x-last.x)*Math.max(400,area.clientWidth*.54);
      turn(((last.angle - Math.round(degrees/2)*2)%360+360)%360);
    }
  };
  area.onpointerup = area.onpointercancel = area.onlostpointercapture = e => {
    if (touches.delete(e.pointerId) && touches.size) last = {...touches.values().next().value,pan:true};
  };
  function orbit(dx, dy) {
    if (isSpin()) {
      if (motion.playing) setPlaying(false);
      spinAngle(((state.angle - dx) % 360 + 360) % 360);
    } else motion.yaw = ((motion.yaw + dx) % 360 + 360) % 360;
    motion.pitch = bound(motion.pitch + dy, -88, 88);
    requestDraw();
    syncURL();
  }
  area.onkeydown = e => {
    const delta = {ArrowLeft:[1,0],ArrowRight:[-1,0],ArrowUp:[0,1],ArrowDown:[0,-1]}[e.key];
    if (delta) {
      if (canOrbit() && !panMode && !e.shiftKey) orbit(-delta[0]*5, delta[1]*5);
      else if (isModel && isSpin() && delta[0] && z===1 && !panMode && !e.shiftKey) {
        stop(); turn((state.angle-delta[0]*2+360)%360);
      } else { x+=delta[0]*.06; y+=delta[1]*.06; update(); }
    } else if (e.key==="+" || e.key==="=") zoom(z*1.3);
    else if (e.key==="-") zoom(z/1.3);
    else if (e.key==="0") fit();
    else return;
    e.preventDefault();
  };
  new ResizeObserver(() => update(false)).observe(area);
  img.onload = () => update(false);
  recoverImage(img);
  return {img, fit, expand, update,
    store(q) {
      if (z !== 1 || x || y) q.set(prefix,[z,x,y].map(v=>Number(v.toFixed(4))).join(","));
    },
    restore(q) {
      const fields = (q.get(prefix)||"").split(",");
      z = bound(fields[0],1,8); x = bound(fields[1],-8,8); y = bound(fields[2],-8,8);
      panMode = false;
      update(false);
    }
  };
}
const artwork = createPanel(art, "art"), subject = createPanel(display, "zoom");

function urlState() {
  const q = new URLSearchParams({model:state.current.id,view:state.view});
  if (isSpin()) q.set("angle", Number(state.angle.toFixed(3)));
  if (state.gear) {
    for (const slot of state.current.motion.gear.slots) {
      if (state.gear[slot.id] !== slot.options[0].id) q.set("gear."+slot.id, state.gear[slot.id]);
    }
  }
  if (motion) {
    if (isSpin()) q.set("live","1");
    if (motion.stage?.hands) {
      if (!motion.runHands) q.set("runHands","0");
      if (motion.stage.hands.articulated && motion.runStyle!=="fist") q.set("runStyle",motion.runStyle);
    }
    const fields = fixedView() ? ["speed"] : isSpin() ? ["pitch","speed"] : ["yaw","pitch","speed","phase"];
    if (hasStride()) fields.push("stride");
    for (const key of fields) q.set(key, Number(motion[key].toFixed(4)));
    if (state.view === "jump") {
      q.set("height",motion.height);
      q.set("length",motion.length);
    }
    if (state.current.motion.actions) {
      if (motion.reverse) q.set("reverse","1");
      if (motion.hideFX) q.set("magic","0");
      if (motion.breeze !== "clip") q.set("air",motion.breeze);
      if (!state.page && (actionFor() || state.gear?.outfit==="linen")) q.set("sheet","0");
    }
    if (motion.wind != null) q.set("wind",motion.wind);
    if (state.view === "limp") {
      q.set("leg", motion.leg);
      if (motion.levels) q.set("intensity", motion.intensity);
    }
    if (!motion.playing) q.set("paused","1");
  }
  if (state.page) q.set("sheet",state.page);
  if (prompts.open) q.set("prompt","1");
  artwork.store(q); subject.store(q);
  return "#" + q;
}
let lastWrite = 0;
function syncURL() {
  if (!state.current || pending) return;
  // Browsers limit history calls during continuous dragging.
  pending = setTimeout(() => {
    pending = 0;
    lastWrite = performance.now();
    const hash = urlState();
    if (location.hash !== hash) {
      try {history.replaceState(null,"",hash);} catch { /* file origin may restrict state */ }
    }
  },Math.max(0,160-(performance.now()-lastWrite)));
}

const frames = new Map(), packs = new Map(), urls = new Map();
let ticket = 0;
function clearFrames() {
  frames.clear(); packs.clear();
  for(const url of urls.values()) URL.revokeObjectURL(url);
  urls.clear();
}
async function source(entry, model) {
  if (typeof entry === "string") return entry;
  if(urls.has(entry)) return urls.get(entry);
  const url = entry.pack;
  if(!packs.has(url)) {
    const request=retry(async attempt=>{
      const result=await fetch(assetUrl(url, attempt));
      if(!result.ok) throw Error("Unavailable spin group");
      const bytes=await result.arrayBuffer();
      const expected=url.split("?v=")[1];
      if(window.crypto?.subtle && expected){
        const hash=new Uint8Array(await crypto.subtle.digest("SHA-256",bytes));
        const hex=Array.from(hash.slice(0,8),v=>v.toString(16).padStart(2,"0")).join("");
        if(hex!==expected) throw Error("Incomplete spin group");
      }
      return new Blob([bytes]);
    });
    packs.set(url,request);
    request.catch(()=>{if(packs.get(url)===request) packs.delete(url);});
  }
  const group=await packs.get(url);
  if(model!==state.current) throw Error("Model changed");
  if(!urls.has(entry)) {
    const blob=group.slice(entry.offset,entry.offset+entry.length,"image/webp");
    urls.set(entry,URL.createObjectURL(blob));
  }
  return urls.get(entry);
}
function frame(i) {
  const model=state.current, list=model.spin, n = (i+list.length)%list.length;
  if (frames.has(n)) return frames.get(n);
  const image = new Image();
  image.decoding = "async";
  const loaded=source(list[n],model).then(src=>retry(async attempt=>{
    if(state.current!==model) throw Error("Model changed");
    image.src=assetUrl(src,attempt);
    await image.decode();
    return image;
  }));
  const entry={loaded,image,ready:false};
  loaded.then(()=>{entry.ready=true;},()=>{
    entry.failed=true;
    if(frames.get(n)===entry) frames.delete(n);
  });
  frames.set(n,entry);
  if (frames.size>28) frames.delete(frames.keys().next().value);
  return entry;
}
function turn(angle, sync=true) {
  const n = Math.round(angle/2);
  state.angle = n*2;
  range.value = state.angle;
  range.style.setProperty("--pct",state.angle/3.6+"%");
  $("#readout").textContent = state.angle+"°";
  const id = ++ticket, img = frame(n);
  const show = image => {
    if (id !== ticket || !isSpin()) return;
    subject.img.src=image.src;
    subject.img.alt=state.current.name+" at "+state.angle+" degrees";
    if (timer) for (let k=1;k<=10;k++) frame(n+k);
  };
  if (img.ready) show(img.image);
  else img.loaded.then(show).catch(() => {
    if (id===ticket) {stop(); message("Unable to load this angle. Try a different frame.");}
  });
  if (sync) syncURL();
}
// The static viewer has no rendering dependency. Load the same classic bundle
// from a sibling file or the inert text shipped in a standalone viewer.
function loadRuntime() {
  if (!runtime) runtime = new Promise((resolve, reject) => {
    const script = document.createElement("script");
    const embedded = $("#motionSource");
    const ready = () => window.ModelMotion ? resolve(window.ModelMotion) : reject(new Error("Movement unavailable"));
    script.onerror = reject;
    if (embedded) script.textContent = embedded.textContent;
    else { script.src = "motion.js"; script.onload = ready; }
    document.head.append(script);
    if (embedded) ready();
  }).catch(error => { runtime = null; throw error; });
  return runtime;
}

// All live views share the selected slot IDs. Detail captures show the original kit.
function setupGear(q) {
  const group = $("#equipment"), list = $("#gearSlots");
  const data = state.current.motion;
  const spec = data?.src && !captureOnly.has(state.current) && data.gear;
  list.replaceChildren();
  state.gear = null;
  group.hidden = !spec?.slots?.length;
  if (group.hidden) return;

  const selected = Object.create(null);
  for (const slot of spec.slots) {
    const label = document.createElement("label");
    label.textContent = slot.label;
    const box = document.createElement("span");
    box.className = "picker";
    const input = document.createElement("select");
    input.dataset.slot = slot.id;
    input.setAttribute("aria-label",slot.label);
    const saved = q.get("gear."+slot.id);
    for (const option of slot.options) input.add(new Option(option.label,option.id));
    selected[slot.id] = slot.options.some(o => o.id === saved) ? saved : slot.options[0].id;
    input.onchange = () => {
      if (slot.options.some(o => o.id === input.value)) applyGear({...state.gear, [slot.id]:input.value});
    };
    box.append(input, $(".picker svg").cloneNode(true));
    label.append(box);
    list.append(label);
  }
  state.gear = selected;
  $("#disarmed").hidden = !spec.disarmed?.length;
  showGear();
}

function kit(disarm) {
  const {slots,disarmed} = state.current.motion.gear;
  return Object.fromEntries(slots.map(slot => [slot.id,
    disarm && disarmed?.includes(slot.id) ? "none" : slot.options[0].id]));
}
function wearing(preset) {
  return Object.keys(preset).every(id => state.gear[id] === preset[id]);
}
function showGear() {
  if (!state.gear) return;
  const full = wearing(kit(false));
  $("#fullKit").setAttribute("aria-pressed",full);
  $("#disarmed").setAttribute("aria-pressed",wearing(kit(true)));
  for (const input of $("#gearSlots").querySelectorAll("select")) input.value = state.gear[input.dataset.slot];
  $("#gearNote").hidden = full || isSpin() || !!motion;
}
function applyGear(selected) {
  if (wearing(selected)) return;
  state.gear = selected;
  if (state.current.motion.actions) sheet(selected.outfit==="linen" ? 1 : actionFor()?.sheet ?? 0);
  if (motion) {
    motion.gear = selected;
    showRunHands();
    showActionControls();
    requestDraw();
    syncURL();
    showGear();
  } else movement("spin");
  if (display.getBoundingClientRect().bottom < 100) display.scrollIntoView({block:"start"});
}
$("#fullKit").onclick = () => applyGear(kit(false));
$("#disarmed").onclick = () => applyGear(kit(true));

// Captured frames start at front and reach the right profile at 90°.
// Live movement cameras start at the right profile instead.
function spinAngle(angle) {
  state.angle = angle;
  motion.phase = angle / 360;
  motion.yaw = 90 - angle;
}
function setupActions(item) {
  const actions = item.motion?.actions, list = $("#actions");
  list.replaceChildren();
  list.hidden = !actions?.length;
  $("#gaits").hidden = !list.hidden && !item.motion.locomotion;
  for (const {id,label} of actions ?? []) {
    button(list,label,()=>movement(id)).dataset.gait = id;
  }
  const link = $("#download");
  link.hidden = !actions?.length || !item.motion?.src;
  if (!link.hidden) {
    link.href = item.motion.src;
    link.download = item.id + ".glb";
  } else link.removeAttribute("href");
}
function showActionControls() {
  const moving=state.current?.motion?.locomotion && !isSpin() && !fixedView() && !actionFor();
  $("#actionControls").hidden = !motion || !(actionFor() || moving);
  $("#match").hidden = $("#effects").hidden = !!moving;
  $("#reverse").hidden = state.view==="jump";
  if ($("#actionControls").hidden) return;
  $("#reverse").setAttribute("aria-pressed",motion.reverse);
  $("#effects").textContent = motion.hideFX ? "Show Magic" : "Hide Magic";
  $("#effects").disabled = state.gear?.outfit==="only";
  $("#air").disabled = state.gear?.outfit==="linen";
  $("#air").value = motion.breeze;
  $('#air option[value="still"]').disabled = !motion.stage?.hasCalm;
}
$("#match").onclick = () => {
  const action = actionFor();
  if (!action || !motion) return;
  subject.fit(false);
  if (state.gear && !wearing(kit(false))) applyGear(kit(false));
  motion.phase = action.pose ?? 0;
  motion.breeze = "clip";
  motion.hideFX = false;
  if (action.sheet != null) sheet(action.sheet);
  setPlaying(false);
  showActionControls();
  showCycle();
};
function updateAction(key,value) {
  if (!motion || $("#actionControls").hidden) return;
  motion[key] = value;
  showActionControls();
  requestDraw();
  syncURL();
}
$("#reverse").onclick = () => updateAction("reverse",!motion?.reverse);
$("#effects").onclick = () => updateAction("hideFX",!motion?.hideFX);
$("#air").onchange = e => updateAction("breeze",e.target.value);
// Preserve manual choices across still views and model switches in this tab.
const runPreferences = new WeakMap();
function showRunHands() {
  const hands = motion?.stage?.hands;
  const active = state.view==="run" && hands?.available(motion);
  $("#runOptions").hidden = !active;
  if (!active) return;
  $("#runHands").checked = motion.runHands;
  $("#runLabel").textContent = hands.articulated ? "Auto Run Hands" : "Inward Fists";
  $("#runStyle").parentElement.hidden = !hands.articulated;
  $("#runStyle").value = motion.runStyle;
  $("#runStyle").disabled = !motion.runHands;
}
function updateRunHands() {
  if (state.view!=="run" || !motion?.stage?.hands?.available(motion)) return;
  const prefs = {runHands:$("#runHands").checked, runStyle:$("#runStyle").value};
  Object.assign(motion,prefs);
  runPreferences.set(state.current,prefs);
  showRunHands();
  requestDraw();
  syncURL();
}
$("#runHands").onchange = $("#runStyle").onchange = updateRunHands;
function setTransport(active) {
  showRunHands();
  showActionControls();
  const cycle = active && !isSpin() && !fixedView();
  $(".rail").hidden = fixedView();
  range.max = cycle ? "1000" : "360";
  range.step = active ? "1" : "2";
  range.setAttribute("aria-label", cycle ? "Movement Cycle" : "Spin Angle");
  range.removeAttribute("aria-valuetext");
  $("#motionControls").hidden = !active || fixedView();
  if (!active) $("#windRate").hidden = true;
  $("#readout").classList.toggle("cycle", cycle);
}
function markView() {
  showGear();
  for (const btn of document.querySelectorAll("[data-view],[data-gait]")) {
    btn.setAttribute("aria-pressed", (btn.dataset.gait || btn.dataset.view) === state.view);
  }
}
function showCycle() {
  if (fixedView()) return;
  if (isSpin()) {
    range.value = Math.round(state.angle);
    range.style.setProperty("--pct", state.angle/3.6+"%");
    $("#readout").textContent = Math.round(state.angle)+"°";
    return;
  }
  const pct = motion.phase * 100;
  range.value = Math.round(pct * 10);
  range.style.setProperty("--pct", pct+"%");
  const text = Math.round(pct)+"%";
  range.setAttribute("aria-valuetext", text);
  $("#readout").textContent = text;
}
function showRate() {
  speed.value = motion.speed;
  speed.style.setProperty("--pct", (motion.speed - .5)*100+"%");
  $("#rate output").textContent = motion.speed+"×";
  speed.setAttribute("aria-valuetext", motion.speed+" times");
}
function showStride() {
  $("#strideRate").hidden = !hasStride();
  if (!hasStride()) return;
  stride.value = motion.stride;
  stride.style.setProperty("--pct", 100*(motion.stride-stride.min)/(stride.max-stride.min)+"%");
  const percent = Math.round(motion.stride*100)+"%";
  $("#strideRate output").textContent = percent;
  stride.setAttribute("aria-valuetext", percent);
}
function rangeSetting(key,q) {
  const input = $("#"+key);
  const raw = q?.get(key)?.trim();
  const value = raw && Number.isFinite(Number(raw)) ? raw : input.defaultValue;
  input.value = value;
  return Number(input.value);
}

function showJump() {
  $("#jumpControls").hidden = state.view !== "jump";
  if ($("#jumpControls").hidden) return;
  for (const key of ["height","length"]) {
    const input = $("#"+key), v = motion[key];
    input.value = v;
    input.style.setProperty("--pct",100*(v-input.min)/(input.max-input.min)+"%");
    input.setAttribute("aria-valuetext",v+" meters");
    $('#jumpControls output[for="'+key+'"]').textContent = v.toFixed(key === "height" ? 2 : 1)+" m";
  }
  $("#airtime").textContent = Math.sqrt(8*motion.height/9.81).toFixed(2)+" s";
}

function showWind() {
  wind.max = motion.stage.maxWind;
  wind.value = motion.wind;
  wind.style.setProperty("--pct", 100*motion.wind/wind.max+"%");
  $("#windRate output").textContent = motion.wind.toFixed(1)+" m/s";
  wind.setAttribute("aria-valuetext", motion.wind.toFixed(1)+" meters per second");
  $("#windRate").hidden = isSpin() || fixedView();
}
function showIntensity() {
  const levels = motion.levels;
  const row = $("#limpRate");
  row.hidden = state.view !== "limp" || !levels;
  if (row.hidden) return;
  intensity.max = levels.count;
  intensity.value = motion.intensity;
  intensity.style.setProperty("--pct", (motion.intensity-1)*100/(levels.count-1)+"%");
  row.querySelector("output").textContent = motion.intensity+" / "+levels.count;
  intensity.setAttribute("aria-valuetext", "Level "+motion.intensity+" of "+levels.count);
}
function requestDraw() {
  if (!motion?.stage || motion.frame) return;
  motion.frame = requestAnimationFrame(now => {
    motion.frame = 0;
    const dt = motion.time ? bound((now-motion.time)/1000,0,.1) : 0;
    motion.time = now;
    try {
      if (isSpin() && motion.playing) spinAngle((state.angle + dt*motion.speed*30) % 360);
      motion.phase = motion.stage.draw(motion, dt);
      if (motion.gear && motion.gear !== motion.drawnGear) {
        showStats(motion.stage.stats);
        motion.drawnGear = motion.gear;
      }
      showCycle();
      if (state.view === "jump" && motion.playing && motion.phase >= 1) setPlaying(false);
      if (motion.playing) { requestDraw(); syncURL(); }
    } catch (error) { fallback(error); }
  });
}
function exitMotion() {
  if (!motion) return;
  const old = motion;
  motion = null;
  old.abort.abort();
  cancelAnimationFrame(old.frame);
  old.canvas.remove();
  old.stage?.dispose();
  subject.img.hidden = false;
  $("#motionStatus").hidden = true;
  setTransport(false);
  showStats(state.current);
}
function fallback(error) {
  const target = fixedView() ? state.view : "spin";
  const q = new URLSearchParams({angle:state.angle});
  if (!isSpin() || !motion?.playing) q.set("paused","1");
  subject.store(q);
  if (state.gear) {
    // Stay on captures for this model after a renderer failure. In particular,
    // choosing Spin or loading another standard view must not re-enter WebGL.
    captureOnly.add(state.current);
    setupGear(q);
    $("#movement").hidden = true;
  }
  choose(target,q);
  subject.restore(q);
  syncURL();
  const reason = captureOnly.has(state.current) ? "Live views are unavailable. Showing original captures of the full kit." :
    error?.message?.includes("WebGL") ? error.message :
    "Movement couldn’t load. Spin and the still views are available. Select a movement to try again.";
  message(reason);
}
function clipName() {
  if (actionFor()) return actionFor().clip;
  if (fixedView()) return "Spin";
  if (state.view !== "limp") return gaitNames[state.view];
  const name = motion.leg === "left" ? "LimpLeft" : "LimpRight";
  // The original pair always represents the model's default setting.
  return motion.levels && motion.intensity !== motion.levels.default ? name + motion.intensity : name;
}
async function loadModel(session, data) {
  const {canvas, abort} = session;
  try {
    const api = await loadRuntime();
    if (motion !== session) return;
    const stage = await api.create(canvas, data, abort.signal);
    if (motion !== session) { stage.dispose(); return; }
    session.stage = stage;
    showRunHands();
    if (!stage.hasCalm && session.breeze==="still") {
      session.breeze = "clip";
      message("Still air couldn’t load. Using the original cloth movement.");
      syncURL();
    }
    showActionControls();
    if (stage.maxWind) {
      session.wind = bound(session.wind,0,stage.maxWind);
      showWind();
      syncURL();
    } else if (data.wind) {
      delete session.wind;
      message("Wind couldn’t load. Using the original movement.");
      syncURL();
    }
    if (data.jump && !stage.canJump) {
      $('[data-gait="jump"]').hidden = true;
      if (state.view === "jump") {
        movement("walk");
        message("Jump couldn’t load. Showing Walk instead.");
      }
    }
    showStats(stage.stats);
    if (stage.hands) syncURL();
    stage.select(clipName(), session.phase, false);
    canvas.addEventListener("webglcontextlost", () => {
      if (motion === session) fallback(new Error("WebGL stopped. Select a movement to try again."));
    }, {once:true});
    $("#motionStatus").hidden = true;
    subject.img.hidden = true;
    requestDraw();
  } catch (error) { if (motion === session) fallback(error); }
}
function setPlaying(playing) {
  if (playing && state.view === "jump" && motion.phase >= 1) motion.phase = 0;
  motion.playing = playing && !fixedView();
  motion.time = 0;
  if (!fixedView()) icon($("#playback"),playing ? "pause" : "play", (playing ? "Pause " : "Play ") + clipLabel(state.view));
  requestDraw();
  syncURL();
}
function movement(gait, q, leg) {
  if (!state.current.motion?.src || captureOnly.has(state.current)) return;
  const fresh = !motion;
  const action = actionFor(gait);
  const angle = standardAngles.get(gait.toLowerCase());
  const fixed = angle !== undefined;
  if (fresh) {
    stop(); ++ticket;
    const canvas = document.createElement("canvas");
    canvas.setAttribute("aria-hidden","true");
    subject.img.parentElement.append(canvas);
    subject.img.hidden = true;
    $("#motionStatus").textContent = fixed || gait === "spin" ? "Loading Equipment…" : "Loading Movement…";
    $("#motionStatus").hidden = false;
    motion = {
      canvas, abort:new AbortController(), gear:state.gear,
      phase:bound(q?.get("phase"),0,1),
      speed:Math.round(bound(q?.get("speed") ?? 1,.5,1.5)*20)/20,
      leg:q?.get("leg")==="right" ? "right" : "left"
    };
    if (state.current.motion.actions) {
      motion.reverse = q?.get("reverse")==="1";
      motion.hideFX = q?.get("magic")==="0";
      const air = q?.get("air");
      motion.breeze = ["left","right","still"].includes(air) ? air : "clip";
    }
    if (state.current.motion.wind) {
      const value = q?.get("wind")?.trim();
      motion.wind = value && Number.isFinite(Number(value)) ? Math.round(Number(value)*10)/10 : 1;
    }
    const prefs = q ? null : runPreferences.get(state.current);
    const style = q?.get("runStyle") ?? prefs?.runStyle;
    motion.runHands = prefs?.runHands ?? q?.get("runHands")!=="0";
    motion.runStyle = ["relaxed","open"].includes(style) ? style : "fist";
    motion.stride = rangeSetting("stride",q);
    motion.height = rangeSetting("height",q);
    motion.length = rangeSetting("length",q);
    const levels = state.current.motion.limpLevels;
    if (Number.isInteger(levels?.count) && levels.count >= 2 && levels.count <= 9 &&
        Number.isInteger(levels.default) && levels.default >= 1 && levels.default <= levels.count) {
      motion.levels = levels;
      const value = Number(q?.get("intensity"));
      motion.intensity = Number.isInteger(value) && value >= 1 && value <= levels.count ? value : levels.default;
    }
    subject.fit(false);
    motion.yaw = bound(q?.get("yaw"),-360,360);
    motion.pitch = bound(q?.get("pitch") ?? homePitch,-88,88);
  }
  // A standard view is a square-on, stationary view of the same equipped rig.
  // Keep the viewer's zoom and pan while switching between live cameras.
  if (fixed) {
    spinAngle(angle);
    motion.pitch = 0;
  } else if (gait === "spin") spinAngle(fresh ? bound(q?.get("angle"),0,360) : (450-motion.yaw)%360);
  else if (!fresh && (isSpin() || fixedView() || gait === "jump" || state.view === "jump")) motion.phase = 0;
  const newGait = state.current.motion.locomotion && !action && !fixed && gait!=="spin";
  const resetGaitCamera = newGait && !fresh && (actionFor() || isSpin() || fixedView());
  const leavingAction = !!actionFor() && !action;
  state.view = gait;
  if (action) {
    subject.fit(false);
    motion.yaw = bound(q?.get("yaw") ?? 90,-360,360);
    motion.pitch = bound(q?.get("pitch") ?? actionPitch,-88,88);
    motion.phase = bound(q?.get("phase") ?? action.pose,0,1);
  } else if (resetGaitCamera) {
    subject.fit(false);
    motion.phase=0;
  } else if (leavingAction && isSpin()) motion.pitch = homePitch;
  if (state.current.motion.actions && !q) {
    sheet(state.gear?.outfit==="linen" ? 1 : action?.sheet ?? 0);
  }
  setTransport(true);
  subject.update(false);
  if (leg) motion.leg = leg;
  $("#viewTitle").textContent = fixed ? state.current.views.find(v=>v.id===gait).label :
    isSpin() ? "Live Spin" : clipLabel(gait) + (gait === "limp" ? " · " + (motion.leg==="right"?"Right":"Left") : "");
  $("#leg").hidden = gait !== "limp";
  for (const b of document.querySelectorAll("[data-leg]")) b.setAttribute("aria-pressed",b.dataset.leg === motion.leg);
  markView();
  const autoplay = !fixed && q?.get("paused")!=="1" && (!isSpin() || !matchMedia("(prefers-reduced-motion: reduce)").matches);
  setPlaying(leg ? motion.playing : autoplay);
  if (fresh) loadModel(motion, {...state.current.motion,modelId:state.current.id});
  else if (motion.stage) motion.phase = motion.stage.select(clipName(), motion.phase, motion.playing);
  showRate();
  showStride();
  if (motion.stage?.maxWind) showWind();
  showJump();
  showIntensity();
  showCycle();
  if (!q && display.getBoundingClientRect().top < -8) display.scrollIntoView({block:"start"});
}
for (const btn of document.querySelectorAll("[data-gait]")) btn.onclick = () => movement(btn.dataset.gait);
for (const btn of document.querySelectorAll("[data-leg]")) btn.onclick = () => movement("limp",null,btn.dataset.leg);
intensity.oninput = () => {
  if (!motion?.levels || state.view !== "limp") return;
  motion.intensity = Number(intensity.value);
  // Preserve the playback clock and user's camera while the slider moves.
  if (motion.stage) motion.phase = motion.stage.select(clipName(), motion.phase, motion.playing);
  showIntensity();
  showCycle();
  requestDraw();
  syncURL();
};
for (const key of ["height","length"]) $("#"+key).oninput = e => {
  if (!motion || state.view !== "jump") return;
  motion[key] = Number(e.target.value);
  if (motion.phase >= 1) setPlaying(true);
  showJump();
  requestDraw();
  syncURL();
};
$("#apex").onclick = () => {
  if (!motion || state.view !== "jump") return;
  setPlaying(false);
  motion.phase = .5;
  showCycle();
  requestDraw();
  syncURL();
};
wind.oninput = () => {
  if (!motion?.stage?.maxWind) return;
  motion.wind = Number(wind.value);
  showWind();
  requestDraw();
  syncURL();
};
stride.oninput = () => {
  if (!motion || !hasStride()) return;
  motion.stride = Number(stride.value);
  showStride();
  requestDraw();
  syncURL();
};
speed.oninput = () => {
  motion.speed = Number(speed.value);
  showRate();
  syncURL();
};

function stop() {
  if (motion) { setPlaying(false); return; }
  clearInterval(timer); timer=null;
  icon($("#playback"),"play","Play Spin");
}
function play() {
  if (timer || !isSpin()) return;
  icon($("#playback"),"pause","Pause Spin");
  for(let i=1;i<6;i++) frame(state.angle/2+i);
  timer=setInterval(()=>{
    const next=(state.angle+2)%360, img=frame(next/2);
    if(img.ready) turn(next);
    else if(!img.watched){
      img.watched=true;
      const timerId=timer;
      img.loaded.catch(()=>{if(timer===timerId){stop();message("Playback paused. Press Play to retry.");}});
    }
  },66);
}
$("#playback").onclick = () => {
  if (motion) setPlaying(!motion.playing);
  else if (timer) stop();
  else play();
};
document.addEventListener("visibilitychange",()=>{if(document.hidden)stop();});
range.oninput = () => {
  stop();
  if (motion) {
    if (isSpin()) spinAngle(Number(range.value));
    else motion.phase = Number(range.value)/1000;
    showCycle();
    requestDraw();
  } else turn(Number(range.value));
};
document.addEventListener("keydown",e=>{
  if(e.key==="Escape" && !prompts.open) {
    const expanded=$(".full");
    if(expanded) (expanded===art?artwork:subject).expand();
    stop();
  }
});

function choose(id, q) {
  const v = state.current.views.find(view=>view.id===id);
  if (state.gear && (!v || standardAngles.has(v.id.toLowerCase()))) {
    movement(v?.id ?? "spin",q);
    return;
  }
  exitMotion();
  stop(); ++ticket;
  state.view = v ? v.id : "spin";
  const capture = state.current.motion?.gear && v;
  $("#viewTitle").textContent = v ? (capture ? "Capture · " : "") + v.label : "360° Spin";
  $(".rail").hidden = !!v;
  markView();
  subject.fit(false);
  if (!q?.has("sheet") && state.current.motion?.actions) sheet(v?.sheet ?? 0);
  if(v) {
    subject.img.src=v.src;
    subject.img.alt=state.current.name+" · "+v.label;
  } else {
    turn(bound(q?.get("angle"),0,360),false);
    if (q?.get("paused")!=="1" && !matchMedia("(prefers-reduced-motion: reduce)").matches) play();
  }
  if(!q) {
    syncURL();
    if (display.getBoundingClientRect().top < -8) display.scrollIntoView({block:"start"});
  }
}
function showPrompts() {
  const steps = state.current.prompts?.[state.page];
  if (!steps?.length) return;
  $("#promptHeading").textContent = state.current.name + (steps.length===1 ? " Art Prompt" : " Art Prompts");
  const list = $("#promptSteps");
  list.replaceChildren();
  for (const [i,step] of steps.entries()) {
    const row = document.createElement("div");
    const heading = document.createElement("h3");
    heading.textContent = steps.length === 1 ? step.title : (i+1) + ". " + step.title;
    row.append(heading);
    const copy = button(row,"Copy Prompt",async () => {
      try {
        await navigator.clipboard.writeText(step.text);
        copy.textContent = "Copied";
        setTimeout(() => copy.textContent = "Copy Prompt",1800);
      } catch { window.prompt("Copy this prompt",step.text); }
    });
    const p = document.createElement("p");
    p.textContent = step.text;
    list.append(row,p);
  }
  prompts.showModal();
  prompts.scrollTop = 0;
  syncURL();
}
promptLink.onclick = e => {
  if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
  e.preventDefault();
  showPrompts();
};
prompts.onclose = syncURL;
function sheet(n) {
  state.page = n;
  promptLink.hidden = !state.current.prompts?.[n]?.length;
  promptLink.href = "#" + new URLSearchParams({model:state.current.id,sheet:n,prompt:1});
  artwork.img.src = state.current.art[n];
  artwork.img.alt=state.current.name+" original artwork";
  artwork.fit(false);
  [...$("#pages").children].forEach((b,i)=>b.setAttribute("aria-pressed",i===n));
}
function showStats(item) {
  $("#stats").textContent=item.vertices.toLocaleString("en-US")+" vertices · "+item.triangles.toLocaleString("en-US")+" triangles";
}
function select(item,q=new URLSearchParams()) {
  exitMotion();
  clearFrames(); state.current=item;
  setupGear(q);
  setupActions(item);
  $("#movement").hidden = !item.motion?.src || captureOnly.has(item);
  $("#detailGroup h3").textContent = item.motion?.gear ? "Original Detail Captures" : "Model Details";
  const canJump = item.motion?.jump || item.motion?.locomotion?.Jump;
  $('[data-gait="jump"]').hidden = !canJump;
  picker.value=item.id;
  $("#name").textContent=item.name;
  $("#collection").textContent=item.collection;
  showStats(item);
  $("#standard").replaceChildren(); $("#special").replaceChildren();
  const spinBtn=button($("#standard"),"",()=>choose("spin"));
  spinBtn.innerHTML='<svg aria-hidden="true"><use href="#spin"/></svg>Spin';
  spinBtn.dataset.view="spin";
  const order = v => standardAngles.get(v.id.toLowerCase()) ?? 360;
  for(const v of [...item.views].sort((a,b)=>order(a)-order(b))) {
    const detail=order(v)===360;
    const b=button($(detail?"#special":"#standard"),"",()=>choose(v.id));
    b.dataset.view=v.id;
    if (v.sheet!=null) b.dataset.sheet=v.sheet;
    if(detail){
      const thumb=new Image();
      thumb.alt=""; thumb.loading="lazy"; thumb.decoding="async"; thumb.fetchPriority="low";
      recoverImage(thumb); thumb.src=v.src; b.append(thumb);
    }
    const text=document.createElement("span");
    text.textContent=v.label;
    b.append(text);
  }
  $("#detailGroup").hidden=!$("#special").childElementCount;
  $("#pages").replaceChildren();
  $("#pages").hidden=item.art.length===1;
  if (item.art.length>1) item.art.forEach((url,i)=>{
    const b = button($("#pages"),item.artLabels?.[i] ?? String(i+1),()=>{sheet(i);syncURL();});
    if (item.artLabels) b.classList.add("sheet");
  });
  const gaitSheet = actionFor(q.get("view"))?.sheet;
  const defaultSheet = state.gear?.outfit==="linen" ? 1 : gaitSheet ?? 0;
  sheet(Math.round(bound(q.get("sheet") ?? defaultSheet,0,item.art.length-1)));
  const gait = q.get("view");
  const cycles = !item.motion?.actions?.length || item.motion.locomotion;
  const supported = actionFor(gait) || (cycles && Object.hasOwn(gaitNames,gait) && (gait !== "jump" || canJump));
  if (gait !== "spin" && !$("#movement").hidden && supported) movement(gait,q);
  else choose(gait,q);
  artwork.restore(q); subject.restore(q);
  syncURL();
}
function restore(){
  const q = new URLSearchParams(location.hash.slice(1));
  if (prompts.open) prompts.close();
  select(state.models.find(m=>m.id===q.get("model"))||state.models[0],q);
  if (q.get("prompt")==="1") showPrompts();
}
picker.onchange=()=>select(state.models[picker.selectedIndex]);
$("#copy").onclick=async()=>{
  if (!motion) stop();
  // A shared inspection angle should stay put until the recipient presses Play.
  const link=location.href.split("#")[0]+urlState()+(isSpin() && !motion ? "&paused=1" : "");
  try { await navigator.clipboard.writeText(link); message("View link copied"); }
  catch { window.prompt("Copy this view link",link); }
};
async function start(){
  const data=window.gallery || await retry(async attempt=>{
    const reply=await fetch(assetUrl("catalog.json",attempt),{cache:"no-store"});
    if(!reply.ok) throw Error("Gallery unavailable");
    return reply.json();
  });
  if(!data.models?.length) throw Error("No models");
  state.models=data.models;
  for(const item of state.models) picker.add(new Option(item.name,item.id));
  picker.disabled=state.models.length===1;
  if(location.protocol==="file:") $("#copy").hidden=true;
  $("main").hidden=false;
  restore();
  addEventListener("hashchange",restore);
}
start().catch(()=>message("The model gallery could not load. Please reload the page.", true));
