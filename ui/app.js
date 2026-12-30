"use strict";
const $ = id => document.getElementById(id);
const paths = {
  home:"M3 10 12 3l9 7v11h-7v-7h-4v7H3Z", menu:"M3 6h18M3 12h18M3 18h18",
  expand:"M4 10V4h6m4 0h6v6m0 4v6h-6m-4 0H4v-6", close:"M5 5l14 14M5 19 19 5",
  search:"M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0ZM15 15l6 6",
  settings:"M3 7h9m4 0h5M3 17h5m4 0h9M16 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0ZM12 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0Z",
  mesh:"M10 6 5 16m2 2h10M14 6l5 10M14 5a2 2 0 1 1-4 0 2 2 0 1 1 4 0ZM7 18a2 2 0 1 1-4 0 2 2 0 1 1 4 0ZM21 18a2 2 0 1 1-4 0 2 2 0 1 1 4 0Z",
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
let skillLabels={},catalog,plan,active,revision=0,single=false;
let warning="";
const promptBox=$("request");
const labelFor=id=>locale==="id"&&Object.hasOwn(skillLabels,id)?skillLabels[id]:null;
const title=id=>labelFor(id)?.[0]??id.replace(/^nein-/,"").replace(/-/g," ").replace(/^\w/,s=>s.toUpperCase());
const description=s=>labelFor(s.id)?.[1]??s.description;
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
  document.querySelector(".output").hidden=!["board","play"].includes(name);
  $("expand").hidden=name==="board";
  if(name==="board")view(false);
  if(name==="network")$("map").scrollLeft=($("map").scrollWidth-$("map").clientWidth)/2;
  menu(false);
  document.title=buttons.find(b=>b.dataset.page===name).textContent+" · NEIN Studio";
  $("main").focus();
  window.scrollTo(0,0);
}
buttons.forEach(b=>b.onclick=()=>page(b.dataset.page));
async function api(path,data){
  const response=await fetch(path,{method:"POST",headers:{"Content-Type":"application/json","X-Nein-Session":token},body:JSON.stringify(data)});
  if(!response.ok)throw new Error(response.status===400?"Use 1–12 nonempty stages separated by then or lalu.":"Reopen the private link printed by NEIN.");
  return response.json();
}
function warn(message){
  warning=message;
  $("error").textContent=t(message);
  $("error").hidden=!message;
}
let choices=[];
function edit(){
  choices=[];
  revision++;
  plan=null;
  $("evidence").replaceChildren();
  $("issues").replaceChildren();
  $("canvas").classList.remove("incomplete");
  $("raw").disabled=true;
  $("jump").hidden=true;
  $("controls").hidden=true;
  $("nodes").removeAttribute("tabindex");
  $("run").removeAttribute("aria-busy");
  $("count").textContent=promptBox.value.length+" / 4000";
  $("download").disabled=true;
  $("run").disabled=!promptBox.value.trim();
  $("nodes").replaceChildren(el("p",t("Build a workflow to see the plan."),"message"));
  $("state").textContent=t("Awaiting input");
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
  $("action").textContent=value?t("Route request"):t("Build workflow");
  $("hint").textContent=value?t("Built-in rules only"):t("Separate steps with then or lalu");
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
  $("evidence").hidden=raw||!$("evidence").childElementCount;
  $("issues").hidden=raw||!$("issues").childElementCount;
  $("jump").hidden=raw||!(plan?.steps.length>=4);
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
// Only the internal validation copy uses IDs. Keep original offsets in the editor.
function validationCopy(selected){
  const stages=[], parts=single?[promptBox.value]:promptBox.value.split(new RegExp(catalog.sequence,"giu"));
  const text=parts.flatMap((part,i)=>{
    const choice=selected.find(c=>c.stage===i+1);
    const values=choice?choice.skills.slice():[part];
    if(choice?.excluded.length)values[0]+=", without "+choice.excluded.join(" ");
    stages.push(...values.map(()=>i+1));
    return values;
  }).join(" then ");
  return {text:selected.length?text:promptBox.value,stages};
}
async function run(scroll=true,selected=choices){
  if(!promptBox.value.trim())return;
  const ticket=++revision;
  $("download").disabled=true;
  $("run").disabled=true;
  warn("");
  $("run").setAttribute("aria-busy","true");
  $("state").textContent=t("Routing…");
  try{
    const mode=$("engine").value;
    $("state").textContent=["core","lite"].includes(mode)?t("Routing…"):t("Checking local models…");
    const {text,stages}=validationCopy(selected);
    const result=await api(single?"/single":"/plan",{request:text,mode});
    if(ticket!==revision)return;
    choices=selected;
    if(choices.length){
      for(const row of [...result.steps,...result.issues,...(result.intelligence?.stages||[])]){
        if(row.stage)row.stage=stages[row.stage-1];
        if(row.previous)row.previous=stages[row.previous-1];
      }
      const info=result.intelligence;
      if(info?.clarify_actions)info.clarify_actions=info.clarify_actions.map(n=>stages[n-1]);
    }
    plan={...result,request:promptBox.value,choices};
    if(mode==="intelligent"){$("engine").value="core";engineHint()}
    warn("");
    render();
    if(scroll && innerWidth<681&&!$("play").hidden)$(plan.issues.length?"issues":"canvas").scrollIntoView({block:"start"});
  }catch(e){if(ticket===revision){$("state").textContent=t("Routing failed");warn(e.message)}}
  finally{if(ticket===revision){$("run").disabled=false;$("run").removeAttribute("aria-busy")}}
}
function stageRange(index){
  const text=promptBox.value;
  if(single)return [0,text.length];
  const cuts=[...text.matchAll(new RegExp(catalog.sequence,"giu"))];
  const previous=cuts[index-2];
  return [previous?previous.index+previous[0].length:0,cuts[index-1]?.index??text.length];
}
function editStage(index){
  page("play");
  promptBox.focus();
  promptBox.setSelectionRange(...stageRange(index));
}
function chooseStage(issue,id){
  const choice={stage:issue.stage,skills:id.split(" then "),excluded:issue.excluded||[]};
  if(issue.reason==="format")choice.acceptedFormat="html";
  const selected=choices.filter(c=>c.stage!==issue.stage).concat(choice).sort((a,b)=>a.stage-b.stage);
  return run(true,selected);
}
function showIssues(){
  const box=$("issues");
  box.replaceChildren();
  if(!plan.issues.length){
    if(plan.status==="empty")box.append(el("p",t("All requested skills were excluded.")));
    box.hidden=plan.status!=="empty";
    return;
  }
  box.hidden=false;
  if(plan.steps.length)box.append(el("b",t("Draft only · Resolved steps are shown below.")));
  for(const issue of plan.issues){
    const block=el("div",undefined,"problem");
    let note=t("Describe an action and its subject, e.g. “verify the fix”.");
    if(issue.reason==="format")note=t("PowerPoint export is unavailable. This skill produces HTML slides only.");
    if(issue.reason==="clarify")note=t("Choose one skill for this stage.");
    if(issue.reason==="excluded")note=t("Excluded prerequisite or step · ")+(issue.skill||t("No active steps"));
    if(issue.suggestions?.length)note=t("No direct match. Replace this stage with a suggested skill or edit it.");
    if(issue.reason==="no_match" && plan.intelligence?.stages?.some(row=>row.stage===issue.stage && row.source==="lite")) note=t("Choose a candidate above or refine the request.");
    if(issue.reason==="no_match" && plan.intelligence?.stages?.some(row=>row.stage===issue.stage && row.proposal?.length)) note=t("Review the proposal above or edit this stage.");
    if(plan.intelligence?.clarify_actions?.includes(issue.stage))note=t("What should NEIN analyze or change? Specify the task and its subject.");
    block.append(el("p",t("Stage ")+issue.stage+" · "+note));
    for(const id of [...issue.options,...(issue.suggestions||[])]){
      const label=issue.reason==="format"?t("Use HTML slides"):title(id);
      const choice=button(label,()=>chooseStage(issue,id));
      choice.title=description(get(id));
      block.append(choice);
    }
    block.append(button(t("Edit stage"),()=>editStage(issue.stage)));
    box.append(block);
  }
  box.append(button(t("Browse registry"),()=>page("registry")));
}
function engineHint(){
  $("engineHint").textContent=t({
    lite:"Word matches and stage context · No model",
    core:"Rules only · No inference",
    semantic:"Local suggestions · E5 sleeps after 40 s",
    intelligent:"One GPU call if needed · Returns to Core after routing"
  }[$("engine").value]);
}
$("engine").onchange=()=>{engineHint();edit()};
$("forget").onclick=async()=>{
  if(!confirm(t("Clear saved corrections?")))return;
  try{await api("/feedback",{clear:true});$("forgot").textContent=t("Cleared");edit()}
  catch{$("forgot").textContent=t("Could not update preferences")}
};
function showEvidence(){
  const panel=$("evidence"),info=plan.intelligence;
  panel.replaceChildren();
  panel.hidden=!info;
  if(!info)return;
  const names={core:"Core",lite:"Lite",context:t("Previous stage"),planner:t("Workflow"),e5:"E5",qwen:"Qwen3",memory:t("Saved choice")};
  const notes={resource_limit:"Low resources · Model skipped",busy:"Model busy · Core only",
    protected:"Explicit choice or exclusion · Core only",unavailable:"Model unavailable",
    integrity:"Model integrity check failed",generation:"Qwen unavailable · E5 only",
    invalid_output:"Unverified response ignored",length:"Input too long for model"};
  const line=el("div",undefined,"line");
  line.append(el("b",names[info.source]+" · "+info.ms+" ms"),
    el("small",info.source==="lite" && info.notice?t("E5 skipped · Using Lite"):info.notice?t(notes[info.notice]||"Model unavailable"):t("Proposals require confirmation")));
  panel.append(line);
  for(const item of info.stages){
    const block=el("details");
    block.open=!!item.proposal||plan.status!=="ready";
    if(item.source==="context"){
      block.append(el("summary",t("Stage ")+item.stage+" · "+title(item.proposal[0])),
        el("p",t("Based on stage ")+item.previous+" · "+t("Confirm this follow-up?")),
        button(t("Use proposal"),()=>chooseStage(item,item.proposal[0])));
      panel.append(block);
      continue;
    }
    const top=item.ranked[0];
    const label=item.source==="lite"&&!item.proposal?t("Review candidates"):t("Top match · ")+title(top.skill);
    const summary=el("summary",t("Stage ")+item.stage+" · "+names[item.source]+" · "+
      (item.proposal?.map(title).join(" → ")||label));
    if(item.source==="lite"){
      const prompt=item.band==="compound"?"Separate tasks with then or lalu.":item.proposal?"Review this word match.":item.ranked.length>1?
        "Which task did you mean?":"Is this the right task? Add detail if needed.";
      block.append(summary,el("p",t(prompt)),el("small",t("Weighted terms")+" · "+top.hits+" · Δ "+item.gap.toFixed(2)));
      const choices=el("div",undefined,"ranks");
      for(const row of item.ranked)choices.append(button(title(row.skill),()=>chooseStage(item,row.skill)));
      block.append(choices);
      panel.append(block);
      continue;
    }
    block.append(summary,el("small",t("Rank = cosine + term bonus")+" · Δ "+item.gap.toFixed(3)));
    if(item.basis){
      const reason=item.basis==="agreement"?"Additional catalog evidence supports this match.":"The top match has a clear lead.";
      block.append(el("p",t(reason)));
    }
    const list=el("div",undefined,"ranks");
    for(const row of item.ranked.slice(0,3)){
      const label=title(row.skill)+" · "+row.similarity.toFixed(3)+(row.support?" + "+row.support.toFixed(3):"");
      list.append(button(label,()=>chooseStage(item,row.skill)));
    }
    block.append(list);
    const actions=el("div",undefined,"ranks");
    if(item.proposal)actions.append(button(t("Use proposal"),()=>chooseStage(item,item.proposal.join(" then "))));
    const pick=el("select");
    pick.setAttribute("aria-label",t("Remember this skill"));
    for(const s of catalog.skills)if(!single||s.origin==="Built-in")pick.append(new Option(title(s.id),s.id));
    pick.value=item.proposal?.[0]||top.skill;
    const save=button(t("Remember this skill"),async()=>{
      const [a,b]=stageRange(item.stage);
      try{
        await api("/feedback",{request:promptBox.value.slice(a,b),single,choice:pick.value});
        save.textContent=t("Saved locally");
      }catch{save.textContent=t("Could not update preferences")}
    });
    pick.onchange=()=>{save.textContent=t("Remember this skill")};
    actions.append(pick,save);
    if(item.proposal?.length>1){pick.hidden=true;save.hidden=true}
    block.append(actions);
    panel.append(block);
  }
}
function planStatus(){
  $("state").textContent={ready:t("● Plan ready"),clarify:t("Review request"),empty:t("No active steps")}[plan.status];
  $("steps").textContent=plan.steps.length+(locale==="id"?" langkah":plan.steps.length===1?" step":" steps");
  $("canvas").classList.toggle("incomplete",plan.status==="clarify");
}
function render(){
  view(false);
  $("raw").disabled=false;
  $("controls").hidden=!plan.steps.length;
  $("download").disabled=false;
  $("json").textContent=JSON.stringify(plan,null,2);
  planStatus();
  const box=$("nodes");
  box.replaceChildren();
  $("inspector").replaceChildren();
  $("jump").hidden=true;
  showIssues();
  showEvidence();
  if(!plan.steps.length)return;
  dimensions="";
  stage.tabIndex=0;
  drawFlow();
  inspect(0);
}
function jumpTo(i){
  const p=points[i];
  x=stage.clientWidth/2-p.x*zoom;
  if(world.classList.contains("vertical"))x=60-p.x*zoom;
  y=stage.clientHeight/2-p.y*zoom;
  transform();
  inspect(i);
}
function inspect(i){
  const s=plan.steps[i];
  $("inspector").style.setProperty("--tone",colors[i%colors.length]);
  document.querySelectorAll(".node").forEach((n,k)=>n.setAttribute("aria-pressed",k===i));
  $("jump").hidden=plan.steps.length<4;
  $("current").textContent=(i+1)+" / "+plan.steps.length;
  $("prev").disabled=i===0;
  $("next").disabled=i===plan.steps.length-1;
  $("prev").onclick=()=>jumpTo(i-1);
  $("next").onclick=()=>jumpTo(i+1);
  const panel=$("inspector"), c=s.decision?.confidence;
  panel.replaceChildren(el("h3",t("Step ")+(i+1)+" / "+plan.steps.length+"   ·   "+s.role));
  const line=el("div",undefined,"line");
  line.append(el("h2",title(s.skill)),el("code",c?t("Rule strength ")+c.score+" · "+t(c.band):s.required?t("Prerequisite"):t("Local package")));
  if(plan.status==="clarify")panel.firstChild.textContent=t("Stage ")+s.stage+" · "+s.role;
  const chosen=choices.some(c=>c.stage===(s.stage||1)&&c.skills.includes(s.skill));
  panel.append(line,el("p",chosen?t("You chose this guide for the original request."):s.required?s.explanation.replace("Added as a prerequisite of ",t("Added as a prerequisite of ")):t(s.explanation)));
  if(s.skill==="guizang-ppt-local")panel.append(el("p",t("PowerPoint export is unavailable. This skill produces HTML slides only.")));
  if(s.decision?.reason==="first_mention"&&s.decision.tied){
    for(const id of s.decision.tied.filter(id=>id!==s.skill&&!s.decision.excluded?.includes(id))){
      panel.append(button(t("Choose instead · ")+title(id),()=>chooseStage({stage:s.stage||1,excluded:s.decision.excluded},id)));
    }
  }
  const bottom=el("div",undefined,"line");
  bottom.append(el("code",s.skill),button(t("Read guide →"),()=>guide(s.skill)));
  panel.append(bottom);
  for(const dep of s.requires)panel.append(button(t("Requires ")+dep,()=>{
    const index=plan.steps.findIndex(t=>t.skill===dep);
    jumpTo(index);
    points[index].n.focus();
  }));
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
  $("meta").textContent=active.role+" · "+t(active.origin)+(active.tests?" · "+active.tests+t(" tests passed · ")+active.license+" · "+active.holder:"");
  $("guide").textContent=active.guide;
  $("guideSummary").textContent=locale==="id"?(labelFor(id)?.[1]||"")+" · Panduan asli":"Original guide";
  $("modal").showModal();
}
$("close").onclick=()=>$("modal").close();
$("use").onclick=()=>{$("modal").close();tryRequest(active.id)};
function registry(){
  const query=$("search").value.trim().toLowerCase(), role=$("role").value, source=$("source").value;
  const rows=catalog.skills.filter(s=>(!role||role===s.role)&&(!source||source===s.origin)&&
    [s.id,title(s.id),s.description,s.role,...(Object.hasOwn(skillLabels,s.id)?skillLabels[s.id]:[])].join(" ").toLowerCase().includes(query));
  $("found").textContent=rows.length+t(" of ")+catalog.skills.length+t(" skills");
  $("cards").replaceChildren();
  if(!rows.length)$("cards").append(el("p",source==="Local"?t("No matches. Load local packages with --discover PATH."):t("No matching skills. Try another filter.")));
  for(const s of rows){
    const b=button("",()=>guide(s.id));
    b.className="panel skill";
    const top=el("div",undefined,"line");
    top.append(el("b",title(s.id)),icon("arrow"));
    b.append(top,el("p",description(s)),el("small",s.role+" · "+t(s.origin)+(s.tests?t(" · Validated"):"")));
    $("cards").append(b);
  }
}
for(const id of ["search","role","source"])$(id).oninput=registry;
function dataset(){
  return $("suite").value==="conversation"?catalog.conversation:catalog;
}
function groupOptions(){
  $("group").options.length=1;
  for(const group of Object.keys(dataset().cases))$("group").append(new Option(t(title(group)),group));
}
$("suite").onchange=()=>{
  groupOptions();
  $("outcome").value="";
  benchmarks();
};
function benchmarks(){
  const {report,cases}=dataset();
  $("scope").textContent=t(dataset()===catalog?"40 known synthetic requests used to improve routing. Scores measure regression coverage.":
    "60 development examples for colloquial Indonesian, mixed prompts and requests to skip.");
  const totals=report.total;
  const all=Object.values(totals).reduce((a,b)=>a+b,0);
  $("metrics").replaceChildren();
  for(const [label,value] of [[t("Exact"),totals.correct+" / "+all],[t("Missed"),totals.missed],[t("Wrong skill"),totals.wrong],[t("Unwanted"),totals.false_route]]){
    const n=el("div",undefined,"metric");
    n.append(el("small",label),el("b",value));
    $("metrics").append(n);
  }
  $("distribution").replaceChildren(...[totals.correct,totals.missed,totals.wrong,totals.false_route].map(v=>{
    const bar=el("div");bar.style.flex=v;return bar;
  }));
  $("cases").replaceChildren();
  let count=0;
  for(const [group,rows] of Object.entries(cases)){
    if($("group").value&&group!==$("group").value)continue;
    rows.forEach(([prompt,expected],index)=>{
      const err=report.errors.find(e=>e[0]===group&&e[1]===index+1);
      const outcome=!err?"Correct":!err[3]?"Missed":!expected?"Unwanted":"Wrong";
      if($("outcome").value&&outcome!==$("outcome").value)return;
      const row=el("div",undefined,"case"), desc=el("span",prompt);
      desc.append(el("code",t(title(group))+" #"+(index+1)+t(" · Expected ")+(expected||t("none"))+t(" · Selected ")+((err?err[3]:expected)||t("none"))));
      row.append(el("small",t(outcome),err?"":"ok"),desc,button(t("Try →"),()=>tryRequest(prompt,true)));
      $("cases").append(row);
      count++;
    });
  }
  if(!count)$("cases").append(el("p",t("No cases match these filters.")));
  $("shown").textContent=count+t(" of ")+all+t(" cases");
}
$("group").oninput=$("outcome").oninput=benchmarks;
async function start(){
  catalog=await api("/catalog",{});
  skillLabels=catalog.labels;
  for(const opt of [...$("engine").options])if(!catalog.modes.includes(opt.value))opt.remove();
  $("engineBar").hidden=false;
  $("memoryControls").hidden=!catalog.modes.includes("semantic");
  engineHint();
  $("version").textContent="v"+catalog.version;
  $("loading").hidden=true;
  $("workspace").hidden=false;
  populate();
  promptBox.value=firstSample;
  edit();
  await run(false);
  document.documentElement.dataset.ready="true";
}
let firstSample;
function populate(){
  const role=$("role").value,group=$("group").value,cluster=$("cluster").value;
  for(const id of ["role","group","cluster"])$(id).options.length=1;
  for(const id of ["examples","map","legend","networkList","quick","mini"])$(id).replaceChildren();
  $("total").textContent=""+catalog.skills.length+t(" skills");
  for(const role of [...new Set(catalog.skills.map(s=>s.role))].sort())$("role").append(new Option(role,role));
  groupOptions();
  $("role").value=role;
  $("group").value=group;
  setupNetwork();
  $("cluster").value=cluster;
  $("cluster").oninput();
  registry();
  benchmarks();
  const samples=[["code",t("Software review"),t("Reproduce a bug then review security then verify before completion")],
    ["book",t("Research workflow"),t("Check DOI then convert Word")],
    ["flow",t("Ambiguous choice"),t("Zotero or Pandoc?")]];
  if(get("release-brief"))samples.push(["link",t("Local release brief"),t("Debug then draft release notes")]);
  for(const [symbol,label,text] of samples){
    const b=button(label,()=>tryRequest(text));
    b.prepend(icon(symbol));
    $("examples").append(b);
  }
  firstSample=samples[0][2];
}
language.onchange=()=>{
  try{sessionStorage.setItem("nein.language",language.value)}catch{}
  localize();
  engineHint();
  warn(warning);
  if(!catalog)return;
  populate();
  $("action").textContent=t(single?"Route request":"Build workflow");
  $("hint").textContent=t(single?"Built-in rules only":"Separate steps with then or lalu");
  if(plan){
    const raw=!$("json").hidden;
    const selected=Number(stage.querySelector('[aria-pressed=true]')?.dataset.index||0);
    if(plan.steps.length){
      planStatus();
      showIssues();
      showEvidence();
      points.slice(0,plan.steps.length).forEach(({n},i)=>{
        const label=n.querySelector(".label");
        if(label)label.replaceWith(nodeLabel(plan.steps[i]));
      });
      inspect(selected);
    }else render();
    view(raw);
  }else{
    $("nodes").replaceChildren(el("p",t("Build a workflow to see the plan."),"message"));
    $("state").textContent=t(!$("error").hidden?"Routing failed":$("run").hasAttribute("aria-busy")?"Routing…":"Awaiting input");
  }
}


const colors=["#ffb47d","#86e1ca","#90bfff","#d5acf9","#f2d286","#faa4a8"];
const stage=$("nodes");
function svg(tag,attrs){
  const n=document.createElementNS("http://www.w3.org/2000/svg",tag);
  for(const [key,value] of Object.entries(attrs))n.setAttribute(key,value);
  return n;
}
let points=[],world,lines,zoom=1,x=0,y=0,drag;
function position(n,p){
  n.style.left=p.x+"px";
  n.style.top=p.y+"px";
}
function transform(){
  world.style.transform="translate("+x+"px,"+y+"px) scale("+zoom+")";
  $("fit").textContent=Math.round(zoom*100)+"%";
}
function scale(d){
  const next=Math.min(2,Math.max(.5,zoom+d));
  x=(x-stage.clientWidth/2)*next/zoom+stage.clientWidth/2;
  y=(y-stage.clientHeight/2)*next/zoom+stage.clientHeight/2;
  zoom=next;
  transform();
}
function nodeLabel(s){
    const label=el("span",undefined,"label");
    label.append(el("b",title(s.skill)),el("code",s.role+(s.required?t(" · required"):"")));
    if(s.requires.length)label.append(el("code",t("Needs ")+s.requires.map(k=>"#"+(plan.steps.findIndex(t=>t.skill===k)+1)).join(", ")));
    return label;
}
function drawFlow(){
  if(!plan?.steps.length||!stage.clientWidth)return;
  dimensions=stage.clientWidth+"x"+stage.clientHeight;
  const selected=stage.querySelector('[aria-pressed=true]')?.dataset.index||0;
  world=el("div",undefined,"world");
  lines=svg("svg",{"aria-hidden":true,width:stage.clientWidth,height:stage.clientHeight});
  world.append(lines);
  stage.replaceChildren(world);
  zoom=1;x=y=0;
  const count=plan.steps.length, vertical=stage.clientWidth<560;
  const size=vertical?stage.clientHeight:stage.clientWidth;
  const gap=Math.max(vertical?104:184,size/count);
  points=plan.steps.map((s,i)=>{
    const n=button("",()=>inspect(i));
    n.dataset.index=i;
    n.className="node";
    n.setAttribute("aria-pressed",i===Number(selected));
    n.style.setProperty("--tone",colors[i%colors.length]);
    const label=nodeLabel(s);
    n.append(icon(glyph(s.skill)),el("small",String(plan.status==="clarify"?s.stage:i+1).padStart(2,"0")),label);
    const a=gap*(i+.5);
    const p={x:vertical?60:a,y:vertical?a:stage.clientHeight/2-28,n};
    n.onfocus=()=>{
      if(!n.matches(":focus-visible"))return;
      const u=p.x*zoom+x,v=p.y*zoom+y;
      if(u<35||u>stage.clientWidth-35)x+=stage.clientWidth/2-u;
      if(v<35||v>stage.clientHeight-35)y+=stage.clientHeight/2-v;
      transform();
    };
    world.append(n);
    return p;
  });
  world.classList.toggle("vertical",vertical);
  connect();
  transform();
}
// The strands share endpoints. Only the sequence of nodes represents plan steps.
function connect(){
  const vertical=world.classList.contains("vertical");
  lines.replaceChildren();
  const first=points[0],last=points.at(-1);
  const ends=[{x:first.x-(vertical?0:300),y:first.y-(vertical?180:0)},...points,
    {x:last.x+(vertical?0:300),y:last.y+(vertical?180:0)}];
  points.forEach(p=>position(p.n,p));
  for(let i=1;i<ends.length;i++){
    const a=ends[i-1],b=ends[i],tone=j=>colors[Math.min(points.length-1,Math.max(0,j))%colors.length];
    const grad=svg("linearGradient",{id:"wire"+i,x2:vertical?0:1,y2:vertical?1:0});
    grad.append(svg("stop",{offset:0,"stop-color":tone(i-2)}),svg("stop",{offset:1,"stop-color":tone(i-1)}));
    lines.append(grad);
    const bend=(t,d)=>[a.x+(b.x-a.x)*t+(vertical?d:0),a.y+(b.y-a.y)*t+(vertical?0:d)].join(" ");
    for(let j=0;j<33;j++){
      const r=(j-16)/16,amp=vertical?42:Math.min(134,stage.clientHeight*.43);
      const d="M"+a.x+" "+a.y+" C"+bend(.26,amp*r)+" "+bend(.66,amp*Math.sin(r*3+i)*.77)+" "+b.x+" "+b.y;
      lines.append(svg("path",{d,fill:"none",stroke:"url(#wire"+i+")",opacity:j===16?.94:.37,"stroke-width":j===16?2:.8}));
      if(j===16)lines.append(svg("path",{d,fill:"none",stroke:"white","stroke-dasharray":"4 16",class:"pulse"}));
    }
  }
}
let dimensions="";
new ResizeObserver(()=>{
  const size=stage.clientWidth+"x"+stage.clientHeight;
  if(!stage.clientWidth||!plan?.steps.length||dimensions===size)return;
  dimensions=size;
  drawFlow();
}).observe(stage);
$("minus").onclick=()=>scale(-.15);
$("plus").onclick=()=>scale(.15);
$("fit").onclick=drawFlow;
$("expand").onclick=()=>page("board");
$("back").onclick=()=>page("play");
stage.onpointerdown=e=>{
  if(!plan?.steps.length||e.button!==0||!e.isPrimary)return;
  const n=e.target.closest(".node");
  if(!n&&e.pointerType==="touch"&&stage.clientWidth<560)return;
  drag={n,p:n?points[n.dataset.index]:null,x:e.clientX,y:e.clientY};
  (n||stage).setPointerCapture(e.pointerId);
};
stage.onpointermove=e=>{
  if(!drag||!e.isPrimary)return;
  const dx=e.clientX-drag.x,dy=e.clientY-drag.y;
  drag.x=e.clientX;drag.y=e.clientY;
  if(drag.p){drag.p.x+=dx/zoom;drag.p.y+=dy/zoom;connect()}
  else{x+=dx;y+=dy;transform()}
};
stage.onlostpointercapture=()=>{drag=null};
stage.onkeydown=e=>{
  const delta={ArrowLeft:[-20,0],ArrowRight:[20,0],ArrowDown:[0,20],ArrowUp:[0,-20]}[e.key];
  if(!delta||!plan?.steps.length)return;
  e.preventDefault();
  if(e.shiftKey&&e.target.matches(".node")){
    const p=points[e.target.dataset.index];
    p.x+=delta[0];p.y+=delta[1];connect();
  }else{x+=delta[0];y+=delta[1];transform()}
};

function setupNetwork(){
  const roles=[...$("role").options].slice(1).map(o=>o.value);
  roles.forEach(r=>$("cluster").append(new Option(r,r)));
  $("summary").textContent=catalog.skills.length+t(" skills across ")+roles.length+t(" roles. Inspect a guide or build a workflow from a request.");
  for(const b of buttons.slice(1,-1)){
    const link=button(b.textContent,()=>page(b.dataset.page));
    link.prepend(b.firstChild.cloneNode(true));link.append(icon("arrow"));
    $("quick").append(link);
  }
  const chart=svg("svg",{viewBox:"0 0 900 560","aria-hidden":true});
  const dot=(x,y,r,fill)=>svg("circle",{cx:x,cy:y,r,fill});
  let layer;
  const branch=(a,b,x,y,color)=>layer.append(svg("path",{d:"M"+a+" "+b+" Q"+(a*.6+x*.4+24)+" "+(b*.4+y*.6-25)+" "+x+" "+y,stroke:color,opacity:.62,fill:"none"}));
  chart.append(dot(450,280,9,"white"));
  roles.forEach((role,i)=>{
    const group=catalog.skills.filter(s=>s.role===role);
    const color=colors[i%colors.length],angle=i*2*Math.PI/roles.length;
    const x=450+Math.cos(angle)*268,y=280+Math.sin(angle)*161;
    layer=svg("g",{"data-cluster":role});
    chart.append(layer);
    branch(450,280,x,y,color);
    layer.append(dot(x,y,6,color));
    const label=button(role+" · "+group.length,()=>{$("cluster").value=role;filter()});
    label.style.setProperty("--tone",color);
    $("legend").append(label);
    group.forEach((s,j)=>{
      const a=angle+j*2.4,r=Math.min(93,34+Math.sqrt(j)*15);
      const u=x+r*Math.cos(a),v=y+r*Math.sin(a);
      branch(x,y,u,v,color);
      const point=button("",()=>guide(s.id));
      point.title=title(s.id)+" · "+role;
      point.tabIndex=-1;
      point.setAttribute("aria-label",point.title);
      point.dataset.role=role;
      point.style.left="max("+u/9+"%, "+u*660/900+"px)";point.style.top=v/5.6+"%";
      point.style.color=color;
      $("map").append(point);
      const entry=button(title(s.id),()=>guide(s.id));
      entry.dataset.role=role;
      entry.append(el("code",role));
      $("networkList").append(entry);
      layer.append(dot(u,v,3,color));
    });
  });
  $("map").prepend(chart);
  $("mini").append(chart.cloneNode(true));
  function filter(){
    const role=$("cluster").value;
    for(const g of chart.querySelectorAll("g"))g.setAttribute("opacity",role&&role!==g.dataset.cluster?".13":"1");
    document.querySelectorAll("[data-role]").forEach(n=>n.hidden=!!role&&n.dataset.role!==role);
    [...$("legend").children].forEach((b,i)=>b.setAttribute("aria-pressed",roles[i]===role));
  }
  $("cluster").oninput=filter;
  filter();
}
function menu(open){
  $("menu").setAttribute("aria-expanded",open);
  $("nav").classList.toggle("open",open);
}
$("menu").onclick=()=>menu(!$("nav").classList.contains("open"));
$("skip").onclick=e=>{e.preventDefault();$("main").focus()};
$("explore").onclick=()=>page("network");
for(const key of ["reduce","compact","dots"])$(key).onchange=()=>document.body.classList.toggle(key,$(key).checked);
document.body.classList.add("dots");
function search(){
  const items=buttons.map(b=>[b.textContent,()=>page(b.dataset.page),t("Page")]);
  for(const s of catalog.skills)items.push([title(s.id),()=>guide(s.id),s.id]);
  $("choices").replaceChildren();
  for(const [label,fn,kind] of items){
    if(!(label+" "+kind).toLowerCase().includes($("query").value.toLowerCase().trim()))continue;
    const b=button(label,()=>{$("palette").close();fn()});
    b.append(el("code",kind));
    $("choices").append(b);
  }
  if(!$("choices").childElementCount)$("choices").append(el("p",t("No matching pages or skills.")));
}
$("commands").onclick=()=>{
  if(!catalog)return;
  menu(false);
  $("query").value="";
  search();
  $("palette").showModal();$("query").focus();
};
$("query").oninput=search;
$("dismiss").onclick=()=>$("palette").close();
$("palette").onkeydown=e=>{
  const list=[$("query"),...$("choices").querySelectorAll("button")];
  if(e.key==="Enter"&&e.target===$("query"))list[1]?.click();
  if(e.key==="ArrowDown"||e.key==="ArrowUp"){
    e.preventDefault();
    list[(list.indexOf(e.target)+(e.key==="ArrowDown"?1:-1)+list.length)%list.length].focus();
  }
};
document.addEventListener("keydown",e=>{
  if(document.querySelector("dialog[open]"))return;
  if(e.key==="Escape"&&$("nav").classList.contains("open")){menu(false);$("menu").focus()}
  if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==="k"){e.preventDefault();$("commands").click()}
});
start().catch(e=>{$("loading").hidden=true;warn(e.message)});
