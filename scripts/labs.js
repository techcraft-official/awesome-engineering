// Deterministic teaching models. No network requests or real workload.
const labKeys = {
  "system-design-primer":"cache", "developer-roadmap":"pool", "public-apis":"retry",
  "awesome-microservices":"retry", "eng-practices":"retry"
};
const challenges=["system-design-primer","developer-roadmap","public-apis"];
function openLessonMode(slug,lab){
  activeSlug=slug;
  history.pushState(null,"",buildUrlString()+(lab?"#lab":""));
  renderSpotlight();
  updateDocTitle();
  window.scrollTo({top:0,behavior:"instant"});
  el("spotlight").querySelector("h1").focus({preventScroll:true});
}
function mountLab(r, box) {
  const key = labKeys[r.slug];
  if (!key) return;
  const L=label, sec=" s", ms=" ms";
  const spec={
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
      note:L("Pool rỗng khi bắt đầu. Mỗi request dùng một kết nối, mất cùng thời gian và được phục vụ theo thứ tự đến. Mô hình bỏ qua chi phí mạng và giới hạn CPU của database.",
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
  const index=["cache","pool","retry"].indexOf(key);
  const next=challenges[(index+1)%3];
  const name=[L("Cache","Cache"),L("Connection pool","Connection pool"),L("Retry","Retry")];
  const prompt=[
    L("URL được lưu 1 giờ. Hãy kéo TTL xác nhận quyền để khóa link trong 10 giây, kể cả khi mất sự kiện xóa cache.",
      "The URL is cached for an hour. Adjust the permission TTL to revoke it within 10 seconds even if invalidation is lost."),
    L("100 request đến cùng lúc, mỗi lượt giữ kết nối 50 ms. Tìm số kết nối ít nhất để 95 request xong trong 500 ms.",
      "100 requests arrive together and hold a connection for 50 ms each. Find the smallest pool that finishes 95 in 500 ms."),
    L("Thử đặt 2 lần retry, mỗi lần nghỉ 200 ms. Kéo timeout để cả 3 lần gọi vừa trong 2 giây.",
      "Try two retries with a 200 ms pause each. Adjust the timeout to fit all three attempts into two seconds.")
  ][index];
  const hints=[
    L("Nếu máy chủ bỏ lỡ thông báo, thời gian gửi thông báo còn tác dụng không?","If the event never arrives, does delivery time matter?"),
    L("Trong 500 ms, mỗi kết nối phục vụ được bao nhiêu lượt 50 ms?","How many 50 ms requests can one connection handle in 500 ms?"),
    L("Trừ thời gian nghỉ khỏi 2.000 ms rồi chia cho tổng số lần gọi.","Subtract the pauses from 2,000 ms before dividing by the total number of attempts.")
  ];
  const answer=[
    L("Giữ nguyên TTL của URL. Đặt TTL xác nhận quyền tối đa 10 giây, chẳng hạn 8 giây để chừa biên an toàn. Thời hạn càng ngắn càng phải kiểm tra quyền thường xuyên.",
      "Keep the URL TTL. Limit the permission TTL to 10 seconds or less. Eight seconds leaves a margin at the cost of more checks."),
    L("Với 100 request và 50 ms mỗi lượt, một kết nối xử lý 10 lượt trong 500 ms. 9 kết nối chỉ xong 90 request. Với 10 kết nối, request thứ 95 chờ 450 ms rồi chạy 50 ms.",
      "At 50 ms per request each connection handles ten in 500 ms. Nine finish only 90. With ten, request 95 waits 450 ms and runs for 50 ms."),
    L("Với 2 lần retry, trừ hai khoảng nghỉ 200 ms còn 1.600 ms cho 3 lần gọi. Mỗi lần tối đa khoảng 533 ms. Thanh trượt có bước 50 ms nên chọn 500 ms, tổng 1.900 ms.",
      "With two retries, subtract two 200 ms pauses. That leaves 1,600 ms for three attempts, about 533 ms each. The largest 50 ms step that fits is 500 ms, totaling 1,900 ms.")
  ][index];
  if(location.hash!=="#lab"){
    const a=document.createElement("a");
    a.href=guideUrl(r.slug)+"#lab";a.className="lab-start";
    a.innerHTML='<span>'+L("Mở Playground","Open playground")+'</span><span aria-hidden="true">→</span>';
    a.onclick=e=>{if(!e.ctrlKey&&!e.metaKey&&!e.shiftKey&&!e.altKey){e.preventDefault();openLessonMode(r.slug,true)}};
    box.querySelector(".md-alert-important p").after(a);
    return;
  }
  document.body.classList.add("lab-mode");
  const lab=document.createElement("section");
  lab.id="lab";lab.className="tc-lab";
  const field=i=>{
    const [title,min,max,step,value,unit]=spec.fields[i];
    return '<label class="lab-field"><span>'+title+'</span><b></b><input aria-label="'+title+'" data-slot="'+i+'" type="range" min="'+min+'" max="'+max+'" step="'+step+'" value="'+value+'"></label>';
  };
  lab.innerHTML=`
    <div class="lab-bar"><a id="lab-back" href="${guideUrl(r.slug)}">← ${L("Về bài học","Back to lesson")}</a>
      <span>${name[index]} · 0${index+1} / 03</span></div>
    <h1 tabindex="-1">${spec.title}</h1><p class="lab-task">${prompt}</p>
    <div class="lab-grid">
      <div class="lab-inputs">
        <div class="lab-row"><strong>${L("Kéo để thử","Drag to try")}</strong><button type="button" id="lab-reset">↺ ${L("Đặt lại","Reset")}</button></div>
        ${key==="cache"?field(0)+'<label class="lab-check"><input type="checkbox" checked> '+spec.toggle+'</label><div id="delivery" hidden>'+field(1)+'</div>':
          key==="pool"?field(1)+'<details class="pool-extra"><summary>'+L("Đổi tải và thời gian giữ","Change load and hold time")+'</summary>'+field(0)+field(2)+'</details>':
          field(1)+field(0)+field(2)}
      </div>
      <div class="lab-result" role="status" aria-atomic="true"></div>
    </div>
    <div id="lab-success" hidden></div>
    <details class="lab-hint"><summary>${L("Xem gợi ý","Show hint")}</summary><p>${hints[index]}</p></details>
    <details class="lab-answer"><summary>${L("Xem lời giải của TechCraft","TechCraft’s solution")}</summary>
      <p>${answer}</p><p class="lab-why"></p><p class="lab-note">${spec.note}</p>
      <button type="button" id="lab-example" class="btn">${L("Thử cấu hình mẫu","Try sample settings")}</button>
    </details>
    <a id="lab-next" href="${guideUrl(next)}#lab">${L("Thử thách tiếp theo","Next challenge")} · ${name[(index+1)%3]} →</a>`;
  const cta=box.querySelector(".spot-next-step");
  if(cta){
    const success=lab.querySelector("#lab-success");
    const deep=cta.querySelector(".btn-insider-solid");
    if(deep){
      const question=[
        L("Nếu giảm TTL xuống 1 giây, kho quyền sẽ chịu thêm bao nhiêu lượt đọc?","How many extra checks would a one-second TTL cause?"),
        L("Tăng pool có thể khiến database chậm hơn khi nào?","When could more connections slow down the database?"),
        L("Nếu thao tác ghi đã thành công trước timeout, retry có tạo bản ghi trùng?","What if the write already succeeded before a retry?")
      ][index];
      success.innerHTML='<p>'+question+'</p>';
      deep.textContent=L("Học sâu hơn với Dev Insider ↗","Go deeper with Dev Insider ↗");
      success.append(deep);
    }
  }
  box.replaceChildren(lab);
  const ranges=spec.fields.map((_,i)=>lab.querySelector('[data-slot="'+i+'"]'));
  const lost=lab.querySelector("input[type=checkbox]");
  const result=lab.querySelector(".lab-result");
  function draw(){
    const values=ranges.map((input,i)=>{
      const display=input.value+spec.fields[i][5];
      input.parentNode.querySelector("b").textContent=display;
      input.setAttribute("aria-valuetext",display);
      return Number(input.value);
    });
    if(lost){values.push(lost.checked);el("delivery").hidden=lost.checked;}
    const [within,measures,why]=spec.calc(values);
    const minimum=key==="pool"?Math.ceil(Math.ceil(.95*values[0])/Math.floor(500/values[2])):0;
    const ok=within && (key==="pool" ? values[1]===minimum : key==="cache" ? values[0]<=10 : values[1]===2 && values[2]===200);
    const feedback=!within ? L("Vượt giới hạn","Over budget") :
      key==="pool" ? L("Thử giảm số kết nối","Try fewer connections") :
      key==="cache" ? L("Thử khi mất sự kiện","Test a lost event") :
      L("Đặt 2 lần retry, nghỉ 200 ms","Use 2 retries and 200 ms pauses");
    const current=measures[key==="pool"?1:0][1],limit=[10,500,2000][index],unit=index===0?sec:ms;
    result.dataset.pass=String(ok);
    result.innerHTML='<strong>'+(ok?L("✓ Đạt mục tiêu","✓ Within target"):feedback)+'</strong>'+
      '<div class="lab-reading"><b>'+current+unit+'</b> / '+limit+unit+'</div>'+
      '<div class="lab-track" aria-hidden="true"><i style="width:'+Math.min(100,100*current/limit)+'%"></i></div>'+
      '<p>'+measures[key==="pool"?1:0][0]+(key==="pool"?' · '+L("Chờ ","Wait ")+measures[0][1]+ms:"")+'</p>';
    lab.querySelector(".lab-why").textContent=why;
    el("lab-success").hidden=!ok;
  }
  lab.addEventListener("input",draw);
  function configure(reset){
    ranges.forEach((input,i)=>input.value=reset?input.defaultValue:spec.preset[i]);
    if(lost)lost.checked=true;
    draw();
    if(!reset)lab.querySelector(".lab-grid").scrollIntoView({block:"nearest"});
  }
  el("lab-reset").onclick=()=>configure(true);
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
  window.scrollTo({top:0,behavior:"instant"});
}
