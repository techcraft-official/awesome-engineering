// Resolve only explicit topics. Keep broad searches focused on the free directory.
function findResources(){
  const q=searchable(query);
  if(!q || activeCat!=="all" || activeLevel!=="all")return "";
  const group=resources.find(row=>[row[1],...row[5]].some(key=>searchable(key)===q));
  const courseMatch=courses.filter(c=>[c[0],"Udemy "+c[0]].some(key=>searchable(key)===q));
  const all=q==="udemy";
  if(!group&&!all&&!courseMatch.length)return "";
  const selected=all?courses:courseMatch.length?courseMatch:courses.filter(c=>c[2]===group?.[0]);
  const sample=group?.[4] || selected[0]?.[3];
  const external=(url,tag,name,detail)=>'<a href="'+esc(url)+'" target="_blank" rel="noopener noreferrer"><small>'+esc(tag)+' ↗</small><strong>'+esc(name)+'</strong>'+esc(detail)+'</a>';
  const parts=[];
  if(bySlug.has(sample))parts.push('<a class="resource-free" data-guide="'+sample+'" data-origin="search" href="'+guideUrl(sample)+'"><small>'+label("Bài thực hành miễn phí","Free exercise")+' →</small><strong>'+esc(bySlug.get(sample)["title_"+lang])+'</strong></a>');
  if(group)parts.push(external("https://www.patreon.com/collection/"+group[0],label("Dev Insider","Dev Insider · VI"),group[1],label(group[2],group[3])));
  for(const [title,url] of selected){
    const link=courseUrl(url);
    parts.push(external(link,"Udemy · "+(link.endsWith("-en")?"EN":"VI"),title,label("Xem giáo trình và học phí","View syllabus and price")));
  }
  return '<section class="resource-matches"><h3>'+label("Gợi ý theo chủ đề","Related resources")+'</h3>'+parts.join("")+'</section>';
}
