(function () {
      const HUB_URL = "https://techcraft-official.github.io/";
      const SITE_URL = "https://techcraft-official.github.io/awesome-engineering/";

      function resolveInitialLang() {
        const q = (location.pathname.match(/^[/]awesome-engineering[/](vi|en)[/]?$/)?.[1] || new URLSearchParams(window.location.search).get("lang") || "").toLowerCase();
        if (q === "vi" || q === "en") {
          try { localStorage.setItem("tc_lang", q); } catch (_) {}
          return q;
        }
        try {
          const saved = localStorage.getItem("tc_lang");
          if (saved === "vi" || saved === "en") return saved;
        } catch (_) {}
        return navigator.language.toLowerCase().startsWith("vi") ? "vi" : "en";
      }

      const ICO_SUN = `<svg class="ico ico-sm" viewBox="0 0 16 16"><path d="M8 12a4 4 0 1 1 0-8 4 4 0 0 1 0 8Zm0-1.5a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5Zm5.657-8.157a.75.75 0 0 1 0 1.061l-1.061 1.06a.749.749 0 0 1-1.275-.326.749.749 0 0 1 .215-.734l1.06-1.06a.75.75 0 0 1 1.06 0Zm-9.193 9.193a.75.75 0 0 1 0 1.06l-1.06 1.061a.75.75 0 1 1-1.061-1.06l1.06-1.061a.75.75 0 0 1 1.061 0ZM8 0a.75.75 0 0 1 .75.75v1.5a.75.75 0 0 1-1.5 0V.75A.75.75 0 0 1 8 0ZM3 8a.75.75 0 0 1-.75.75H.75a.75.75 0 0 1 0-1.5h1.5A.75.75 0 0 1 3 8Zm13 0a.75.75 0 0 1-.75.75h-1.5a.75.75 0 0 1 0-1.5h1.5A.75.75 0 0 1 16 8Zm-8 5a.75.75 0 0 1 .75.75v1.5a.75.75 0 0 1-1.5 0v-1.5A.75.75 0 0 1 8 13Zm3.536-1.464a.75.75 0 0 1 1.06 0l1.061 1.06a.75.75 0 0 1-1.06 1.061l-1.061-1.06a.75.75 0 0 1 0-1.061ZM2.343 2.343a.75.75 0 0 1 1.061 0l1.06 1.061a.751.751 0 0 1-.018 1.042.751.751 0 0 1-1.042.018l-1.06-1.06a.75.75 0 0 1 0-1.06Z"></path></svg>`;
      const ICO_MOON = `<svg class="ico ico-sm" viewBox="0 0 16 16"><path d="M9.598 1.591a.749.749 0 0 1 .785-.175 7.001 7.001 0 1 1-8.967 8.967.75.75 0 0 1 .961-.96 5.5 5.5 0 0 0 7.046-7.046.75.75 0 0 1 .175-.786Zm1.616 1.945a7 7 0 0 1-7.678 7.678 5.499 5.499 0 1 0 7.678-7.678Z"></path></svg>`;
      let theme = document.documentElement.getAttribute("data-theme") === "light" ? "light" : "dark";
      function applyTheme() {
        document.documentElement.setAttribute("data-theme", theme);
        const btn = document.getElementById("btn-theme");
        if (!btn) return;
        const isDark = theme === "dark";
        const label = lang === "vi"
          ? (isDark ? "Chuyển sang chế độ Sáng" : "Chuyển sang chế độ Tối")
          : (isDark ? "Switch to Light mode" : "Switch to Dark mode");
        btn.innerHTML = isDark ? ICO_SUN : ICO_MOON;
        btn.setAttribute("aria-label", label);
        btn.setAttribute("title", label);
      }

      let lang = resolveInitialLang();

      // Seamless redirect for legacy ?tab=about bookmarks -> unified Hub Overview
      if ((new URLSearchParams(window.location.search).get("tab") || "").toLowerCase() === "about") {
        window.location.replace(lang === "vi" ? `${HUB_URL}?lang=vi` : HUB_URL);
        return;
      }

      const payload = window.techcraftDirectory;
      const repos = payload.repos || [];
      const cats = payload.categories || [];
      const catIds = new Set(cats.map(c => c.id));
      const labs = [{"id": "cache", "slug": "system-design-primer", "title_vi": "Cache 1 giờ, khóa link trong 10 giây?", "title_en": "Cached for an hour. Revoked in 10 seconds?", "summary_vi": "Điều chỉnh TTL để khóa link ngay cả khi mất sự kiện xóa cache.", "summary_en": "Tune the permission TTL to revoke a link even when invalidation is lost.", "terms": ["ttl cache", "cache ttl", "cache invalidation", "khóa link", "thu hồi quyền"], "next_question": {"vi": "Nếu kho dữ liệu tạm ngừng, bạn còn khóa được link trong 10 giây không?", "en": "If the store is down, can you still enforce a ten-second revocation window?"}}, {"id": "connection-pool", "slug": "developer-roadmap", "title_vi": "100 request cần bao nhiêu kết nối?", "title_en": "How many connections for 100 requests?", "summary_vi": "Tìm số kết nối ít nhất để 95 request hoàn tất trong 500 ms.", "summary_en": "Find the smallest pool that completes 95 of 100 requests within 500 ms.", "terms": ["connection pool", "pool size", "api timeout", "timeout api", "kết nối database", "số kết nối", "db pool"], "next_question": {"vi": "Khi nào tăng số kết nối lại khiến database chậm hơn?", "en": "When would adding connections slow down the database?"}}, {"id": "retry", "slug": "public-apis", "title_vi": "Retry 2 lần có kịp trong 2 giây?", "title_en": "Can two retries fit in two seconds?", "summary_vi": "Thử thay đổi timeout và thời gian nghỉ để ba lần gọi vừa trong 2 giây.", "summary_en": "Fit three attempts into two seconds by adjusting timeout and backoff.", "terms": ["retry", "retries", "retry budget", "backoff", "thử lại"], "next_question": {"vi": "Nếu lần gọi đầu đã trừ tiền nhưng mất phản hồi, có nên thử lại ngay?", "en": "If the first charge succeeded but the reply was lost, is it safe to retry?"}}, {"id": "stampede", "slug": "awesome-redis", "title_vi": "10.000 lượt cùng trượt cache", "title_en": "10,000 simultaneous cache misses", "summary_vi": "Gộp các lượt đọc cùng khóa để nguồn nhận tối đa 10 truy vấn.", "summary_en": "Coalesce same-key misses to keep origin reads at 10 or fewer.", "terms": ["cache stampede", "stampede"], "range": [100, 2000, 100, 200], "sample": 1000, "target": 10, "control": ["Lượt đọc mỗi nhóm", "Reads per batch"], "metric": ["Lượt đọc nguồn", "Origin reads"], "hint": ["Mỗi nhóm cùng chờ một lần nạp.", "Each batch waits for one fill."], "answer": ["Chia 10.000 cho 10. Cần ít nhất 1.000 lượt mỗi nhóm.", "Divide 10,000 by 10. Each batch needs at least 1,000 readers."], "assumption": ["Giả sử mọi lượt đều đến cùng lúc và không có lỗi nạp. Nhóm là mô hình lý tưởng cho việc gộp request.", "All misses overlap and fills succeed. Batches model ideal request coalescing."], "next_question": {"vi": "Nếu máy đang nạp lại cache bị treo, các request còn lại chờ bao lâu?", "en": "How long should other requests wait if the cache loader stalls?"}}, {"id": "index-scan", "slug": "awesome-database-learning", "title_vi": "Khi nào đọc index tốn hơn quét bảng?", "title_en": "When does an index cost more than a scan?", "summary_vi": "Giảm số trang dữ liệu cần tìm để tổng chi phí không vượt 100 đơn vị.", "summary_en": "Reduce heap pages fetched to stay within a scan cost of 100 units.", "terms": ["index scan", "index scan"], "range": [1, 50, 1, 40], "sample": 24, "target": 100, "control": ["Trang dữ liệu cần tìm", "Heap pages fetched"], "metric": ["Chi phí đọc", "Read cost"], "hint": ["Đi qua index tốn 4 đơn vị. Mỗi trang tìm thêm tốn 4.", "Index traversal costs 4 units. Each additional page costs 4."], "answer": ["4 + 4 × 24 = 100. Trang thứ 25 khiến kế hoạch index đắt hơn.", "4 + 4 × 24 = 100. A 25th page makes the index plan more expensive."], "assumption": ["Chi phí giả định, không tính cache. Thay đổi số trang tương ứng với thay đổi độ chọn lọc của truy vấn.", "Illustrative costs without caching. Page count models changing query selectivity."], "next_question": {"vi": "Khi nào đọc cả bảng lại nhanh hơn dùng index?", "en": "When would a full scan beat an index?"}}, {"id": "replica-lag", "slug": "talent-plan", "title_vi": "Vừa ghi xong đã đọc thấy dữ liệu cũ", "title_en": "A stale read after a write", "summary_vi": "Replica chậm 800 ms. Đợi đủ lâu để không còn đọc phiên bản cũ.", "summary_en": "The replica lags by 800 ms. Wait until the new version is visible.", "terms": ["replication lag", "replica lag"], "range": [0, 1200, 50, 150], "sample": 800, "target": 0, "control": ["Chờ trước khi đọc (ms)", "Read delay (ms)"], "metric": ["Thời gian còn thiếu", "Remaining lag"], "hint": ["So sánh lúc đọc với lúc áp dụng bản ghi.", "Compare read time with the apply time."], "answer": ["Đọc từ mốc 800 ms trở đi. Với độ trễ thay đổi, hãy kiểm tra mốc ghi hoặc dùng primary.", "Read at or after 800 ms. With variable lag, check the write position or use the primary."], "assumption": ["Độ trễ cố định chỉ dùng cho bài tập. Chờ một khoảng cố định không bảo đảm nhất quán ngoài thực tế.", "This exercise fixes replication lag. A fixed sleep cannot guarantee consistency in production."], "next_question": {"vi": "Nếu replica vẫn chậm sau thời gian chờ, bạn đọc ở đâu để người mua thấy đơn mới?", "en": "If the replica is still behind, where can the buyer read the new order?"}}, {"id": "rate-limit", "slug": "api-guidelines", "title_vi": "Giới hạn tốc độ mà vẫn đủ chỗ cho khách", "title_en": "Rate limits without blocking regular users", "summary_vi": "100 khách, mỗi người cần 2 lượt mỗi giây. Server chịu được 300. Chọn hạn mức lớn nhất an toàn cho mỗi người.", "summary_en": "100 clients need 2 calls each per second. Capacity is 300. Pick the highest safe per-client limit.", "terms": ["rate limiting", "rate limit"], "range": [1, 10, 1, 6], "sample": 3, "target": 300, "control": ["Lượt/giây mỗi khách", "Calls/s per client"], "metric": ["Tổng hạn mức mỗi giây", "Total allowed per second"], "hint": ["Phân đều ngân sách cho 100 khách.", "Split the budget across 100 clients."], "answer": ["300 chia 100 bằng 3. Hạn mức 2 vẫn đủ nhưng chưa tận dụng hết ngân sách.", "300 divided by 100 is 3. A cap of 2 meets demand but leaves capacity unused."], "assumption": ["Cửa sổ một giây cố định. Chưa tính burst giữa hai cửa sổ hoặc thay đổi số khách.", "Fixed one-second windows, ignoring boundary bursts and changes in client count."], "follow_up": {"url": "https://www.patreon.com/posts/165845473?collection=2291707", "vi": "Giới hạn tốc độ gọi API", "en": "Rate limiting", "part": 12}, "next_question": {"vi": "Một khách gửi request qua ba máy chủ. Giới hạn chung được tính ở đâu?", "en": "One client hits three servers. Where is its shared limit enforced?"}}, {"id": "queue", "slug": "awesome-scalability", "title_vi": "Hàng đợi có dọn kịp trong một phút?", "title_en": "Can the queue drain in one minute?", "summary_vi": "Tồn 600 việc, mỗi giây đến thêm 90. Tìm số worker ít nhất để dọn hết sau 60 giây.", "summary_en": "Start with 600 jobs and 90 new jobs/s. Find the fewest workers that clear the backlog in 60 seconds.", "terms": ["message queue", "queue"], "range": [1, 10, 1, 3], "sample": 5, "target": 0, "control": ["Số worker", "Workers"], "metric": ["Việc tồn sau 60 giây", "Backlog at 60 seconds"], "hint": ["Mỗi worker làm 20 việc mỗi giây. Tính cả việc mới đến.", "Each worker handles 20 jobs/s. Include new arrivals."], "answer": ["Cần xử lý 90 + 600/60 = 100 việc mỗi giây. Năm worker vừa đủ.", "90 + 600/60 = 100 jobs per second. Five workers suffice."], "assumption": ["Giả sử dòng việc đều và worker độc lập. Nếu cùng chờ database, hiệu năng có thể không tăng tuyến tính.", "Constant arrivals and independent workers. A shared database can limit scaling."], "next_question": {"vi": "Nếu worker chết sau khi ghi đơn nhưng chưa xác nhận message, lần xử lý tiếp theo có tạo đơn trùng?", "en": "A worker commits an order and dies before acknowledging the message. Will redelivery duplicate the order?"}}, {"id": "load-balancer", "slug": "system-design", "title_vi": "Mất một máy, còn đủ tải không?", "title_en": "Can you lose one server?", "summary_vi": "Tìm số máy ít nhất để vẫn phục vụ 900 lượt mỗi giây khi một máy dừng.", "summary_en": "Find the smallest fleet serving 900 requests/s after losing one host.", "terms": ["load balancing", "load balancer"], "range": [1, 12, 1, 4], "sample": 7, "target": 0, "control": ["Máy trước sự cố", "Hosts before failure"], "metric": ["Lượt mỗi giây bị thiếu", "Requests/s short"], "hint": ["Mỗi máy còn sống phục vụ 150 lượt mỗi giây.", "Each surviving host serves 150 requests/s."], "answer": ["Cần 6 máy hoạt động và 1 dự phòng. Thực tế còn phải tính thời gian chuyển tải.", "Six serving hosts plus one spare. Account for failover time in a real deployment."], "assumption": ["Cân bằng tải hoàn hảo, bỏ qua giới hạn dịch vụ phía sau và thời gian làm nóng.", "Ideal load balancing, ignoring downstream bottlenecks and warm-up time."], "next_question": {"vi": "Nếu chỉ một máy bị chậm, bạn phát hiện nó ở bước nào trên đường đi của request?", "en": "Where along the request path would you detect a slow instance?"}}, {"id": "idempotency", "slug": "system-design-101", "title_vi": "Một đơn hàng, hai lần bấm thanh toán", "title_en": "One order, two payment attempts", "summary_vi": "Client gửi lại sau 45 giây với cùng khóa. Tìm thời hạn lưu khóa ngắn nhất để chỉ trừ tiền một lần.", "summary_en": "The client retries after 45 seconds with the same key. Find the shortest retention that prevents a second debit.", "terms": ["idempotency key", "idempotency", "trừ tiền hai lần", "bị trừ tiền hai lần", "trừ tiền 2 lần", "thanh toán hai lần", "double charge", "charged twice", "duplicate payment"], "range": [5, 120, 5, 20], "sample": 50, "target": 1, "control": ["Thời hạn lưu khóa (giây)", "Retention in seconds"], "metric": ["Số lần trừ tiền", "Debits"], "hint": ["Ở đúng thời điểm hết hạn, khóa đã bị xóa.", "At expiry the key is already gone."], "answer": ["Khóa phải còn sau 45 giây. Với bước 5 giây, chọn 50 giây.", "Retention must exceed 45 seconds. With five-second steps the answer is 50 seconds."], "assumption": ["Giả sử đã ghi khóa và kết quả cùng giao dịch. Hệ thật cần bao phủ cả cửa sổ phát lại và đối soát bên ngoài.", "Atomic key and result storage. Cover the entire replay window and reconcile external transactions in production."], "next_question": {"vi": "Nếu retry đến sau khi khóa hết hạn, làm sao biết giao dịch đầu đã trừ tiền?", "en": "After the key expires, how can you tell whether the first charge succeeded?"}}];
      const bySlug = new Map(repos.map(r => [r.slug, r]));

      const CAT_COLORS = {
        "system-design": "#3178c6",
        "database-caching": "#336791",
        "backend-api-security": "#3fb950",
        "reliability-sre-testing": "#f78166",
        "devops-cloud-linux": "#e3b341",
        "clean-code-internals": "#a371f7",
        "cs-roadmap-career": "#58a6ff",
        "ai-engineering": "#ec6cb9",
      };

      const CAT_SHORT = {
        en: {
          "system-design": "System Design",
          "database-caching": "Databases",
          "backend-api-security": "Backend & API",
          "reliability-sre-testing": "SRE & Testing",
          "devops-cloud-linux": "DevOps & Linux",
          "clean-code-internals": "Clean Code",
          "cs-roadmap-career": "CS & Career",
          "ai-engineering": "AI & LLMs",
        },
        vi: {
          "system-design": "System Design",
          "database-caching": "Database",
          "backend-api-security": "Backend & API",
          "reliability-sre-testing": "SRE & Testing",
          "devops-cloud-linux": "DevOps & Linux",
          "clean-code-internals": "Clean Code",
          "cs-roadmap-career": "CS & Lộ trình",
          "ai-engineering": "AI & LLMs",
        },
      };

      const CAT_TAGLINES_VI = {
        "system-design": "Đánh đổi thiết kế, case study mở rộng hệ thống, ranh giới module và đồng thuận phân tán từ nguyên lý gốc.",
        "database-caching": "Storage engine, B+Tree, MVCC, vận hành Redis, migration không downtime và chẩn đoán execution plan.",
        "backend-api-security": "Hợp đồng API, bảo mật OWASP, bản chất networking, graceful shutdown và kiến trúc backend thực chiến.",
        "reliability-sre-testing": "Post-mortem thực tế, SLO, tracing với OpenTelemetry, playbook trực sự cố và kiểm thử giá trị cao.",
        "devops-cloud-linux": "Bảo mật container, bản chất Kubernetes, Terraform an toàn, nhân Linux và làm chủ công cụ CLI.",
        "clean-code-internals": "Kỷ luật code review, design pattern thực dụng, runtime ngôn ngữ và kỹ nghệ frontend/systems.",
        "cs-roadmap-career": "Khoa học máy tính cốt lõi, bài lab tự xây từ đầu, paper kinh điển, lộ trình học và tư duy leadership.",
        "ai-engineering": "Prompt có cấu trúc, đánh giá RAG, công cụ MCP, bản chất transformer và workflow lập trình spec-driven với AI.",
      };

      const TC_BY_KEY = {
        "roadmap": ["backend-engineering-roadmap", "https://github.com/techcraft-official/backend-engineering-roadmap"],
        "database": ["database-internals", "https://github.com/techcraft-official/database-internals"],
        "sysdesign": ["system-design-visualized", "https://github.com/techcraft-official/system-design-visualized"],
        "incidents": ["production-incident-handbook", "https://github.com/techcraft-official/production-incident-handbook"],
        "distributed": ["distributed-systems-patterns", "https://github.com/techcraft-official/distributed-systems-patterns"],
        "cheatsheets": ["engineering-cheatsheets", "https://github.com/techcraft-official/engineering-cheatsheets"],
      };

      const DI_LABELS_BY_KEY = {
        "HOME": {
          en: "TechCraft Dev Insider (Backend P01 · VI)",
          vi: "TechCraft Dev Insider (Đọc thử Backend P01)",
        },
        "BE": {
          en: "Dev Insider: Backend Internals",
          vi: "Dev Insider: Backend Internals",
        },
        "DBI": {
          en: "Dev Insider: Database Internals",
          vi: "Dev Insider: Database Internals",
        },
        "DBO": {
          en: "Dev Insider: Database Optimization",
          vi: "Dev Insider: Tối ưu Database",
        },
        "PDD": {
          en: "Dev Insider: Production Database Design (P1–P35)",
          vi: "Dev Insider: Production Database Design (P1–P35)",
        },
        "DA": {
          en: "Dev Insider: Data Architecture (P1–P20)",
          vi: "Dev Insider: Data Architecture (P1–P20)",
        },
        "ES": {
          en: "Dev Insider: Event Sourcing & CQRS (P1–P30)",
          vi: "Dev Insider: Event Sourcing & CQRS (P1–P30)",
        },
      };


      const SB_UD_LINKS = [
        { url: "https://dub.sh/backend-udemy", en: "Udemy: Backend Engineering (VI)", vi: "Udemy: Backend Engineering" },
        { url: "https://dub.sh/database-udemy", en: "Udemy: Database Internals (VI)", vi: "Udemy: Database Internals" },
        { url: "https://dub.sh/db-design-udemy", en: "Udemy: Production DB Design (VI)", vi: "Udemy: Prod DB Design" },
        { url: "https://dub.sh/payment-udemy", en: "Udemy: Payment System (EN)", vi: "Udemy: Payment System" },
      ];

      const CORE_REPOS = [
        { name: "backend-engineering-roadmap", url: "https://github.com/techcraft-official/backend-engineering-roadmap" },
        { name: "database-internals", url: "https://github.com/techcraft-official/database-internals" },
        { name: "system-design-visualized", url: "https://github.com/techcraft-official/system-design-visualized" },
        { name: "production-incident-handbook", url: "https://github.com/techcraft-official/production-incident-handbook" },
        { name: "distributed-systems-patterns", url: "https://github.com/techcraft-official/distributed-systems-patterns" },
        { name: "engineering-cheatsheets", url: "https://github.com/techcraft-official/engineering-cheatsheets" },
      ];

      const ICO_REPO = `<svg class="ico ico-sm" viewBox="0 0 16 16"><path d="M2 2.5A2.5 2.5 0 0 1 4.5 0h8.75a.75.75 0 0 1 .75.75v12.5a.75.75 0 0 1-.75.75h-2.5a.75.75 0 0 1 0-1.5h1.75v-2h-8a1 1 0 0 0-.714 1.7.75.75 0 1 1-1.072 1.05A2.495 2.495 0 0 1 2 11.5Zm10.5-1h-8a1 1 0 0 0-1 1v6.708A2.486 2.486 0 0 1 4.5 9h8ZM5 12.25a.25.25 0 0 1 .25-.25h3.5a.25.25 0 0 1 .25.25v3.25a.25.25 0 0 1-.4.2l-1.45-1.087a.249.249 0 0 0-.3 0L5.4 15.7a.25.25 0 0 1-.4-.2Z"></path></svg>`;
      const ICO_STAR = `<svg class="ico ico-sm" viewBox="0 0 16 16"><path d="M8 .25a.75.75 0 0 1 .673.418l1.882 3.815 4.21.612a.75.75 0 0 1 .416 1.279l-3.046 2.97.719 4.192a.751.751 0 0 1-1.088.791L8 12.347l-3.766 1.98a.75.75 0 0 1-1.088-.79l.72-4.194L.818 6.374a.75.75 0 0 1 .416-1.28l4.21-.611L7.327.668A.75.75 0 0 1 8 .25Z"></path></svg>`;
      const ICO_TIP = `<svg class="ico ico-sm" viewBox="0 0 16 16"><path d="M8 1.5c-2.363 0-4 1.69-4 3.75 0 .984.424 1.625.984 2.304l.214.253c.223.264.47.556.673.848.284.411.537.896.621 1.49a.75.75 0 0 1-1.484.211c-.04-.282-.163-.547-.37-.847a8.456 8.456 0 0 0-.542-.68c-.084-.1-.173-.205-.268-.32C3.201 7.75 2.5 6.766 2.5 5.25 2.5 2.31 4.863 0 8 0s5.5 2.31 5.5 5.25c0 1.516-.701 2.5-1.328 3.259-.095.115-.184.22-.268.319-.207.245-.383.453-.541.681-.208.3-.33.565-.37.847a.751.751 0 0 1-1.485-.212c.084-.593.337-1.078.621-1.489.203-.292.45-.584.673-.848.075-.088.147-.173.213-.253.561-.679.985-1.32.985-2.304 0-2.06-1.637-3.75-4-3.75ZM5.75 12h4.5a.75.75 0 0 1 0 1.5h-4.5a.75.75 0 0 1 0-1.5ZM6 15.25a.75.75 0 0 1 .75-.75h2.5a.75.75 0 0 1 0 1.5h-2.5a.75.75 0 0 1-.75-.75Z"></path></svg>`;
      const ICO_NOTE = `<svg class="ico ico-sm" viewBox="0 0 16 16"><path d="M0 8a8 8 0 1 1 16 0A8 8 0 0 1 0 8Zm8-6.5a6.5 6.5 0 1 0 0 13 6.5 6.5 0 0 0 0-13ZM6.5 7.75A.75.75 0 0 1 7.25 7h1a.75.75 0 0 1 .75.75v2.75h.25a.75.75 0 0 1 0 1.5h-2a.75.75 0 0 1 0-1.5h.25v-2h-.25a.75.75 0 0 1-.75-.75ZM8 6a1 1 0 1 1 0-2 1 1 0 0 1 0 2Z"></path></svg>`;
      const ICO_IMP = `<svg class="ico ico-sm" viewBox="0 0 16 16"><path d="M0 1.75C0 .784.784 0 1.75 0h12.5C15.216 0 16 .784 16 1.75v9.5A1.75 1.75 0 0 1 14.25 13H8.06l-2.573 2.573A1.458 1.458 0 0 1 3 14.543V13H1.75A1.75 1.75 0 0 1 0 11.25Zm1.75-.25a.25.25 0 0 0-.25.25v9.5c0 .138.112.25.25.25h2a.75.75 0 0 1 .75.75v2.19l2.72-2.72a.749.749 0 0 1 .53-.22h6.5a.25.25 0 0 0 .25-.25v-9.5a.25.25 0 0 0-.25-.25Zm7 2.25v2.5a.75.75 0 0 1-1.5 0v-2.5a.75.75 0 0 1 1.5 0ZM9 9a1 1 0 1 1-2 0 1 1 0 0 1 2 0Z"></path></svg>`;

      let activeTab = "directory";
      let activeCat = "all";
      let activeLevel = "all";
      let sortBy = "curated";
      let viewMode = "list";
      let query = "";
      let activeSlug = "";
      const currentRepo = () => activeSlug || null;
      // Inline at build time so that blocked tags never block navigation.
// Keep attribution on this history entry only. A fresh visit starts a new journey.
const params = new URLSearchParams(location.search);
const sources = new Map([
  ["fb","facebook"], ["facebook","facebook"], ["youtube","youtube"], ["ytb","youtube"],
  ["ig","instagram"], ["instagram","instagram"], ["threads","threads"], ["github","github"], ["tiktok","tiktok"], ["tt","tiktok"]
]);
const tagged = (params.get("utm_source") || params.get("source") || "").trim().toLowerCase();
let ref = null;
try { ref = new URL(document.referrer); } catch {}
const internal = ref?.origin === location.origin;
const facebook = /(^|\.)facebook\.com$/.test(ref?.hostname || "") ||
  ref?.hostname === "com.facebook.katana" || ref?.hostname === "com.facebook.orca";
const instagram = /(^|\.)instagram\.com$/.test(ref?.hostname || "") ||
  ref?.hostname === "com.instagram.android";
const handoffKey = "tc_navigation_v1";
let prior;
try {
  const item = sessionStorage.getItem(handoffKey);
  sessionStorage.removeItem(handoffKey);
  const revisit = ["reload","back_forward"].includes(performance.getEntriesByType("navigation")[0]?.type);
  const v = revisit ? history.state?.tcVisit : internal && item ? JSON.parse(item) : null;
  if (v) {
    if ((revisit || (v.path === location.pathname && Date.now() - v.time < 120000)) &&
        (v.source === "other" || sources.get(v.source) === v.source) &&
        ["utm","alias","referrer","other"].includes(v.kind) &&
        [v.repo,v.entry].every(s => s === null || (typeof s === "string" && /^[a-z0-9-]{1,80}$/.test(s)))) prior = v;
  }
} catch {}
if((tagged||params.has("utm_campaign")) && !["reload","back_forward"].includes(performance.getEntriesByType("navigation")[0]?.type))prior=null;
const source = tagged ? (sources.get(tagged) || "other") : prior?.source || (facebook ? "facebook" : instagram ? "instagram" : "other");
const sourceKind = prior?.source === source ? prior.kind : tagged ?
  (params.has("utm_source") ? "utm" : "alias") : (facebook || instagram) ? "referrer" : "other";
const isHubPath = path => ["/", "/index.html", "/vi/", "/en/"].includes(path);
const onHub = isHubPath(location.pathname);
// Restrict attribution to campaign placements. Never forward raw query text.
const campaigns = new Set(["engineering-playgrounds","production-cases","awesome-engineering"]);
const campaignValue = params.get("utm_campaign");
const campaignName = campaigns.has(campaignValue) ? campaignValue : campaigns.has(prior?.campaign) ? prior.campaign : "none";
const labCodes=["cache","pool","retry","stampede","index-scan","replica-lag","rate-limit","queue","load-balancer","idempotency"];
function placementTag(value){
  if(/^(page|group|broadcast)_[0-9]{1,3}$/.test(value||""))return value;
  if(campaignName!=="engineering-playgrounds")return "none";
  const match=/^(?:(group|broadcast|page)_)?([a-z-]+)$/.exec(value||"");
  if(!match)return "none";
  const i=labCodes.indexOf(match[2]);
  return i<0 ? "none" : (match[1]||"page")+"_"+String(i+1).padStart(2,"0");
}
const campaignSlot = source==="facebook" ? placementTag(params.get("utm_content") || prior?.slot) : "none";
const casePage=document.querySelector("article.case-route");
const validCase = id => /^case-(pending|pool|vacuum|index-scan|stampede)$/.test(id||"")?id:"none";
const carriedCase=validCase(casePage?.id || prior?.incident);
function insiderUrl(id){
  const tag=new Map([[2186651,"PaymentSystem"],[2116449,"Caching101"],[2116484,"Redis101"]]).get(Number(id));
  if(tag)return "https://www.patreon.com/techcraft_official/posts?filters%5Btag%5D=%23"+tag;
  if(Number(id)===2116574)return "https://www.patreon.com/posts/155821288";
  return "https://www.patreon.com/collection/"+id;
}
let entryRepo = prior?.entry || null;
function visitState(repo) {
  return {tcVisit:{source,kind:sourceKind,slot:campaignSlot,campaign:campaignName,incident:carriedCase,repo:repo||null,entry:entryRepo}};
}
function rememberVisit(repo) {
  try { history.replaceState({...history.state,...visitState(repo)},""); } catch {}
}
if(onHub||casePage) rememberVisit(casePage ? currentRepo() : prior?.repo);
let lastView;
const seen = new WeakSet();
function report(name, repo, fields = {}) {
  const lab=document.querySelector("body.lab-mode #lab");
  const context=lab ? {lab_id:lab.dataset.labId, lab_method:lab.dataset.method,
    cta_variant:lab.dataset.variant} : {};
  if (typeof window.gtag !== "function") return;
  window.gtag("event", name, {
    send_to: "G-8VWCJG1F0N",
    tc_source: source, source_kind: sourceKind, campaign_slot: campaignSlot, tc_campaign:campaignName, case_id:carriedCase, repo_slug: repo || "none",
    entry_repo: entryRepo || "none", page_kind: casePage ? "case" : lab ? "playground" : onHub ? "hub" : location.pathname.includes("/topics/") ? "path" : repo ? "guide" : "directory",
    guide_lang: lang, ...context, ...fields
  });
}
function trackView() {
  const repo = currentRepo();
  const lab=document.querySelector("body.lab-mode #lab");
  const view=lab ? "lab/"+repo : repo;
  if (view === lastView) return;
  const landing = lastView === undefined && !internal && !prior &&
    !["reload","back_forward"].includes(performance.getEntriesByType("navigation")[0]?.type);
  lastView = view;
  if (landing && repo) entryRepo = repo;
  rememberVisit(repo);
  if (!repo) return;
  report("tc_repo_view", repo, {view_type:landing ? "landing" : "internal"});
  if(lab) report("tc_lab_view",repo);
}
document.addEventListener("submit", e=>{
  if(e.target.id!=="quick")return;
  const dest=new URL(e.target.action);
  if(dest.origin!==location.origin)return;
  try {
    sessionStorage.setItem(handoffKey,JSON.stringify({time:Date.now(),path:dest.pathname,
      source,kind:sourceKind,slot:campaignSlot,campaign:campaignName,incident:carriedCase,entry:entryRepo,repo:null}));
  } catch {}
},true);
document.addEventListener("click", e => {
  const a = e.target.closest("a[href]");
  if (!a || a.origin !== location.origin || a.target === "_blank" || e.defaultPrevented ||
      e.ctrlKey || e.metaKey || e.altKey || e.shiftKey || e.button !== 0) return;
  if (a.pathname === location.pathname && a.search === location.search) return;
  if (a.matches("[data-guide]")) return;
  try {
    sessionStorage.setItem(handoffKey, JSON.stringify({time:Date.now(),path:a.pathname,
      source,kind:sourceKind,slot:campaignSlot,campaign:campaignName,incident:validCase(a.closest('.case-route')?.id||carriedCase),entry:entryRepo,repo:currentRepo(),
      catalog:a.hash === "#udemy" ? placement(a) : null}));
  } catch {}
}, true);
if (onHub && location.hash === "#udemy" && ["nav","footer","sidebar","guide","content"].includes(prior?.catalog)) {
  report("tc_udemy_browse", currentRepo(), {cta_position:prior.catalog,link_step:"browse",click_target:"catalog"});
}
const emit = (event, fields = {}) => {
  const record = {event, source, lang, ...fields};
  if (window.dataLayer) window.dataLayer.push(record);
  window.dispatchEvent(new CustomEvent("techcraft:event", {detail:record}));
  if(event==="directory_search") report("tc_search_results",null,{result_count:fields.results});
  if (event === "lesson_expand") {
    report("tc_lesson_expand", fields.repo, {lesson_part:fields.part});
    if(fields.part==="insider_preview")report("tc_preview_open",fields.repo,{cta_position:"guide"});
  }
  if(event==="lesson_share" && fields.method==="copy")report("tc_guide_copy",fields.repo);
  if (event === "lesson_open") report("tc_lesson_open", fields.repo, {next_repo:fields.destination});
};
function offerFields(a, kind, browse) {
  if (browse) return {click_target:"catalog", offer_kind:"catalog"};
  if (kind === "udemy") {
    const course = a.pathname.slice(1).replace(/-udemy(?:-en)?$/, "");
    return {click_target:course, offer_kind:"course", course_lang:course==="payment" && a.pathname.endsWith("-en") ? "en":"vi"};
  }
  const tag=new URL(a.href).searchParams.get("filters[tag]");
  if(["#PaymentSystem","#Redis101","#Caching101"].includes(tag))return {click_target:"tag_"+tag.slice(1),offer_kind:"topic"};
  const series = a.pathname.match(/^\/collection\/(\d+)\/?$/);
  const post = a.pathname.match(/^\/posts\/(\d+)/);
  if (post) return {click_target:"post_"+post[1],offer_kind:["155821288","160402749"].includes(post[1]) ? "free_sample":"article"};
  if (series) return {click_target:"series_"+series[1],offer_kind:"collection"};
  if (a.pathname.endsWith("/collections")) return {click_target:"collections",offer_kind:"catalog"};
  return {click_target:"membership",offer_kind:"membership"};
}
function trackOfferView(a) {
  const kind = product(a);
  if (kind!=="dev_insider" && kind!=="udemy") return;
  const browse = a.origin===location.origin && ["#udemy","#dev-insider"].includes(a.hash);
  report("tc_offer_view",currentRepo(),{
    offer_product:kind, case_id:a.closest(".case-route")?.id || carriedCase, cta_position:placement(a),link_step:browse?"browse":"outbound",...offerFields(a,kind,browse)
  });
}
function trackClick(a) {
  const kind = product(a);
  if (!kind) return;
  const browse = a.origin === location.origin && ["#udemy","#dev-insider"].includes(a.hash);
  const step = browse ? "browse" : a.origin === location.origin ? "internal" : "outbound";
  const repo = currentRepo();
  const position = placement(a);
  emit(kind + "_click", {repo:a.dataset.lesson || repo, placement:position, step});
  if (browse && !onHub) return; // Report on arrival instead of racing page unload.
  const fields = {cta_position:position,link_step:step};
  const incident=a.closest(".case-route");
  if(incident)fields.case_id=incident.id;
  if (kind === "reading_guide" || kind === "github_repo") {
    report("tc_" + kind + "_click",repo,fields);
  } else if (kind === "dev_insider" || kind === "udemy") {
    Object.assign(fields, offerFields(a, kind, browse));
    report("tc_" + kind + (browse ? "_browse" : "_click"), repo, fields);
    if (fields.offer_kind==="membership") report("tc_membership_click",repo,fields);
    if (fields.offer_kind==="free_sample") report("tc_sample_click",repo,fields);
  }
}
document.addEventListener("click", e => {
  const a = e.target.closest("a[href]");
  if (a) trackClick(a);
},true);
document.addEventListener("auxclick", e => {
  const a = e.target.closest("a[href]");
  if (a && e.button === 1) trackClick(a);
},true);
      function product(a) {
        if (a.matches(".review-method")) return "";
        if (a.matches(".spot-related a")) return "companion";
        if (a.matches(".spot-actions a:nth-child(2)")) return "reading_guide";
        if (a.matches(".spot-actions a:first-child") || a.hostname === "github.com") return "github_repo";
        if ((a.origin === location.origin && a.hash === "#udemy") ||
            (a.hostname === "dub.sh" && (a.pathname.endsWith("-udemy") || a.pathname === "/payment-udemy-en")) ||
            a.hostname === "www.udemy.com") return "udemy";
        if (a.hostname === "www.patreon.com" || /cta-insider|#dev-insider/.test(a.href)) return "dev_insider";
        return "";
      }
      function placement(a) {
        if (a.closest(".resource-matches")) return "catalog_search";
        if (a.closest(".insight-preview")) return "preview";
        if (a.closest(".spot-next-step")) return "guide_end";
        if (a.closest("#di-items")) return "collection_list";
        if (a.closest("#udemy-list")) return "course_list";
        if (a.closest("#dev-insider")) return "hub_insider";
        return a.closest("#lab") ? "playground" : a.closest(".spotlight") ? "guide" :
          a.closest(".gh-tabs") ? "nav" : a.closest(".hero-actions") ? "hero" :
          a.closest("aside") ? "sidebar" : a.closest("footer") ? "footer" : "content";
      }
      const visible = typeof IntersectionObserver === "function" && new IntersectionObserver(entries => {
        for (const entry of entries) {
          if (entry.intersectionRatio < 0.5 || seen.has(entry.target)) continue;
          seen.add(entry.target);
          const a = entry.target;
          if (a.closest("#lab-success")) report("tc_lab_offer_view",currentRepo(),{click_target:product(a)});
          trackOfferView(a);
          emit("cta_impression", {repo: currentRepo(), product:product(a), placement:placement(a)});
          visible.unobserve(a);
        }
      },{threshold:0.5});
      function observeLinks() {
        if (!visible) return;
        visible.disconnect();
        for (const a of document.querySelectorAll("a[href]")) {
          if (product(a) && !seen.has(a)) visible.observe(a);
        }
      }
      let milestones = new Set();
      window.addEventListener("scroll", () => {
        const guide = document.querySelector(".spotlight.open");
        const end = guide ? guide.getBoundingClientRect().bottom + scrollY : document.documentElement.scrollHeight;
        for (const depth of [25,50,75,100]) {
          if ((scrollY + innerHeight + 1) * 100 >= end * depth && !milestones.has(depth)) {
            milestones.add(depth);
            emit("scroll_depth", {repo:currentRepo(), depth});
          }
        }
      },{passive:true});

      let invalidSlug = "";
      let visibleLimit = 20;

      const UI = {
        en: {
          docTitleDefault: `techcraft-official/awesome-engineering: 101 Curated GitHub Repos for Production Engineers`,
          docTitlePillars: `8 Engineering Pillars | TechCraft Awesome Engineering`,
          hubPill: "Engineering Hub",
          starLabel: "Star on GitHub ↗",
          tabOverview: "Overview",
          tabDir: "Directory",
          tabPil: "Pillars",
          tabOrg: "GitHub Org ↗",
          tabDi: "Dev Insider ↗",
          tabUdemy: "Udemy",
          heroTitle: `101 High-Signal Repos for Production Engineers`,
          heroDesc: `Stop bookmarking giant repositories without knowing where to start. Every entry pairs a concrete <strong>Start Here</strong> path with TechCraft&apos;s production lens and a real-world thought experiment.`,
          p1: "Curated, not dumped",
          p2: 'Exact "Start Here" path',
          p3: "Production trade-offs > hype",
          p4: "Updated " + payload.updated_at,
          searchPh: "Search repos, Redis…",
          allLevels: "Level: All",
          sortCurated: "Sort: Curated",
          sortStars: "Sort: Most stars",
          sortAlpha: "Sort: Name A–Z",
          viewList: "List",
          viewCards: "Cards",
          allChip: "All",
          showing: (shown, totalFiltered, totalAll) => shown < totalFiltered ? `Showing ${shown} of ${totalFiltered} repositories` : `${totalFiltered} of ${totalAll} repositories`,
          showMore: (n) => `Show ${n} more`,
          showAll: (n) => `Show all (${n})`,
          clearFilters: "Clear filters ×",
          propose: "Propose a repo →",
          startHere: "Start here",
          openGuide: "Read guide",
          openGh: "GitHub ↗",
          verified: "Verified",
          spotOpenGh: "Open repo ↗",
          spotOpenRead: "Start reading ↗",
          spotCopy: "Copy link",
          spotStartH: "Start here",
          spotLensH: "TechCraft’s take",
          spotScenarioH: "Production scenario",
          nextBadge: "TechCraft Deep Dive",
          nextH: "Keep learning",
          nextD: "External repos give great breadth. TechCraft breaks down the underlying internals, real trade-offs, and failure labs step by step:",
          nextCompanion: "Free TechCraft guide",
          nextOverview: "Overview & all 8 official channels →",
          copied: "Share link copied!",
          empty: "No repositories matched your filter. Try clearing the search or selecting another pillar.",
          invalidRepo: (slug) => `Repository <strong>${esc(slug)}</strong> was not found in this directory. Showing all 101 repositories below.`,
          pilTitle: `8 Engineering Pillars`,
          pilDesc: `Explore 101 curated repositories grouped by production domain. Open any standout repo directly or filter the full directory by pillar.`,
          pilRepos: (n) => `${n} repos`,
          pilFilterBtn: (n) => `Filter ${n} repos →`,
          pilTopLabel: "Top starred in this pillar",
          pilCompanion: "Companion:",
          sbAbout: "About",
          sbAboutD: `A production-first curated directory of 101 high-signal GitHub repositories for Backend, System Design, Database Internals, SRE, DevOps & AI Engineers.`,
          sbReadme: "Readme",
          sbLicense: "MIT license",
          sbContrib: "Contributing",
          sbPillars: "Pillars",
          sbRepos: "TechCraft Core Repos",
          sbEco: "Deep-Dive Ecosystem",
          sbDiCta: "Read Backend P01 (VI) ↗",
          sbUdH: "Udemy Courses",
          sbUdOffer: "4 courses",
          sbOpenOverview: "TechCraft · 8 Official Channels →",
          ftOverview: "Overview",
          ftDir: "Directory",
          ftPillars: "Pillars",
          ftUdemy: "Udemy Courses",
        },
        vi: {
          docTitleDefault: `techcraft-official/awesome-engineering: 101 Repo Đáng Đọc Cho Production Engineer`,
          docTitlePillars: `8 Trụ cột Kỹ thuật | TechCraft Awesome Engineering`,
          hubPill: "Engineering Hub",
          starLabel: "Star trên GitHub ↗",
          tabOverview: "Tổng quan",
          tabDir: "Danh bạ",
          tabPil: "Trụ cột",
          tabOrg: "GitHub Org ↗",
          tabDi: "Dev Insider ↗",
          tabUdemy: "Udemy",
          heroTitle: `101 repo cho kỹ sư phần mềm`,
          heroDesc: `Mỗi repo có điểm bắt đầu, phân tích và một tình huống thực tế.`,
          p1: "Tuyển chọn, không nhồi link",
          p2: "Chỉ rõ mục đọc đầu tiên",
          p3: "Trade-off thực tế > trào lưu",
          p4: "Cập nhật " + payload.updated_at,
          searchPh: "Tìm repo, Redis, K8s…",
          allLevels: "Mức độ: Tất cả",
          sortCurated: "Sắp xếp: Tuyển chọn",
          sortStars: "Sắp xếp: Nhiều sao",
          sortAlpha: "Sắp xếp: A–Z",
          viewList: "Danh sách",
          viewCards: "Thẻ",
          allChip: "Tất cả",
          showing: (shown, totalFiltered, totalAll) => shown < totalFiltered ? `Đang hiển thị ${shown} / ${totalFiltered} repo` : `${totalFiltered} / ${totalAll} repo`,
          showMore: (n) => `Xem thêm ${n} repo`,
          showAll: (n) => `Hiện tất cả (${n})`,
          clearFilters: "Bỏ lọc ×",
          propose: "Đề xuất thêm repo →",
          startHere: "Mở trước",
          openGuide: "Xem bài học",
          openGh: "GitHub ↗",
          verified: "Đã kiểm tra",
          spotOpenGh: "Mở repo gốc ↗",
          spotOpenRead: "Mở bài đọc ↗",
          spotCopy: "Sao chép link",
          spotStartH: "Bắt đầu từ đâu?",
          spotLensH: "Góc nhìn từ TechCraft",
          spotScenarioH: "Tình huống thực tế",
          nextBadge: "Lộ trình chuyên sâu · TechCraft",
          nextH: "Học tiếp theo chủ đề",
          nextD: "Repo ngoài giúp mở rộng góc nhìn. TechCraft đi sâu cơ chế bên dưới, số liệu thực tế và bài lab xử lý sự cố theo lộ trình:",
          nextCompanion: "Tài liệu miễn phí của TechCraft",
          nextOverview: "Tổng quan TechCraft & 8 kênh chính thức →",
          copied: "Đã sao chép link chia sẻ!",
          empty: "Không tìm thấy repo phù hợp. Thử xóa từ khóa hoặc chọn trụ cột khác.",
          invalidRepo: (slug) => `Không tìm thấy repo <strong>${esc(slug)}</strong> trong danh bạ. Đang hiển thị toàn bộ 101 repo bên dưới.`,
          pilTitle: `8 Trụ cột Kỹ thuật`,
          pilDesc: `Khám phá 101 repo tuyển chọn theo từng miền Production. Mở nhanh repo nổi bật hoặc bấm lọc danh bạ theo đúng trụ cột.`,
          pilRepos: (n) => `${n} repo`,
          pilFilterBtn: (n) => `Lọc ${n} repo →`,
          pilTopLabel: "Nhiều sao nhất trong trụ cột",
          pilCompanion: "Repo gốc:",
          sbAbout: "Giới thiệu",
          sbAboutD: `Danh bạ tuyển chọn theo góc nhìn Production gồm 101 GitHub repo chất lượng cao cho Backend, System Design, Database Internals, SRE, DevOps & AI Engineer.`,
          sbReadme: "README",
          sbLicense: "MIT",
          sbContrib: "Đóng góp",
          sbPillars: "8 Trụ cột",
          sbRepos: "6 Repo gốc của TechCraft",
          sbEco: "Hệ sinh thái đào sâu",
          sbDiCta: "Đọc miễn phí · Backend P01 ↗",
          sbUdH: "Khóa học Udemy",
          sbUdOffer: "4 khóa học",
          sbOpenOverview: "TechCraft · 8 kênh chính thức →",
          ftOverview: "Tổng quan",
          ftDir: "Danh bạ",
          ftPillars: "Trụ cột",
          ftUdemy: "Khóa học Udemy",
        },
      };

      const el = (id) => document.getElementById(id);
      const esc = (s) => String(s || "").replace(/[&<>"']/g, m => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[m]));
      const norm = (s) => String(s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/đ/g, "d");
      const diText = (funnel) => (funnel && funnel.di_key && DI_LABELS_BY_KEY[funnel.di_key] && DI_LABELS_BY_KEY[funnel.di_key][lang]) || (funnel && funnel.di_label) || "";

      const hubUrl = () => HUB_URL + lang + "/";
      const hubChannelsUrl = () => `${hubUrl()}#channels`;
      const courseUrl = url => lang === "en" && url === "https://dub.sh/payment-udemy" ? "https://dub.sh/payment-udemy-en" : url;
      const hubUdemyUrl = () => `${hubUrl()}#udemy`;
      const siteUrl = (extra = "") => {
        const parts = [];
        if (extra) parts.push(extra);
        if (lang === "vi") parts.push("lang=vi");
        return parts.length ? `${SITE_URL}?${parts.join("&")}` : SITE_URL;
      };

      function showToast(msg) {
        const t = el("toast");
        t.textContent = msg;
        t.classList.add("show");
        setTimeout(() => t.classList.remove("show"), 1800);
      }

      function readStateFromUrl() {
        const p = new URLSearchParams(window.location.search);
        const direct = location.pathname.match(/^[/]playgrounds[/]([a-z0-9-]+)[/](vi|en)[/]?$/);
        const lab = labs.find(l => l.id === direct?.[1]);
        const route = lab ? [null,lab.slug,direct[2]] : location.pathname.match(/[/]repo[/]([a-z0-9-]+)[/](?:(vi|en)[/]?)?$/);
        const qLang = (route?.[2] || location.pathname.match(/^[/]awesome-engineering[/](vi|en)[/]?$/)?.[1] || p.get("lang") || (route ? "en" : "")).toLowerCase();
        if (qLang === "vi" || qLang === "en") {
          lang = qLang;
          try { localStorage.setItem("tc_lang", lang); } catch (_) {}
        } else {
          try {
            const saved = localStorage.getItem("tc_lang");
            if (saved === "vi" || saved === "en") lang = saved;
          } catch (_) {}
        }
        query = (p.get("q") || "").slice(0,120);
        el("search").value = query;
        const tabRaw = (p.get("tab") || "").toLowerCase();
        if (tabRaw === "about") {
          window.location.replace(hubUrl());
          return;
        }
        activeTab = tabRaw === "pillars" ? "pillars" : "directory";
        const catRaw = p.get("cat") || "all";
        activeCat = catIds.has(catRaw) ? catRaw : "all";
        const repoRaw = lab?.slug || p.get("repo") || route?.[1] || "";
        if (activeTab === "directory" && repoRaw) {
          if (bySlug.has(repoRaw)) {
            activeSlug = repoRaw;
            invalidSlug = "";
          } else {
            activeSlug = "";
            invalidSlug = repoRaw;
          }
        } else {
          activeSlug = "";
          invalidSlug = "";
        }
      }

      function buildUrlString() {
        const p = new URLSearchParams();
        if (activeTab === "pillars") {
          p.set("tab", "pillars");
        } else {
          if (activeSlug) p.set("repo", activeSlug);
          if (query.trim()) p.set("q", query.trim());
          if (activeCat !== "all") p.set("cat", activeCat);
        }
        if (lang === "vi" && activeSlug) p.set("lang", "vi");
        const qs = p.toString();
        const path = new URL(SITE_URL).pathname;
        if (activeTab === "directory" && activeSlug && bySlug.has(activeSlug)) {
          const cat = activeCat === "all" ? "" : "?cat=" + encodeURIComponent(activeCat);
          const prefix = path + "repo/" + encodeURIComponent(activeSlug) + "/";
          const explicitEn = location.pathname.replace(/[/]$/, "") === prefix + "en";
          return prefix + (lang === "vi" ? "vi/" : explicitEn ? "en/" : "") + cat;
        }
        return path + lang + "/" + (qs ? "?" + qs : "");
      }

      function syncUrl(push = false, lab = false) {
        const target = lab ? labUrl(activeSlug) : buildUrlString();
        const current = window.location.pathname + window.location.search + location.hash;
        if (push && target !== current) {
          history.pushState(visitState(activeSlug), "", target);
        } else if (target !== current) {
          history.replaceState(visitState(activeSlug), "", target);
        }
      }

      function syncCrossSiteLinks() {
        el("brand-home").href = hubUrl();
        el("tab-overview").href = hubUrl();
        el("sb-open-about").href = hubChannelsUrl();
        el("tab-udemy").href = hubUdemyUrl();
        el("ft-overview").href = hubUrl();
        el("ft-dir").href = siteUrl();
        el("ft-pillars").href = siteUrl("tab=pillars");
        el("ft-udemy").href = hubUdemyUrl();
      }

      function updateDocTitle() {
        trackView();
        const t = UI[lang];
        if (document.body.classList.contains("lab-mode")) {
          document.title = el("lab").querySelector("h1").textContent + " · TechCraft";
          document.querySelector('link[rel="canonical"]').href = new URL(labUrl(activeSlug), SITE_URL).href;
          return;
        }
        const page = activeSlug && bySlug.has(activeSlug) ? "repo/" + activeSlug + "/" + (lang === "vi" ? "vi/" : "") : "";
        document.querySelector('link[rel="canonical"]').href = SITE_URL + (page || lang + "/");
        if (activeTab === "pillars") {
          document.title = t.docTitlePillars;
        } else if (activeSlug && bySlug.has(activeSlug)) {
          const r = bySlug.get(activeSlug);
          const ttl = lang === "vi" ? r.title_vi : r.title_en;
          document.title = `${r.repository} — ${ttl} | TechCraft Awesome Engineering`;
        } else {
          document.title = t.docTitleDefault;
        }
      }

      function syncTabUI() {
        const isDir = activeTab === "directory";
        const isPil = activeTab === "pillars";

        el("tab-dir").classList.toggle("active", isDir);
        el("tab-dir").setAttribute("aria-selected", String(isDir));
        el("tab-pillars").classList.toggle("active", isPil);
        el("tab-pillars").setAttribute("aria-selected", String(isPil));

        el("pillars-view").classList.toggle("open", isPil);
        el("directory-section").style.display = isDir ? "" : "none";
        el("shelf").style.display = isDir ? "" : "none";
        el("query-tips").style.display = isDir ? "" : "none";
        el("query-tips").innerHTML = ["API timeout",label("Truy vấn chậm","Slow query"),"Redis",label("Hàng đợi","Queue")].map(t=>'<button type="button">'+t+'</button>').join("");
        el("query-tips").onclick = e=>{ if(e.target.tagName==="BUTTON") syncSearchInputs(e.target.textContent); };
        if (isDir && !activeSlug) { renderShelf(); renderList(); }

        if (isPil) {
          document.body.classList.remove("is-guide","lab-mode");
          el("spotlight").classList.remove("open");
          el("intro-box").style.display = "none";
          el("invalid-repo-banner").classList.remove("open");
          renderPillars();
        } else {
          renderInvalidBanner();
          renderSpotlight();
        }
      }

      function switchTab(tab, push = true, opts = {}) {
        if (!opts.preserveSlug) listOrigin = null;
        activeTab = tab;
        if (tab === "pillars") {
          activeSlug = "";
          invalidSlug = "";
        } else if (!opts.preserveSlug) {
          activeSlug = "";
          invalidSlug = "";
        }
        syncTabUI();
        updateDocTitle();
        syncUrl(push);
        if (!opts.noScroll) window.scrollTo({ top: 0, behavior: "smooth" });
      }

      function syncSearchInputs(val) {
        query = val.slice(0,120);
        visibleLimit = 20;
        if (el("search").value !== query) el("search").value = query;
        if ((activeSlug || activeTab !== "directory") && val.trim()) {
          switchTab("directory", true, { noScroll: true });
        }
        renderList();
        if (!activeSlug) syncUrl(false);
      }

      function renderInvalidBanner() {
        const banner = el("invalid-repo-banner");
        if (activeTab !== "directory" || !invalidSlug) {
          banner.classList.remove("open");
          return;
        }
        el("invalid-repo-text").innerHTML = UI[lang].invalidRepo(invalidSlug);
        banner.classList.add("open");
      }

      const label = (vi, en) => lang === "vi" ? vi : en;
      const guideUrl = slug => SITE_URL + "repo/" + slug + "/" + (lang === "vi" ? "vi/" : "");
      const readingPath = slug => payload.paths.find(path => path.slugs.includes(slug));
      const memory = {};
      function getList(key) {
        try {
          const list = JSON.parse(localStorage.getItem("tc_" + key) || "[]");
          return Array.isArray(list) ? [...new Set(list.filter(s => bySlug.has(s)))] : [];
        } catch { return []; }
      }
      function putList(key, list) {
        memory[key] = list;
        try { localStorage.setItem("tc_" + key, JSON.stringify(list)); }
        catch { showToast(label("Chỉ lưu trong tab này", "Saved in this tab only")); }
      }
      memory.saved = getList("saved");
      memory.recent = getList("recent");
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
  tools.insertAdjacentHTML("afterend",'<details class="tc-group-box"><summary>'+L("Bộ sưu tập của tôi","My collections")+'</summary>'+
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
    if(tally(path)===path.slugs.length){
      report("tc_path_complete",r.slug,{path_size:path.slugs.length});
      inviteStar(out.parentElement,"path");
    }
  };
  const share=document.createElement("button");
  share.type="button";share.className="btn";share.textContent=L("Chia sẻ tình huống","Share scenario");
  const solution=box.querySelector('details[data-part="discussion"]');
  (solution || tools).append(share);
  share.classList.add("scenario-share");
  share.onclick=async()=>{
    const text=r["scenario_"+lang], url=guideUrl(r.slug);
    try{
      if(navigator.share)await navigator.share({title:r["title_"+lang],text,url});
      else {await navigator.clipboard.writeText(text+"\n"+url);showToast(L("Đã sao chép tình huống và link","Scenario and link copied"))}
      report("tc_scenario_share",r.slug,{share_method:navigator.share?"native":"clipboard"});
    }catch(e){
      if(e.name==="AbortError")return;
      let manual=box.querySelector(".scenario-manual");
      if(!manual){
        manual=document.createElement("textarea");
        manual.className="scenario-manual";
        manual.readOnly=true;manual.rows=4;
        manual.setAttribute("aria-label",L("Sao chép tình huống","Copy scenario"));
        share.after(manual);
      }
      manual.value=text+"\n"+url;manual.focus();manual.select();
      showToast(L("Sao chép nội dung đã chọn","Copy the selected text"));
    }
  };
  if(!r.worked)return;
  const c=r.worked[lang],choices=[c.correct,c.incorrect];
  if(r.order%2===0)choices.reverse();
  const card=document.createElement("div");
  card.className="study-card";
  card.innerHTML='<h3>'+esc(c.focus || L("Ví dụ từng bước","Worked example"))+'</h3>'+
    '<div class="study-body"><div class="tc-flow">'+c.flow.split(" → ").map(x=>'<span>'+esc(x)+'</span>').join('<i aria-hidden="true">→</i>')+'</div>'+
    (c.focus ? [L("Giả định","Assumptions"),L("Lời giải mẫu","Worked solution"),L("Cách kiểm tra","How to verify")] : [L("Cách làm ban đầu","First approach"),L("Điều chỉnh","Revised approach"),L("Đánh đổi và kiểm chứng","Trade-offs and checks")]).map((title,i)=>
    '<h3>'+title+'</h3><p>'+esc([c.baseline,c.change,c.cost][i]).replace(/ ([②③④])/g,'</p><p>$1')+'</p>').join("")+
    '<fieldset><legend>'+esc(c.question)+'</legend>'+choices.map(x=>'<button class="btn" type="button">'+esc(x)+'</button>').join("")+
    '<p role="status"></p></fieldset></div>';
  share.before(card);
  card.querySelectorAll("button").forEach((b,i)=>b.onclick=()=>{
    const correct=choices[i]===c.correct;
    report("tc_case_answer",r.slug,{answer_correct:correct ? 1 : 0});
    card.querySelector('[role="status"]').textContent=(correct?L("Đúng. ","Correct. "):L("Thử lại. ","Try again. "))+c.reason;
    card.querySelectorAll("button").forEach(item=>item.setAttribute("aria-pressed",String(item===b)));
  });
}

function inviteStar(parent, milestone){
  if(!parent || parent.querySelector(".star-invite"))return;
  try{
    const key="tc_star_prompt_v1";
    if(localStorage.getItem(key))return;
    localStorage.setItem(key,milestone);
  }catch{return}
  const a=document.createElement("a");
  a.className="star-invite";
  a.href="https://github.com/techcraft-official/awesome-engineering";
  a.target="_blank";a.rel="noopener noreferrer";
  a.textContent=label("Hữu ích với bạn? Lưu repo bằng Star trên GitHub ↗","Useful? Star the GitHub repo to save it ↗");
  a.addEventListener("click",()=>report("tc_star_prompt_click",currentRepo(),{milestone}));
  parent.append(a);
}
      function lessonMarkup(r) {
        const blocks = [
          ["discussion", "Cách tiếp cận", "Approach"],
          ["mistake", "Lỗi dễ mắc", "Common pitfall"],
          ["limit", "Khi nào cần đổi cách làm?", "When does this break down?"],
          ["exercise", "Thử áp dụng", "Try it yourself"]
        ];
        return '<details class="spot-answer" data-part="discussion"><summary>'+label("Xem bài giải","Show solution")+'</summary>'+(r.worked?.[lang]?.focus ? [] : blocks).filter(([k]) => r[k]?.[lang]).map(([k, vi, en]) =>
          '<h3>'+label(vi,en)+'</h3><p>'+esc(r[k][lang])+'</p>').join("")+'</details>';
      }
      function guideLink(slug, origin, text) {
        return '<a data-guide="'+slug+'" data-origin="'+origin+'" href="'+guideUrl(slug)+'">'+esc(text || bySlug.get(slug)["title_"+lang])+'</a>';
      }
      const topicUrl = path => SITE_URL + "topics/" + (path ? path.en.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") + "/" : "") + (lang === "vi" ? "vi/" : "");
      function pathMarkup(r) {
        const path = readingPath(r.slug);
        const i = path.slugs.indexOf(r.slug);
        const others = path.slugs.slice(i+1).concat(path.slugs.slice(0,i)).slice(0,3);
        return '<nav class="lesson-path" aria-label="'+label("Bài liên quan","Related lessons")+'"><strong>'+
          label("Đọc tiếp","Keep reading")+' · <a href="'+topicUrl(path)+'">'+esc(path[lang])+'</a></strong><span>'+(i+1)+' / '+path.slugs.length+'</span><div>'+
          others.map(slug => guideLink(slug,"related",slug)).join("")+'</div></nav>';
      }
      function savedLabel() {
        return memory.saved.includes(activeSlug) ? label("Đã lưu ✓","Saved ✓") : label("Lưu bài","Save");
      }
      function renderShelf() {
        if (activeSlug) return;
        const shelf = el("shelf");
        const selected = Array.from(shelf.querySelectorAll("details[open]"),d=>d.id);
        const section = (key,name) => '<details id="shelf-'+key+'"><summary>'+name+' ('+memory[key].length+')</summary><div>'+
          (memory[key].map(s => guideLink(s,key)).join("") || label("Chưa có bài nào.","No lessons yet."))+
          (key==="recent" && memory.recent.length ? '<button class="btn" id="clear-history">'+label("Xóa lịch sử trên máy","Clear history on this device")+'</button>' : "")+'</div></details>';
        shelf.innerHTML = '<a href="'+topicUrl()+'">'+label("18 lộ trình","18 paths")+'</a>'+
          '<a href="'+hubUrl()+'#labs">Playgrounds</a>'+
          '<details id="library"><summary>'+label("Tủ sách của tôi","My library")+'</summary>'+
          (memory.recent.length ? '<div>'+label("Đọc tiếp","Continue")+' · '+guideLink(memory.recent[0],"recent")+'</div>' : "")+
          '<details id="shelf-paths"><summary>'+label("Lộ trình","Paths")+'</summary><div>'+
          '<a class="btn" href="'+topicUrl()+'">'+label("Cả 18 lộ trình →","All 18 paths →")+'</a>'+
          payload.paths.map(path => '<details><summary>'+esc(path[lang])+' · '+tally(path)+'/'+path.slugs.length+'</summary><ol>'+
            path.slugs.map(s => '<li>'+guideLink(s,"path")+'</li>').join("")+'</ol></details>').join("")+'</div></details>'+
          section("saved",label("Đã lưu","Saved"))+section("recent",label("Gần đây","Recent"))+
          '<button class="btn" id="surprise">'+label("Bài ngẫu nhiên","Random lesson")+'</button>'+studyShelf()+'</details>';
        bindShelf();
        selected.forEach(id=>{if(id && el(id)) el(id).open=true;});
        el("surprise").onclick=()=>{
          const pool = repos.filter(r=>r.slug!==activeSlug);
          const slug = pool[Math.floor(Math.random()*pool.length)].slug;
          emit("lesson_open",{repo:currentRepo(),destination:slug,origin:"random"});
          openRepoSpotlight(slug);
        };
        if(el("clear-history")) el("clear-history").onclick=()=>{
          putList("recent",[]);
          try {localStorage.removeItem("tc_focus_v2");localStorage.removeItem("tc_read_part")} catch {}
          renderShelf();el("shelf-recent").querySelector("summary").focus();
        };
      }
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
      function bindLesson(r, box) {
        mountLab(r,box);
        if (document.body.classList.contains("lab-mode")) return;
        bindStudy(r,box);
        if (memory.recent[0]!==r.slug) putList("recent",[r.slug,...memory.recent.filter(s=>s!==r.slug)].slice(0,10));
        const save = el("save-lesson");
        save.onclick=()=>{
          const saved = !memory.saved.includes(r.slug);
          putList("saved",saved ? [r.slug,...memory.saved] : memory.saved.filter(s=>s!==r.slug));
          save.textContent=savedLabel();
          save.setAttribute("aria-pressed",String(saved));
          emit("lesson_save",{repo:r.slug,saved});
          renderShelf();
        };
        box.querySelectorAll(".spot-answer").forEach(d=>d.ontoggle=()=>{
          if(d.dataset.restored) {delete d.dataset.restored;return;}
          if(!d.isConnected)return;
          if(d.open) rememberTopic("answer",r.slug);
          if(d.open) emit("lesson_expand",{repo:r.slug,part:d.dataset.part});
          const reading = d.open ? d : box.querySelector("details[data-part][open]");
          try {
            if(reading) localStorage.setItem("tc_read_part",r.slug+"/"+reading.dataset.part);
            else localStorage.removeItem("tc_read_part");
          } catch {}
        });
        if (location.hash==="#continue") {
          let saved="";
          try {saved=localStorage.getItem("tc_read_part")} catch {}
          const section=[...box.querySelectorAll("details[data-part]")].find(d=>saved===r.slug+"/"+d.dataset.part);
          if(section) {
            section.open=true;
            requestAnimationFrame(()=>section.scrollIntoView({block:"start",behavior:"instant"}));
          }
          history.replaceState(history.state,"",location.pathname+location.search);
        }
        box.querySelectorAll(".review-method").forEach(a=>{
          a.href="https://github.com/techcraft-official/awesome-engineering/blob/main/REVIEW"+(lang==="en"?".en":"")+".md";
        });
      }
      document.addEventListener("click", e=>{
        const a=e.target.closest("a[data-guide]");
        if (!a || e.defaultPrevented || e.button!==0 || e.ctrlKey || e.metaKey || e.altKey || e.shiftKey) return;
        e.preventDefault();
        emit("lesson_open",{repo:currentRepo(),destination:a.dataset.guide,origin:a.dataset.origin});
        openRepoSpotlight(a.dataset.guide);
      });
      function renderSpotlight() {
        document.body.classList.remove("lab-mode");
        document.body.classList.toggle("is-guide", !!activeSlug && activeTab==="directory");
        const box = el("spotlight");
        const intro = el("intro-box");
        if (activeTab !== "directory") {
          box.classList.remove("open");
          box.innerHTML = "";
          return;
        }
        const r = bySlug.get(activeSlug);
        if (!r) {
          box.classList.remove("open");
          box.innerHTML = "";
          intro.style.display = "";
          return;
        }
        intro.style.display = "none";
        el("repo-container").replaceChildren();
        el("shelf").replaceChildren();
        const t = UI[lang];
        const catName = lang === "vi" ? r.category_name_vi : r.category_name_en;
        const catColor = CAT_COLORS[r.category_id] || "#58a6ff";
        const title = lang === "vi" ? r.title_vi : r.title_en;
        const summary = lang === "vi" ? r.summary_vi : r.summary_en;
        const readFirst = lang === "vi" ? r.read_first_vi : r.read_first_en;
        const scenario = lang === "vi" ? r.scenario_vi : r.scenario_en;
        const shareUrl = payload.site_url + "repo/" + encodeURIComponent(r.slug) + "/" + (lang === "vi" ? "vi/" : "");
        const general = r.funnel.di_key === "HOME";
        const diLbl = r.follow_up ? "P"+String(r.follow_up.part).padStart(2,"0")+" · "+r.follow_up[lang] : general ? (lang === "vi" ? "Xem quyền lợi thành viên" : "View membership")
          : diText(r.funnel).replace(/^Dev Insider: /, "").replace(/ ?[(].*$/, "");
        const free = r.funnel.di_url === "https://www.patreon.com/posts/155821288?collection=2114789";
        const destination = free ? label("Đọc miễn phí","Free lesson in Vietnamese")
          : r.follow_up ? label("Mở bài trên Patreon","Read in Vietnamese on Patreon")
          : label("Xem bộ bài trên Patreon","Browse collection in Vietnamese");
        const udHome = r.funnel.ud_url.endsWith("#udemy");
        const udLink = udHome ? hubUdemyUrl() : courseUrl(r.funnel.ud_url);
        const udLbl = udHome ? (lang === "vi" ? "Xem 4 khóa video" : "Browse all 4 courses")
          : r.funnel.ud_url === "https://dub.sh/payment-udemy" ? label("Payment System", "Payment System · English")
          : r.funnel.ud_label.split(" (")[0].replace(" for Production", lang === "vi" ? " thực chiến" : " for Production") + (lang === "en" ? " (VI)" : "");

        const nextStep = r.next_step?.[lang];
        const access = r.slug==="spec-kit" ? label("P05 mở cho khách. P09 về đối soát cần mở khóa.","P05 is public. P09 on reconciliation requires unlocking. Both are in Vietnamese.")
          : r.slug==="papers-we-love" ? label("Xem P04 trên Patreon và kiểm tra quyền đọc tại đó.","View P04 in Vietnamese on Patreon for access details.")
          : r.funnel.di_url.endsWith("/2160616")
          ? label("Cả 16 bài dành cho hội viên miễn phí và trả phí.","All 16 lessons are open to free and paid members.")
          : r.funnel.di_url.endsWith("/2126081")
          ? label("Bài 1–5 miễn phí. Bài 6–15 dành cho hội viên trả phí.","Lessons 1–5 are free. Lessons 6–15 require paid membership.") : "";
        const bridge = {
          "ai-agents-for-beginners":["awesome-distributed-systems","Kiểm tra thiết kế khi một dịch vụ ngừng phản hồi","Test the design when a service stops responding"],
          "claude-cookbooks":["tech-interview-handbook","Giải thích quyết định kỹ thuật khi phỏng vấn","Defend your technical decision in an interview"],
          "awesome-mcp-servers":["public-apis","Kiểm tra retry khi công cụ gọi API","Test retries when a tool calls an API"]
        }[r.slug];
        const labPractice = {
          "spec-kit":["payment-pending","Thử webhook trễ và trùng","Test delayed and duplicate webhooks"],
          "prompt-engineering-guide":["payment-pending","Thử quy tắc xử lý thanh toán","Test payment rules"],
          "papers-we-love":["index-scan","Khi nào quét bảng nhanh hơn?","When does a table scan win?"],
          "computer-science":["queue","Thử tăng tốc độ nhận việc","Increase the arrival rate"]
        }[r.slug];
        const tryNext = labPractice ? '<div class="bridge-next"><a href="/'+(labPractice[0]==="payment-pending"?"cases":"playgrounds")+'/'+labPractice[0]+'/'+lang+'/">'+label("Thử miễn phí · ","Free lab · ")+label(labPractice[1],labPractice[2])+' →</a></div>' : bridge ? '<div class="bridge-next"><small>'+label("Thử áp dụng miễn phí","Free practice")+'</small>'+guideLink(bridge[0],"ai_practice",label(bridge[1],bridge[2])+" →")+'</div>' : "";
        const memberLink = `<a class="membership-link" href="https://www.patreon.com/cw/techcraft_official/membership" target="_blank" rel="noopener noreferrer">${label("Xem quyền lợi hội viên","View membership benefits")} ↗</a>`;
        const readingBtn = r.reading_url
          ? `<a class="btn" href="${esc(r.reading_url)}" target="_blank" rel="noopener noreferrer">${esc(t.spotOpenRead)}</a>`
          : "";
        const hint = lessonMarkup(r);
        const scenarioHtml = scenario
          ? `<div class="md-alert md-alert-important"><div class="md-alert-title">${ICO_IMP}${esc(t.spotScenarioH)}</div><p>${esc(scenario)}</p>${hint}</div>`
          : "";

        box.innerHTML = `
          <div class="spot-source">
            <button type="button" class="back-link" id="spot-close" aria-label="${label('Về danh bạ','Back to directory')}">←<span> ${label("Danh bạ","Directory")}</span></button>
            <div class="spot-head">
              <div class="spot-head-left">
                ${ICO_REPO}
                <span class="spot-repo-name" title="${esc(r.repository)}"><span class="spot-owner">${esc(r.repository.split("/")[0])}/</span>${esc(r.repository.split("/").pop())}</span>
                <span class="label-pill spot-public-pill">Public</span>
                <span class="spot-star-tag" title="${esc(r.checked)}">${ICO_STAR}${esc(r.stars_display || "—")}</span>
                <span class="label-pill"><span class="pdot-lg" style="width:8px;height:8px;background:${catColor};margin-right:5px;"></span>${esc(catName)}</span>
                <span class="label-pill">${esc(r.level.replace("->", "→"))}</span>
              </div>
            </div>
          </div>
          <div class="spot-body">
            <div class="spot-hero-grid">
              <div class="spot-hero-left">
                <h1 class="spot-title" tabindex="-1">${esc(title)}</h1>
                <div class="spot-actions">
                  <a class="btn btn-primary" href="${esc(r.url)}" target="_blank" rel="noopener noreferrer">${esc(t.spotOpenGh)}</a>
                  ${readingBtn}
                </div>
              </div>
            </div>
            ${scenarioHtml}
            <div class="md-alert md-alert-note">
              <div class="md-alert-title">${ICO_NOTE}${esc(t.spotLensH)}</div>
              <p>${esc(summary)}</p>
            </div>
            <div class="md-alert md-alert-tip">
              <div class="md-alert-title">${ICO_TIP}${esc(t.spotStartH)}</div>
              <p class="mono-path">${esc(readFirst)}</p>
            </div>
            <p class="source-credit">TechCraft · ${label("Kiểm tra nguồn","Source checked")} ${esc(r.checked)} · <a class="review-method" target="_blank" rel="noopener noreferrer">${label("Cách chọn bài","Review method")} ↗</a></p>
            <p class="spot-source-info">${esc(r.repository)} · ${esc(catName)} · ${esc(r.level.replace("->","→"))}</p>
            ${r.practice ? `<div class="practice"><p>${esc(r.practice[lang][0])}</p><a class="btn" href="${esc(r.practice[lang][2])}">${esc(r.practice[lang][1])} →</a></div>` : ""}
            ${r.preview ? `<details class="spot-answer insight-preview" data-part="insider_preview">
              <summary><small>${label("Ví dụ miễn phí từ TechCraft","Free worked example by TechCraft")}</small><br>${esc(r.preview[lang][0])}</summary>
              <p>${esc(r.preview[lang][1])}</p>
              ${nextStep ? "" : memberLink}
            </details>` : ""}
            ${general ? tryNext : `<section class="spot-next-step">
              <div class="spot-next-head"><h2 class="spot-next-h">${esc(nextStep ? nextStep[0] : t.nextH)}</h2></div>
              ${nextStep ? `<p class="step-reason">${esc(nextStep[1])}</p>` : ""}
              ${tryNext}
              ${access ? '<p class="step-access">'+esc(access)+'</p>' : ""}
              <div class="spot-next-btns">
                <a class="btn btn-insider-solid" href="${esc(r.funnel.di_url)}" target="_blank" rel="noopener noreferrer">
                  ${nextStep
                    ? `<strong>${label("Đọc thử","Preview")} ${esc(diLbl)} ↗</strong><small>Dev Insider · ${label(r.follow_up?"Bài trên Patreon":"Bộ bài trên Patreon","In Vietnamese on Patreon")}</small>`
                    : `<strong>Dev Insider · ${esc(destination)} ↗</strong><small>${esc(diLbl)}</small>`}
                </a>
                ${udHome ? "" : `<a class="btn btn-udemy-hl" href="${esc(udLink)}" target="_blank" rel="noopener noreferrer">
                  <strong>Udemy · ${label("Xem giáo trình","View syllabus")} ↗</strong><small>${esc(udLbl)}</small>
                </a>`}
              </div>
              ${r.slug==="spec-kit" ? '<a class="membership-link" target="_blank" rel="noopener noreferrer" href="https://www.patreon.com/posts/161106747">'+label("Xem trước P09 · Đối soát","Preview P09 · Reconciliation · VI")+' ↗</a>' : nextStep ? memberLink : ""}
            </section>`}
            <div class="spot-next-meta">
              <span class="spot-related">${esc(t.nextCompanion)} <a href="${esc(r.related_tc_repo.url)}" target="_blank" rel="noopener noreferrer">${esc(r.related_tc_repo.name)} ↗</a></span>
              <details class="lesson-options"><summary>${label("Lưu, chia sẻ và đánh dấu đã học","Save, share and track progress")}</summary>
              <div class="lesson-tools">
                <button type="button" class="btn" id="save-lesson" aria-pressed="${memory.saved.includes(r.slug)}">${savedLabel()}</button>
                <button type="button" class="btn" id="spot-copy">${esc(t.spotCopy)}</button>
              </div>
              <input class="share-manual" id="manual-link" readonly hidden aria-label="${esc(t.spotCopy)}" value="${esc(shareUrl)}">
              </details>
            </div>
            <p class="lab-note"><a href="https://github.com/techcraft-official/awesome-engineering/blob/main/CONTRIBUTING.md" target="_blank" rel="noopener noreferrer">${label("Góp ý bài học","Suggest a correction")} ↗</a></p>
            ${pathMarkup(r)}
            <button type="button" class="back-link" id="back-end">← ${label("Về danh bạ","Back to directory")}</button>
          </div>
        `;
        bindLesson(r,box);
        box.classList.add("open");

        milestones.clear();
        emit("spotlight_view",{repo:activeSlug});
        requestAnimationFrame(observeLinks);
        if (document.body.classList.contains("lab-mode")) return;
        el("spot-close").addEventListener("click", () => {
          activeSlug = "";
          invalidSlug = "";
          syncTabUI();
          const origin = listOrigin;
          listOrigin = null;
          const trigger = origin && document.querySelector('#repo-container [data-open="' + origin.slug + '"]');
          (trigger || el("tab-dir")).focus({preventScroll:true});
          window.scrollTo({top:trigger ? origin.top : 0, behavior:"instant"});
          updateDocTitle();
          syncUrl(true);
        });
        el("back-end").onclick=()=>el("spot-close").click();
        el("spot-copy").addEventListener("click", async () => {
          try {
            await navigator.clipboard.writeText(shareUrl);
            emit("lesson_share",{repo:r.slug,method:"copy"});
            showToast(t.copied);
          } catch {
            const input = el("manual-link");
            input.value = shareUrl;
            input.hidden = false;
            input.focus();
            input.select();
            emit("lesson_share",{repo:r.slug,method:"manual_prompt"});
            showToast(lang === "vi" ? "Hãy sao chép đường dẫn đã chọn" : "Copy the selected URL");
          }
        });
      }

      function renderChipsAndSidebar() {
        const t = UI[lang];
        const counts = {};
        repos.forEach(r => counts[r.category_id] = (counts[r.category_id] || 0) + 1);

        const chips = [`<button type="button" class="chip ${activeCat === "all" ? "active" : ""}" data-cat="all">${esc(t.allChip)} <span class="cnt">${repos.length}</span></button>`];
        cats.forEach(c => {
          const label = (CAT_SHORT[lang] && CAT_SHORT[lang][c.id]) || c.name_en;
          const col = CAT_COLORS[c.id] || "#58a6ff";
          chips.push(`<button type="button" class="chip ${activeCat === c.id ? "active" : ""}" data-cat="${esc(c.id)}"><span class="pdot" style="background:${col}"></span>${esc(label)} <span class="cnt">${counts[c.id] || 0}</span></button>`);
        });
        el("chips").innerHTML = chips.join("");
        el("chips").querySelectorAll("button").forEach(btn => {
          btn.addEventListener("click", () => {
            activeCat = btn.dataset.cat;
            visibleLimit = 20;
            renderChipsAndSidebar();
            renderList();
            syncUrl(true);
          });
        });

        const sortedCats = [...cats].sort((a, b) => (counts[b.id] || 0) - (counts[a.id] || 0));
        el("lang-bar").innerHTML = sortedCats.map(c => {
          const cnt = counts[c.id] || 0;
          const pct = (cnt / repos.length * 100).toFixed(1);
          const col = CAT_COLORS[c.id] || "#58a6ff";
          const label = lang === "vi" ? c.name_vi : c.name_en;
          return `<button type="button" data-cat="${esc(c.id)}" style="width:${pct}%;background:${col};" title="${esc(label)} (${cnt} — ${pct}%)"></button>`;
        }).join("");
        el("lang-legend").innerHTML = sortedCats.map(c => {
          const cnt = counts[c.id] || 0;
          const pct = (cnt / repos.length * 100).toFixed(1);
          const col = CAT_COLORS[c.id] || "#58a6ff";
          const label = (CAT_SHORT[lang] && CAT_SHORT[lang][c.id]) || c.name_en;
          return `<button type="button" class="lang-item" data-cat="${esc(c.id)}"><span class="pdot" style="background:${col};width:8px;height:8px;border-radius:50%;flex-shrink:0;"></span><span class="lang-name">${esc(label)}</span><span class="lang-pct">${pct}%</span></button>`;
        }).join("");
        el("lang-bar").querySelectorAll("button").forEach(btn => btn.addEventListener("click", () => selectCat(btn.dataset.cat)));
        el("lang-legend").querySelectorAll("button").forEach(btn => btn.addEventListener("click", () => selectCat(btn.dataset.cat)));

        el("sb-core-repos").innerHTML = CORE_REPOS.map(cr => `<li><a href="${esc(cr.url)}" target="_blank" rel="noopener noreferrer">${ICO_REPO}<span>${esc(cr.name)}</span></a></li>`).join("");

        el("sb-ud-links").innerHTML = SB_UD_LINKS.map(u =>
          `<a class="sb-ud-link" href="${esc(courseUrl(u.url))}" target="_blank" rel="noopener noreferrer"><span>${esc(lang === "vi" ? u.vi : u.en)}</span><span>↗</span></a>`
        ).join("");
      }

      function selectCat(catId, forceSet = false) {
        activeCat = forceSet ? catId : (activeCat === catId ? "all" : catId);
        visibleLimit = 20;
        activeSlug = "";
        invalidSlug = "";
        activeTab = "directory";
        syncTabUI();
        renderChipsAndSidebar();
        renderList();
        updateDocTitle();
        syncUrl(true);
        el("directory-section").scrollIntoView({ behavior: "smooth", block: "start" });
      }

      const glossary = [
        ["database","co so du lieu","db"], ["postgresql","postgres"], ["k8s","kubernetes"],
        ["cache","bo nho dem"], ["hang doi","queue"], ["truy van","query"], ["cham","slow"],
        ["timeout","het thoi gian cho"], ["chi muc","index"],
        ["replica","ban sao"], ["retry","thu lai"], ["ket noi","connection"]
      ];
      const searchable = text => norm(text).replace(/[^a-z0-9+#]+/g," ").trim();
      const equivalents = [["hang doi","queue"],["truy van cham","slow query"],["co so du lieu","database"]];
      const searchIndex = new Map(repos.map(r => {
        const path = payload.paths.find(p=>p.slugs.includes(r.slug));
        const fields = ["title","summary","read_first","scenario","category_name"].flatMap(k=>[r[k+"_vi"],r[k+"_en"]]);
        const notes = ["discussion","mistake","limit","exercise"].flatMap(k=>Object.values(r[k] || {}));
        const title = searchable([r.repository, r.slug,r.title_vi,r.title_en].join(" "));
        const lab = labs.find(l=>l.slug===r.slug);
        const extra = lab ? [...lab.terms,lab.title_vi,lab.title_en,lab.summary_vi,lab.summary_en] : [];
        const body = searchable([title,...fields,...notes,...extra,r.follow_up?.vi,r.follow_up?.en,r.level,path.vi,path.en].join(" "));
        return [r.slug,{title,body,expanded:body+" "+glossary.filter(g=>g.some(x=>(" "+body+" ").includes(" "+x+" "))).flat().join(" ")}];
      }));
      function featuredResult(q) {
        if (!q) return;
        return labs.find(l=>l.terms.some(t=>searchable(t)===q)) ||
          (q==='cache stampede' ? {slug:'awesome-redis',title_vi:'50.000 khóa cache cùng hết hạn',title_en:'50,000 cache keys expire at once'} : null);
      }
      const resources = [[2114789, "Backend Internals", "Request chờ ở đâu khi API chậm?", "Where does a slow request wait?", "developer-roadmap", ["backend", "backend engineering", "backend engineering for production"]], [2291707, "API Design Patterns", "Client gửi lại request, làm sao tránh tạo đơn trùng?", "Can a retry create a second order?", "api-guidelines", ["api design", "thiết kế api"]], [2116484, "Redis & In-Memory Caching", "Redis đầy bộ nhớ sẽ loại key nào trước?", "Which key goes first when Redis fills up?", "awesome-redis", ["redis", "redis cache", "cache redis", "redis caching"]], [2116449, "Caching Strategies & Patterns", "Dữ liệu vừa đổi, khi nào cần xóa cache?", "When should a write invalidate the cache?", "system-design-primer", ["cache", "caching", "bộ nhớ đệm"]], [2555584, "Database Optimization", "Có index rồi, vì sao truy vấn vẫn chậm?", "Why is the query still slow with an index?", "awesome-postgres", ["tối ưu database", "sql chậm", "slow query", "tối ưu truy vấn", "tối ưu sql", "sql optimization", "sql performance", "sql index", "slow sql"]], [2115129, "Database Internals", "Xóa nửa bảng, vì sao ổ đĩa vẫn đầy?", "Why is the disk still full after deleting half a table?", "bustub", ["database", "postgres", "postgresql", "cơ sở dữ liệu"]], [2489303, "Database Design", "Hai người đặt ghế cuối cùng, ai được giữ chỗ?", "Can two buyers book the last seat?", "awesome-database-learning", ["thiết kế database", "production database design", "thiết kế cơ sở dữ liệu"]], [2221997, "Data Modeling Patterns", "Giá thay đổi, đơn cũ lưu giá nào?", "What price belongs on an old order?", "awesome-database-learning", ["data modeling", "mô hình dữ liệu"]], [2451327, "Data Architecture", "Khi nào nên tách dữ liệu báo cáo khỏi hệ thống giao dịch?", "When should reporting run on a separate store?", "awesome-distributed-systems", ["kiến trúc dữ liệu"]], [2186651, "Payment System", "Thanh toán bị timeout, có nên thử lại?", "A payment timed out. Is it safe to retry?", "system-design-101", ["payment", "thanh toán", "webhook", "idempotency", "payment system design", "thanh toán trực tuyến", "payments", "thiet ke he thong thanh toan"]], [2256242, "Transaction & Consistency", "Hai giao dịch cùng trừ tiền, làm sao giữ đúng số dư?", "How do concurrent debits preserve the balance?", "bustub", ["transaction", "giao dịch", "consistency"]], [2351128, "Replication & Scaling", "Vừa lưu xong, vì sao đọc lại vẫn thấy bản cũ?", "Why can a read return stale data after a write?", "awesome-postgres", ["replication", "replica", "replica lag"]], [2318606, "Distributed Systems Explained", "Mạng bị chia cắt, dịch vụ nào còn nhận ghi?", "Who can accept writes during a partition?", "awesome-distributed-systems", ["distributed systems", "hệ phân tán", "kafka", "hàng đợi", "queue"]], [2388709, "Event Sourcing & CQRS", "Làm sao dựng lại trạng thái đơn từ sự kiện?", "How do you rebuild an order from its events?", "modular-monolith-with-ddd", ["event sourcing", "cqrs"]], [2116574, "HTTP · Backend Internals P01", "Đọc miễn phí · Request đi qua server như thế nào?", "Free article · How does a request travel through a server?", "computer-science", ["system foundations", "mini lessons"]], [2220113, "TechCraft Dev Insider", "Chọn lộ trình và lưu tiến độ học thế nào?", "How do I choose a path and save my progress?", "developer-roadmap", ["dev insider", "devinsider"]], [2126081, "System Design Interview", "Nên hỏi gì trước khi vẽ kiến trúc?", "What should I ask before sketching the design?", "tech-interview-handbook", ["interview", "phỏng vấn", "system design interview prep", "phỏng vấn system design"]], [2160616, "AI-Proof Engineer", "Khi AI viết code, kỹ sư cần rèn kỹ năng nào?", "Which skills matter when AI writes code?", "prompt-engineering-guide", ["AI proof", "AI-Proof Engineer", "spec kit", "prompt engineering", "prompt", "ai agent", "mcp", "rag", "ai agents"]]];
      const courses = [["Backend Engineering", "https://dub.sh/backend-udemy", 2114789, "developer-roadmap"], ["Database Internals", "https://dub.sh/database-udemy", 2115129, "bustub"], ["Production Database Design", "https://dub.sh/db-design-udemy", 2489303, "awesome-database-learning"], ["Payment System", "https://dub.sh/payment-udemy", 2186651, "system-design-101"]];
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
    return topic(hubUrl()+"#dev-insider",label("Chọn trong 18 chủ đề","Browse 18 topics in Vietnamese"),"Dev Insider");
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
  if(group)parts.push(external(insiderUrl(group[0]),label("Dev Insider","Dev Insider · VI"),group[1],label(group[2],group[3])));
  for(const [title,url] of (all && lang==="en" ? [...selected].sort((a,b)=>Number(b[1].endsWith("/payment-udemy"))-Number(a[1].endsWith("/payment-udemy"))) : selected)){
    const link=courseUrl(url);
    parts.push(external(link,"Udemy · "+(link.endsWith("-en")?"EN":"VI"),title,label("Xem giáo trình và học phí","View syllabus and price")));
  }
  return '<section class="resource-matches"><h3>'+label("Gợi ý theo chủ đề","Related resources")+'</h3>'+parts.join("")+'</section>';
}
      function getFiltered() {
        const qn = searchable(query), terms = qn.split(" ").filter(Boolean);
        const exact = exactRepo(qn);
        const scores = new Map();
        let list = repos.filter(r => {
          if (activeCat !== "all" && r.category_id !== activeCat) return false;
          if (activeLevel !== "all" && r.level !== activeLevel) return false;
          if (!qn) return true;
          if (r===exact) { scores.set(r,10000); return true; }
          const {title,body,expanded} = searchIndex.get(r.slug);
          const aliases = equivalents.find(pair=>pair.includes(qn));
          if (aliases && !aliases.some(t=>(" "+body+" ").includes(" "+t+" "))) return false;
          if (!terms.every(t=>t.length<=3 ? (" "+expanded+" ").includes(" "+t+" ") : expanded.includes(t))) return false;
          scores.set(r,(featuredResult(qn)?.slug===r.slug?500:0)+(title.includes(qn)?200:0)+(body.includes(qn)?100:0)+terms.reduce((n,t)=>n+(title.includes(t)?3:body.includes(t)?1:0),0));
          return true;
        });
        if (qn && sortBy === "curated") list.sort((a,b)=>scores.get(b)-scores.get(a));
        if (sortBy === "stars") list = [...list].sort((a, b) => (b.stars_num || 0) - (a.stars_num || 0));
        else if (sortBy === "alpha") list = [...list].sort((a, b) => a.repository.localeCompare(b.repository));
        return list;
      }

      let listOrigin;
      function openRepoSpotlight(slug) {
        if (!activeSlug && activeTab==="directory") listOrigin = {slug,top:window.scrollY};
        activeSlug = slug;
        invalidSlug = "";
        if (activeTab !== "directory") {
          activeTab = "directory";
          syncTabUI();
        } else {
          renderSpotlight();
        }
        syncUrl(true);
        updateDocTitle();
        el("spotlight").querySelector("h1").focus({preventScroll:true});
        window.scrollTo({ top: 0, behavior: "instant" });
      }

      function renderPillars() {
        const t = UI[lang];
        const byCat = {};
        cats.forEach(c => byCat[c.id] = []);
        repos.forEach(r => {
          if (byCat[r.category_id]) byCat[r.category_id].push(r);
        });

        const cardsHtml = cats.map(c => {
          const list = byCat[c.id] || [];
          const cnt = list.length;
          const pct = (cnt / repos.length * 100).toFixed(1);
          const col = CAT_COLORS[c.id] || "#58a6ff";
          const name = lang === "vi" ? c.name_vi : c.name_en;
          const tagline = lang === "vi" ? (CAT_TAGLINES_VI[c.id] || c.tagline_en) : c.tagline_en;
          const top3 = [...list].sort((a, b) => (b.stars_num || 0) - (a.stars_num || 0)).slice(0, 3);
          const tcPair = TC_BY_KEY[c.tc_key] || TC_BY_KEY.roadmap;

          return `
            <article class="pillar-card">
              <div class="pillar-card-head">
                <h2 class="pillar-card-title"><span class="pdot-lg" style="background:${col}"></span><span>${esc(name)}</span></h2>
                <span class="label-pill">${esc(t.pilRepos(cnt))}</span>
              </div>
              <div class="pillar-share" title="${pct}%">
                <span style="width:${Math.max(4, Number(pct))}%;background:${col};"></span>
              </div>
              <p class="pillar-tagline">${esc(tagline)}</p>
              <ul class="pillar-top-list" aria-label="${esc(t.pilTopLabel)}">
                ${top3.map(r => `
                  <li>
                    <button type="button" class="pillar-top-btn" data-open="${esc(r.slug)}">${esc(r.repository)}</button>
                    <span class="pillar-top-stars">${ICO_STAR}${esc(r.stars_display || "—")}</span>
                  </li>
                `).join("")}
              </ul>
              <div class="pillar-card-foot">
                <span class="pillar-comp">${esc(t.pilCompanion)} <a href="${esc(tcPair[1])}" target="_blank" rel="noopener noreferrer">${esc(tcPair[0])}</a></span>
                <button type="button" class="btn btn-sm" data-filter-cat="${esc(c.id)}">${esc(t.pilFilterBtn(cnt))}</button>
              </div>
            </article>
          `;
        }).join("");

        el("pillars-view").innerHTML = `
          <div class="pillars-head-box">
            <h1>${esc(t.pilTitle)}</h1>
            <p>${esc(t.pilDesc)}</p>
          </div>
          <div class="pillars-grid">${cardsHtml}</div>
        `;
        el("pillars-view").querySelectorAll("button[data-open]").forEach(btn => {
          btn.addEventListener("click", () => openRepoSpotlight(btn.dataset.open));
        });
        el("pillars-view").querySelectorAll("button[data-filter-cat]").forEach(btn => {
          btn.addEventListener("click", () => selectCat(btn.dataset.filterCat, true));
        });
      }

      function renderList() {
        const t = UI[lang];
        const list = getFiltered();
        const shown = list.slice(0, visibleLimit);
        el("query-tips").hidden = !!list.length;
        el("result-count").textContent = t.showing(shown.length, list.length, repos.length);
        const clearBtn = el("btn-clear-filters");
        if (clearBtn) {
          clearBtn.textContent = t.clearFilters;
          clearBtn.classList.toggle("show", activeCat !== "all" || activeLevel !== "all" || query.trim() !== "");
        }
        const container = el("repo-container");
        const suggestions = findResources();
        if (!list.length) {
          el("query-tips").hidden = !!suggestions;
          if (suggestions) el("result-count").textContent = label("Có tài liệu liên quan","Related resources found");
          requestAnimationFrame(observeLinks);
          container.innerHTML = suggestions || `<div class="empty">${esc(t.empty)}</div>`;
          return;
        }
        let html = "";
        if (viewMode === "cards") {
          html = `<div class="repo-cards-grid">` + shown.map(r => {
            const title = lang === "vi" ? r.title_vi : r.title_en;
            const catName = (CAT_SHORT[lang] && CAT_SHORT[lang][r.category_id]) || r.category_name_en;
            const col = CAT_COLORS[r.category_id] || "#58a6ff";
            return `
              <article class="pin-card">
                <div class="pin-card-head">
                  <button type="button" class="repo-link-btn" data-open="${esc(r.slug)}">${ICO_REPO}<span>${esc(r.repository)}</span></button>
                  <span class="label-pill">${esc(r.level.split("/")[0].replace("->", "→").trim())}</span>
                </div>
                <p class="repo-desc">${esc(title)}</p>
                  ${query.trim() ? '<p class="repo-desc">'+esc(r["scenario_"+lang])+'</p>' : ""}
                <div class="pin-card-foot">
                  <button type="button" class="btn btn-sm" data-open="${esc(r.slug)}">${esc(t.openGuide)}</button>
                  <div class="repo-meta-line">
                    <span class="repo-meta-item"><span class="pdot-lg" style="background:${col}"></span>${esc(catName)}</span>
                    <span class="repo-meta-item">${ICO_STAR}${esc(r.stars_display || "—")}</span>
                  </div>
                  <a class="btn btn-sm" href="${esc(r.url)}" target="_blank" rel="noopener noreferrer">${esc(t.openGh)}</a>
                </div>
              </article>
            `;
          }).join("") + `</div>`;
        } else {
          html = shown.map(r => {
            const title = lang === "vi" ? r.title_vi : r.title_en;
            const readFirst = lang === "vi" ? r.read_first_vi : r.read_first_en;
            const catName = lang === "vi" ? r.category_name_vi : r.category_name_en;
            const col = CAT_COLORS[r.category_id] || "#58a6ff";
            return `
              <article class="repo-row">
                <div class="repo-row-main">
                  <div class="repo-row-title">
                    <button type="button" class="repo-link-btn" data-open="${esc(r.slug)}">${ICO_REPO}<span>${esc(r.repository)}</span></button>
                    <span class="label-pill">${esc(r.level.replace("->", "→"))}</span>
                  </div>
                  <p class="repo-desc">${esc(title)}</p>
                  ${query.trim() ? '<p class="repo-desc">'+esc(r["scenario_"+lang])+'</p>' : ""}
                  <div class="repo-start-inline"><strong>${esc(t.startHere)}:</strong> ${esc(readFirst)}</div>
                  <div class="repo-meta-line">
                    <span class="repo-meta-item"><span class="pdot-lg" style="background:${col}"></span>${esc(catName)}</span>
                    <span class="repo-meta-item">${ICO_STAR}${esc(r.stars_display || "—")}</span>
                    <span class="repo-meta-item">${esc(t.verified)} ${esc(r.checked || payload.updated_at)}</span>
                  </div>
                </div>
                <div class="repo-row-actions">
                  <button type="button" class="btn btn-sm" data-open="${esc(r.slug)}">${esc(t.openGuide)}</button>
                  <a class="btn btn-sm" href="${esc(r.url)}" target="_blank" rel="noopener noreferrer">${esc(t.openGh)}</a>
                </div>
              </article>
            `;
          }).join("");
        }

        const match = featuredResult(searchable(query));
        if (match && !exactRepo(searchable(query)) && list[0]?.slug===match.slug) {
          const url = match.id ? labUrl(match.slug) : guideUrl(match.slug);
          const action = match.id ? label("Thử ngay","Try now") : label("Xem bài giải","Explore case");
          html = '<a class="lab-start search-match" href="'+url+'"><span>'+esc(match["title_"+lang])+
            '<small>'+esc(list[0].repository)+'</small></span><b>'+action+' →</b></a>'+html;
        }
        const remaining = list.length - shown.length;
        if (remaining > 0) {
          const step = Math.min(20, remaining);
          html += `
            <div class="load-more-bar">
              <button type="button" class="btn btn-sm" id="btn-show-more">${esc(t.showMore(step))}</button>
              <button type="button" class="btn btn-sm btn-primary" id="btn-show-all">${esc(t.showAll(list.length))}</button>
            </div>
          `;
        }

        container.innerHTML = suggestions + html;
        requestAnimationFrame(observeLinks);
        container.querySelectorAll("button[data-open]").forEach(btn => {
          btn.addEventListener("click", () => openRepoSpotlight(btn.dataset.open));
        });
        const moreBtn = el("btn-show-more");
        const allBtn = el("btn-show-all");
        if (moreBtn) moreBtn.addEventListener("click", () => { visibleLimit += 20; renderList(); });
        if (allBtn) allBtn.addEventListener("click", () => { visibleLimit = list.length; renderList(); });
      }

      function applyLang() {
        const t = UI[lang];
        document.documentElement.lang = lang;
        el("btn-en").classList.toggle("active", lang === "en");
        el("btn-vi").classList.toggle("active", lang === "vi");
        el("hub-pill").textContent = t.hubPill;
        el("star-label").textContent = t.starLabel;
        el("tab-overview-lbl").textContent = t.tabOverview;
        el("tab-dir-lbl").textContent = t.tabDir;
        el("tab-pil-lbl").textContent = t.tabPil;
        el("tab-org-lbl").textContent = t.tabOrg;
        el("tab-di-lbl").textContent = t.tabDi;
        el("tab-udemy-lbl").textContent = t.tabUdemy;
        el("hero-title").textContent = t.heroTitle;
        el("hero-desc").innerHTML = t.heroDesc;
        el("p1").textContent = t.p1;
        el("p2").textContent = t.p2;
        el("p3").textContent = t.p3;
        el("p4").textContent = t.p4;
        el("filters-toggle").textContent = lang === "vi" ? "Bộ lọc" : "Filters";
        el("search").placeholder = t.searchPh;
        el("search").setAttribute("aria-label", label("Tìm trong bài học", "Search lessons"));
        el("level-filter").options[0].textContent = t.allLevels;
        el("sort-by").options[0].textContent = t.sortCurated;
        el("sort-by").options[1].textContent = t.sortStars;
        el("sort-by").options[2].textContent = t.sortAlpha;
        el("view-list").textContent = t.viewList;
        el("view-cards").textContent = t.viewCards;
        el("propose-link").textContent = t.propose;
        el("sb-about-h").textContent = t.sbAbout;
        el("sb-about-d").textContent = t.sbAboutD;
        el("sb-readme-lnk").textContent = t.sbReadme;
        el("sb-license-lnk").textContent = t.sbLicense;
        el("sb-contrib-lnk").textContent = t.sbContrib;
        el("sb-pillars-h").textContent = t.sbPillars;
        el("sb-repos-h").textContent = t.sbRepos;
        el("sb-eco-h").textContent = t.sbEco;
        el("sb-di-cta").textContent = t.sbDiCta;
        el("sb-ud-h").textContent = t.sbUdH;
        el("sb-ud-offer").textContent = t.sbUdOffer;
        el("sb-open-about").textContent = t.sbOpenOverview;
        el("ft-overview").textContent = t.ftOverview;
        el("ft-dir").textContent = t.ftDir;
        el("ft-pillars").textContent = t.ftPillars;
        el("ft-udemy").textContent = t.ftUdemy;
        syncCrossSiteLinks();
        renderChipsAndSidebar();
        syncTabUI();
        updateDocTitle();
        applyTheme();
      }

      function setLang(next) {
        if(next===lang)return;
        const sections = [...document.querySelectorAll("#spotlight details[data-part][open]")];
        const parts = sections.map(d=>d.dataset.part);
        const anchor = sections.filter(d=>d.getBoundingClientRect().top<=innerHeight).pop() || sections.at(-1);
        const y = anchor?.getBoundingClientRect().top;
        lang = next;
        try { localStorage.setItem("tc_lang", lang); } catch (_) {}
        applyLang();
        syncUrl(true, document.body.classList.contains("lab-mode"));
        for (const d of document.querySelectorAll("#spotlight details[data-part]")) {
          if (!parts.includes(d.dataset.part)) continue;
          d.dataset.restored="1";
          d.open=true;
          if (d.dataset.part===anchor?.dataset.part) {
            const offset=y<innerHeight ? y : 120;
            window.scrollBy({top:d.getBoundingClientRect().top-offset,behavior:"instant"});
          }
        }
      }

      el("btn-theme").addEventListener("click", () => { theme = theme === "dark" ? "light" : "dark"; try { localStorage.setItem("tc_theme", theme); } catch (_) {} applyTheme(); });
      el("btn-en").addEventListener("click", () => setLang("en"));
      el("btn-vi").addEventListener("click", () => setLang("vi"));
      el("filters-toggle").addEventListener("click", e => {
        const open = e.currentTarget.closest(".toolbar-row").classList.toggle("expanded");
        e.currentTarget.setAttribute("aria-expanded",String(open));
      });
      let searchTimer;
      el("search").addEventListener("input", e => {
        syncSearchInputs(e.target.value);
        clearTimeout(searchTimer);
        if (query.trim()) searchTimer = setTimeout(() => emit("directory_search",{results:getFiltered().length}),500);
      });
      el("level-filter").addEventListener("change", (e) => { activeLevel = e.target.value; visibleLimit = 20; renderList(); });
      el("sort-by").addEventListener("change", (e) => { sortBy = e.target.value; visibleLimit = 20; renderList(); });
      el("view-list").addEventListener("click", () => {
        viewMode = "list";
        el("view-list").classList.add("active");
        el("view-cards").classList.remove("active");
        renderList();
      });
      el("view-cards").addEventListener("click", () => {
        viewMode = "cards";
        el("view-cards").classList.add("active");
        el("view-list").classList.remove("active");
        renderList();
      });
      el("btn-clear-filters").addEventListener("click", () => {
        activeCat = "all";
        activeLevel = "all";
        query = "";
        visibleLimit = 20;
        el("search").value = "";
        el("level-filter").value = "all";
        renderChipsAndSidebar();
        renderList();
        syncUrl(true);
      });
      el("invalid-repo-close").addEventListener("click", () => {
        invalidSlug = "";
        el("invalid-repo-banner").classList.remove("open");
        syncUrl(false);
      });
      el("tab-dir").addEventListener("click", () => switchTab("directory", true));
      el("tab-pillars").addEventListener("click", () => switchTab("pillars", true));

      el("sb-topics").querySelectorAll(".topic-pill").forEach(btn => {
        btn.addEventListener("click", () => {
          syncSearchInputs(btn.dataset.q || "");
          el("directory-section").scrollIntoView({ behavior: "smooth", block: "start" });
        });
      });

      document.addEventListener("keydown", (e) => {
        if (e.key === "/" && !["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement.tagName)) {
          e.preventDefault();
          if (activeSlug || activeTab !== "directory") switchTab("directory", true, { noScroll: true });
          el("search").focus();
        }
      });

      window.addEventListener("popstate", () => {
        readStateFromUrl();
        applyLang();
      });

      function jumpToDirectoryIfNeeded() {
        if (!activeSlug && activeTab === "directory" && (query.trim() || activeCat !== "all" || window.location.hash === "#directory-section")) {
          el("directory-section").scrollIntoView({ behavior: "instant", block: "start" });
        }
      }

      readStateFromUrl();
      applyLang();
      if(query.trim() && !activeSlug) emit("directory_search",{results:getFiltered().length});
      requestAnimationFrame(jumpToDirectoryIfNeeded);
      window.addEventListener("load", () => requestAnimationFrame(jumpToDirectoryIfNeeded));
    })();
