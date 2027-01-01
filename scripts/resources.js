// Normalize course intent without keeping the visitor's search text.
function rememberTopic(kind,value){
  try{
    const key="tc_focus_v2";
    const records=JSON.parse(localStorage.getItem(key)||"{}")||{};
    if(records[kind]?.value===value && Date.now()-records[kind].at<15000 &&
       Object.values(records).every(item=>item.at<=records[kind].at))return;
    records[kind]={value,at:Date.now()};
    localStorage.setItem(key,JSON.stringify(records));
  }catch{}
}
function exactRepo(q){
  return q && repos.find(r=>searchable(r.slug)===q || searchable(r.repository)===q);
}
function findResources(){
  const raw=searchable(query);
  if(!raw||activeCat!=="all"||activeLevel!=="all")return "";
  // An exact repository should keep its own action above all recommendations.
  if(exactRepo(raw))return "";
  const topic=(href,title,tag)=>'<section class="resource-matches"><a class="resource-free" href="'+esc(href)+'"><small>'+esc(tag)+' →</small><strong>'+esc(title)+'</strong></a></section>';
  if(["dev insider","devinsider","patreon"].includes(raw))
    return topic(hubUrl()+"#dev-insider",label("Chọn trong 18 bộ bài","Browse 18 collections in Vietnamese"),"Dev Insider");
  const docs=[
    [["mvcc","vacuum","autovacuum","delete","xoa du lieu"],"database-internals/02-mvcc-and-autovacuum/README.md","MVCC · Vì sao DELETE chưa trả dung lượng?","MVCC · Why disk space stays allocated after DELETE"],
    [["lock","locks","blocking","postgres lock","postgresql lock","khoa postgres"],"engineering-cheatsheets/cheatsheets/postgresql-production-queries.md","PostgreSQL · Tìm transaction giữ lock","PostgreSQL · Find the blocking transaction"],
    [["outbox","transactional outbox","cdc"],"distributed-systems-patterns/patterns/02-transactional-outbox-cdc.md","Ghi dữ liệu và phát sự kiện với Outbox","Store data and publish events with an outbox"]
  ].find(d=>d[0].includes(raw));
  if(docs){
    const [repo,...path]=docs[1].split("/");
    return topic("https://github.com/techcraft-official/"+repo+"/blob/main/"+path.join("/"),label(docs[2],docs[3]),label("Tài liệu TechCraft · GitHub","TechCraft guide · GitHub · VI"));
  }
  const q=raw.replace(/\b(udemy|khoa hoc|khoa|online|video|course|courses|hoc|dev insider)\b/g," ").replace(/ +/g," ").trim()||raw;
  const exact=text=>resources.find(row=>[row[1],...row[5]].some(k=>searchable(k)===text));
  const group=exact(raw)||exact(q);
  const courseMatch=courses.filter(c=>searchable(c[0])===q);
  const all=raw==="udemy";
  if(!group&&!all&&!courseMatch.length)return "";
  const selected=all?courses:courseMatch.length?courseMatch:courses.filter(c=>c[2]===group?.[0]||group?.[0]===2555584&&c[2]===2115129);
  const sample=group?.[4] || selected[0]?.[3];
  if(group)rememberTopic("search",group[0]);
  const external=(url,tag,name,detail)=>'<a href="'+esc(url)+'" target="_blank" rel="noopener noreferrer"><small>'+esc(tag)+' ↗</small><strong>'+esc(name)+'</strong>'+esc(detail)+'</a>';
  const parts=[];
  if(!all && bySlug.has(sample))parts.push('<a class="resource-free" data-guide="'+sample+'" data-origin="search" href="'+guideUrl(sample)+'"><small>'+label("Bài thực hành miễn phí","Free exercise")+' →</small><strong>'+esc(bySlug.get(sample)["title_"+lang])+'</strong></a>');
  if(group)parts.push(external("https://www.patreon.com/collection/"+group[0],label("Dev Insider","Dev Insider · VI"),group[1],label(group[2],group[3])));
  for(const [title,url] of (all && lang==="en" ? [...selected].sort((a,b)=>Number(b[1].endsWith("/payment-udemy"))-Number(a[1].endsWith("/payment-udemy"))) : selected)){
    const link=courseUrl(url);
    parts.push(external(link,"Udemy · "+(link.endsWith("-en")?"EN":"VI"),title,label("Xem giáo trình và học phí","View syllabus and price")));
  }
  return '<section class="resource-matches"><h3>'+label("Gợi ý theo chủ đề","Related resources")+'</h3>'+parts.join("")+'</section>';
}
