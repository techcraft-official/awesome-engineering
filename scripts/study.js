// Reading state stays in this browser. Only valid lesson slugs enter a list.
memory.done=getList("done");
let groups=[];
try {
  const stored=JSON.parse(localStorage.getItem("tc_groups")||"[]");
  if(Array.isArray(stored)) groups=stored.filter(g=>typeof g?.name==="string" && Array.isArray(g.slugs))
    .map(g=>({name:g.name.slice(0,45),slugs:[...new Set(g.slugs.filter(s=>bySlug.has(s)))]}));
} catch {}
function persistGroups(){
  try{localStorage.setItem("tc_groups",JSON.stringify(groups));}
  catch{showToast(label("Chỉ lưu trong tab này","Saved in this tab only"))}
}
function tally(path){return path.slugs.filter(s=>memory.done.includes(s)).length}
function studyShelf(){
  const L=label;
  const now=new Date();
  const daily=repos[Math.floor(Date.UTC(now.getFullYear(),now.getMonth(),now.getDate())/86400000)%repos.length];
  const last=memory.recent.find(s=>s!==activeSlug&&!memory.done.includes(s));
  const next=memory.recent.length && readingPath(memory.recent[0]).slugs.find(s=>s!==activeSlug&&!memory.done.includes(s));
  const resume=last||next;
  return '<details id="shelf-study"><summary>'+L("Tiến độ","Progress")+' · '+memory.done.length+'/'+repos.length+'</summary><div>'+
    '<p>'+L("Lưu trên trình duyệt này. Mở bài để đánh dấu đã học hoặc tạo bộ sưu tập.","Saved in this browser. Open a lesson to mark it complete or create a collection.")+'</p>'+
    (resume?'<b>'+L("Học tiếp","Continue")+'</b>'+guideLink(resume,"resume"):"")+
    '<b>'+L("Bài hôm nay","Today’s lesson")+'</b>'+guideLink(daily.slug,"daily")+
    '<button type="button" class="btn" id="tc-export">'+L("Xuất tiến độ JSON","Export progress as JSON")+'</button>'+
    groups.map((g,i)=>'<details><summary>'+esc(g.name)+' ('+g.slugs.length+')</summary>'+
      g.slugs.map(s=>guideLink(s,"collection")).join("")+
      (!g.slugs.length?'<button type="button" class="btn" data-empty="'+i+'">'+L("Bỏ nhóm trống","Remove empty group")+'</button>':"")+'</details>').join("")+
    '</div></details>';
}
function bindShelf(){
  el("tc-export").onclick=()=>{
    const contents={version:1,completed:memory.done,saved:memory.saved,collections:groups,
      paths:payload.paths.map(p=>({title:p[lang],done:tally(p),total:p.slugs.length}))};
    const link=document.createElement("a");
    link.href=URL.createObjectURL(new Blob([JSON.stringify(contents,null,2)],{type:"application/json"}));
    link.download="techcraft-progress.json";link.click();
    setTimeout(()=>URL.revokeObjectURL(link.href),1000);
  };
  el("shelf-study").querySelectorAll("[data-empty]").forEach(b=>b.onclick=()=>{
    const i=Number(b.dataset.empty);
    if(groups[i]?.slugs.length===0){groups.splice(i,1);persistGroups();renderShelf();renderGroups()}
  });
}
function renderGroups(){
  const target=el("tc-groups");
  if(!target)return;
  target.innerHTML=groups.map((g,i)=>'<label><input type="checkbox" data-group="'+i+'" '+(g.slugs.includes(activeSlug)?'checked':'')+'> '+esc(g.name)+'</label>').join("");
  target.onchange=e=>{
    const g=groups[Number(e.target.dataset.group)];
    if(!g)return;
    g.slugs=g.slugs.filter(s=>s!==activeSlug);
    if(e.target.checked)g.slugs.unshift(activeSlug);
    persistGroups();renderShelf();
  };
}
function bindStudy(r,box){
  const L=label,tools=box.querySelector(".lesson-tools"),path=readingPath(r.slug);
  const out=box.querySelector(".lesson-path");
  const summary=document.createElement("p");
  summary.className="study-progress";out.after(summary);
  tools.insertAdjacentHTML("beforeend",'<button class="btn" id="tc-complete" type="button"></button>');
  tools.parentNode.insertAdjacentHTML("afterend",'<details class="tc-group-box"><summary>'+L("Bộ sưu tập của tôi","My collections")+'</summary>'+
    '<div id="tc-groups"></div><form id="group-form"><input maxlength="45" placeholder="'+L("Tên bộ sưu tập","Collection name")+'" aria-label="'+L("Tên bộ sưu tập","Collection name")+'" required>'+
    '<button class="btn">'+L("Tạo và thêm bài","Create and add")+'</button></form></details>');
  renderGroups();
  el("group-form").onsubmit=e=>{
    e.preventDefault();
    const input=e.target.querySelector("input"),name=input.value.trim();
    if(!name)return;
    let g=groups.find(g=>g.name.toLowerCase()===name.toLowerCase());
    if(!g){g={name,slugs:[]};groups.unshift(g)}
    if(!g.slugs.includes(r.slug))g.slugs.push(r.slug);
    input.value="";persistGroups();renderGroups();renderShelf();
  };
  const done=el("tc-complete");
  function refresh(){
    const yes=memory.done.includes(r.slug);
    done.textContent=yes?L("Đã học ✓","Completed ✓"):L("Đánh dấu đã học","Mark complete");
    done.setAttribute("aria-pressed",String(yes));
    summary.innerHTML='<progress value="'+tally(path)+'" max="'+path.slugs.length+'" aria-label="'+esc(path[lang])+'"></progress> '+tally(path)+' / '+path.slugs.length+' '+L("bài đã học","completed");
  }
  refresh();
  done.onclick=()=>{
    putList("done",memory.done.includes(r.slug)?memory.done.filter(s=>s!==r.slug):[r.slug,...memory.done]);
    refresh();renderShelf();
  };
  const share=document.createElement("button");
  share.type="button";share.className="btn";share.textContent=L("Chia sẻ tình huống","Share scenario");
  tools.append(share);
  share.onclick=async()=>{
    const text=r["scenario_"+lang], url=guideUrl(r.slug);
    try{
      if(navigator.share)await navigator.share({title:r["title_"+lang],text,url});
      else {await navigator.clipboard.writeText(text+"\n"+url);showToast(L("Đã sao chép tình huống và link","Scenario and link copied"))}
    }catch(e){
      if(e.name==="AbortError")return;
      const manual=el("manual-link");manual.value=text+" "+url;manual.hidden=false;manual.focus();manual.select();
    }
  };
  if(!r.worked)return;
  const c=r.worked[lang],choices=[c.correct,c.incorrect];
  if(r.order%2===0)choices.reverse();
  const card=document.createElement("details");
  card.className="study-card";
  card.innerHTML='<summary>'+L("Xem bài giải từng bước","Work through the example")+'</summary>'+
    '<div class="study-body"><div class="tc-flow">'+c.flow.split(" → ").map(x=>'<span>'+esc(x)+'</span>').join('<i aria-hidden="true">→</i>')+'</div>'+
    [L("Cách làm ban đầu","First approach"),L("Điều chỉnh","Revised approach"),L("Đánh đổi và kiểm chứng","Trade-offs and checks")].map((title,i)=>
    '<h3>'+title+'</h3><p>'+esc([c.baseline,c.change,c.cost][i])+'</p>').join("")+
    '<fieldset><legend>'+esc(c.question)+'</legend>'+choices.map(x=>'<button class="btn" type="button">'+esc(x)+'</button>').join("")+
    '<p role="status"></p></fieldset></div>';
  box.querySelector(".spot-next-meta").before(card);
  card.querySelectorAll("button").forEach((b,i)=>b.onclick=()=>{
    const correct=choices[i]===c.correct;
    card.querySelector('[role="status"]').textContent=(correct?L("Đúng. ","Correct. "):L("Thử lại. ","Try again. "))+c.reason;
    card.querySelectorAll("button").forEach(item=>item.setAttribute("aria-pressed",String(item===b)));
  });
}
