(function () {
      const HUB_URL = "https://techcraft-official.github.io/";
      const SITE_URL = "https://techcraft-official.github.io/awesome-engineering/";

      function resolveInitialLang() {
        const q = (new URLSearchParams(window.location.search).get("lang") || "").toLowerCase();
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
          en: "TechCraft Dev Insider (Free P01–P05 previews)",
          vi: "TechCraft Dev Insider (Mở đọc thử P01–P05)",
        },
        "BE": {
          en: "Dev Insider: Backend Internals (Free P01–P05)",
          vi: "Dev Insider: Backend Internals (Miễn phí P01–P05)",
        },
        "DBI": {
          en: "Dev Insider: Database Internals (Free P01–P05)",
          vi: "Dev Insider: Database Internals (Miễn phí P01–P05)",
        },
        "DBO": {
          en: "Dev Insider: Database Optimization (Free P01–P05)",
          vi: "Dev Insider: Tối ưu Database (Miễn phí P01–P05)",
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
        { url: "https://dub.sh/backend-udemy", en: "Udemy: Backend Engineering", vi: "Udemy: Backend Engineering" },
        { url: "https://dub.sh/database-udemy", en: "Udemy: Database Internals", vi: "Udemy: Database Internals" },
        { url: "https://dub.sh/db-design-udemy", en: "Udemy: Production DB Design", vi: "Udemy: Prod DB Design" },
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
// Only hand off a short-lived, non-identifying context on internal navigation.
const params = new URLSearchParams(location.search);
const sources = new Map([
  ["fb","facebook"], ["facebook","facebook"], ["youtube","youtube"], ["ytb","youtube"],
  ["threads","threads"], ["github","github"], ["tiktok","tiktok"], ["tt","tiktok"]
]);
const tagged = (params.get("utm_source") || params.get("source") || "").trim().toLowerCase();
let ref = null;
try { ref = new URL(document.referrer); } catch {}
const internal = ref?.origin === location.origin;
const facebook = /(^|\.)facebook\.com$/.test(ref?.hostname || "") ||
  ref?.hostname === "com.facebook.katana" || ref?.hostname === "com.facebook.orca";
const handoffKey = "tc_navigation_v1";
let prior;
try {
  const item = sessionStorage.getItem(handoffKey);
  sessionStorage.removeItem(handoffKey);
  if (internal && item) {
    const v = JSON.parse(item);
    if (v.path === location.pathname && Date.now() - v.time < 120000 &&
        (v.source === "other" || sources.get(v.source) === v.source) &&
        ["utm","alias","referrer","other"].includes(v.kind) &&
        [v.repo,v.entry].every(s => s === null || (typeof s === "string" && /^[a-z0-9-]{1,80}$/.test(s)))) prior = v;
  }
} catch {}
const source = tagged ? (sources.get(tagged) || "other") : prior?.source || (facebook ? "facebook" : "other");
const sourceKind = prior?.source === source ? prior.kind : tagged ?
  (params.has("utm_source") ? "utm" : "alias") : facebook ? "referrer" : "other";
const onHub = location.pathname === "/" || location.pathname === "/index.html";
let entryRepo = prior?.entry || null;
let lastView;
const seen = new WeakSet();
function report(name, repo, fields = {}) {
  if (typeof window.gtag !== "function") return;
  window.gtag("event", name, {
    send_to: "G-8VWCJG1F0N",
    tc_source: source, source_kind: sourceKind, repo_slug: repo || "none",
    entry_repo: entryRepo || "none", page_kind: onHub ? "hub" : repo ? "guide" : "directory",
    guide_lang: lang, ...fields
  });
}
function trackView() {
  const repo = currentRepo();
  if (repo === lastView) return;
  const landing = lastView === undefined && !internal && !prior &&
    !["reload","back_forward"].includes(performance.getEntriesByType("navigation")[0]?.type);
  lastView = repo;
  if (!repo) return;
  if (landing) entryRepo = repo;
  report("tc_repo_view", repo, {view_type:landing ? "landing" : "internal"});
}
document.addEventListener("click", e => {
  const a = e.target.closest("a[href]");
  if (!a || a.origin !== location.origin || a.target === "_blank" || e.defaultPrevented ||
      e.ctrlKey || e.metaKey || e.altKey || e.shiftKey || e.button !== 0) return;
  const toHub = a.pathname === "/" || a.pathname === "/index.html";
  const topicBase = "/awesome-engineering/topics/";
  if (toHub === onHub && !location.pathname.startsWith(topicBase) && !a.pathname.startsWith(topicBase)) return;
  try {
    sessionStorage.setItem(handoffKey, JSON.stringify({time:Date.now(),path:a.pathname,
      source,kind:sourceKind,entry:entryRepo,repo:currentRepo(),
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
  if (event === "lesson_expand") report("tc_lesson_expand", fields.repo, {lesson_part:fields.part});
  if (event === "lesson_open") report("tc_lesson_open", fields.repo, {next_repo:fields.destination});
};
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
  if (kind === "reading_guide" || kind === "github_repo") {
    report("tc_" + kind + "_click",repo,fields);
  } else if (kind === "dev_insider" || kind === "udemy") {
    const target = a.pathname.match(/^\/collection\/(\d+)\/?$/);
    fields.click_target = browse ? "catalog" : target ? "series_" + target[1] :
      kind === "dev_insider" ? "membership" : a.pathname.slice(1).replace("-udemy","");
    report("tc_" + kind + (browse ? "_browse" : "_click"), repo, fields);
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
        if (a.matches(".spot-related a")) return "companion";
        if (a.matches(".spot-actions a:nth-child(2),.reading-path")) return "reading_guide";
        if (a.matches(".spot-actions a:first-child") || a.hostname === "github.com") return "github_repo";
        if ((a.origin === location.origin && a.hash === "#udemy") ||
            (a.hostname === "dub.sh" && a.pathname.endsWith("-udemy")) ||
            a.hostname === "www.udemy.com") return "udemy";
        if (a.hostname === "www.patreon.com" || /cta-insider|#dev-insider/.test(a.href)) return "dev_insider";
        return "";
      }
      function placement(a) {
        return a.closest(".spotlight") ? "guide" :
          a.closest(".gh-tabs") ? "nav" : a.closest(".hero-actions") ? "hero" :
          a.closest("aside") ? "sidebar" : a.closest("footer") ? "footer" : "content";
      }
      const visible = typeof IntersectionObserver === "function" && new IntersectionObserver(entries => {
        for (const entry of entries) {
          if (entry.intersectionRatio < 0.5 || seen.has(entry.target)) continue;
          seen.add(entry.target);
          const a = entry.target;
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
          spotOpenGh: "GitHub ↗",
          spotOpenRead: "Start reading ↗",
          spotCopy: "Copy link",
          spotStartH: "Start here",
          spotLensH: "Why we chose it",
          spotScenarioH: "Production scenario",
          nextBadge: "TechCraft Deep Dive",
          nextH: "Keep learning in Vietnamese",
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
          sbDiCta: "Preview Dev Insider (P01–P05) ↗",
          sbUdH: "Udemy Courses",
          sbUdOffer: "3 courses",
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
          openGuide: "Xem hướng dẫn",
          openGh: "GitHub ↗",
          verified: "Đã kiểm tra",
          spotOpenGh: "Mở repo gốc ↗",
          spotOpenRead: "Mở bài đọc ↗",
          spotCopy: "Sao chép link",
          spotStartH: "Bắt đầu từ đâu?",
          spotLensH: "Góc nhìn từ TechCraft",
          spotScenarioH: "Tình huống thực tế",
          nextBadge: "Lộ trình chuyên sâu · TechCraft",
          nextH: "Muốn học sâu hơn?",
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
          sbDiCta: "Đọc thử Dev Insider (P01–P05) ↗",
          sbUdH: "Khóa học Udemy",
          sbUdOffer: "3 khóa học",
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

      const hubUrl = () => (lang === "vi" ? `${HUB_URL}?lang=vi` : HUB_URL);
      const hubChannelsUrl = () => `${hubUrl()}#channels`;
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
        const route = location.pathname.match(/[/]repo[/]([a-z0-9-]+)[/](?:(vi|en)[/]?)?$/);
        const qLang = (route?.[2] || p.get("lang") || (route ? "en" : "")).toLowerCase();
        if (qLang === "vi" || qLang === "en") {
          lang = qLang;
          try { localStorage.setItem("tc_lang", lang); } catch (_) {}
        } else {
          try {
            const saved = localStorage.getItem("tc_lang");
            if (saved === "vi" || saved === "en") lang = saved;
          } catch (_) {}
        }
        const tabRaw = (p.get("tab") || "").toLowerCase();
        if (tabRaw === "about") {
          window.location.replace(hubUrl());
          return;
        }
        activeTab = tabRaw === "pillars" ? "pillars" : "directory";
        const catRaw = p.get("cat") || "all";
        activeCat = catIds.has(catRaw) ? catRaw : "all";
        const repoRaw = p.get("repo") || route?.[1] || "";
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
          if (activeCat !== "all") p.set("cat", activeCat);
        }
        if (lang === "vi") p.set("lang", "vi");
        const qs = p.toString();
        const path = new URL(SITE_URL).pathname;
        if (activeTab === "directory" && activeSlug && bySlug.has(activeSlug)) {
          const cat = activeCat === "all" ? "" : "?cat=" + encodeURIComponent(activeCat);
          const prefix = path + "repo/" + encodeURIComponent(activeSlug) + "/";
          const explicitEn = location.pathname.replace(/[/]$/, "") === prefix + "en";
          return prefix + (lang === "vi" ? "vi/" : explicitEn ? "en/" : "") + cat;
        }
        return qs ? path + "?" + qs : path;
      }

      function syncUrl(push = false) {
        const target = buildUrlString();
        const current = window.location.pathname + window.location.search;
        if (push && target !== current) {
          history.pushState(null, "", target);
        } else if (target !== current) {
          history.replaceState(null, "", target);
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
        const page = activeSlug && bySlug.has(activeSlug) ? "repo/" + activeSlug + "/" + (lang === "vi" ? "vi/" : "") : "";
        document.querySelector('link[rel="canonical"]').href = SITE_URL + page;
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
        if (isDir && !activeSlug) renderShelf();

        if (isPil) {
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
        query = val;
        visibleLimit = 20;
        if (el("search").value !== val) el("search").value = val;
        if (activeTab !== "directory" && val.trim()) {
          switchTab("directory", true, { noScroll: true });
        }
        renderList();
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
      function lessonMarkup(r) {
        const blocks = [
          ["discussion", "Xem gợi ý của TechCraft", "See a suggested approach"],
          ["mistake", "Lỗi dễ mắc", "Common pitfall"],
          ["limit", "Khi nào cần đổi cách làm?", "When does this break down?"],
          ["exercise", "Thử áp dụng", "Try it yourself"]
        ];
        return blocks.filter(([k]) => r[k]?.[lang]).map(([k, vi, en]) =>
          '<details class="spot-answer" data-part="'+k+'"><summary>'+label(vi,en)+'</summary><p>'+esc(r[k][lang])+'</p></details>').join("");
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
        const shelf = el("shelf");
        const selected = shelf.querySelector("details[open]")?.id;
        const section = (key,name) => '<details id="shelf-'+key+'"><summary>'+name+' ('+memory[key].length+')</summary><div>'+
          (memory[key].map(s => guideLink(s,key)).join("") || label("Chưa có bài nào.","No lessons yet."))+
          (key==="recent" && memory.recent.length ? '<button class="btn" id="clear-history">'+label("Xóa lịch sử trên máy","Clear history on this device")+'</button>' : "")+'</div></details>';
        shelf.innerHTML = '<details id="shelf-paths"><summary>'+label("Lộ trình","Paths")+'</summary><div>'+
          '<a class="btn" href="'+topicUrl()+'">'+label("Cả 18 lộ trình →","All 18 paths →")+'</a>'+
          payload.paths.map(path => '<details><summary>'+esc(path[lang])+'</summary><ol>'+
            path.slugs.map(s => '<li>'+guideLink(s,"path")+'</li>').join("")+'</ol></details>').join("")+'</div></details>'+
          section("saved",label("Đã lưu","Saved"))+section("recent",label("Gần đây","Recent"))+
          '<button class="btn" id="surprise">'+label("Bài ngẫu nhiên","Random lesson")+'</button>';
        if (selected && el(selected)) el(selected).open=true;
        shelf.querySelectorAll(":scope > details").forEach(item => item.ontoggle=()=>{
          if(item.open) shelf.querySelectorAll(":scope > details").forEach(other=>{if(item!==other) other.open=false;});
        });
        el("surprise").onclick=()=>{
          const pool = repos.filter(r=>r.slug!==activeSlug);
          const slug = pool[Math.floor(Math.random()*pool.length)].slug;
          emit("lesson_open",{repo:currentRepo(),destination:slug,origin:"random"});
          openRepoSpotlight(slug);
        };
        if(el("clear-history")) el("clear-history").onclick=()=>{
          putList("recent",[]);renderShelf();el("shelf-recent").querySelector("summary").focus();
        };
      }
      function bindLesson(r, box) {
        if (memory.recent[0]!==r.slug) putList("recent",[r.slug,...memory.recent.filter(s=>s!==r.slug)].slice(0,10));
        renderShelf();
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
          if(d.open) emit("lesson_expand",{repo:r.slug,part:d.dataset.part});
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
        const t = UI[lang];
        const catName = lang === "vi" ? r.category_name_vi : r.category_name_en;
        const catColor = CAT_COLORS[r.category_id] || "#58a6ff";
        const title = lang === "vi" ? r.title_vi : r.title_en;
        const summary = lang === "vi" ? r.summary_vi : r.summary_en;
        const readFirst = lang === "vi" ? r.read_first_vi : r.read_first_en;
        const scenario = lang === "vi" ? r.scenario_vi : r.scenario_en;
        const shareUrl = payload.site_url + "repo/" + encodeURIComponent(r.slug) + "/" + (lang === "vi" ? "vi/" : "");
        const general = r.funnel.di_key === "HOME";
        const diLbl = general ? (lang === "vi" ? "Xem quyền lợi thành viên" : "View membership")
          : diText(r.funnel).replace(/^Dev Insider: /, "").replace(/ ?[(].*$/, "");
        const free = ["BE","DBI","DBO"].includes(r.funnel.di_key);
        const udHome = r.funnel.ud_url.endsWith("#udemy");
        const udLink = udHome ? hubUdemyUrl() : r.funnel.ud_url;
        const udLbl = udHome ? (lang === "vi" ? "Xem 3 khóa video" : "Browse all 3 courses")
          : r.funnel.ud_label.split(" (")[0].replace(" for Production", lang === "vi" ? " thực chiến" : " for Production");

        const readingBtn = r.reading_url
          ? `<a class="btn" href="${esc(r.reading_url)}" target="_blank" rel="noopener noreferrer">${esc(t.spotOpenRead)}</a>`
          : "";
        const ogUrl = r.repository ? `https://opengraph.githubassets.com/1/${r.repository}` : "";
        const ogHtml = ogUrl
          ? `<a class="spot-og-wrap" href="${esc(r.url)}" target="_blank" rel="noopener noreferrer" title="${esc(r.repository)} — GitHub preview"><picture><source media="(max-width:760px)" srcset="/awesome-engineering/assets/techcraft-logo.png"><img class="spot-og-img" src="${esc(ogUrl)}" alt="${esc(r.repository)} preview" loading="lazy" decoding="async" onerror="const w=this.closest('.spot-og-wrap');const g=this.closest('.spot-hero-grid');if(w)w.remove();if(g)g.style.gridTemplateColumns='1fr';" /></picture></a>`
          : "";
        const hint = lessonMarkup(r);
        const scenarioHtml = scenario
          ? `<div class="md-alert md-alert-important"><div class="md-alert-title">${ICO_IMP}${esc(t.spotScenarioH)}</div><p>${esc(scenario)}</p>${hint}</div>`
          : "";

        box.innerHTML = `
          <div class="spot-head">
            <div class="spot-head-left">
              ${ICO_REPO}
              <span class="spot-repo-name">${esc(r.repository)}</span>
              <span class="label-pill spot-public-pill">Public</span>
              <span class="spot-star-tag">${ICO_STAR}${esc(r.stars_display || "—")}</span>
              <span class="label-pill"><span class="pdot-lg" style="width:8px;height:8px;background:${catColor};margin-right:5px;"></span>${esc(catName)}</span>
              <span class="label-pill">${esc(r.level.replace("->", "→"))}</span>
            </div>
            <button type="button" class="spot-close" id="spot-close" aria-label="Close">×</button>
          </div>
          <div class="spot-body">
            <div class="spot-hero-grid">
              <div class="spot-hero-left">
                <h1 class="spot-title" tabindex="-1">${esc(title)}</h1>
                <div class="spot-actions">
                  <a class="btn btn-primary" href="${esc(r.url)}" target="_blank" rel="noopener noreferrer">${esc(t.spotOpenGh)}</a>
                  ${readingBtn}
                </div>
                <div class="md-alert md-alert-tip">
                  <div class="md-alert-title">${ICO_TIP}${esc(t.spotStartH)}</div>
                  <p class="mono-path"><a class="reading-path" target="_blank" rel="noopener noreferrer" href="${esc(r.reading_url || r.url)}">${esc(readFirst)}&nbsp;↗</a></p>
                </div>
              </div>
              ${ogHtml}
            </div>
            <div class="md-alert md-alert-note">
              <div class="md-alert-title">${ICO_NOTE}${esc(t.spotLensH)}</div>
              <p>${esc(summary)}</p>
            </div>
            ${scenarioHtml}
            <div class="spot-next-meta">
              <span class="spot-related">${esc(t.nextCompanion)} <a href="${esc(r.related_tc_repo.url)}" target="_blank" rel="noopener noreferrer">${esc(r.related_tc_repo.name)} ↗</a></span>
              <div class="lesson-tools">
                <button type="button" class="btn" id="save-lesson" aria-pressed="${memory.saved.includes(r.slug)}">${savedLabel()}</button>
                <button type="button" class="btn" id="spot-copy">${esc(t.spotCopy)}</button>
              </div>
              <input class="share-manual" id="manual-link" readonly hidden aria-label="${esc(t.spotCopy)}" value="${esc(shareUrl)}">
            </div>
            ${pathMarkup(r)}
            ${general ? "" : `<section class="spot-next-step">
              <div class="spot-next-head"><h2 class="spot-next-h">${esc(t.nextH)}</h2></div>
              <div class="spot-next-btns">
                <a class="btn btn-insider-solid" href="${esc(r.funnel.di_url)}" target="_blank" rel="noopener noreferrer">
                  <strong>Dev Insider ↗</strong><small>${esc(diLbl)}${free ? (lang === "vi" ? " · Đọc thử" : " · Preview") : ""}</small>
                </a>
                ${udHome ? "" : `<a class="btn btn-udemy-hl" href="${esc(udLink)}" target="_blank" rel="noopener noreferrer">
                  <strong>Udemy ↗</strong><small>${esc(udLbl)}</small>
                </a>`}
              </div>
            </section>`}
          </div>
        `;
        bindLesson(r,box);
        box.classList.add("open");
        el("spot-close").setAttribute("aria-label",lang === "vi" ? "Đóng hướng dẫn" : "Close guide");
        milestones.clear();
        emit("spotlight_view",{repo:activeSlug});
        requestAnimationFrame(observeLinks);
        el("spot-close").addEventListener("click", () => {
          const previous = activeSlug;
          activeSlug = "";
          invalidSlug = "";
          renderSpotlight();
          (document.querySelector('[data-open="' + previous + '"]') || el("search")).focus();
          updateDocTitle();
          syncUrl(true);
        });
        el("spot-copy").addEventListener("click", async () => {
          try {
            await navigator.clipboard.writeText(shareUrl);
            emit("lesson_share",{repo:r.slug,method:"copy"});
            showToast(t.copied);
          } catch {
            const input = el("manual-link");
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
          `<a class="sb-ud-link" href="${esc(u.url)}" target="_blank" rel="noopener noreferrer"><span>${esc(lang === "vi" ? u.vi : u.en)}</span><span>↗</span></a>`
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

      function getFiltered() {
        const qn = norm(query.trim());
        let list = repos.filter(r => {
          if (activeCat !== "all" && r.category_id !== activeCat) return false;
          if (activeLevel !== "all" && r.level !== activeLevel) return false;
          if (!qn) return true;
          const hay = norm([
            r.repository, r.slug, r.title_en, r.summary_en, r.read_first_en,
            r.title_vi, r.summary_vi, r.category_name_en, r.category_name_vi, r.level
          ].join(" "));
          return hay.includes(qn);
        });
        if (sortBy === "stars") list = [...list].sort((a, b) => (b.stars_num || 0) - (a.stars_num || 0));
        else if (sortBy === "alpha") list = [...list].sort((a, b) => a.repository.localeCompare(b.repository));
        return list;
      }

      function openRepoSpotlight(slug) {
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
        el("result-count").textContent = t.showing(shown.length, list.length, repos.length);
        const clearBtn = el("btn-clear-filters");
        if (clearBtn) {
          clearBtn.textContent = t.clearFilters;
          clearBtn.classList.toggle("show", activeCat !== "all" || activeLevel !== "all" || query.trim() !== "");
        }
        const container = el("repo-container");
        if (!list.length) {
          container.innerHTML = `<div class="empty">${esc(t.empty)}</div>`;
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
                <div class="pin-card-foot">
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

        container.innerHTML = html;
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
        renderList();
        syncTabUI();
        updateDocTitle();
        applyTheme();
      }

      function setLang(next) {
        lang = next;
        try { localStorage.setItem("tc_lang", lang); } catch (_) {}
        applyLang();
        syncUrl(true);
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
          if (activeTab !== "directory") switchTab("directory", true, { noScroll: true });
          el("search").focus();
        }
      });

      window.addEventListener("popstate", () => {
        readStateFromUrl();
        applyLang();
      });

      function jumpToDirectoryIfNeeded() {
        if (!activeSlug && activeTab === "directory" && (activeCat !== "all" || window.location.hash === "#directory-section")) {
          el("directory-section").scrollIntoView({ behavior: "auto", block: "start" });
        }
      }

      readStateFromUrl();
      applyLang();
      requestAnimationFrame(jumpToDirectoryIfNeeded);
      window.addEventListener("load", () => requestAnimationFrame(jumpToDirectoryIfNeeded));
    })();
