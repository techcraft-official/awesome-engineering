// Deterministic teaching models. No network requests or real workload.
const labKeys = {
  "system-design-primer":"cache", "developer-roadmap":"pool", "public-apis":"retry",
  "awesome-microservices":"retry", "eng-practices":"retry"
};
const challenges=labs.map(l=>l.slug);
for(const item of labs)if(item.range)labKeys[item.slug]=item.id;
const modelValue={
  stampede:n=>Math.ceil(10000/n),
  "index-scan":n=>4+n*4,
  "replica-lag":n=>Math.max(0,800-n),
  "rate-limit":n=>100*n,
  queue:n=>Math.max(0,600+(90-20*n)*60),
  "load-balancer":n=>Math.max(0,900-(n-1)*150),
  idempotency:n=>n>45?1:2
};
function labUrl(slug) {
  const spec=labs.find(item=>item.slug===slug);
  return spec ? "/playgrounds/"+spec.id+"/"+lang+"/" : guideUrl(slug)+"#lab";
}
function openLessonMode(slug,lab){
  activeSlug=slug;
  history.pushState(visitState(slug),"",lab ? labUrl(slug) : buildUrlString());
  renderSpotlight();
  updateDocTitle();
  window.scrollTo({top:0,behavior:"instant"});
  el("spotlight").querySelector("h1").focus({preventScroll:true});
}
// Preserve help usage and assignments across in-page language changes.
const attempts=new Map();
function labVariant(){
  try {
    const stored=sessionStorage.getItem("tc_lab_cta_v1");
    if(["topic","action"].includes(stored))return stored;
    const variant=Math.random()<0.5?"topic":"action";
    sessionStorage.setItem("tc_lab_cta_v1",variant);
    return variant;
  } catch {return "topic"}
}
function mountLab(r, box) {
  const key = labKeys[r.slug];
  if (!key) return;
  const L=label, sec=" s", ms=" ms";
  const extra=labs.find(l=>l.id===key && l.range);
  const spec=extra?{
    title:extra["title_"+lang],fields:[[L(...extra.control),...extra.range,""]],
    note:L(...extra.assumption),preset:[extra.sample],
    calc:([n])=>{
      const value=modelValue[key](n);
      const exact=["queue","load-balancer","idempotency","rate-limit"].includes(key);
      const ok=exact?n===extra.sample:value<=extra.target;
      const details={
        stampede:()=>L("Số nhóm","Batches")+" = ⌈10000 / "+n+"⌉",
        "index-scan":()=>"4 + 4 × "+n,
        "replica-lag":()=>"max(0, 800 − "+n+") ms",
        "rate-limit":()=>"100 × "+n,
        queue:()=>"max(0, 600 + (90 − 20 × "+n+") × 60)",
        "load-balancer":()=>"max(0, 900 − 150 × ("+n+" − 1))",
        idempotency:()=>n+" s "+(n>45?">":"≤")+" 45 s"
      };
      return [ok,[[L(...extra.metric),value,Math.max(1,value,extra.target),""]],details[key]()+" → "+value];
    }
  }:{
    cache:{
      title:L("Khóa link trong 10 giây","Revoke a link in 10 seconds"),
      fields:[[L("TTL xác nhận quyền","Permission TTL"),1,60,1,30,sec],
        [L("Độ trễ gửi sự kiện","Delivery delay"),0,15,1,2,sec]],
      toggle:L("Mất sự kiện xóa cache","Lose invalidation event"),
      preset:[8,2,true],
      note:L("Quyền vừa được kiểm tra trước lúc khóa. Sự kiện đến sẽ xóa quyền ngay. Khi hết TTL, hệ thống phải kiểm tra lại nguồn nhất quán và dừng chuyển hướng nếu không xác minh được. Bỏ qua sai lệch đồng hồ.",
        "Assume a fresh permission just before revocation. Invalidation clears it immediately. On expiry, recheck a consistent source and deny on uncertainty. Ignore clock skew."),
      calc:([ttl,delay,lost])=>{
        const t=lost?ttl:Math.min(ttl,delay);
        return [t<=10,[[L("Cửa sổ dùng quyền cũ","Stale window"),t,60,sec],[L("Giới hạn","Limit"),10,60,sec]],
          lost?L("Khi sự kiện bị mất, TTL của quyền quyết định thời gian tối đa có thể dùng quyền cũ.","Only the permission TTL limits stale access here."):
          L("Quyền cũ hết hiệu lực ở mốc đến trước giữa TTL và sự kiện. Thử làm mất sự kiện.","The earlier of expiry and invalidation wins. Now lose the event.")];
      }
    },
    pool:{
      title:L("Bao nhiêu kết nối là đủ?","How many connections are enough?"),
      fields:[[L("Request đồng thời","Concurrent requests"),10,200,10,100,""],
        [L("Số kết nối","Connections"),1,40,1,5,""],[L("Giữ kết nối","Hold time"),10,200,10,50,ms]],
      preset:[100,10,50],
      note:L("Mọi kết nối đều sẵn sàng khi bắt đầu. Mỗi request dùng một kết nối, mất cùng thời gian và được phục vụ theo thứ tự đến. Mô hình bỏ qua chi phí mạng và giới hạn CPU của database.",
        "Start with all connections available. FIFO, one connection per request, equal hold times. Network time and database CPU limits are excluded."),
      calc:([n,c,h])=>{
        const wave=Math.ceil(Math.ceil(.95*n)/c), finish=wave*h;
        return [finish<=500,[[L("Chờ ở p95","p95 queue wait"),finish-h,Math.max(500,finish),ms],
          [L("Hoàn tất ở p95","p95 completion"),finish,Math.max(500,finish),ms]],
          L("Request ở p95 thuộc đợt "+wave+". Thử giảm thời gian giữ kết nối trước khi tăng pool.",
          "The p95 request is in wave "+wave+". Try shortening hold time before growing the pool.")];
      }
    },
    retry:{
      title:L("Kịp thử lại trong 2 giây?","Can retries fit the deadline?"),
      fields:[[L("Timeout mỗi lần","Attempt timeout"),100,1200,50,600,ms],
        [L("Số lần thử lại","Retries"),0,5,1,2,""],[L("Khoảng nghỉ cố định","Fixed backoff"),0,500,50,200,ms]],
      preset:[500,2,200],
      note:L("Tổng = (1 + số retry) × timeout + số retry × khoảng nghỉ. Chỉ thử lại khi thao tác an toàn để lặp và còn đủ ngân sách. Với HTTP 429, cần tôn trọng Retry-After. Không mô phỏng jitter.",
        "Total = (1 + retries) × timeout + retries × backoff. Retry only when safe and within the remaining budget. Respect Retry-After on HTTP 429. Jitter is excluded."),
      calc:([t,n,b])=>{
        const total=(n+1)*t+n*b, scale=Math.max(total,2000);
        return [total<=2000,[[L("Thời gian tối đa","Worst case"),total,scale,ms],
          [L("Ngân sách","Budget"),2000,scale,ms]],
          L("Mỗi 100 yêu cầu gốc có thể tạo tới "+100*(n+1)+" lần gọi. Giảm số lần thử để tránh làm quá tải dịch vụ.",
          "Every 100 initial requests can generate up to "+100*(n+1)+" calls. Reduce attempts to protect the service.")];
      }
    }
  }[key];
  const index=extra?labs.indexOf(extra):["cache","pool","retry"].indexOf(key);
  const related = ["cache","stampede","connection-pool","index-scan","replica-lag",
    "load-balancer","rate-limit","queue","retry","idempotency"];
  const pos=related.indexOf(labs[index].id);
  const nextId=related[(pos+1)%related.length];
  const nextIndex=pos<0 ? (index+1)%labs.length : labs.findIndex(l=>l.id===nextId);
  const next=challenges[nextIndex];
  const name=[L("Cache","Cache"),L("Connection pool","Connection pool"),L("Retry","Retry"),...labs.slice(3).map(l=>l["title_"+lang])];
  const prompt=extra?extra["summary_"+lang]:[
    L("URL được lưu 1 giờ. Hãy kéo TTL xác nhận quyền để khóa link trong 10 giây, kể cả khi mất sự kiện xóa cache.",
      "The URL is cached for an hour. Adjust the permission TTL to revoke it within 10 seconds even if invalidation is lost."),
    L("100 request đến cùng lúc, mỗi lượt giữ kết nối 50 ms. Tìm số kết nối ít nhất để 95 request xong trong 500 ms.",
      "100 requests arrive together and hold a connection for 50 ms each. Find the smallest pool that finishes 95 in 500 ms."),
    L("Kéo timeout để 3 lần gọi và 2 khoảng nghỉ 200 ms vừa trong 2 giây.",
      "Fit 3 calls and two 200 ms pauses into 2 seconds. Adjust the timeout.")
  ][index];
  const hints=[
    L("Nếu máy chủ bỏ lỡ thông báo, thời gian gửi thông báo còn tác dụng không?","If the event never arrives, does delivery time matter?"),
    L("Trong 500 ms, mỗi kết nối phục vụ được bao nhiêu lượt 50 ms?","How many 50 ms requests can one connection handle in 500 ms?"),
    L("Trừ thời gian nghỉ khỏi 2.000 ms rồi chia cho tổng số lần gọi.","Subtract the pauses from 2,000 ms before dividing by the total number of attempts.")
  ];
  const answer=extra?L(...extra.answer):[
    L("Giữ nguyên TTL của URL. Đặt TTL xác nhận quyền tối đa 10 giây, chẳng hạn 8 giây để chừa biên an toàn. Thời hạn càng ngắn càng phải kiểm tra quyền thường xuyên.",
      "Keep the URL TTL. Limit the permission TTL to 10 seconds or less. Eight seconds leaves a margin at the cost of more checks."),
    "", // The pool solution depends on the selected load and hold time.
    L("Với 2 lần retry, trừ hai khoảng nghỉ 200 ms còn 1.600 ms cho 3 lần gọi. Mỗi lần tối đa khoảng 533 ms. Thanh trượt có bước 50 ms nên chọn 500 ms, tổng 1.900 ms.",
      "With two retries, subtract two 200 ms pauses. That leaves 1,600 ms for three attempts, about 533 ms each. The largest 50 ms step that fits is 500 ms, totaling 1,900 ms.")
  ][index];
  if(location.hash!=="#lab" && !location.pathname.startsWith("/playgrounds/")){
    const a=document.createElement("a");
    a.href=labUrl(r.slug);a.className="lab-start";
    a.innerHTML='<span>'+L("Mở Playground","Open playground")+'</span><span aria-hidden="true">→</span>';
    a.onclick=e=>{if(!e.ctrlKey&&!e.metaKey&&!e.shiftKey&&!e.altKey){e.preventDefault();openLessonMode(r.slug,true)}};
    box.querySelector(".md-alert-important p").after(a);
    return;
  }
  document.body.classList.add("lab-mode");
  const lab=document.createElement("section");
  lab.id="lab";lab.className="tc-lab";
  lab.dataset.labId=key==="pool"?"connection-pool":key;
  if(!attempts.has(r.slug)) attempts.set(r.slug,{seen:new Set(),method:"self",variant:labVariant()});
  const attempt=attempts.get(r.slug);
  lab.dataset.variant=attempt.variant;
  lab.dataset.method=attempt.method;
  function once(action){
    if(attempt.seen.has(action))return;
    attempt.seen.add(action);
    report("tc_lab_"+action,r.slug);
  }
  function noteProgress(method){
    const rank={viewed:1,hint:2,self:3};
    try{
      const id=lab.dataset.labId;
      const previous=JSON.parse(localStorage.getItem("tc_lab_results_v2")||"{}");
      const results=previous && typeof previous==="object" && !Array.isArray(previous)?previous:{};
      if((rank[results[id]]||0)<rank[method]){
        results[id]=method;
        localStorage.setItem("tc_lab_results_v2",JSON.stringify(results));
      }
    }catch{}
  }
  function assist(method){
    rememberTopic("lab",lab.dataset.labId);
    if(method==="solution"||method==="sample")noteProgress("viewed");
    const order=["self","hint","solution","sample"];
    if(order.indexOf(method)>order.indexOf(attempt.method))attempt.method=method;
    lab.dataset.method=attempt.method;
    once(method);
  }
  const field=i=>{
    const [title,min,max,step,value,unit]=spec.fields[i];
    return '<label class="lab-field"><span>'+title+'</span><b></b><input aria-label="'+title+'" data-slot="'+i+'" type="range" min="'+min+'" max="'+max+'" step="'+step+'" value="'+value+'"></label>';
  };
  lab.innerHTML=`
    <div class="lab-bar"><a id="lab-back" href="${guideUrl(r.slug)}">← ${L("Xem bài nền","Background guide")}</a>
      <span>${L("Thử thách","Challenge")} · ${index+1} / ${labs.length}</span></div>
    <h1 tabindex="-1">${spec.title}</h1><p class="lab-task">${prompt}</p>
    <div class="lab-grid">
      <div class="lab-inputs">
        <div class="lab-row"><strong>${L("Kéo để thử","Drag to try")}</strong><button type="button" id="lab-reset">↺ ${L("Đặt lại","Reset")}</button></div>
        ${extra?field(0):key==="cache"?field(0)+'<label class="lab-check"><input type="checkbox" checked> '+spec.toggle+'</label><div id="delivery" hidden>'+field(1)+'</div>':
          key==="pool"?field(1)+'<details class="pool-extra"><summary>'+L("Đổi tải và thời gian giữ","Change load and hold time")+'</summary>'+field(0)+field(2)+'</details>':
          field(0)+'<details class="pool-extra"><summary>'+L("Đổi số lần thử và khoảng nghỉ","Change retries and backoff")+'</summary>'+field(1)+field(2)+'</details>'}
      </div>
      <div class="lab-result" role="status" aria-atomic="true"></div>
    </div>
    <div id="lab-success" hidden></div>
    <details class="lab-hint"><summary>${L("Xem gợi ý","Show hint")}</summary><p>${extra?L(...extra.hint):hints[index]}</p></details>
    <details class="lab-answer"><summary>${L("Xem lời giải của TechCraft","TechCraft’s solution")}</summary>
      <p>${answer}</p><p class="lab-why"></p><p class="lab-note">${spec.note}</p>
      <button type="button" id="lab-example" class="btn">${L("Dùng cấu hình mẫu","Load sample settings")}</button>
    </details>
    <details class="lab-community"><summary>${L("Góp ý hoặc gửi cách giải khác","Share feedback or another solution")}</summary>
      <p>${L("Nêu cấu hình, kết quả và giả định bạn muốn thay đổi. Chỉ dùng dữ liệu giả lập.","Describe the settings, result and the assumption you would change. Use synthetic data only.")}</p>
      <a href="https://github.com/techcraft-official/awesome-engineering/issues/new?title=${encodeURIComponent('[Playground] '+spec.title)}" target="_blank" rel="noopener noreferrer">${L("Mở bản nháp trên GitHub","Draft a GitHub issue")} ↗</a>
    </details>
    <a id="lab-next" href="${labUrl(next)}">${L("Thử thách tiếp theo","Next challenge")} · ${name[nextIndex]} →</a>`;
  const cta=box.querySelector(".spot-next-step");
  if(cta){
    const success=lab.querySelector("#lab-success");
    const deep=cta.querySelector(".btn-insider-solid");
    if(deep){
      const current=labs.find(item=>item.id===lab.dataset.labId);
      const question=current.next_question[lang];
      const follow=current.follow_up || r.follow_up;
      if(current.follow_up)deep.href=follow.url;
      const title = "P"+String(follow.part).padStart(2,"0")+" · "+follow[lang];
      success.innerHTML='<p class="lab-proof"></p><p class="lab-boundary lab-note"></p><p class="lab-question"></p>';
      success.querySelector(".lab-boundary").textContent=spec.note;
      success.querySelector(".lab-question").textContent=question;
      deep.textContent=attempt.variant==="action"
        ? L("Đọc trên Dev Insider · ","Read in Vietnamese · Dev Insider · ")+title+" ↗"
        : title+L(" · Dev Insider ↗"," · Dev Insider (VI) ↗");
      success.append(deep);
      const more={
        "stampede":[["https://github.com/techcraft-official/system-design-visualized/blob/main/diagrams/01-caching-strategies.md","Xem sơ đồ cache","Cache diagram · VI"],["https://github.com/techcraft-official/production-incident-handbook/tree/main/production-failure-labs","Chạy lab stampede · 8 → 1","Run the stampede lab · 8 → 1"]],
        "idempotency":[["/cases/payment-pending/"+lang+"/","Thử phát lại webhook","Replay a webhook"]],
        "connection-pool":[["/cases/connection-pool/"+lang+"/","Thử giảm thời gian giữ kết nối","Try a shorter connection hold"]]
      }[current.id];
      for (const [href,vi,en] of more||[]){
        const a=document.createElement("a");
        a.href=href;
        if(href.startsWith("https:")){a.target="_blank";a.rel="noopener noreferrer"}
        a.textContent=L(vi,en)+(a.target?" ↗":" →");
        a.className="lab-video";success.append(a);
      }
      const video=cta.querySelector(".btn-udemy-hl");
      if(video){
        video.className="lab-video";
        video.textContent=L("Udemy · Xem giáo trình · ","Udemy · View syllabus · ")+(video.querySelector("small")?.textContent || L("Xem giáo trình","View syllabus (VI)"))+" ↗";
        success.append(video);
      }
    }
  }
  box.replaceChildren(lab);
  const ranges=spec.fields.map((_,i)=>lab.querySelector('[data-slot="'+i+'"]'));
  const lost=lab.querySelector("input[type=checkbox]");
  const result=lab.querySelector(".lab-result");
  const panel=document.createElement("div");
  panel.className="lesson-tools";
  panel.innerHTML='<button class="btn" type="button">'+L("Chia sẻ kết quả","Share result")+'</button><textarea hidden readonly rows="4" aria-label="'+L("Kết quả","Result")+'"></textarea><span role="status"></span>';
  const status=panel.querySelector("span"), fallback=panel.querySelector("textarea");
  el("lab-success").append(panel);
  const nextLink=el("lab-next"), nextHome=document.createComment("next challenge");
  nextLink.before(nextHome);
  panel.querySelector("button").onclick=async()=>{
    const config=ranges.map((input,i)=>spec.fields[i][0]+" "+input.value+spec.fields[i][5]).join(", ");
    const method={self:L("Tự giải","Unaided"),hint:L("Có gợi ý","With a hint"),solution:L("Đã xem lời giải","Solution viewed"),sample:L("Dùng mẫu","Sample used")};
    const url=new URL(labUrl(r.slug),location.origin).href;
    const text=[L("Mô phỏng TechCraft","TechCraft simulation")+" · "+spec.title,method[attempt.method]+" · "+config+(lost&&lost.checked?" · "+spec.toggle:""),result.querySelector(".lab-reading").textContent+" · "+result.querySelector("p").textContent,L("Bạn thử xem!","Your turn!")].join("\n");
    try{
      if(navigator.share)await navigator.share({title:spec.title,text,url});
      else {await navigator.clipboard.writeText(text+"\n"+url);status.textContent=L("Đã sao chép","Copied");}
      report("tc_lab_share",r.slug);
    }catch(e){
      if(e.name==="AbortError")return;
      fallback.hidden=false;fallback.value=text+"\n"+url;fallback.select();
    }
  };
  function draw(interacted=false){
    fallback.hidden=true;status.textContent="";
    const values=ranges.map((input,i)=>{
      const display=input.value+spec.fields[i][5];
      input.parentNode.querySelector("b").textContent=display;
      input.setAttribute("aria-valuetext",display);
      return Number(input.value);
    });
    if(lost){values.push(lost.checked);el("delivery").hidden=lost.checked;}
    const [within,measures,why]=spec.calc(values);
    const minimum=key==="pool"?Math.ceil(Math.ceil(.95*values[0])/Math.floor(500/values[2])):0;
    const ok=extra?within:within && (key==="pool" ? values[1]===minimum : key==="cache" ? values[0]<=10 : values[1]===2 && values[2]===200);
    const impossible=key==="pool" && minimum>Number(ranges[1].max);
    const feedback=extra?(key==="rate-limit" && values[0]<2 ? L("Chưa đủ cho khách","Below client demand"):
      key==="rate-limit" && values[0]===2 ? L("Còn dư năng lực","Capacity left"):
      !within && measures[0][1]===extra.target ? L("Thử giảm thêm","Try a lower setting"):
      L("Chưa đạt · Thử lại","Not yet · Try again")):impossible ? L("Cần ít nhất "+minimum+" kết nối","At least "+minimum+" connections needed") : !within ? L("Vượt giới hạn","Over budget") :
      key==="pool" ? L("Thử giảm số kết nối","Try fewer connections") :
      key==="cache" ? L("Thử khi mất sự kiện","Test a lost event") :
      L("Đặt 2 lần retry, nghỉ 200 ms","Use 2 retries and 200 ms pauses");
    const demo=attempt.method==="solution" || attempt.method==="sample";
    const current=measures[key==="pool"?1:0][1],limit=extra?extra.target:[10,500,2000][index],unit=extra?"":index===0?sec:ms;
    result.dataset.pass=String(ok);
    result.innerHTML='<strong>'+(ok ? demo ? L("Đã xem lời giải · Đặt lại để tự thử","Solution viewed · Reset to try yourself") : attempt.method==="hint" ? L("✓ Đạt với gợi ý","✓ Solved with a hint") : L("✓ Tự giải","✓ Solved independently") : feedback)+'</strong>'+
      '<div class="lab-reading"><b>'+current+unit+'</b>'+ (extra? ' · '+L('Mục tiêu ','Target ')+limit : ' / '+limit+unit)+'</div>'+
      '<div class="lab-track" aria-hidden="true"><i style="width:'+(extra?(ok?100:Math.max(0,100-100*Math.abs(values[0]-extra.sample)/(extra.range[1]-extra.range[0]))):Math.min(100,100*current/limit))+'%"></i></div>'+
      '<p>'+measures[key==="pool"?1:0][0]+(key==="pool"?' · '+L("Chờ ","Wait ")+measures[0][1]+ms:"")+'</p>';
    let explanation=why;
    if(key==="pool"){
      const [n,,h]=values, need=Math.ceil(.95*n), slots=Math.floor(500/h), limit=Number(ranges[1].max);
      const maxHold=Math.floor(500/Math.ceil(need/limit)/10)*10;
      const task=L(n+" request đến cùng lúc, mỗi lượt giữ kết nối "+h+" ms. Tìm số kết nối ít nhất để "+need+" request xong trong 500 ms.",
        n+" requests arrive together, each holding a connection for "+h+" ms. Find the smallest pool that finishes "+need+" in 500 ms.");
      lab.querySelector(".lab-task").textContent=task;
      lab.querySelector(".lab-hint p").textContent=L("Trong 500 ms, một kết nối xử lý được bao nhiêu lượt "+h+" ms?","How many "+h+" ms requests fit into 500 ms per connection?");
      lab.querySelector(".lab-answer p").textContent=L(
        "Mỗi kết nối phục vụ tối đa "+slots+" lượt trong 500 ms. Cần làm tròn lên "+need+" / "+slots+" = "+minimum+" kết nối. Với "+(minimum-1)+" kết nối chỉ xong "+((minimum-1)*slots)+" request.",
        "Each connection can serve "+slots+" requests in 500 ms. Round "+need+" / "+slots+" up to "+minimum+" connections. With "+(minimum-1)+", only "+((minimum-1)*slots)+" finish.");
      if(impossible){
        explanation=L("Thanh kéo tối đa "+limit+" kết nối. Giảm thời gian giữ xuống "+maxHold+" ms hoặc giảm tải.",
          "The slider stops at "+limit+". Reduce hold time to "+maxHold+" ms or lower the load.");
        const tip=document.createElement("p");tip.className="lab-limit";tip.textContent=explanation;
        result.append(tip);
      }
    }
    lab.querySelector(".lab-why").textContent=extra&&ok?"":explanation;
    const proof=lab.querySelector(".lab-proof");
    if(ok && proof){
      proof.textContent=extra?why:key==="pool" ? L(
        "Mỗi kết nối xử lý được "+Math.floor(500/values[2])+" lượt. Bớt một kết nối chỉ xong "+((minimum-1)*Math.floor(500/values[2]))+" request trong 500 ms.",
        "Each connection handles "+Math.floor(500/values[2])+" requests. One fewer completes only "+((minimum-1)*Math.floor(500/values[2]))+" in 500 ms.") :
        key==="cache" ? L("Dù mất sự kiện, quyền cũ chỉ còn hiệu lực tối đa "+values[0]+" giây.","Even if the event is lost, stale access lasts at most "+values[0]+" seconds.") :
        L("3 lần gọi và 2 khoảng nghỉ","3 attempts and 2 pauses")+" · 3 × "+values[0]+" + 2 × "+values[2]+" = "+current+" ms.";
    }
    el("lab-success").hidden=!ok;
    lab.querySelector(".lab-answer .lab-note").hidden=!!(ok && proof);
    if(ok && nextLink.parentElement!==el("lab-success")) el("lab-success").append(nextLink);
    if(!ok && nextLink.parentElement===el("lab-success")) nextHome.after(nextLink);
    if(interacted)rememberTopic("lab",lab.dataset.labId);
    if(ok && interacted && !demo){
      noteProgress(attempt.method);
      once("complete");
      inviteStar(el("lab-success"),"playground");
    }
    attempt.values=ranges.map(e=>e.value);
    attempt.lost=lost?.checked;
  }
  lab.addEventListener("input",()=>{once("start");draw(true)});
  for(const [selector,method] of [[".lab-hint","hint"],[".lab-answer","solution"]]){
    const panel=lab.querySelector(selector);
    panel.ontoggle=()=>{if(panel.open && lab.isConnected)assist(method)};
  }
  if(attempt.values){
    ranges.forEach((input,i)=>input.value=attempt.values[i]);
    if(lost)lost.checked=attempt.lost;
  }
  function configure(reset){
    ranges.forEach((input,i)=>input.value=reset?input.defaultValue:spec.preset[i]);
    if(lost)lost.checked=true;
    if(!reset)assist("sample");
    else {
      for(const d of lab.querySelectorAll("details[open]"))d.open=false;
      attempt.method=lab.dataset.method="self";
      attempt.seen.clear();
    }
    draw(!reset);
    if(!reset)lab.querySelector(".lab-grid").scrollIntoView({block:"nearest"});
  }
  el("lab-reset").onclick=()=>{report("tc_lab_reset",r.slug);configure(true)};
  el("lab-example").onclick=()=>configure(false);
  for(const [id,slug,mode] of [["lab-back",r.slug,false],["lab-next",next,true]]){
    el(id).onclick=e=>{
      if(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;
      e.preventDefault();
      if(mode)emit("lesson_open",{repo:r.slug,destination:slug,origin:"playground"});
      openLessonMode(slug,mode);
    };
  }
  draw();
  requestAnimationFrame(observeLinks);
  window.scrollTo({top:0,behavior:"instant"});
}
