// Deterministic teaching models. No network requests or real workload.
const labKeys = {
  "system-design-primer":"cache", "developer-roadmap":"pool", "public-apis":"retry",
  "awesome-microservices":"retry", "eng-practices":"retry"
};
function mountLab(r, box) {
  const key = labKeys[r.slug];
  if (!key) return;
  const L=label, sec=" s", ms=" ms";
  const spec={
    cache:{
      title:L("Khóa link trong 10 giây","Revoke a link in 10 seconds"),
      task:L("URL lưu 1 giờ. Nếu mất sự kiện xóa, quyền chuyển hướng còn hiệu lực bao lâu?",
        "The URL stays cached for an hour. How long can stale permission survive a lost invalidation?"),
      fields:[[L("TTL xác nhận quyền","Permission TTL"),1,60,1,30,sec],
        [L("Độ trễ gửi sự kiện","Delivery delay"),0,15,1,2,sec]],
      toggle:L("Mất sự kiện xóa cache","Lose invalidation event"),
      preset:[8,2,true],
      note:L("Quyền vừa được kiểm tra trước lúc khóa. Sự kiện đến sẽ xóa quyền ngay. Khi hết TTL, hệ thống phải kiểm tra lại nguồn nhất quán và dừng chuyển hướng nếu không xác minh được. Bỏ qua sai lệch đồng hồ.",
        "Assume a fresh permission just before revocation. Invalidation clears it immediately. On expiry, recheck a consistent source and deny on uncertainty. Ignore clock skew."),
      calc:([ttl,delay,lost])=>{
        const t=lost?ttl:Math.min(ttl,delay);
        return [t<=10,[[L("Cửa sổ dùng quyền cũ","Stale window"),t,60,sec],[L("Giới hạn","Limit"),10,60,sec]],
          lost?L("Mất sự kiện nên chỉ TTL bảo vệ bạn. Thử giảm TTL xuống 8 giây.","Only the TTL protects you here. Try 8 seconds."):
          L("Quyền cũ hết hiệu lực ở mốc đến trước giữa TTL và sự kiện. Thử làm mất sự kiện.","The earlier of expiry and invalidation wins. Now lose the event.")];
      }
    },
    pool:{
      title:L("Tìm chỗ nghẽn trong connection pool","Find a connection pool bottleneck"),
      task:L("Một đợt request đến cùng lúc. Ít nhất 95% có hoàn tất trong 500 ms?",
        "Requests arrive together. Can 95% finish within 500 ms?"),
      fields:[[L("Request đồng thời","Concurrent requests"),10,200,10,100,""],
        [L("Số kết nối","Connections"),1,40,1,5,""],[L("Giữ kết nối","Hold time"),10,200,10,50,ms]],
      preset:[100,5,20],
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
      title:L("Retry có kịp deadline?","Can retries fit the deadline?"),
      task:L("Dịch vụ phản hồi quá chậm. Tính thời gian tệ nhất cho một request có ngân sách 2 giây.",
        "A slow service hits every timeout. Budget the worst case for a two-second request."),
      fields:[[L("Timeout mỗi lần","Attempt timeout"),100,1200,50,600,ms],
        [L("Số lần thử lại","Retries"),0,5,1,3,""],[L("Khoảng nghỉ cố định","Fixed backoff"),0,500,50,200,ms]],
      preset:[450,2,200],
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
  const lab=document.createElement("details");
  lab.id="lab";lab.className="tc-lab";
  lab.innerHTML='<summary><small>ENGINEERING PLAYGROUND</small><strong>'+spec.title+'</strong></summary>'+
    '<div class="lab-inner"><p>'+spec.task+'</p><div class="lab-grid"><div>'+
    spec.fields.map(([name,min,max,step,value,unit],i)=>
      '<label class="lab-field"><span>'+name+'</span><b></b><input type="range" min="'+min+'" max="'+max+'" step="'+step+'" value="'+value+'"></label>').join("")+
    (spec.toggle?'<label class="lab-check"><input type="checkbox" checked> '+spec.toggle+'</label>':'')+
    '</div><div class="lab-result" role="status"></div></div>'+
    '<div class="lab-controls"><button type="button" class="btn btn-primary">'+L("Thử cấu hình khác","Try another setup")+'</button>'+
    '<button type="button" class="btn">'+L("Đặt lại","Reset")+'</button></div>'+
    '<p class="lab-note">'+spec.note+'</p></div>';
  box.querySelector(".spot-next-meta").before(lab);
  const controls=[...lab.querySelectorAll("input")];
  const result=lab.querySelector(".lab-result");
  function draw(){
    const values=controls.map((input,i)=>{
      if(input.type==="checkbox")return input.checked;
      input.parentNode.querySelector("b").textContent=input.value+spec.fields[i][5];
      input.setAttribute("aria-valuetext",input.value+spec.fields[i][5]);
      return Number(input.value);
    });
    const [ok,measures,why]=spec.calc(values);
    result.dataset.pass=String(ok);
    result.innerHTML='<strong>'+(ok?L("✓ Đạt mục tiêu","✓ Within target"):L("× Vượt giới hạn","× Over budget"))+'</strong>'+
      measures.map(([name,n,max,unit])=>'<div class="lab-axis"><span>'+name+'</span><b>'+n+unit+'</b></div><div class="lab-track"><i style="width:'+100*n/max+'%"></i></div>').join("")+
      '<p>'+why+'</p>';
  }
  lab.addEventListener("input",draw);
  lab.querySelectorAll("button").forEach((b,index)=>b.onclick=()=>{
    controls.forEach((c,i)=>{
      if(c.type==="checkbox")c.checked=index?c.defaultChecked:spec.preset[i];
      else c.value=index?c.defaultValue:spec.preset[i];
    });
    draw();
  });
  draw();
  if(location.hash==="#lab"){
    lab.open=true;
    requestAnimationFrame(()=>lab.scrollIntoView({block:"start",behavior:"instant"}));
  }
}
