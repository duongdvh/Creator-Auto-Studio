/* Only same-origin requests; no credentials in browser storage. */
"use strict";
const $=id=>document.getElementById(id), platforms={youtube:"YouTube",facebook:"Facebook",tiktok:"TikTok"};
const providers={openai:"OpenAI",gemini:"Google Gemini",anthropic:"Anthropic",...platforms};
const modelDefaults={openai:"gpt-6-luna",gemini:"gemini-3.8-flash",anthropic:"claude-haiku-5-5"};
const uploading=new Set();
let dict={},token="",view="dashboard",overview=null,config=null,skills=[],activeJob=null,editingSkill=null,videoSrc="",offset=0,refreshing=null,jobLoad=0;
const t=k=>dict[k]||k;
function el(tag,text,cls){const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n;}
function btn(text,fn,cls){const n=el("button",text,cls);n.type="button";n.addEventListener("click",()=>run(fn));return n;}
function link(text,href,external=false){const n=el("a",text,"button");n.href=href;if(external){n.target="_blank";n.rel="noopener noreferrer";}return n;}
function text(id,value){$(id).textContent=value;}
function notice(msg,error=false){const n=$("notice");n.textContent=msg;n.className="notice"+(error?" error":"");n.hidden=false;}
async function run(fn){try{await fn();}catch(e){notice(t("operation_failed")+": "+(e.message||e),true);}}
async function api(path,method="GET",payload){
  const headers={};if(method!=="GET"){headers["Content-Type"]="application/json";headers["X-App-Token"]=token;}
  const r=await fetch("/api"+path,{method,headers,body:method==="GET"?undefined:JSON.stringify(payload||{}),cache:"no-store"});
  const data=await r.json();if(!r.ok)throw Error(data.error||r.statusText);return data;
}
function translate(lang){
  document.documentElement.lang=lang;
  document.querySelectorAll("[data-i18n]").forEach(n=>n.textContent=t(n.dataset.i18n));
  document.querySelectorAll("[data-placeholder]").forEach(n=>n.placeholder=t(n.dataset.placeholder));
}
async function go(v){
  view=v;document.querySelectorAll(".view").forEach(n=>n.hidden=n.id!==v);
  document.querySelectorAll(".nav").forEach(n=>{n.classList.toggle("active",n.dataset.view===v);if(n.dataset.view===v)n.setAttribute("aria-current","page");else n.removeAttribute("aria-current");});
  text("pageTitle",t(v));$("notice").hidden=true;
  if(v==="settings")await loadSettings(true);if(v==="logs")await loadLogs();if(v==="skills")await loadSkills();
  if(v==="schedule"&&activeJob?.status==="rendered")$("scheduleJob").value=activeJob.id;
}
function pill(state){return el("span",t("state_"+state),"pill "+state);}
function health(id,key,good){const n=$(id);n.textContent=t(key);n.className="pill "+(good?"good":"bad");}
function choices(id,entries){const n=$(id),old=n.value;if(n.options.length===entries.length&&entries.every(([v,s],i)=>n.options[i].value===v&&n.options[i].textContent===s))return;n.replaceChildren();for(const [v,s] of entries){const o=el("option",s);o.value=v;n.append(o);}if(entries.some(([v])=>v===old))n.value=old;}
function table(id,heads,rows){
  const p=$(id);p.replaceChildren();
  if(!rows.length){p.append(el("p",t("empty"),"empty"));return;}
  const n=el("table"),head=el("thead"),body=el("tbody"),tr=el("tr");
  heads.forEach(h=>{const th=el("th",t(h));th.scope="col";tr.append(th);});head.append(tr);n.append(head,body);
  for(const row of rows){const tr=el("tr");for(const cell of row){const td=el("td");if(cell instanceof Node)td.append(cell);else td.textContent=String(cell??"");tr.append(td);}body.append(tr);}p.append(n);
}
function check(value,label,checked=false){const n=el("label",undefined,"check"),i=el("input");i.type="checkbox";i.value=value;i.checked=checked;n.append(i,el("span",label));return n;}
function selected(id){return [...$(id).querySelectorAll("input:checked")].map(n=>n.value);}
function clock(iso){const m=iso.match(/([+-])(\d{2}):(\d{2})$/);offset=m?(Number(m[2])*60+Number(m[3]))*(m[1]==="-"?-1:1):0;text("serverClock",t("server_time")+" · "+iso.replace("T"," ").slice(0,19)+(m?" UTC"+m[0]:""));}
function date(epoch){return new Date((epoch+offset*60)*1000).toISOString().slice(0,16).replace("T"," ");}
const heads=["time","job","platform","method","status","note","actions"];
function rows(items,compact=false){
  return items.map(r=>{
    const a=el("div",undefined,"row wrap");
    if(r.state==="ready"){
      if(!compact&&r.mode==="api"&&!uploading.has(r.id))a.append(btn(t("api_upload"),()=>sendApi(r),"primary"));
      a.append(link(t("download_pack"),"/api/jobs/"+r.job_id+"/pack"));
      if(config?.platforms[r.platform])a.append(link(t("upload_page"),config.platforms[r.platform],true));
      if(!compact)a.append(btn(t("confirm_posted"),async()=>{if(window.confirm(t("confirm_question"))){await api("/schedule/"+r.id,"POST",{action:"confirm"});await refresh();}}));
    }
    if(!compact&&r.state==="missed")a.append(btn(t("requeue"),async()=>{await api("/schedule/"+r.id,"POST",{action:"requeue",time:$("scheduleTime").value});await refresh();notice(t("saved"));}));
    if(!compact&&["pending","missed","ready"].includes(r.state))a.append(btn(t("cancel"),async()=>{if(window.confirm(t("cancel_question"))){await api("/schedule/"+r.id,"POST",{action:"cancel"});await refresh();}},"danger"));
    if(!compact&&r.provider_id&&["processing","uploaded","unknown"].includes(r.state))a.append(btn(t("check_status"),async()=>{if(!window.confirm(t("status_consent")))return;await api("/schedule/"+r.id+"/status","POST",{consent:true});await refresh();}));
    if(["processing","uploaded","unknown","failed"].includes(r.state)&&config?.platforms[r.platform])a.append(link(t("upload_page"),config.platforms[r.platform],true));
    return [date(r.due),r.idea,platforms[r.platform],t(r.mode),pill(r.state),r.note+(r.provider_id?" · ID: "+r.provider_id:""),a];
  });
}
async function sendApi(r){
  if(uploading.has(r.id))return;
  uploading.add(r.id);
  try{
    if(!window.confirm(t("account_consent")))return;
    const account=await api("/account/"+r.platform,"POST",{consent:true});
    const job=await api("/jobs/"+r.job_id);
    const action=t("send_"+r.platform);
    if(!window.confirm(action+"\n"+account.name+" ("+account.id+")\n\n"+job.idea+"\n"+job.caption+"\n"+job.hashtags+"\n\n"+t("rights_consent")))return;
    let kids=false;
    if(r.platform==="youtube"){
      const selection=window.prompt(t("audience_question"),"");
      if(selection!=="1"&&selection!=="2")return;
      kids=selection==="1";
    }
    await api("/schedule/"+r.id+"/upload","POST",{consent:true,account_id:account.id,made_for_kids:kids});await refresh();notice(t("upload_result"));
  }finally{uploading.delete(r.id);}
}
function aiChoice(){
  const provider=$("aiProvider").value;
  $("aiModel").disabled=provider==="mock";
  $("aiModel").value=modelDefaults[provider]||"";
}
function jobStatus(job){
  activeJob=job;const status=$("jobStatus");status.textContent=t("state_"+job.status);status.className="pill "+job.status;
  const locked=job.status==="rendering"||!!job.is_scheduled;
  $("saveJob").disabled=!!locked;$("renderJob").disabled=!!locked;$("makeVoice").disabled=!!locked;$("transcribeVoice").disabled=!!locked;
  for(const id of ["scriptText","captionText","hashtagsText"])$(id).readOnly=!!locked;
  text("usedSkills",t("skill_history")+" "+job.skill_snapshot.map(s=>s.title).join(" · ")+(locked?" · "+t("locked"):""));
  $("renderOutput").hidden=job.status!=="rendered";
  if(job.status==="rendered"){
    const s="/api/jobs/"+job.id+"/video";if(s!==videoSrc){$("videoPreview").src=s;videoSrc=s;}
    $("packLink").href="/api/jobs/"+job.id+"/pack";
  }else if(videoSrc){$("videoPreview").removeAttribute("src");$("videoPreview").load();videoSrc="";}
}
async function loadJob(id){
  const load=++jobLoad;
  if(!id){activeJob=null;$("jobEditor").hidden=true;text("jobStatus","");$("videoPreview").removeAttribute("src");$("videoPreview").load();videoSrc="";return;}
  const job=await api("/jobs/"+id);
  if(load!==jobLoad)return;
  $("jobEditor").hidden=false;
  $("scriptText").value=job.script;$("captionText").value=job.caption;$("hashtagsText").value=job.hashtags;jobStatus(job);
}
async function refresh(force=true){
  if(refreshing){
    await refreshing;
    if(!force)return;
    if(refreshing)return refresh(force);
  }
  const task=reloadOverview();
  refreshing=task;
  try{await task;}finally{if(refreshing===task)refreshing=null;}
}
async function reloadOverview(){
  try{
    overview=await api("/overview");clock(overview.server_time);
    health("healthServer","server_online",true);health("healthFfmpeg",overview.ffmpeg?"ffmpeg_ok":"ffmpeg_missing",overview.ffmpeg);health("healthVault",overview.dpapi?"dpapi_ok":"dpapi_missing",overview.dpapi);
    const today=overview.schedule.filter(r=>date(r.due).slice(0,10)===overview.server_time.slice(0,10));
    text("metricJobs",overview.jobs.length);text("metricPending",today.filter(r=>r.state==="pending").length);text("metricReady",today.filter(r=>r.state==="ready").length);
    text("metricAttention",overview.schedule.filter(r=>["missed","unknown","failed"].includes(r.state)).length+overview.jobs.filter(j=>j.status==="error").length);
    table("todayRows",heads,rows(today,true));table("scheduleRows",heads,rows(overview.schedule));
    table("recentJobs",["job","status","time","actions"],overview.jobs.slice(0,12).map(j=>[j.idea,pill(j.status),date(j.created),btn(t("open"),async()=>{await go("studio");$("jobSelect").value=j.id;await loadJob(j.id);})]));
    choices("jobSelect",[["",t("none")],...overview.jobs.map(j=>[j.id,j.idea+" · "+t("state_"+j.status)])]);
    choices("scheduleJob",[["",t("none")],...overview.jobs.filter(j=>j.status==="rendered"&&!j.is_scheduled).map(j=>[j.id,j.idea])]);
    if(activeJob){const latest=overview.jobs.find(j=>j.id===activeJob.id);if(latest)jobStatus({...activeJob,status:latest.status,is_scheduled:latest.is_scheduled});}
  }catch(error){health("healthServer","server_offline",false);throw error;}
}
async function loadSkills(){
  skills=await api("/skills");const previous=selected("jobSkills");$("jobSkills").replaceChildren();
  for(const s of skills.filter(s=>s.enabled))$("jobSkills").append(check(s.id,s.title,previous.includes(s.id)));
  const list=$("skillList");list.replaceChildren();
  for(const s of skills){const b=btn(s.title,()=>editSkill(s),"skill-card"+(editingSkill===s.id?" selected":""));b.append(el("small",s.id+" · "+t(s.enabled?"enabled":"disabled")),el("small",s.description));list.append(b);}
  if(!skills.length)list.append(el("p",t("empty"),"empty"));
}
function editSkill(s=null,copy=false){
  editingSkill=s&&!copy?s.id:null;$("skillId").readOnly=!!editingSkill;$("skillId").value=s?(copy?s.id.slice(0,43)+"-copy":s.id):"";
  $("skillTitle").value=s?.title||"";$("skillDescription").value=s?.description||"";$("skillEnabled").checked=s?.enabled??true;$("skillMarkdown").value=s?.markdown||"";
  text("testResult",t("no_preview"));document.querySelectorAll(".skill-card").forEach(n=>n.classList.remove("selected"));
}
function skillPayload(){return {id:$("skillId").value.trim(),title:$("skillTitle").value,description:$("skillDescription").value,enabled:$("skillEnabled").checked,markdown:$("skillMarkdown").value};}
function download(name,value){const u=URL.createObjectURL(new Blob([JSON.stringify(value,null,2)],{type:"application/json"}));const a=el("a");a.href=u;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),1000);}
async function readJSON(input){const f=input.files[0];input.value="";if(!f||f.size>200000)throw Error(t("invalid_file"));try{return JSON.parse(await f.text());}catch{throw Error(t("invalid_file"));}}
async function loadAssets(){
  const r=await api("/assets"),ext=n=>n.split(".").at(-1).toLowerCase(),v=["png","jpg","jpeg","webp","mp4","mov","mkv"],a=["wav","mp3","m4a","aac","flac","ogg"];
  for(const [id,types] of [["visual",v],["intro",v],["outro",v],["voice",a],["music",a],["font",["ttf","otf"]]])choices(id,[["",t("none")],...r.files.filter(n=>types.includes(ext(n))).map(n=>[n,n])]);
  text("assetFolder",r.folder);
}
function draftPayload(){return {idea:$("idea").value,skills:selected("jobSkills")};}
function preview(r,target,tokens){text(target,r.prompt);if(tokens)text(tokens,t("estimated")+" "+r.estimated_tokens);}
async function saveJob(){
  if(!activeJob)throw Error(t("choose_job"));
  const original=activeJob;
  const payload={script:$("scriptText").value,caption:$("captionText").value,hashtags:$("hashtagsText").value};
  if(Object.keys(payload).every(k=>payload[k].trim()===original[k]))return original;
  const j=await api("/jobs/"+original.id,"PUT",payload);
  if(activeJob?.id===original.id)jobStatus(j);
  return j;
}
function updateVault(){
  const parent=$("vaultStatus");parent.replaceChildren();
  for(const [name,exists] of Object.entries(config.vault)){const n=el("div",undefined,"row wrap");n.append(el("span",providers[name]||name),el("span",t(exists?"key_present":"key_missing"),"pill "+(exists?"good":"")));parent.append(n);}
}
function defaults(force=false){
  if(force||!$("scheduleTime").value){let day=overview?.server_time.slice(0,10)||new Date().toISOString().slice(0,10),time=config.settings.default_time;
    if(overview&&overview.server_time.slice(11,16)>=time)day=new Date(Date.parse(day+"T00:00:00Z")+86400000).toISOString().slice(0,10);
    $("scheduleTime").value=day+"T"+time;$("jitter").value=config.settings.jitter_max;
  }
}
async function loadSettings(fill=false){
  config=await api("/settings");updateVault();text("dataFolder",config.data_folder);
  await ffmpegStatus();
  choices("provider",config.secrets.map(n=>[n,providers[n]||n]));
  const p=$("platformChoices"),prior=selected("platformChoices"),initial=!p.childNodes.length;p.replaceChildren();
  for(const name of Object.keys(platforms))p.append(check(name,platforms[name]+" · "+t(config.settings.channels[name].mode),initial||prior.includes(name)));
  if(fill){
    const s=config.settings;$("language").value=s.language;$("defaultTime").value=s.default_time;$("defaultJitter").value=s.jitter_max;$("openUpload").checked=s.open_upload;
    const parent=$("channelSettings");parent.replaceChildren();
    for(const name of Object.keys(platforms)){
      const sect=el("div",undefined,"channel-line"),grid=el("div",undefined,"form-grid"),l=el("div"),m=el("div"),lab=el("label",t("channel_label")),lab2=el("label",t("method"));
      const input=el("input");input.id="label-"+name;input.maxLength=100;input.value=s.channels[name].label;lab.htmlFor=input.id;
      const select=el("select");select.id="mode-"+name;lab2.htmlFor=select.id;
      for(const mode of ["quick","api"]){const o=el("option",t(mode));o.value=mode;select.append(o);}select.value=s.channels[name].mode;
      l.append(lab,input);m.append(lab2,select);grid.append(l,m);sect.append(el("strong",platforms[name]),grid);parent.append(sect);
    }
  }
  defaults();
}
async function ffmpegStatus(){const r=await api("/ffmpeg");const bundled=r.source==="bundled"||r.source==="bundled_missing";text("ffmpegState",t(bundled?(r.available?"ffmpeg_bundled":"ffmpeg_bundled_missing"):(r.available?"install_done":"install_"+r.state)));$("installFfmpeg").disabled=bundled||r.available||r.state==="installing";}
async function loadLogs(){const r=await api("/logs");table("logRows",["time","level","event","detail"],r.map(x=>[date(x.at),x.level,x.event,x.detail]));}
function bind(id,fn){$(id).addEventListener("click",()=>run(async()=>{const button=$(id);if(button.dataset.busy)return;button.dataset.busy="1";try{await fn();}finally{delete button.dataset.busy;}}));}
function wire(){
  document.querySelectorAll("[data-view]").forEach(n=>n.addEventListener("click",()=>run(()=>go(n.dataset.view))));
  document.querySelectorAll("[data-goto]").forEach(n=>n.addEventListener("click",()=>run(()=>go(n.dataset.goto))));
  $("jobSelect").addEventListener("change",()=>run(()=>loadJob($("jobSelect").value)));
  bind("previewPrompt",async()=>preview(await api("/preview","POST",draftPayload()),"promptText","tokens"));
  $("aiProvider").addEventListener("change",aiChoice);
  bind("createDraft",async()=>{const p={...draftPayload(),provider:$("aiProvider").value,model:$("aiModel").value};preview(await api("/preview","POST",p),"promptText","tokens");if(p.provider!=="mock"&&!window.confirm(t("ai_consent")))return;p.consent=true;const j=await api("/jobs","POST",p);await refresh();$("jobSelect").value=j.id;await loadJob(j.id);notice(t("created"));});
  bind("makeVoice",async()=>{if(!window.confirm(t("tts_consent")))return;const r=await api("/voice","POST",{consent:true,text:$("scriptText").value,model:$("ttsModel").value,voice:$("ttsVoice").value});await loadAssets();$("voice").value=r.file;notice(t("voice_created"));});
  bind("transcribeVoice",async()=>{if(!window.confirm(t("asr_consent")))return;const job=activeJob?.id,r=await api("/transcribe","POST",{consent:true,file:$("voice").value,model:$("asrModel").value});if(activeJob?.id===job&&!$("scriptText").readOnly){$("scriptText").value=r.text;notice(t("transcript_ready"));}else notice(t("operation_failed"));});
  bind("connectYoutube",()=>{if(window.confirm(t("oauth_consent")))$("oauthFile").click();});
  $("oauthFile").addEventListener("change",()=>run(async()=>{const client=await readJSON($("oauthFile"));if(!client?.installed)throw Error(t("oauth_note"));notice(t("oauth_wait"));config.vault=await api("/oauth/youtube","POST",{client,consent:true});updateVault();notice(t("saved"));}));
  bind("installFfmpeg",async()=>{if(!window.confirm(t("ffmpeg_confirm")))return;const r=await api("/ffmpeg","POST",{consent:true});text("ffmpegState",t("install_"+r.state));});
  bind("saveJob",async()=>{await saveJob();await refresh();notice(t("saved"));});
  bind("renderJob",async()=>{const j=await saveJob(),p={duration:Number($("duration").value),border:$("border").checked,font_name:$("fontName").value};for(const k of ["visual","voice","music","intro","outro","font"])p[k]=$(k).value;await api("/jobs/"+j.id+"/render","POST",p);if(activeJob?.id===j.id)jobStatus({...j,status:"rendering"});await refresh();notice(t("render_started"));});
  bind("refreshAssets",async()=>{await loadAssets();notice(t("saved"));});
  bind("newSkill",()=>editSkill());
  bind("saveSkill",async()=>{const s=await api(editingSkill?"/skills/"+editingSkill:"/skills",editingSkill?"PUT":"POST",skillPayload());editSkill(s);await loadSkills();notice(t("saved_skill"));});
  bind("copySkill",()=>{if(!editingSkill)throw Error(t("choose_skill"));editSkill(skillPayload(),true);notice(t("copy_note"));});
  bind("exportSkill",()=>{if(!editingSkill)throw Error(t("choose_skill"));if(window.confirm(t("export_warning"))){const s=skills.find(x=>x.id===editingSkill);download(s.id+".json",s);}});
  bind("importSkill",()=>$("skillFile").click());
  $("skillFile").addEventListener("change",()=>run(async()=>{const s=await readJSON($("skillFile"));if(!s||typeof s!=="object"||Array.isArray(s))throw Error(t("invalid_file"));const v=await api("/skills","POST",{id:s.id,title:s.title,description:s.description,enabled:s.enabled,markdown:s.markdown});editSkill(v);await loadSkills();notice(t("saved_skill"));}));
  bind("testSkill",async()=>{if(!editingSkill)throw Error(t("choose_skill"));preview(await api("/preview","POST",{idea:$("testIdea").value,skills:[editingSkill]}),"testResult");});
  bind("scheduleBatch",async()=>{await api("/schedule","POST",{job_id:$("scheduleJob").value,time:$("scheduleTime").value,platforms:selected("platformChoices"),jitter_max:Number($("jitter").value)});await refresh();notice(t("scheduled"));});
  bind("saveSettings",async()=>{
    const channels={};for(const name of Object.keys(platforms))channels[name]={label:$("label-"+name).value,mode:$("mode-"+name).value};
    const p={language:$("language").value,default_time:$("defaultTime").value,jitter_max:Number($("defaultJitter").value),open_upload:$("openUpload").checked,channels};
    const old=config.settings.language;await api("/settings","PUT",p);if(old!==p.language){location.reload();return;}await loadSettings(true);defaults(true);notice(t("saved"));
  });
  bind("saveSecret",async()=>{const input=$("secretInput");try{config.vault=await api("/vault/"+$("provider").value,"PUT",{value:input.value});updateVault();notice(t("saved"));}finally{input.value="";}});
  bind("deleteSecret",async()=>{if(window.confirm(t("delete_question"))){config.vault=await api("/vault/"+$("provider").value,"DELETE",{});updateVault();notice(t("saved"));}});
  bind("exportPreset",async()=>download("creator-studio-preset.json",await api("/preset")));
  bind("importPreset",()=>$("presetFile").click());
  $("presetFile").addEventListener("change",()=>run(async()=>{const old=config.settings.language,s=await api("/preset","PUT",await readJSON($("presetFile")));if(s.language!==old){location.reload();return;}await loadSettings(true);defaults(true);notice(t("saved"));}));
  bind("refreshLogs",loadLogs);
}
async function init(){
  const b=await api("/bootstrap");token=b.token;const r=await fetch("/i18n/"+b.language+".json");if(!r.ok)throw Error("Missing i18n dictionary");
  dict=await r.json();translate(b.language);clock(b.server_time);wire();await loadSkills();await loadAssets();await loadSettings(true);await refresh();defaults(true);
  setInterval(()=>run(async()=>{await refresh(false);if(view==="logs")await loadLogs();if(view==="settings")await ffmpegStatus();}),5000);
}
run(init);
