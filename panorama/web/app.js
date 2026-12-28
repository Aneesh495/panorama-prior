"use strict";
const $ = id => document.getElementById(id);
const names = new Intl.DisplayNames(["en"],{type:"region"});
const km = n => Math.round(n).toLocaleString("en")+" km";
const pct = n => (100*n).toFixed(1)+"%";
const map = new World($("map"),point=>{
  map.marker=point;
  $("lat").value=point.lat.toFixed(5);
  $("lon").value=point.lon.toFixed(5);
  map.draw();
});
let scene, event, index=0, manual=false, busy=false, uploads=[];
const logKey = "prior.atlas.rounds.v1";
function text(id,value) { $(id).textContent=value; }
function button(label,click) {
  const b=document.createElement("button");
  b.textContent=label;b.type="button";b.onclick=click;return b;
}
function error(err) {
  text("notice",err.message); $("notice").hidden=false;
}
async function request(path,data) {
  const res=await fetch(path,data?{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(data)}:{});
  const payload=await res.json();
  if (!res.ok) throw Error(payload.detail || "Request rejected");
  return payload;
}
async function action(job) {
  if (busy) return;
  busy=true;
  $("notice").hidden=true;
  try { await job(); } catch (err) { error(err); } finally { busy=false; }
}
function choose(mode) {
  for (const name of ["play","history","upload"]) $(name).setAttribute("aria-pressed",mode===name);
  $("import").hidden=mode!=="upload";
  $("replays").hidden=mode!=="history";
  $("board").hidden=mode!=="play";
}
function showView(i) {
  const src=manual?uploads[i]:"/pixels/"+scene.pixels[i];
  $("street").src=src;
  Array.from($("views").children).forEach((node,j)=>node.setAttribute("aria-pressed",i===j));
}
function render(next,record=null) {
  scene=next;event=record;
  const prediction=scene.prediction;
  const count=scene.pixels.length;
  $("board").hidden=false;
  $("coords").hidden=!!event||manual;
  $("result").hidden=!event;
  $("truthlegend").hidden=!event;
  text("title",manual?"Image estimate":event?"Round result":"Street challenge");
  text("progress",manual?count+" local view"+(count===1?"":"s"):"Round "+(scene.index+1)+" of "+scene.total);
  $("views").replaceChildren();
  for(let i=0;i<count;i++) $("views").append(button("View "+(i+1),()=>showView(i)));
  if(!event&&!manual&&scene.available>count) $("views").append(button("Add second view",()=>action(async()=>{
    const paired=await request("/scene?round="+index+"&views=2");
    const previous=map.marker;
    render(paired);showView(1);
    if(previous) map.pick(previous);
  })));
  showView(0);
  const credit=$("credit");
  credit.replaceChildren();
  if(!manual) {
    const source=document.createElement("a");
    source.href=scene.source;source.textContent=scene.credit;source.target="_blank";source.rel="noreferrer";
    const license=document.createElement("a");
    license.href=scene.license;license.textContent="CC BY-SA 4.0";license.target="_blank";license.rel="noreferrer";
    credit.append(source,license);
  } else credit.textContent="Local image · OCR off";
  text("country",names.of(prediction.country)+" "+pct(prediction.confidence));
  text("radius",km(prediction.radius80_km));
  text("near",pct(prediction.nearby_mass));
  text("status",prediction.ood?"Out of distribution":prediction.abstain?"Low confidence":"Estimate");
  const ranks=$("ranks");ranks.replaceChildren();
  const top=Object.entries(prediction.countries).sort((a,b)=>b[1]-a[1]).slice(0,4);
  for (const [country,mass] of top) {
    const row=button("",()=>{
      const cell=map.candidates.filter(c=>c.country===country).sort((a,b)=>b.mass-a.mass)[0];
      map.inspect(cell);map.change(8/map.zoom,cell);
    });
    const label=document.createElement("span");
    label.textContent=names.of(country);
    const meter=document.createElement("meter");
    meter.min=0;meter.max=1;meter.value=mass;
    const amount=document.createElement("b");amount.textContent=pct(mass);
    row.append(label,meter,amount);ranks.append(row);
  }
  map.candidates=prediction.candidates;
  map.model=prediction;
  map.marker=event?.guess||null;
  map.truth=event?.truth||null;
  map.enabled=!manual&&!event;
  map.change(0);
  $("coords").reset();
  text("detail",manual?"Select a country to inspect its strongest cell.":event?"Actual location shown in purple.":"Select a point on the map or enter coordinates.");
  if(event) {
    text("destination",event.city+", "+names.of(event.country));
    text("score",km(event.result.km)+" away · "+event.result.points.toLocaleString("en")+" / 5,000 points");
    text("next",event.scene.index+1===event.scene.total?"Start over":"Next round");
  }
}
map.inspect=cell=>text("detail",names.of(cell.country)+" · "+pct(cell.mass)+" of total mass · "+pct(cell.conditional)+" within country");
async function start(i) {
  const next=await request("/scene?round="+i+"&views=1");
  index=i;manual=false;choose("play");render(next);
}
function saved() { return JSON.parse(localStorage.getItem(logKey)||"[]"); }
async function replay(item) {
  const checked=await request("/replay",item);
  manual=false;index=checked.scene.index;render(checked.scene,checked);
}
$("play").onclick=()=>action(()=>start(index));
$("next").onclick=()=>action(()=>start((index+1)%scene.total));
$("zoomIn").onclick=()=>map.change(2);
$("zoomOut").onclick=()=>map.change(.5);
$("reset").onclick=()=>map.change(0);
$("coords").onsubmit=e=>{
  e.preventDefault();
  action(async()=>{
    const result=await request("/guess",{index,views:scene.pixels.length,lat:$("lat").valueAsNumber,lon:$("lon").valueAsNumber});
    render(result.scene,result);
    const records=saved().filter(item=>item.scene.index!==index);
    localStorage.setItem(logKey,JSON.stringify([result,...records].slice(0,51)));
  });
};
$("history").onclick=()=>action(async()=>{
  choose("history");
  const list=$("log");list.replaceChildren();
  const records=saved();
  if(!records.length) list.textContent="Complete a round to save a replay.";
  for(const item of records) list.append(button("Round "+(item.scene.index+1)+" · "+item.city+" · "+km(item.result.km),()=>action(()=>replay(item))));
});
$("save").onclick=()=>{
  const a=document.createElement("a");
  a.download="atlas-"+(index+1)+".json";
  a.href=URL.createObjectURL(new Blob([JSON.stringify(event)],{type:"application/json"}));
  a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
};
$("read").onchange=()=>action(async()=>{
  const file=$("read").files[0];
  if(!file||file.size>1e6) throw Error("Choose a round JSON file under 1 MB.");
  await replay(JSON.parse(await file.text()));
});
$("upload").onclick=()=>{choose("upload");$("files").value="";};
$("files").onchange=()=>action(async()=>{
  const files=Array.from($("files").files);
  if(!files.length||files.length>2||files.some(f=>f.size>2e7)) throw Error("Choose one or two images under 20 MB each.");
  const data=await Promise.all(files.map(file=>new Promise((resolve,reject)=>{
    const reader=new FileReader();
    reader.onload=()=>resolve(reader.result);reader.onerror=()=>reject(Error("Image read failed."));
    reader.readAsDataURL(file);
  })));
  const output=await request("/manual",{images:data.map(s=>s.split(",")[1])});
  uploads=data;manual=true;render({pixels:data,prediction:output.prediction});
});
action(async()=>{
  map.areas=(await request("/borders")).countries;
  await start(0);
});
