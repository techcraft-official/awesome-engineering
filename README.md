# Awesome Engineering — 101 High-Signal Repositories for Production Engineers

**[Tiếng Việt · 101 bài thực hành](https://techcraft-official.github.io/awesome-engineering/vi/?utm_source=github)** · **[English · 101 guides](https://techcraft-official.github.io/awesome-engineering/en/?utm_source=github)**

> A curated, production-first directory of repositories worth your time — complete with **exact "Start Here" entry points** and **real-world thought experiments** from **TechCraft**.

**[Thử 10 bài tương tác](https://techcraft-official.github.io/vi/?utm_source=github#labs)** · **[Explore 10 interactive challenges](https://techcraft-official.github.io/en/?utm_source=github#labs)**

**[Try one in 5 minutes · Connection pool](https://techcraft-official.github.io/playgrounds/connection-pool/en/?utm_source=github)**

**[TechCraft Open-Source Org](https://github.com/techcraft-official)** · **[Contribute](./CONTRIBUTING.md)**

**Try a lesson** · [Cache invalidation](https://techcraft-official.github.io/awesome-engineering/repo/system-design-primer/?utm_source=github) · [Buffer pool eviction](https://techcraft-official.github.io/awesome-engineering/repo/bustub/?utm_source=github) · [Tracing](https://techcraft-official.github.io/awesome-engineering/repo/opentelemetry-demo/?utm_source=github)

[Đơn Pending · Thử webhook](https://techcraft-official.github.io/cases/payment-pending/vi/?utm_source=github&utm_medium=referral&utm_campaign=production-cases) · [Replay a payment webhook](https://techcraft-official.github.io/cases/payment-pending/en/?utm_source=github&utm_medium=referral&utm_campaign=production-cases)

[Chạy 6 lab bằng Python](https://github.com/techcraft-official/production-incident-handbook/tree/main/production-failure-labs) · [Run the six labs](https://github.com/techcraft-official/production-incident-handbook/blob/main/production-failure-labs/README.en.md) · Cache stampede · 8 → 1 lượt đọc nguồn trong mô hình thử nghiệm / origin reads in the simulation.

[Cách chọn repo và 7 mẫu miễn phí](./REVIEW.md) · [Review method and 7 free templates](./REVIEW.en.md)

**Ví dụ · Worked example**

Đơn đã đóng gói có được hủy? Nếu mốc chốt là lúc bàn giao cho hãng vận chuyển, hãy kiểm tra cả trường hợp hai lệnh đến cùng lúc. [Thử 3 ca hủy đơn](https://techcraft-official.github.io/awesome-engineering/repo/spec-kit/vi/?utm_source=github) · [Test three cancellations before and after carrier handoff](https://techcraft-official.github.io/awesome-engineering/repo/spec-kit/en/?utm_source=github)

Star là số liệu tại lần kiểm tra từng repo. · Star counts are snapshots from each repository review.

## Why another awesome list?

- **Curated, not dumped:** Every entry earned its spot for practical engineering depth, not star-chasing noise.
- **Always tells you where to start:** No more opening a giant repository and closing the tab five seconds later.
- **Production lens included:** Each repository links to an interactive card with a real constraint change or failure scenario to stress-test your understanding.

## Pillars

- [System Design & Architecture](#system-design--architecture-12) (`12`) — Trade-offs, scalability case studies, modular boundaries, and distributed consensus from first principles.
- [Database Internals, Caching & Data](#database-internals-caching--data-7) (`7`) — Storage engines, B+Trees, MVCC, Redis operations, online schema changes, and query-plan diagnostics.
- [Backend, API Design & Security](#backend-api-design--security-15) (`15`) — API contracts, OWASP hardening, networking internals, graceful runtime habits, and production web stacks.
- [Production Reliability, SRE & Testing](#production-reliability-sre--testing-6) (`6`) — Real post-mortems, SLOs, OpenTelemetry tracing, on-call playbooks, and high-signal testing practices.
- [DevOps, Cloud, Kubernetes & Linux](#devops-cloud-kubernetes--linux-16) (`16`) — Container hardening, Kubernetes internals, Terraform safety, Linux kernel mechanics, and CLI fluency.
- [Clean Code, Patterns & Language Internals](#clean-code-patterns--language-internals-20) (`20`) — Code review discipline, pragmatic design patterns, language runtimes, and frontend/systems craft.
- [CS Fundamentals, Roadmaps & Leadership](#cs-fundamentals-roadmaps--leadership-12) (`12`) — Core computer science, build-from-scratch labs, classic papers, study blueprints, and engineering leadership.
- [AI Engineering, LLMs & Agents](#ai-engineering-llms--agents-13) (`13`) — Structured prompting, RAG evaluation, MCP tooling, transformer internals, and spec-driven AI workflows.

---

## System Design & Architecture (12)

*Trade-offs, scalability case studies, modular boundaries, and distributed consensus from first principles.* Companion TechCraft repo: [`system-design-visualized`](https://github.com/techcraft-official/system-design-visualized) *(Vietnamese)*.

| Repository | Stars | Start Here | Production Lens |
|---|---:|---|---|
| [`donnemartin/system-design-primer`](https://github.com/donnemartin/system-design-primer) | `381.5k` | [Pastebin & URL Shortener Design (solutions/system_design/pastebin/README.md)](https://github.com/donnemartin/system-design-primer/blob/master/solutions/system_design/pastebin/README.md) | Adding Redis to a diagram is easy — what breaks when you remove it? — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/system-design-primer/) |
| [`ByteByteGoHq/system-design-101`](https://github.com/ByteByteGoHq/system-design-101) | `91.9k` | [Polling vs Webhooks guide](https://bytebytego.com/guides/polling-vs-webhooks/) | Visual mental models when payment succeeds but the UI keeps spinning — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/system-design-101/) |
| [`karanpratapsingh/system-design`](https://github.com/karanpratapsingh/system-design) | `47.6k` | [Table of Contents -> IP, OSI Model, Transport Protocols](https://github.com/karanpratapsingh/system-design/blob/main/README.md) | Connecting networking fundamentals directly to distributed design — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/system-design/) |
| [`binhnguyennus/awesome-scalability`](https://github.com/binhnguyennus/awesome-scalability) | `76.8k` | [Principles -> Scalability / Availability / Stability](https://github.com/binhnguyennus/awesome-scalability#content) | Learning architecture from how real high-traffic companies evolved — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/awesome-scalability/) |
| [`ashishps1/awesome-system-design-resources`](https://github.com/ashishps1/awesome-system-design-resources) | `44.1k` | [System Design Tradeoffs + diagrams/ + implementations/](https://github.com/ashishps1/awesome-system-design-resources/tree/main/diagrams) | Start system design with trade-offs before memorizing box diagrams — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/awesome-system-design-resources/) |
| [`theanalyst/awesome-distributed-systems`](https://github.com/theanalyst/awesome-distributed-systems) | `12.5k` | [Bootcamp -> Papers -> Distributed Consensus](https://github.com/theanalyst/awesome-distributed-systems#bootcamp) | Bridging theory papers to real distributed consensus and replication — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/awesome-distributed-systems/) |
| [`kgrzybek/modular-monolith-with-ddd`](https://github.com/kgrzybek/modular-monolith-with-ddd) | `14.2k` | [README (1. Introduction) + src/ + docker-compose](https://github.com/kgrzybek/modular-monolith-with-ddd#1-introduction) | A real-world blueprint proving you do not need microservices on day one — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/modular-monolith-with-ddd/) |
| [`mfornos/awesome-microservices`](https://github.com/mfornos/awesome-microservices) | `14.6k` | [Table of Contents -> Infrastructure / Architecture / Resilience](https://github.com/mfornos/awesome-microservices#infrastructure) | Navigating the operational reality behind microservice architectures — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/awesome-microservices/) |
| [`madd86/awesome-system-design`](https://github.com/madd86/awesome-system-design) | `12.7k` | [Articles (Introduction / Advanced) -> Books](https://github.com/madd86/awesome-system-design#articles) | Curated deep-dive articles spanning intro fundamentals to real scale — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/awesome-system-design/) |
| [`mehdihadeli/awesome-software-architecture`](https://github.com/mehdihadeli/awesome-software-architecture) | `11.9k` | [Explore Awesome Architecture -> ADRs & Architecture Styles](https://github.com/mehdihadeli/awesome-software-architecture#explore-awesome-architecture) | Comparing architectural styles without framework hype — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/awesome-software-architecture/) |
| [`heroku/12factor`](https://github.com/heroku/12factor) | `3.8k` | [content/en/ (Config, Processes, Disposability, Logs)](https://github.com/heroku/12factor/tree/main/content) | Twelve timeless operational rules for cloud-native backend apps — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/12factor/) |
| [`checkcheckzz/system-design-interview`](https://github.com/checkcheckzz/system-design-interview) | `23.9k` | [Tips -> Basic Knowledge -> Company Engineering Blogs](https://github.com/checkcheckzz/system-design-interview#-system-design-interview-tips) | Company engineering case studies mapped directly to design topics — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/system-design-interview/) |

---

## Database Internals, Caching & Data (7)

*Storage engines, B+Trees, MVCC, Redis operations, online schema changes, and query-plan diagnostics.* Companion TechCraft repo: [`database-internals`](https://github.com/techcraft-official/database-internals) *(Vietnamese)*.

| Repository | Stars | Start Here | Production Lens |
|---|---:|---|---|
| [`cmu-db/bustub`](https://github.com/cmu-db/bustub) | `5.2k` | [README.md -> Cloning this Repository & Architecture overview](https://github.com/cmu-db/bustub#cloning-this-repository) | Learning database internals by implementing buffer pools and B+Trees — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/bustub/) |
| [`pingcap/talent-plan`](https://github.com/pingcap/talent-plan) | `11.1k` | [README.md -> Series 3: Distributed Databases](https://github.com/pingcap/talent-plan#our-courses) | Hands-on labs bridging single-node storage to distributed databases — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/talent-plan/) |
| [`dhamaniasad/awesome-postgres`](https://github.com/dhamaniasad/awesome-postgres) | `12.2k` | [Contents -> High-Availability / Backups / Monitoring](https://github.com/dhamaniasad/awesome-postgres#high-availability) | A curated map of PostgreSQL extensions, HA, backups, and tuning — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/awesome-postgres/) |
| [`mgramin/awesome-db-tools`](https://github.com/mgramin/awesome-db-tools) | `5.4k` | [Contents -> CLI / Schema / Changes / Monitoring](https://github.com/mgramin/awesome-db-tools#cli) | Practical CLI, schema diff, migration, and diagnostics tools for DBAs — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/awesome-db-tools/) |
| [`shlomi-noach/awesome-mysql`](https://github.com/shlomi-noach/awesome-mysql) | `2.6k` | [Contents -> Analysis / Backup / Online Schema Change](https://github.com/shlomi-noach/awesome-mysql#analysis) | Production-grade MySQL references from an engineer who scaled it — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/awesome-mysql/) |
| [`JamzyWang/awesome-redis`](https://github.com/JamzyWang/awesome-redis) | `744` | [Performance Monitoring -> Debugging & Best Practices](https://github.com/JamzyWang/awesome-redis#performance-monitoring) | Operational Redis references focused on latency, memory, and safety — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/awesome-redis/) |
| [`pingcap/awesome-database-learning`](https://github.com/pingcap/awesome-database-learning) | `11.3k` | [Recommended Courses -> SQL & Relational Algebra -> Storage](https://github.com/pingcap/awesome-database-learning#recommended-courses-books-and-talks) | A university-grade roadmap into storage engines and SQL internals — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/awesome-database-learning/) |

---

## Backend, API Design & Security (15)

*API contracts, OWASP hardening, networking internals, graceful runtime habits, and production web stacks.* Companion TechCraft repo: [`backend-engineering-roadmap`](https://github.com/techcraft-official/backend-engineering-roadmap) *(Vietnamese)*.

| Repository | Stars | Start Here | Production Lens |
|---|---:|---|---|
| [`goldbergyoni/nodebestpractices`](https://github.com/goldbergyoni/nodebestpractices) | `105.8k` | [Section 8.6 -> Shutdown smartly and gracefully](https://github.com/goldbergyoni/nodebestpractices#-86-shutdown-smartly-and-gracefully) | Production Node.js habits that matter during deploys and spikes — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/nodebestpractices/) |
| [`OWASP/API-Security`](https://github.com/OWASP/API-Security) | `2.4k` | [docs/ + editions/ (OWASP API Security Top 10)](https://github.com/OWASP/API-Security/tree/master/editions) | The official catalog of how real-world APIs actually get breached — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/api-security/) |
| [`OWASP/CheatSheetSeries`](https://github.com/OWASP/CheatSheetSeries) | `34.7k` | [cheatsheets/ directory (start with Auth & SQL Injection)](https://github.com/OWASP/CheatSheetSeries/tree/master/cheatsheets) | Concise, copy-safe security baselines for everyday engineering — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/cheatsheetseries/) |
| [`microsoft/api-guidelines`](https://github.com/microsoft/api-guidelines) | `23.4k` | [Azure REST API Guidelines (Errors, Pagination, Long-Running Operations)](https://github.com/microsoft/api-guidelines/blob/vNext/azure/Guidelines.md) | Keeping REST APIs predictable as teams and versions multiply — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/api-guidelines/) |
| [`public-apis/public-apis`](https://github.com/public-apis/public-apis) | `506.5k` | [README.md -> Index (Authentication, Currency, Weather)](https://github.com/public-apis/public-apis/blob/master/README.md) | Real external APIs for prototyping webhooks, auth, and rate limits — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/public-apis/) |
| [`EbookFoundation/free-programming-books`](https://github.com/EbookFoundation/free-programming-books) | `404.4k` | [README.md -> Books / Cheat Sheets / Free Online Courses](https://github.com/EbookFoundation/free-programming-books#resources) | The most trusted index of free, legal engineering books and references — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/free-programming-books/) |
| [`realworld-apps/realworld`](https://github.com/realworld-apps/realworld) | `84.5k` | [specs/ + Spec-compliant implementations](https://github.com/realworld-apps/realworld/tree/main/specs) | Comparing identical production specs across stacks side by side — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/realworld/) |
| [`golang-standards/project-layout`](https://github.com/golang-standards/project-layout) | `56.8k` | [Overview -> /cmd, /internal, /pkg, /api](https://github.com/golang-standards/project-layout#overview) | Understanding Go repository boundaries without over-engineering — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/project-layout/) |
| [`zhanymkanov/fastapi-best-practices`](https://github.com/zhanymkanov/fastapi-best-practices) | `18.4k` | [Project Structure -> Async Routes (I/O vs CPU)](https://github.com/zhanymkanov/fastapi-best-practices#project-structure) | Hard-won FastAPI patterns for async I/O, structure, and migrations — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/fastapi-best-practices/) |
| [`alex/what-happens-when`](https://github.com/alex/what-happens-when) | `43.5k` | [README.rst -> Parse URL -> DNS / TCP / HTTP](https://github.com/alex/what-happens-when#parse-url) | The classic deep dive into every layer behind pressing Enter on a URL — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/what-happens-when/) |
| [`sbilly/awesome-security`](https://github.com/sbilly/awesome-security) | `15.3k` | [Network -> Monitoring / Logging -> IDS/IPS](https://github.com/sbilly/awesome-security#monitoring--logging) | A structured map of network defense, monitoring, and app hardening — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/awesome-security/) |
| [`avelino/awesome-go`](https://github.com/avelino/awesome-go) | `202.2k` | [Contents -> Authentication / Logging / Database](https://github.com/avelino/awesome-go/blob/main/README.md) | High-trust directory for picking mature Go libraries wisely — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/awesome-go/) |
| [`vinta/awesome-python`](https://github.com/vinta/awesome-python) | `342.8k` | [Categories -> Web / Task Queues / Testing / AI](https://github.com/vinta/awesome-python#categories) | Navigating the massive Python ecosystem by real production role — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/awesome-python/) |
| [`shieldfy/API-Security-Checklist`](https://github.com/shieldfy/API-Security-Checklist) | `23.4k` | [Authentication -> Access -> Authorization -> Output](https://github.com/shieldfy/API-Security-Checklist#authentication) | A pre-launch API security sweep covering auth, access, and output — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/api-security-checklist/) |
| [`OWASP/wstg`](https://github.com/OWASP/wstg) | `10.8k` | [checklists/ + document/ (Business Logic Testing)](https://github.com/OWASP/wstg/tree/master/checklists) | The standard web security testing handbook for systematic audits — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/wstg/) |

---

## Production Reliability, SRE & Testing (6)

*Real post-mortems, SLOs, OpenTelemetry tracing, on-call playbooks, and high-signal testing practices.* Companion TechCraft repo: [`production-incident-handbook`](https://github.com/techcraft-official/production-incident-handbook) *(Vietnamese)*.

| Repository | Stars | Start Here | Production Lens |
|---|---:|---|---|
| [`danluu/post-mortems`](https://github.com/danluu/post-mortems) | `12.9k` | [Table of Contents -> Config Errors / Time & Clock Issues](https://github.com/danluu/post-mortems#table-of-contents) | Studying real outages instead of invented textbook failures — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/post-mortems/) |
| [`dastergon/awesome-sre`](https://github.com/dastergon/awesome-sre) | `13.8k` | [Reliability -> Monitoring & Observability -> Incident Management](https://github.com/dastergon/awesome-sre#reliability) | Practical SRE reading list covering SLOs, alerting, and incident ops — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/awesome-sre/) |
| [`goldbergyoni/javascript-testing-best-practices`](https://github.com/goldbergyoni/javascript-testing-best-practices) | `24.6k` | [Section 0 -> The Golden Rule (Design for lean testing)](https://github.com/goldbergyoni/javascript-testing-best-practices#section-0-the-golden-rule) | Writing tests that catch real regressions instead of testing mocks — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/javascript-testing-best-practices/) |
| [`upgundecha/howtheysre`](https://github.com/upgundecha/howtheysre) | `9.9k` | [Topics -> Organizations -> Incident Response](https://github.com/upgundecha/howtheysre#topics) | How mature engineering orgs actually run reliability and on-call — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/howtheysre/) |
| [`abhivaikar/howtheytest`](https://github.com/abhivaikar/howtheytest) | `6.9k` | [README -> Test Pyramid & Production Testing entries](https://github.com/abhivaikar/howtheytest#kind-of-topics-here) | Real testing cultures across high-scale software companies — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/howtheytest/) |
| [`open-telemetry/opentelemetry-demo`](https://github.com/open-telemetry/opentelemetry-demo) | `3.5k` | [Quick start -> Documentation -> Feature Flag failure scenarios](https://github.com/open-telemetry/opentelemetry-demo#quick-start) | A live distributed-tracing playground with built-in failure injection — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/opentelemetry-demo/) |

---

## DevOps, Cloud, Kubernetes & Linux (16)

*Container hardening, Kubernetes internals, Terraform safety, Linux kernel mechanics, and CLI fluency.* Companion TechCraft repo: [`engineering-cheatsheets`](https://github.com/techcraft-official/engineering-cheatsheets) *(Vietnamese)*.

| Repository | Stars | Start Here | Production Lens |
|---|---:|---|---|
| [`bregman-arie/devops-exercises`](https://github.com/bregman-arie/devops-exercises) | `87.2k` | [Observability -> Data & Metrics](https://github.com/bregman-arie/devops-exercises/blob/master/topics/observability/README.md) | Scenario drills for Linux, Kubernetes, cloud, and observability — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/devops-exercises/) |
| [`kelseyhightower/kubernetes-the-hard-way`](https://github.com/kelseyhightower/kubernetes-the-hard-way) | `51.1k` | [README.md -> Target Audience & Cluster Design](https://github.com/kelseyhightower/kubernetes-the-hard-way#labs) | Understanding Kubernetes by wiring every control-plane piece yourself — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/kubernetes-the-hard-way/) |
| [`GoogleCloudPlatform/microservices-demo`](https://github.com/GoogleCloudPlatform/microservices-demo) | `21.3k` | [README.md -> Architecture + protos/ directory](https://github.com/GoogleCloudPlatform/microservices-demo#architecture) | A realistic multi-language microservices sandbox you can inspect — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/microservices-demo/) |
| [`jlevy/the-art-of-command-line`](https://github.com/jlevy/the-art-of-command-line) | `163.0k` | [README.md -> Processing files and data / System debugging](https://github.com/jlevy/the-art-of-command-line#system-debugging) | Sharp shell fluency for incident response over SSH — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/the-art-of-command-line/) |
| [`trimstray/the-book-of-secret-knowledge`](https://github.com/trimstray/the-book-of-secret-knowledge) | `269.3k` | [README.md -> Table of Contents (Network & Diagnostics)](https://github.com/trimstray/the-book-of-secret-knowledge/blob/master/README.md) | A compact field manual of tools and CLI checks for sysadmins — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/the-book-of-secret-knowledge/) |
| [`0xAX/linux-insides`](https://github.com/0xAX/linux-insides) | `33.9k` | [README (Chapter status) -> Booting/ & Cgroups/](https://github.com/0xAX/linux-insides/tree/master/Booting) | Seeing what the Linux kernel actually does beneath your containers — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/linux-insides/) |
| [`veggiemonk/awesome-docker`](https://github.com/veggiemonk/awesome-docker) | `37.4k` | [Contents -> Building Images -> Base Images & Security](https://github.com/veggiemonk/awesome-docker#building-images) | Building smaller, safer, faster-booting container images — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/awesome-docker/) |
| [`ramitsurana/awesome-kubernetes`](https://github.com/ramitsurana/awesome-kubernetes) | `16.2k` | [README -> Roadmap -> Starting Point & Debugging](https://github.com/ramitsurana/awesome-kubernetes#roadmap) | Structured Kubernetes ecosystem map without getting lost in CNCF — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/awesome-kubernetes/) |
| [`awesome-foss/awesome-sysadmin`](https://github.com/awesome-foss/awesome-sysadmin) | `36.0k` | [Table of contents -> Automation / Backups / Monitoring](https://github.com/awesome-foss/awesome-sysadmin#automation) | Battle-tested open-source infrastructure for self-reliant teams — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/awesome-sysadmin/) |
| [`awesome-selfhosted/awesome-selfhosted`](https://github.com/awesome-selfhosted/awesome-selfhosted) | `350.4k` | [Table of contents -> Analytics / Automation / Monitoring](https://github.com/awesome-selfhosted/awesome-selfhosted/blob/master/README.md) | Evaluating mature open-source alternatives to pricey SaaS stacks — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/awesome-selfhosted/) |
| [`trimstray/test-your-sysadmin-skills`](https://github.com/trimstray/test-your-sysadmin-skills) | `11.9k` | [Simple Questions -> Junior -> Regular -> Senior](https://github.com/trimstray/test-your-sysadmin-skills#diamond_shape_with_a_dot_inside-simple-questions) | Progressive Linux and networking troubleshooting drills — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/test-your-sysadmin-skills/) |
| [`donnemartin/awesome-aws`](https://github.com/donnemartin/awesome-aws) | `14.2k` | [Index -> Security / Cost Control / Architecture Patterns](https://github.com/donnemartin/awesome-aws#index) | Practical AWS architecture guides, security checks, and field notes — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/awesome-aws/) |
| [`shuaibiyy/awesome-tf`](https://github.com/shuaibiyy/awesome-tf) | `6.7k` | [Official Resources -> Best Practices -> State Management](https://github.com/shuaibiyy/awesome-tf#official-resources) | Keeping Terraform state, modules, and drift under production control — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/awesome-tf/) |
| [`docker/awesome-compose`](https://github.com/docker/awesome-compose) | `46.9k` | [README (Samples) -> fastapi/ / nginx/ / postgres/ stacks](https://github.com/docker/awesome-compose#samples-of-docker-compose-applications-with-multiple-integrated-services) | Ready-to-run local multi-service stacks straight from Docker — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/awesome-compose/) |
| [`tldr-pages/tldr`](https://github.com/tldr-pages/tldr) | `64.5k` | [How do I use it? -> Common debugging commands](https://github.com/tldr-pages/tldr#how-do-i-use-it) | Practical, example-first man pages when you just need the right flags — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/tldr/) |
| [`alebcay/awesome-shell`](https://github.com/alebcay/awesome-shell) | `38.1k` | [Command-Line Productivity -> Files & Text Processing](https://github.com/alebcay/awesome-shell#command-line-productivity) | Curated CLI productivity tools that speed up log and repo workflows — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/awesome-shell/) |

---

## Clean Code, Patterns & Language Internals (20)

*Code review discipline, pragmatic design patterns, language runtimes, and frontend/systems craft.* Companion TechCraft repo: [`engineering-cheatsheets`](https://github.com/techcraft-official/engineering-cheatsheets) *(Vietnamese)*.

| Repository | Stars | Start Here | Production Lens |
|---|---:|---|---|
| [`nextlevelbuilder/ui-ux-pro-max-skill`](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | `177.4k` | [Pre-Delivery Checklist](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/main/.claude/skills/ui-ux-pro-max/references/pro-rules.md#pre-delivery-checklist-canonical--the-only-one) | Why does one long name break an AI-built checkout? — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/ui-ux-pro-max-skill/) |
| [`google/eng-practices`](https://github.com/google/eng-practices) | `23.3k` | [review/ directory + Terminology](https://github.com/google/eng-practices/tree/master/review) | Code review standards focused on clarity, velocity, and respect — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/eng-practices/) |
| [`charlax/professional-programming`](https://github.com/charlax/professional-programming) | `51.7k` | [README.md -> Principles & antipatterns/](https://github.com/charlax/professional-programming#principles) | Distilled engineering judgment beyond framework syntax — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/professional-programming/) |
| [`ryanmcdermott/clean-code-javascript`](https://github.com/ryanmcdermott/clean-code-javascript) | `94.6k` | [README.md -> Functions (Avoid flag arguments)](https://github.com/ryanmcdermott/clean-code-javascript#functions) | Practical readability rules adapted for real JavaScript codebases — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/clean-code-javascript/) |
| [`lydiahallie/javascript-questions`](https://github.com/lydiahallie/javascript-questions) | `65.2k` | [README.md (try predicting outputs before expanding answers)](https://github.com/lydiahallie/javascript-questions/blob/master/README.md) | Exposing subtle JS event-loop, closure, and coercion blind spots — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/javascript-questions/) |
| [`iluwatar/java-design-patterns`](https://github.com/iluwatar/java-design-patterns) | `95.0k` | [anti-corruption-layer, circuit-breaker, and transactional-outbox folders](https://github.com/iluwatar/java-design-patterns/tree/master/circuit-breaker) | Concrete implementations of classic and distributed patterns — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/java-design-patterns/) |
| [`faif/python-patterns`](https://github.com/faif/python-patterns) | `43.1k` | [README.md -> Anti-Patterns (Singleton / Global state)](https://github.com/faif/python-patterns#-anti-patterns) | Idiomatic Python patterns paired with honest anti-patterns — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/python-patterns/) |
| [`uber-go/guide`](https://github.com/uber-go/guide) | `17.8k` | [style.md + .golangci.yml](https://github.com/uber-go/guide/blob/master/style.md) | Battle-tested Go conventions shaped by large-scale production services — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/guide/) |
| [`alan2207/bulletproof-react`](https://github.com/alan2207/bulletproof-react) | `36.2k` | [Introduction -> Project Structure -> docs/state-management](https://github.com/alan2207/bulletproof-react#introduction) | Feature-first React architecture that scales beyond small demos — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/bulletproof-react/) |
| [`labs42io/clean-code-typescript`](https://github.com/labs42io/clean-code-typescript) | `9.9k` | [Table of Contents -> Variables & Functions -> Avoid Mental Mapping](https://github.com/labs42io/clean-code-typescript#variables) | Pragmatic TypeScript habits that keep types honest and code clear — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/clean-code-typescript/) |
| [`satwikkansal/wtfpython`](https://github.com/satwikkansal/wtfpython) | `37.2k` | [Examples -> Strain your brain! (guess before opening)](https://github.com/satwikkansal/wtfpython/blob/master/README.md) | Turning weird Python quirks into sharp language-internals intuition — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/wtfpython/) |
| [`nilbuild/design-patterns-for-humans`](https://github.com/nilbuild/design-patterns-for-humans) | `49.0k` | [Introduction -> Be Careful -> Structural & Behavioral](https://github.com/nilbuild/design-patterns-for-humans#introduction) | Plain-English intuition for design patterns — plus when to skip them — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/design-patterns-for-humans/) |
| [`google/styleguide`](https://github.com/google/styleguide) | `40.0k` | [README.md -> Pick your primary language guide](https://github.com/google/styleguide/blob/gh-pages/README.md) | Reducing style debates with battle-tested multi-language conventions — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/styleguide/) |
| [`airbnb/javascript`](https://github.com/airbnb/javascript) | `148.0k` | [Types -> References -> Objects -> Functions](https://github.com/airbnb/javascript#types) | Readable JavaScript conventions grounded in preventing subtle bugs — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/javascript/) |
| [`getify/You-Dont-Know-JS`](https://github.com/getify/You-Dont-Know-JS) | `184.8k` | [get-started/ -> scope-closures/ -> objects-classes/](https://github.com/getify/You-Dont-Know-JS/tree/2nd-ed/get-started) | Deep JavaScript mechanics for engineers tired of guessing quirks — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/you-dont-know-js/) |
| [`leonardomso/33-js-concepts`](https://github.com/leonardomso/33-js-concepts) | `66.5k` | [Fundamentals -> Functions & Execution -> Async JS](https://github.com/leonardomso/33-js-concepts#fundamentals) | Compact mental-model index across the core pillars of JavaScript — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/33-js-concepts/) |
| [`rust-lang/rustlings`](https://github.com/rust-lang/rustlings) | `65.2k` | [exercises/ + rustlings watch loop](https://github.com/rust-lang/rustlings/tree/main/exercises) | Building ownership and borrowing instincts through tiny compiler drills — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/rustlings/) |
| [`tmrts/go-patterns`](https://github.com/tmrts/go-patterns) | `28.4k` | [concurrency/ + synchronization/ + stability/](https://github.com/tmrts/go-patterns/tree/master/concurrency) | Concise Go idioms for concurrency, stability, and synchronization — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/go-patterns/) |
| [`rust-unofficial/awesome-rust`](https://github.com/rust-unofficial/awesome-rust) | `61.9k` | [Applications -> Database / Networking / Web Programming](https://github.com/rust-unofficial/awesome-rust/blob/main/README.md) | Tracking production-ready Rust crates across systems and backend — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/awesome-rust/) |
| [`yangshun/front-end-interview-handbook`](https://github.com/yangshun/front-end-interview-handbook) | `44.0k` | [questions/ + website/ (Performance & Architecture)](https://github.com/yangshun/front-end-interview-handbook/tree/main/questions) | Structured mental models for browser rendering, JS, and UI architecture — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/front-end-interview-handbook/) |

---

## CS Fundamentals, Roadmaps & Leadership (12)

*Core computer science, build-from-scratch labs, classic papers, study blueprints, and engineering leadership.* Companion TechCraft repo: [`backend-engineering-roadmap`](https://github.com/techcraft-official/backend-engineering-roadmap) *(Vietnamese)*.

| Repository | Stars | Start Here | Production Lens |
|---|---:|---|---|
| [`yangshun/tech-interview-handbook`](https://github.com/yangshun/tech-interview-handbook) | `144.3k` | [Behavioral interview questions](https://github.com/yangshun/tech-interview-handbook/blob/main/apps/website/contents/behavioral-interview-questions.md) | Your team halved API latency. What did you do? — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/tech-interview-handbook/) |
| [`codecrafters-io/build-your-own-x`](https://github.com/codecrafters-io/build-your-own-x) | `571.1k` | [Database -> Let's Build a Simple Database](https://cstack.github.io/db_tutorial/) | Stop treating databases and runtimes like opaque black boxes — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/build-your-own-x/) |
| [`papers-we-love/papers-we-love`](https://github.com/papers-we-love/papers-we-love) | `112.9k` | [How To Read a Paper](https://github.com/papers-we-love/papers-we-love#how-to-read-a-paper) | AI says it’s 10× faster. Faster than what? — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/papers-we-love/) |
| [`ossu/computer-science`](https://github.com/ossu/computer-science) | `214.2k` | [Core systems track](https://github.com/ossu/computer-science#core-systems) | One hour a night. How do you get back into CS? — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/computer-science/) |
| [`nilbuild/developer-roadmap`](https://github.com/nilbuild/developer-roadmap) | `374.6k` | [roadmaps/ + Best Practices + Questions](https://github.com/nilbuild/developer-roadmap/tree/master/roadmaps) | Using roadmaps as a compass instead of a guilt checklist — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/developer-roadmap/) |
| [`mtdvio/every-programmer-should-know`](https://github.com/mtdvio/every-programmer-should-know) | `100.7k` | [README.md -> Falsehoods & Latency sections](https://github.com/mtdvio/every-programmer-should-know#falsehoods) | Essential reality checks on time, latency, strings, and distributed truth — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/every-programmer-should-know/) |
| [`trekhleb/javascript-algorithms`](https://github.com/trekhleb/javascript-algorithms) | `196.8k` | [README.md -> Big O Notation & Data Structures](https://github.com/trekhleb/javascript-algorithms#big-o-notation) | Building Big-O and data-structure intuition with readable JS examples — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/javascript-algorithms/) |
| [`TheAlgorithms/Python`](https://github.com/TheAlgorithms/Python) | `227.0k` | [data_structures/ and dynamic_programming/ directories](https://github.com/TheAlgorithms/Python/tree/master/data_structures) | Reference algorithm implementations written for readability — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/python/) |
| [`jwasham/coding-interview-university`](https://github.com/jwasham/coding-interview-university) | `366.2k` | [README.md -> The Study Plan](https://github.com/jwasham/coding-interview-university#the-study-plan) | A disciplined multi-month CS study blueprint from first principles — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/coding-interview-university/) |
| [`practical-tutorials/project-based-learning`](https://github.com/practical-tutorials/project-based-learning) | `292.4k` | [README.md -> Pick exactly one project in your primary stack](https://github.com/practical-tutorials/project-based-learning#table-of-contents) | Escaping tutorial hell by shipping one complete vertical slice — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/project-based-learning/) |
| [`munificent/craftinginterpreters`](https://github.com/munificent/craftinginterpreters) | `11.2k` | [README (Repository Layout) -> java/ & c/ implementations](https://github.com/munificent/craftinginterpreters/tree/main/c) | Demystifying parsers, bytecode VMs, and garbage collection end to end — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/craftinginterpreters/) |
| [`kuchin/awesome-cto`](https://github.com/kuchin/awesome-cto) | `35.9k` | [Hiring -> People Management -> Development process -> Architecture](https://github.com/kuchin/awesome-cto#hiring) | High-signal leadership playbook when coding is only half the job — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/awesome-cto/) |

---

## AI Engineering, LLMs & Agents (13)

*Structured prompting, RAG evaluation, MCP tooling, transformer internals, and spec-driven AI workflows.* Companion TechCraft repo: [`backend-engineering-roadmap`](https://github.com/techcraft-official/backend-engineering-roadmap) *(Vietnamese)*.

| Repository | Stars | Start Here | Production Lens |
|---|---:|---|---|
| [`dair-ai/Prompt-Engineering-Guide`](https://github.com/dair-ai/Prompt-Engineering-Guide) | `81.1k` | [Few-Shot Prompting](https://www.promptingguide.ai/techniques/fewshot) | The AI demo worked. Why did a paraphrase break it? — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/prompt-engineering-guide/) |
| [`github/spec-kit`](https://github.com/github/spec-kit) | `157.8k` | [Idea assessment & specification workflow](https://github.com/github/spec-kit#idea-assessment) | AI wrote the code. Can a packed order be canceled? — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/spec-kit/) |
| [`microsoft/ai-agents-for-beginners`](https://github.com/microsoft/ai-agents-for-beginners) | `84.2k` | [04-tool-use/ -> 06-building-trustworthy-agents/](https://github.com/microsoft/ai-agents-for-beginners#️-lessons) | Engineering reliable AI agents beyond happy-path chat demos — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/ai-agents-for-beginners/) |
| [`NirDiamant/RAG_Techniques`](https://github.com/NirDiamant/RAG_Techniques) | `30.9k` | [all_rag_techniques/ + evaluation notebooks](https://github.com/NirDiamant/RAG_Techniques#advanced-techniques) | Systematic RAG patterns paired with evaluation discipline — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/rag-techniques/) |
| [`rasbt/LLMs-from-scratch`](https://github.com/rasbt/LLMs-from-scratch) | `110.6k` | [ch01 -> ch04 + Prerequisites & Hardware notes](https://github.com/rasbt/LLMs-from-scratch#table-of-contents) | Demystifying transformers by implementing an LLM step by step — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/llms-from-scratch/) |
| [`mlabonne/llm-course`](https://github.com/mlabonne/llm-course) | `86.0k` | [README.md -> The LLM Engineer track](https://github.com/mlabonne/llm-course#-the-llm-engineer) | An end-to-end map from ML foundations to practical LLM engineering — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/llm-course/) |
| [`microsoft/generative-ai-for-beginners`](https://github.com/microsoft/generative-ai-for-beginners) | `126.1k` | [04-prompt-engineering -> 07-chat-apps -> 08-rag](https://github.com/microsoft/generative-ai-for-beginners/tree/main/04-prompt-engineering-fundamentals) | Structured fundamentals for shipping LLM-powered applications — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/generative-ai-for-beginners/) |
| [`GokuMohandas/Made-With-ML`](https://github.com/GokuMohandas/Made-With-ML) | `50.5k` | [README (Lessons) -> madewithml/ + tests/](https://github.com/GokuMohandas/Made-With-ML#lessons) | Treating ML systems with real software engineering rigor — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/made-with-ml/) |
| [`Shubhamsaboo/awesome-llm-apps`](https://github.com/Shubhamsaboo/awesome-llm-apps) | `149.6k` | [starter_ai_agents/ -> rag_tutorials/ -> mcp_ai_agents/](https://github.com/Shubhamsaboo/awesome-llm-apps/tree/main/starter_ai_agents) | Inspectable blueprints for real RAG pipelines, agents, and MCP apps — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/awesome-llm-apps/) |
| [`openai/openai-cookbook`](https://github.com/openai/openai-cookbook) | `78.8k` | [examples/ + articles/ (Evals & Structured Outputs)](https://github.com/openai/openai-cookbook/tree/main/examples) | Battle-tested integration recipes for structured outputs and evals — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/openai-cookbook/) |
| [`anthropics/claude-cookbooks`](https://github.com/anthropics/claude-cookbooks) | `56.9k` | [evals/ + prompt caching & tool-use guides](https://github.com/anthropics/claude-cookbooks/tree/main/evals/agentic_search) | Practical recipes for agentic evals, tool use, caching, and cost control — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/claude-cookbooks/) |
| [`punkpeye/awesome-mcp-servers`](https://github.com/punkpeye/awesome-mcp-servers) | `99.6k` | [What is MCP? -> Clients -> Security & Remote Servers](https://github.com/punkpeye/awesome-mcp-servers/blob/main/README.md) | Exploring the Model Context Protocol ecosystem safely — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/awesome-mcp-servers/) |
| [`microsoft/ML-For-Beginners`](https://github.com/microsoft/ML-For-Beginners) | `93.1k` | [1-Introduction -> 2-Regression -> 4-Classification](https://github.com/microsoft/ML-For-Beginners/tree/main/1-Introduction) | Approachable, intuition-first machine learning foundations — [Guide](https://techcraft-official.github.io/awesome-engineering/repo/ml-for-beginners/) |

---

## Go Deeper with TechCraft

This directory points you to great external references. When you want structured, original engineering guides written from real production systems:

### Core Open-Source Repositories (Vietnamese)

- [`backend-engineering-roadmap`](https://github.com/techcraft-official/backend-engineering-roadmap) — 5-stage Backend & Internals learning roadmap.
- [`database-internals`](https://github.com/techcraft-official/database-internals) — Storage pages, B+Tree, MVCC, WAL, Isolation Levels, `EXPLAIN`, and zero-downtime migrations.
- [`system-design-visualized`](https://github.com/techcraft-official/system-design-visualized) — 8 Mermaid architecture diagrams with real trade-off tables.
- [`production-incident-handbook`](https://github.com/techcraft-official/production-incident-handbook) — 8 on-call incident playbooks and a 1-page blameless post-mortem template.
- [`distributed-systems-patterns`](https://github.com/techcraft-official/distributed-systems-patterns) — 6 production fault-tolerance patterns with failure diagrams.
- [`engineering-cheatsheets`](https://github.com/techcraft-official/engineering-cheatsheets) — Read-only SQL diagnostics, HTTP timeouts, Redis, K8s shutdown, and PR review checklists.

### Structured Deep-Dive Series & Video Courses

- **TechCraft Dev Insider (Patreon · articles in Vietnamese):** [TechCraft Dev Insider (Backend P01 · VI)](https://www.patreon.com/posts/155821288?collection=2114789) · [Backend Internals](https://www.patreon.com/collection/2114789) · [Database Internals](https://www.patreon.com/collection/2115129) · [Database Optimization](https://www.patreon.com/collection/2555584)
- **Video Courses on Udemy:** [Backend Engineering for Production (Udemy, VI)](https://dub.sh/backend-udemy) · [Database Internals (Udemy, VI)](https://dub.sh/database-udemy) · [Production Database Design (Udemy, VI)](https://dub.sh/db-design-udemy) · Payment System [EN](https://dub.sh/payment-udemy-en) / [VI](https://dub.sh/payment-udemy)

### Community & Contributions

Found a high-signal repository with a clear "Start Here" path? Read [CONTRIBUTING.md](./CONTRIBUTING.md) and open an issue or pull request.

YouTube: [TechCraft Official](https://www.youtube.com/@TechCraftOfficial?source=github) · Facebook: [TechCraft](https://www.facebook.com/techcraft.official?source=github) · Threads / IG: `@techcraft7.official` · [All 8 Official Channels](https://techcraft-official.github.io/#channels) · License: [MIT](./LICENSE)
