"use strict";
const $ = id => document.getElementById(id);
const paths = {
  play:"M6 4 20 12 6 20Z", grid:"M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z",
  bars:"M4 19V12M11 19V5M18 19V9", prompt:"M4 6l6 6-6 6M12 18h8",
  flow:"M3 3h7v6H3zM14 15h7v6h-7zM6 9v9h8M10 6h8v9",
  down:"M12 3v12m-5-5 5 5 5-5M4 16v5h16v-5", arrow:"M5 12h14m-6-6 6 6-6 6",
  shield:"M12 2 3 6v5q0 7 9 11 9-4 9-11V6zM8 12l3 3 5-6",
  code:"M7 6l-5 6 5 6M17 6l5 6-5 6M14 3l-4 18", book:"M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14",
  link:"M9 15 15 9M7 11l-3 3a5 5 0 0 0 7 7l3-3M17 13l3-3a5 5 0 0 0-7-7l-3 3",
  check:"M21 12a9 9 0 1 1-9-9q3 0 5 1M8 11l4 4 9-10",
  sound:"M3 10v4M8 5v14M13 2v20M18 6v12M23 10v4"
};
function el(tag,text,cls){
  const n=document.createElement(tag);
  if(text!==undefined)n.textContent=text;
  if(cls)n.className=cls;
  return n;
}
function icon(name){
  const n=el("i");
  n.setAttribute("aria-hidden","true");
  n.innerHTML='<svg viewBox="0 0 24 24"><path d="'+paths[name]+'"/></svg>';
  return n;
}
for(const n of document.querySelectorAll("[data-icon]"))n.replaceWith(icon(n.dataset.icon));
const buttons=[...document.querySelectorAll("[data-page]")];
const token=location.hash.slice(1);
let catalog,plan,active,revision=0,single=false;
const promptBox=$("request");
const title=id=>id.replace(/^nein-/,"").replace(/-/g," ").replace(/^\w/,s=>s.toUpperCase());
const get=id=>catalog.skills.find(s=>s.id===id);
const glyph=id=>/verification/.test(id)?"check":/security|defensive/.test(id)?"shield":/bug|software/.test(id)?"code":/audio/.test(id)?"sound":"book";
function button(label,fn){
  const b=el("button",label);
  b.onclick=fn;
  return b;
}
function page(name){
  for(const b of buttons){
    const current=b.dataset.page===name;
    b.setAttribute("aria-pressed",current);
    $(b.dataset.page).hidden=!current;
  }
  window.scrollTo(0,0);
}
buttons.forEach(b=>b.onclick=()=>page(b.dataset.page));
async function api(path,data){
  const response=await fetch(path,{method:"POST",headers:{"Content-Type":"application/json","X-Nein-Session":token},body:JSON.stringify(data)});
  if(!response.ok)throw new Error(response.status===400?"Use 1–12 nonempty stages separated by then or lalu.":"Reopen the private link printed by NEIN.");
  return response.json();
}
function warn(message){
  $("error").textContent=message;
  $("error").hidden=!message;
}
function edit(){
  revision++;
  plan=null;
  $("count").textContent=promptBox.value.length+" / 4000";
  $("download").disabled=true;
  $("run").disabled=!promptBox.value.trim();
  $("nodes").replaceChildren(el("p","Build a workflow to see the plan.","message"));
  $("state").textContent="Awaiting input";
  $("steps").textContent="";
  $("inspector").replaceChildren();
  $("json").textContent="";
  warn("");
  view(false);
}
function mode(value){
  single=value;
  $("multi").setAttribute("aria-pressed",!value);
  $("single").setAttribute("aria-pressed",value);
  $("action").textContent=value?"Route request":"Build workflow";
  $("hint").textContent=value?"Built-in rules only":"Separate steps with then or lalu";
  edit();
}
$("multi").onclick=()=>mode(false);
$("single").onclick=()=>mode(true);
function tryRequest(text,one=false){
  page("play");
  promptBox.value=text;
  mode(one);
  return run();
}
function view(raw){
  $("json").hidden=!raw;
  $("canvas").hidden=$("inspector").hidden=raw;
  $("graph").setAttribute("aria-pressed",!raw);
  $("raw").setAttribute("aria-pressed",raw);
}
$("graph").onclick=()=>view(false);
$("raw").onclick=()=>view(true);
$("clear").onclick=()=>{promptBox.value="";edit();promptBox.focus()};
promptBox.oninput=edit;
promptBox.onkeydown=e=>{
  if((e.ctrlKey||e.metaKey)&&e.key==="Enter"){e.preventDefault();run()}
};
$("run").onclick=()=>run();
async function run(scroll=true){
  if(!promptBox.value.trim())return;
  const ticket=++revision;
  $("run").disabled=true;
  try{
    const result=await api(single?"/single":"/plan",{request:promptBox.value});
    if(ticket!==revision)return;
    plan=result;
    warn("");
    render();
    if(scroll && innerWidth<681)$("canvas").scrollIntoView({block:"start"});
  }catch(e){if(ticket===revision)warn(e.message)}
  finally{if(ticket===revision)$("run").disabled=false}
}
function render(){
  view(false);
  $("download").disabled=false;
  $("json").textContent=JSON.stringify(plan,null,2);
  $("state").textContent={ready:"● Plan ready",clarify:"Review request",empty:"No active steps"}[plan.status];
  $("steps").textContent=plan.steps.length+" step"+(plan.steps.length===1?"":"s");
  const box=$("nodes");
  box.replaceChildren();
  $("inspector").replaceChildren();
  if(!plan.steps.length){
    const msg=el("div",undefined,"message");
    if(!plan.issues.length)msg.append(el("p","All requested skills were excluded."));
    if(plan.decision)msg.append(el("p",plan.decision.explanation));
    for(const issue of plan.issues){
      if(plan.decision && !issue.options.length)continue;
      msg.append(el("p",issue.skill?"Excluded prerequisite or step · "+issue.skill:
        "Stage "+issue.stage+(issue.options.length?" · Choose one skill":" · No match. Try a specific skill ID.")));
      for(const option of issue.options){
        msg.append(button(option,()=>{
          if(single)return tryRequest(option,true);
          const parts=promptBox.value.split(/\s*(?:;|->|\b(?:then|lalu|kemudian)\b)\s*/i);
          parts[issue.stage-1]=option;
          tryRequest(parts.join(" then "));
        }));
      }
    }
    msg.append(button("Browse registry",()=>page("registry")));
    box.append(msg);
    return;
  }
  plan.steps.forEach((s,i)=>{
    if(i)box.append(el("span",undefined,"connector"));
    const n=button("",()=>inspect(i));
    n.className="node";
    const top=el("div",undefined,"line");
    top.append(icon(glyph(s.skill)),el("small",String(i+1).padStart(2,"0")));
    n.append(top,el("b",title(s.skill)),el("code",s.role+(s.required?" · required":"")));
    if(s.requires.length)n.append(el("small","Needs "+s.requires.map(k=>"#"+(plan.steps.findIndex(t=>t.skill===k)+1)).join(", ")));
    box.append(n);
  });
  inspect(0);
}
function inspect(i){
  const s=plan.steps[i];
  document.querySelectorAll(".node").forEach((n,k)=>n.setAttribute("aria-pressed",k===i));
  const panel=$("inspector"), c=s.decision?.confidence;
  panel.replaceChildren(el("h3","Step "+(i+1)+" / "+plan.steps.length+"   ·   "+s.role));
  const line=el("div",undefined,"line");
  line.append(el("h2",title(s.skill)),el("code",c?"Rule strength "+c.score+" · "+c.band:s.required?"Prerequisite":"Local package"));
  panel.append(line,el("p",s.explanation));
  const bottom=el("div",undefined,"line");
  bottom.append(el("code",s.skill),button("Read guide →",()=>guide(s.skill)));
  panel.append(bottom);
  for(const dep of s.requires)panel.append(button("Requires "+dep,()=>inspect(plan.steps.findIndex(t=>t.skill===dep))));
}
$("download").onclick=()=>{
  if(!plan)return;
  const a=el("a");
  a.href=URL.createObjectURL(new Blob([JSON.stringify(plan,null,2)],{type:"application/json"}));
  a.download="nein-plan.json";
  a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),2000);
};
function guide(id){
  active=get(id);
  $("guideTitle").textContent=id;
  $("meta").textContent=active.role+" · "+active.origin+(active.tests?" · "+active.tests+" tests passed · "+active.license+" · "+active.holder:"");
  $("guide").textContent=active.guide;
  $("modal").showModal();
}
$("close").onclick=()=>$("modal").close();
$("use").onclick=()=>{$("modal").close();tryRequest(active.id)};
function registry(){
  const query=$("search").value.trim().toLowerCase(), role=$("role").value, source=$("source").value;
  const rows=catalog.skills.filter(s=>(!role||role===s.role)&&(!source||source===s.origin)&&
    [s.id,title(s.id),s.description,s.role].join(" ").toLowerCase().includes(query));
  $("found").textContent=rows.length+" of "+catalog.skills.length+" skills";
  $("cards").replaceChildren();
  if(!rows.length)$("cards").append(el("p",source==="Local"?"No matches. Load local packages with --discover PATH.":"No matching skills. Try another filter."));
  for(const s of rows){
    const b=button("",()=>guide(s.id));
    b.className="panel skill";
    const top=el("div",undefined,"line");
    top.append(el("b",title(s.id)),icon("arrow"));
    b.append(top,el("p",s.description),el("small",s.role+" · "+s.origin+(s.tests?" · Validated":"")));
    $("cards").append(b);
  }
}
for(const id of ["search","role","source"])$(id).oninput=registry;
function benchmarks(){
  const totals=catalog.report.total;
  const all=Object.values(totals).reduce((a,b)=>a+b,0);
  $("metrics").replaceChildren();
  for(const [label,value] of [["Exact",totals.correct+" / "+all],["Missed",totals.missed],["Wrong skill",totals.wrong],["Unwanted",totals.false_route]]){
    const n=el("div",undefined,"metric");
    n.append(el("small",label),el("b",value));
    $("metrics").append(n);
  }
  $("cases").replaceChildren();
  let count=0;
  for(const [group,rows] of Object.entries(catalog.cases)){
    if($("group").value&&group!==$("group").value)continue;
    rows.forEach(([prompt,expected],index)=>{
      const err=catalog.report.errors.find(e=>e[0]===group&&e[1]===index+1);
      const outcome=!err?"Correct":!err[3]?"Missed":!expected?"Unwanted":"Wrong";
      if($("outcome").value&&outcome!==$("outcome").value)return;
      const row=el("div",undefined,"case"), desc=el("span",prompt);
      desc.append(el("code",group+" #"+(index+1)+" · Expected "+(expected||"none")+" · Selected "+((err?err[3]:expected)||"none")));
      row.append(el("small",outcome,err?"":"ok"),desc,button("Try →",()=>tryRequest(prompt,true)));
      $("cases").append(row);
      count++;
    });
  }
  $("shown").textContent=count+" of "+all+" cases";
}
$("group").oninput=$("outcome").oninput=benchmarks;
async function start(){
  catalog=await api("/catalog",{});
  $("version").textContent="v"+catalog.version;
  $("total").textContent="· "+catalog.skills.length+" skills";
  for(const role of [...new Set(catalog.skills.map(s=>s.role))].sort())$("role").append(new Option(role,role));
  for(const group of Object.keys(catalog.cases))$("group").append(new Option(title(group),group));
  registry();
  benchmarks();
  const samples=[["code","Software review","Reproduce a bug then review security then verify before completion"],
    ["book","Research workflow","Cek DOI lalu konversi Word"],
    ["flow","Ambiguous choice","Zotero or Pandoc?"]];
  if(get("release-brief"))samples.push(["link","Local release brief","Debug then draft release notes"]);
  for(const [symbol,label,text] of samples){
    const b=button(label,()=>tryRequest(text));
    b.prepend(icon(symbol));b.append(icon("arrow"));
    $("examples").append(b);
  }
  promptBox.value=samples[0][2];
  edit();
  await run(false);
}
start().catch(e=>warn(e.message));
