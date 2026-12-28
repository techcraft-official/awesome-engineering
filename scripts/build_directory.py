#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build TechCraft's Awesome Engineering directory (English-first + EN/VI toggle).

Usage:
  python3 scripts/build_directory.py --extract   # extract data/repos.json from local TechCraft toolbox + rebuild all
  python3 scripts/build_directory.py             # rebuild README.md & docs/index.html from data/repos.json
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
DATA_PATH = REPO_ROOT / "data" / "repos.json"
README_PATH = REPO_ROOT / "README.md"
DOCS_DIR = REPO_ROOT / "docs"
HTML_PATH = DOCS_DIR / "index.html"
NOJEKYLL_PATH = DOCS_DIR / ".nojekyll"

SITE_URL = "https://techcraft-official.github.io/awesome-engineering/"
GH_REPO_URL = "https://github.com/techcraft-official/awesome-engineering"
GH_ORG_URL = "https://github.com/techcraft-official"

DI_URLS = {
    "HOME": ("TechCraft Dev Insider (Free P01–P05 previews)", "https://www.patreon.com/cw/techcraft_official?source=github"),
    "BE":   ("Backend Internals (Dev Insider · Free P01–P05)", "https://www.patreon.com/collection/2114789?view=expanded&source=github"),
    "DBI":  ("Database Internals (Dev Insider · Free P01–P05)", "https://www.patreon.com/collection/2115129?view=expanded&source=github"),
    "PDD":  ("Production Database Design (Dev Insider · P1–P35)", "https://www.patreon.com/collection/2489303?view=expanded&source=github"),
    "DBO":  ("Database Optimization (Dev Insider · Free P01–P05)", "https://www.patreon.com/collection/2555584?view=expanded&source=github"),
    "ES":   ("Event Sourcing & CQRS (Dev Insider · P1–P30)", "https://www.patreon.com/collection/2388709?view=expanded&source=github"),
    "DA":   ("Data Architecture (Dev Insider · P1–P20)", "https://www.patreon.com/collection/2451327?view=expanded&source=github"),
}

UD_URLS = {
    "BE":  ("Backend Engineering for Production (Udemy, VI)", "https://www.udemy.com/course/backend-engineering-hieu-sau-server-api-chuan-production/?couponCode=TECHCRAFT_BE_DEC13"),
    "DBI": ("Database Internals (Udemy, VI · Free P01–P02)", "https://dub.sh/database-udemy"),
    "PDD": ("Production Database Design (Udemy, VI · Free P01–P02)", "https://dub.sh/db-design-udemy"),
}

TC_REPOS = {
    "roadmap":     ("backend-engineering-roadmap", f"{GH_ORG_URL}/backend-engineering-roadmap"),
    "database":    ("database-internals", f"{GH_ORG_URL}/database-internals"),
    "sysdesign":   ("system-design-visualized", f"{GH_ORG_URL}/system-design-visualized"),
    "incidents":   ("production-incident-handbook", f"{GH_ORG_URL}/production-incident-handbook"),
    "distributed": ("distributed-systems-patterns", f"{GH_ORG_URL}/distributed-systems-patterns"),
    "cheatsheets": ("engineering-cheatsheets", f"{GH_ORG_URL}/engineering-cheatsheets"),
}

CATEGORIES = [
    {
        "id": "system-design",
        "name_en": "System Design & Architecture",
        "name_vi": "System Design & Kiến trúc",
        "tagline_en": "Trade-offs, scalability case studies, modular boundaries, and distributed consensus from first principles.",
        "tc_key": "sysdesign",
        "di_key": "BE",
        "ud_key": "BE",
    },
    {
        "id": "database-caching",
        "name_en": "Database Internals, Caching & Data",
        "name_vi": "Database Internals & Caching",
        "tagline_en": "Storage engines, B+Trees, MVCC, Redis operations, online schema changes, and query-plan diagnostics.",
        "tc_key": "database",
        "di_key": "DBI",
        "ud_key": "DBI",
    },
    {
        "id": "backend-api-security",
        "name_en": "Backend, API Design & Security",
        "name_vi": "Backend, API & Bảo mật",
        "tagline_en": "API contracts, OWASP hardening, networking internals, graceful runtime habits, and production web stacks.",
        "tc_key": "roadmap",
        "di_key": "BE",
        "ud_key": "BE",
    },
    {
        "id": "reliability-sre-testing",
        "name_en": "Production Reliability, SRE & Testing",
        "name_vi": "Độ tin cậy, SRE & Kiểm thử",
        "tagline_en": "Real post-mortems, SLOs, OpenTelemetry tracing, on-call playbooks, and high-signal testing practices.",
        "tc_key": "incidents",
        "di_key": "BE",
        "ud_key": "BE",
    },
    {
        "id": "devops-cloud-linux",
        "name_en": "DevOps, Cloud, Kubernetes & Linux",
        "name_vi": "DevOps, Cloud, K8s & Linux",
        "tagline_en": "Container hardening, Kubernetes internals, Terraform safety, Linux kernel mechanics, and CLI fluency.",
        "tc_key": "cheatsheets",
        "di_key": "BE",
        "ud_key": "BE",
    },
    {
        "id": "clean-code-internals",
        "name_en": "Clean Code, Patterns & Language Internals",
        "name_vi": "Clean Code, Patterns & Ngôn ngữ",
        "tagline_en": "Code review discipline, pragmatic design patterns, language runtimes, and frontend/systems craft.",
        "tc_key": "cheatsheets",
        "di_key": "BE",
        "ud_key": "BE",
    },
    {
        "id": "cs-roadmap-career",
        "name_en": "CS Fundamentals, Roadmaps & Leadership",
        "name_vi": "Nền tảng CS, Lộ trình & Leadership",
        "tagline_en": "Core computer science, build-from-scratch labs, classic papers, study blueprints, and engineering leadership.",
        "tc_key": "roadmap",
        "di_key": "BE",
        "ud_key": "BE",
    },
    {
        "id": "ai-engineering",
        "name_en": "AI Engineering, LLMs & Agents",
        "name_vi": "AI Engineering, LLM & Agents",
        "tagline_en": "Structured prompting, RAG evaluation, MCP tooling, transformer internals, and spec-driven AI workflows.",
        "tc_key": "roadmap",
        "di_key": "HOME",
        "ud_key": "BE",
    },
]
CAT_MAP = {c["id"]: c for c in CATEGORIES}

PILLAR_TO_CAT = {
    "system design": "system-design",
    "software architecture": "system-design",
    "scalability & production": "system-design",
    "cloud-native & architecture": "system-design",
    "distributed systems": "system-design",
    "database internals": "database-caching",
    "caching & performance": "database-caching",
    "backend & api": "backend-api-security",
    "api & security": "backend-api-security",
    "security": "backend-api-security",
    "networking & web": "backend-api-security",
    "apis & learning resources": "backend-api-security",
    "production incidents": "reliability-sre-testing",
    "reliability & sre": "reliability-sre-testing",
    "observability & sre": "reliability-sre-testing",
    "testing & quality": "reliability-sre-testing",
    "devops & cloud": "devops-cloud-linux",
    "kubernetes & cloud": "devops-cloud-linux",
    "devops & tooling": "devops-cloud-linux",
    "systems & linux": "devops-cloud-linux",
    "systems & cli": "devops-cloud-linux",
    "infrastructure & self-host": "devops-cloud-linux",
    "clean code & best practices": "clean-code-internals",
    "clean code & patterns": "clean-code-internals",
    "engineering craft": "clean-code-internals",
    "software design": "clean-code-internals",
    "language internals": "clean-code-internals",
    "systems & rust": "clean-code-internals",
    "frontend architecture": "clean-code-internals",
    "cs fundamentals": "cs-roadmap-career",
    "algorithms & cs": "cs-roadmap-career",
    "career & roadmap": "cs-roadmap-career",
    "engineering leadership": "cs-roadmap-career",
    "ai engineering": "ai-engineering",
    "ai & engineering": "ai-engineering",
}

UNCATEGORIZED_OVERRIDES = {
    "donnemartin/system-design-primer": "system-design",
    "bytebytegohq/system-design-101": "system-design",
    "goldbergyoni/nodebestpractices": "backend-api-security",
    "bregman-arie/devops-exercises": "devops-cloud-linux",
    "nextlevelbuilder/ui-ux-pro-max-skill": "clean-code-internals",
    "yangshun/tech-interview-handbook": "cs-roadmap-career",
    "codecrafters-io/build-your-own-x": "cs-roadmap-career",
    "papers-we-love/papers-we-love": "cs-roadmap-career",
    "ossu/computer-science": "cs-roadmap-career",
    "dair-ai/prompt-engineering-guide": "ai-engineering",
    "github/spec-kit": "ai-engineering",
}

# Explicit level tags for crisp learner navigation
FOUNDATION_REPOS = {
    "nilbuild/developer-roadmap", "ossu/computer-science", "jwasham/coding-interview-university",
    "practical-tutorials/project-based-learning", "ebookfoundation/free-programming-books",
    "public-apis/public-apis", "trekhleb/javascript-algorithms", "thealgorithms/python",
    "tldr-pages/tldr", "microsoft/ml-for-beginners", "microsoft/generative-ai-for-beginners",
    "microsoft/ai-agents-for-beginners", "heroku/12factor", "alex/what-happens-when",
    "yangshun/front-end-interview-handbook", "yangshun/tech-interview-handbook",
    "rust-lang/rustlings", "leonardomso/33-js-concepts", "lydiahallie/javascript-questions",
    "nextlevelbuilder/ui-ux-pro-max-skill", "dair-ai/prompt-engineering-guide",
}
DEEP_DIVE_REPOS = {
    "cmu-db/bustub", "pingcap/talent-plan", "pingcap/awesome-database-learning",
    "0xax/linux-insides", "munificent/craftinginterpreters", "papers-we-love/papers-we-love",
    "theanalyst/awesome-distributed-systems", "kelseyhightower/kubernetes-the-hard-way",
    "rasbt/llms-from-scratch", "shlomi-noach/awesome-mysql", "danluu/post-mortems",
    "open-telemetry/opentelemetry-demo", "kgrzybek/modular-monolith-with-ddd",
    "binhnguyennus/awesome-scalability", "jamzywang/awesome-redis", "kuchin/awesome-cto",
    "owasp/wstg", "codecrafters-io/build-your-own-x", "gokumohandas/made-with-ml",
}

def strip_tracking(url: str) -> str:
    if not url:
        return ""
    u = url.strip().rstrip(".,;")
    parsed = urlparse(u)
    q = [(k, v) for k, v in parse_qsl(parsed.query, keep_blank_values=False) if k.lower() not in ("source", "fbclid", "utm_source", "utm_medium", "utm_campaign")]
    clean = parsed._replace(query=urlencode(q))
    return urlunparse(clean).rstrip("?")

def parse_stars(s: str) -> float:
    if not s:
        return 0.0
    m = re.match(r"^\s*([\d.]+)\s*([kKmM]?)", s.replace(",", "."))
    if not m:
        return 0.0
    num = float(m.group(1))
    mult = m.group(2).lower()
    if mult == "k":
        num *= 1000
    elif mult == "m":
        num *= 1_000_000
    return num

def make_slug(repo: str, used: set[str]) -> str:
    owner, name = repo.split("/", 1)
    base = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    slug = base
    if slug in used:
        slug = re.sub(r"[^a-z0-9]+", "-", f"{owner}-{name}".lower()).strip("-")
    used.add(slug)
    return slug

def clean_emoji(text: str) -> str:
    # Remove common decorative emojis while keeping text clean
    return re.sub(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]+", "", text).strip()

def extract_vi_summary_and_scenario(cap: str, pc: str, repo: str) -> tuple[str, str]:
    # Strip trailing hashtag lines and Facebook-specific link instructions
    skip_phrases = (
        "mình để link", "link repo", "bình luận đầu tiên", "comment đầu tiên",
        "comment bên dưới", "ảnh chụp", "tình huống cuối bài là ví dụ",
        "tình huống học tập là ví dụ", "chụp lúc", "lưu ý:",
    )
    paras = [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\n\s*\n", cap.strip()) if p.strip()]
    clean_paras = []
    for p in paras:
        if p.startswith("#") or re.match(r"^https?://", p):
            continue
        # Remove inline Facebook comment cues
        p = re.sub(r"Mình để link[^.]*\.", "", p, flags=re.IGNORECASE).strip()
        if not p:
            continue
        clean_paras.append(p)

    # Special crisp handling for system-design-primer spotlight
    if repo.lower() == "donnemartin/system-design-primer":
        return (
            "Biến các khái niệm scalability trừu tượng thành bài toán tính toán tải, bảng trade-off và lời giải thiết kế từng bước — nên tự vẽ bản đơn giản nhất trước khi mở đáp án.",
            "Bạn lưu đích đến của mỗi link trong Redis suốt 1 giờ. Nhưng khi chủ link bấm khóa, hệ thống chỉ có 10 giây để ngừng chuyển hướng. Bạn sẽ sửa thiết kế thế nào để vừa giữ được tốc độ, vừa khóa link kịp lúc?",
        )

    summary_vi = ""
    for p in clean_paras:
        if len(p) >= 60 and not p.endswith("?"):
            summary_vi = clean_emoji(p)
            break
    if not summary_vi and clean_paras:
        summary_vi = clean_emoji(clean_paras[0])
    if len(summary_vi) > 260:
        cut = summary_vi[:255]
        sp = cut.rfind(". ")
        summary_vi = (cut[:sp + 1] if sp > 90 else cut.rsplit(" ", 1)[0] + "…")

    # Find last question paragraph as scenario_vi
    scenario_vi = ""
    for p in reversed(clean_paras):
        if "?" in p and 35 <= len(p) <= 320 and not any(x in p.lower() for x in skip_phrases):
            scenario_vi = clean_emoji(p)
            break
    if not scenario_vi:
        # Fall back to non-URL guidance lines from pinned comment
        pc_lines = []
        for l in pc.splitlines():
            ls = l.strip()
            if not ls or ls.startswith("⭐") or "http://" in ls or "https://" in ls:
                continue
            if any(x in ls.lower() for x in ("chuyển hướng về", "source=fb", "github.com/")):
                continue
            pc_lines.append(clean_emoji(ls))
        if pc_lines:
            scenario_vi = " ".join(pc_lines)[:260]
    return summary_vi, scenario_vi

def extract_all() -> dict:
    # Load EN curations
    sys.path.insert(0, str(SCRIPT_DIR))
    from en_curations import EN_CURATIONS

    toolbox = REPO_ROOT.parent.parent.parent  # .../toolbox
    sources = [
        ("spotlight", toolbox / "github-spotlight"),
        ("batch1", toolbox / "github-series"),
        ("batch2", toolbox / "github-series-batch2"),
        ("batch3", toolbox / "github-series-batch3"),
        ("batch4", toolbox / "github-series-batch4"),
    ]

    used_slugs: set[str] = set()
    items = []
    seen_repos = set()

    for batch_name, root in sources:
        candidates = []
        if (root / "meta.json").is_file():
            candidates.append(root)
        else:
            for sub in sorted(root.iterdir()):
                if sub.is_dir() and (sub / "meta.json").is_file():
                    candidates.append(sub)

        for folder in candidates:
            m = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
            repo = (m.get("repository") or "").strip()
            if batch_name == "spotlight" and not repo:
                repo = "donnemartin/system-design-primer"
            if not repo or "/" not in repo:
                raise RuntimeError(f"Invalid repo in {folder}")
            key = repo.lower()
            if key in seen_repos:
                continue
            seen_repos.add(key)

            if key not in EN_CURATIONS:
                raise KeyError(f"Missing EN_CURATIONS entry for {key}")
            title_en, summary_en, read_first_en, scenario_en = EN_CURATIONS[key]

            raw_url = strip_tracking(m.get("url") or f"https://github.com/{repo}")
            # Normalize to canonical https://github.com/owner/repo if github link
            if "github.com/" in raw_url:
                url = f"https://github.com/{repo}"
            else:
                url = raw_url

            stars = (m.get("stars_display") or "").strip()
            if batch_name == "spotlight" and not stars:
                stars = "381.5k"

            reading_vi = (m.get("reading") or "").strip()
            reading_url = strip_tracking((m.get("reading_url") or "").strip())
            if batch_name == "spotlight":
                reading_vi = "Bài thiết kế Pastebin và Bit.ly"
                reading_url = "https://github.com/donnemartin/system-design-primer/blob/master/solutions/system_design/pastebin/README.md"
            # Omit redundant reading_url if identical to repo root
            if reading_url.rstrip("/").lower() == url.rstrip("/").lower():
                reading_url = ""

            pillar_raw = (m.get("pillar") or "").strip()
            cat_id = UNCATEGORIZED_OVERRIDES.get(key) or PILLAR_TO_CAT.get(pillar_raw.lower())
            if not cat_id:
                raise RuntimeError(f"Unmapped pillar '{pillar_raw}' for {repo}")
            cat = CAT_MAP[cat_id]

            if key in FOUNDATION_REPOS:
                level = "Foundation"
            elif key in DEEP_DIVE_REPOS:
                level = "Production / Deep Dive"
            else:
                level = "Mid -> Senior"

            cap_p = folder / "caption.txt"
            cap = cap_p.read_text(encoding="utf-8") if cap_p.is_file() else ""
            pc_p = folder / "pinned_comment.txt"
            pc = pc_p.read_text(encoding="utf-8") if pc_p.is_file() else (m.get("pinned_comment") or "")
            summary_vi, scenario_vi = extract_vi_summary_and_scenario(cap, pc, repo)
            title_vi = clean_emoji((m.get("title") or "").strip()) or title_en

            # Override per-repo DB funnel links cleanly for Redis/DB/Migration topics
            tc_key, di_key, ud_key = cat["tc_key"], cat["di_key"], cat["ud_key"]
            if "redis" in key or "cache" in key:
                tc_key, di_key, ud_key = "sysdesign", "BE", "BE"
            elif "mysql" in key or "db-tools" in key:
                tc_key, di_key, ud_key = "database", "PDD", "PDD"
            elif "postgres" in key or "database" in key or "bustub" in key or "talent-plan" in key:
                tc_key, di_key, ud_key = "database", "DBI", "DBI"
            elif "post-mortem" in key or "sre" in key or "telemetry" in key:
                tc_key, di_key, ud_key = "incidents", "BE", "BE"
            elif "distributed" in key or "microservices" in key or "modular-monolith" in key:
                tc_key, di_key, ud_key = "distributed", "BE", "BE"

            tc_name, tc_url = TC_REPOS[tc_key]
            di_label, di_url = DI_URLS[di_key]
            ud_label, ud_url = UD_URLS[ud_key]

            slug = make_slug(repo, used_slugs)
            items.append({
                "order": len(items) + 1,
                "slug": slug,
                "repository": repo,
                "url": url,
                "stars_display": stars,
                "stars_num": int(parse_stars(stars)),
                "checked": (m.get("checked") or "2026-12-27").strip(),
                "source_batch": batch_name,
                "episode": int(m.get("episode") or 0),
                "category_id": cat_id,
                "category_name_en": cat["name_en"],
                "category_name_vi": cat["name_vi"],
                "level": level,
                "title_en": title_en,
                "summary_en": summary_en,
                "read_first_en": read_first_en,
                "scenario_en": scenario_en,
                "title_vi": title_vi,
                "summary_vi": summary_vi,
                "read_first_vi": reading_vi or read_first_en,
                "scenario_vi": scenario_vi,
                "reading_url": reading_url,
                "related_tc_repo": {"name": tc_name, "url": tc_url},
                "funnel": {
                    "di_label": di_label,
                    "di_url": di_url,
                    "ud_label": ud_label,
                    "ud_url": ud_url,
                },
            })

    payload = {
        "schema_version": "1.0.0",
        "brand": "TechCraft",
        "site_url": SITE_URL,
        "repo_url": GH_REPO_URL,
        "total_repos": len(items),
        "updated_at": "2026-12-28",
        "categories": CATEGORIES,
        "repos": items,
    }
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    DATA_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return payload

def md_escape(s: str) -> str:
    return s.replace("|", "\\|").replace("\n", " ").strip()

def anchor_for(cat_id: str, name_en: str, count: int) -> str:
    # GitHub heading slugger approximation (simple ASCII lowercase)
    raw = f"{name_en} ({count})"
    slug = re.sub(r"[^a-z0-9 -]+", "", raw.lower())
    slug = re.sub(r"\s+", "-", slug).strip("-")
    return slug

def build_readme(payload: dict) -> str:
    repos = payload["repos"]
    cats = payload["categories"]
    by_cat: dict[str, list[dict]] = {c["id"]: [] for c in cats}
    for r in repos:
        by_cat[r["category_id"]].append(r)

    lines = [
        f"# Awesome Engineering — {len(repos)} High-Signal Repositories for Production Engineers",
        "",
        "> A curated, production-first directory of repositories worth your time — complete with **exact \"Start Here\" entry points** and **real-world thought experiments** from **TechCraft**.",
        "",
        f"**[Interactive Web Directory & Instant Search]({SITE_URL})** · **[TechCraft Open-Source Org]({GH_ORG_URL})** · **[Contribute](./CONTRIBUTING.md)**",
        "",
        "## Why another awesome list?",
        "",
        "- **Curated, not dumped:** Every entry earned its spot for practical engineering depth, not star-chasing noise.",
        "- **Always tells you where to start:** No more opening a giant repository and closing the tab five seconds later.",
        "- **Production lens included:** Each repository links to an interactive card with a real constraint change or failure scenario to stress-test your understanding.",
        "",
        "## Pillars",
        "",
    ]
    for c in cats:
        cnt = len(by_cat[c["id"]])
        anc = anchor_for(c["id"], c["name_en"], cnt)
        lines.append(f"- [{c['name_en']}](#{anc}) (`{cnt}`) — {c['tagline_en']}")
    lines.extend(["", "---", ""])

    for c in cats:
        cat_repos = by_cat[c["id"]]
        tc_name, tc_url = TC_REPOS[c["tc_key"]]
        lines.extend([
            f"## {c['name_en']} ({len(cat_repos)})",
            "",
            f"*{c['tagline_en']}* Companion TechCraft repo: [`{tc_name}`]({tc_url}) *(Vietnamese)*.",
            "",
            "| Repository | Stars | Start Here | Production Lens |",
            "|---|---:|---|---|",
        ])
        for r in cat_repos:
            stars = r["stars_display"] or "—"
            repo_link = f"[`{r['repository']}`]({r['url']})"
            start = md_escape(r["read_first_en"])
            deep_url = f"{SITE_URL}?repo={r['slug']}"
            lens = f"{md_escape(r['title_en'])} — [Guide]({deep_url})"
            lines.append(f"| {repo_link} | `{stars}` | {start} | {lens} |")
        lines.extend(["", "---", ""])

    lines.extend([
        "## Go Deeper with TechCraft",
        "",
        "This directory points you to great external references. When you want structured, original engineering guides written from real production systems:",
        "",
        "### Core Open-Source Repositories (Vietnamese)",
        "",
        f"- [`backend-engineering-roadmap`]({GH_ORG_URL}/backend-engineering-roadmap) — 5-stage Backend & Internals learning roadmap.",
        f"- [`database-internals`]({GH_ORG_URL}/database-internals) — Storage pages, B+Tree, MVCC, WAL, Isolation Levels, `EXPLAIN`, and zero-downtime migrations.",
        f"- [`system-design-visualized`]({GH_ORG_URL}/system-design-visualized) — 8 Mermaid architecture diagrams with real trade-off tables.",
        f"- [`production-incident-handbook`]({GH_ORG_URL}/production-incident-handbook) — 8 on-call incident playbooks and a 1-page blameless post-mortem template.",
        f"- [`distributed-systems-patterns`]({GH_ORG_URL}/distributed-systems-patterns) — 6 production fault-tolerance patterns with failure diagrams.",
        f"- [`engineering-cheatsheets`]({GH_ORG_URL}/engineering-cheatsheets) — Read-only SQL diagnostics, HTTP timeouts, Redis, K8s shutdown, and PR review checklists.",
        "",
        "### Structured Deep-Dive Series & Video Courses",
        "",
        f"- **TechCraft Dev Insider (Patreon · free P01–P05 previews in core series):** [{DI_URLS['HOME'][0]}]({DI_URLS['HOME'][1]}) · [Backend Internals]({DI_URLS['BE'][1]}) · [Database Internals]({DI_URLS['DBI'][1]}) · [Database Optimization]({DI_URLS['DBO'][1]})",
        f"- **Video Courses on Udemy (Vietnamese):** [{UD_URLS['BE'][0]}]({UD_URLS['BE'][1]}) · [{UD_URLS['DBI'][0]}]({UD_URLS['DBI'][1]}) · [{UD_URLS['PDD'][0]}]({UD_URLS['PDD'][1]})",
        "",
        "### Community & Contributions",
        "",
        "Found a high-signal repository with a clear \"Start Here\" path? Read [CONTRIBUTING.md](./CONTRIBUTING.md) and open an issue or pull request.",
        "",
        f"YouTube: [TechCraft Official](https://www.youtube.com/@TechCraftOfficial?source=github) · Facebook: [TechCraft](https://www.facebook.com/techcraft.official?source=github) · Threads / IG: `@techcraft7.official` · License: [MIT](./LICENSE)",
        "",
    ])
    return "\n".join(lines)

def build_html(payload: dict) -> str:
    safe_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    total = payload["total_repos"]
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Awesome Engineering — {total} Curated GitHub Repos for Production Engineers | TechCraft</title>
  <meta name="description" content="A production-first directory of {total} high-signal GitHub repositories for Backend, System Design, Database Internals, SRE, DevOps & AI Engineers — with where-to-start guides and real-world scenarios by TechCraft." />
  <meta property="og:title" content="Awesome Engineering — {total} Curated GitHub Repos | TechCraft" />
  <meta property="og:description" content="Stop bookmarking giant repos without knowing where to start. Explore {total} vetted engineering repositories with start-here paths and production thought experiments." />
  <meta property="og:image" content="{SITE_URL}assets/techcraft-logo.png" />
  <meta property="og:url" content="{SITE_URL}" />
  <meta property="og:type" content="website" />
  <meta name="twitter:card" content="summary" />
  <link rel="icon" type="image/png" href="./assets/techcraft-logo.png" />
  <style>
    :root {{
      --bg: #0b1120;
      --bg-elev: #111827;
      --bg-card: #131c31;
      --bg-card-hover: #18233d;
      --border: rgba(148, 163, 184, 0.16);
      --border-strong: rgba(56, 189, 248, 0.45);
      --text: #f1f5f9;
      --text-soft: #cbd5e1;
      --text-muted: #94a3b8;
      --accent: #38bdf8;
      --accent-soft: rgba(56, 189, 248, 0.12);
      --amber: #fbbf24;
      --amber-soft: rgba(251, 191, 36, 0.14);
      --green: #34d399;
      --mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace;
      --sans: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, Helvetica, Arial, sans-serif;
    }}
    * {{ box-sizing: border-box; }}
    html, body {{ margin: 0; padding: 0; background: var(--bg); color: var(--text); font-family: var(--sans); line-height: 1.55; -webkit-font-smoothing: antialiased; }}
    a {{ color: var(--accent); text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}

    .topbar {{
      position: sticky; top: 0; z-index: 40;
      background: rgba(11, 17, 32, 0.9);
      backdrop-filter: blur(12px);
      border-bottom: 1px solid var(--border);
    }}
    .topbar-inner {{
      max-width: 1220px; margin: 0 auto; padding: 12px 20px;
      display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
    }}
    .brand {{ display: flex; align-items: center; gap: 10px; color: var(--text); font-weight: 700; letter-spacing: -0.02em; }}
    .brand:hover {{ text-decoration: none; }}
    .brand img {{ width: 32px; height: 32px; border-radius: 8px; border: 1px solid var(--border); }}
    .brand small {{ display: block; color: var(--text-muted); font-size: 11px; font-weight: 500; letter-spacing: 0.02em; }}
    .nav-actions {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
    .lang-toggle {{
      display: inline-flex; border: 1px solid var(--border); border-radius: 999px; overflow: hidden; background: var(--bg-elev);
    }}
    .lang-toggle button {{
      border: 0; background: transparent; color: var(--text-muted); padding: 6px 11px; font-size: 12px; font-weight: 700; cursor: pointer;
    }}
    .lang-toggle button.active {{ background: var(--accent); color: #0b1120; }}
    .btn {{
      display: inline-flex; align-items: center; justify-content: center; gap: 6px;
      padding: 7px 14px; border-radius: 10px; font-size: 13px; font-weight: 600;
      border: 1px solid var(--border); background: var(--bg-elev); color: var(--text); cursor: pointer; transition: 0.15s ease;
    }}
    .btn:hover {{ background: var(--bg-card-hover); border-color: rgba(148, 163, 184, 0.35); text-decoration: none; }}
    .btn-primary {{ background: var(--accent); color: #061321; border-color: var(--accent); }}
    .btn-primary:hover {{ background: #7dd3fc; border-color: #7dd3fc; }}
    .btn-star {{ border-color: rgba(251, 191, 36, 0.4); color: var(--amber); background: var(--amber-soft); }}
    .btn-star:hover {{ background: rgba(251, 191, 36, 0.24); }}

    .container {{ max-width: 1220px; margin: 0 auto; padding: 28px 20px 64px; }}

    /* Spotlight Panel */
    .spotlight {{
      display: none;
      margin-bottom: 28px;
      border: 1px solid var(--border-strong);
      border-radius: 18px;
      background: linear-gradient(155deg, #132038 0%, #0f172a 100%);
      padding: 24px;
      box-shadow: 0 24px 60px rgba(0, 0, 0, 0.42);
    }}
    .spotlight.open {{ display: block; }}
    .spot-top {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; margin-bottom: 12px; flex-wrap: wrap; }}
    .badges {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
    .badge {{
      display: inline-flex; align-items: center; gap: 4px;
      font-size: 11px; font-weight: 700; padding: 4px 10px; border-radius: 999px;
      background: var(--accent-soft); color: var(--accent); border: 1px solid rgba(56, 189, 248, 0.25);
    }}
    .badge-star {{ background: var(--amber-soft); color: var(--amber); border-color: rgba(251, 191, 36, 0.3); font-family: var(--mono); }}
    .badge-level {{ background: rgba(148, 163, 184, 0.12); color: var(--text-soft); border-color: var(--border); }}
    .spot-close {{ background: transparent; border: 1px solid var(--border); color: var(--text-muted); border-radius: 8px; width: 32px; height: 32px; cursor: pointer; font-size: 16px; }}
    .spot-close:hover {{ color: var(--text); border-color: var(--text-muted); }}
    .spot-repo {{ font-family: var(--mono); font-size: clamp(18px, 3vw, 24px); font-weight: 700; color: var(--text); margin: 0 0 6px; word-break: break-word; }}
    .spot-title {{ margin: 0 0 18px; color: var(--text-soft); font-size: 16px; max-width: 820px; }}
    .spot-cta-row {{ display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 20px; }}
    .spot-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 14px; margin-bottom: 18px; }}
    .spot-box {{
      background: rgba(11, 17, 32, 0.65); border: 1px solid var(--border); border-radius: 12px; padding: 14px 16px;
    }}
    .spot-box h4 {{ margin: 0 0 6px; font-size: 11px; letter-spacing: 0.08em; text-transform: uppercase; color: var(--accent); }}
    .spot-box p {{ margin: 0; font-size: 14px; color: var(--text-soft); }}
    .spot-box .mono-path {{ font-family: var(--mono); font-size: 13px; color: var(--text); word-break: break-word; }}
    .spot-box.scenario {{ border-color: rgba(251, 191, 36, 0.28); }}
    .spot-box.scenario h4 {{ color: var(--amber); }}
    .spot-funnel {{
      display: flex; flex-wrap: wrap; align-items: center; gap: 8px; padding-top: 14px; border-top: 1px solid var(--border);
      font-size: 12px; color: var(--text-muted);
    }}
    .pill-link {{
      display: inline-flex; align-items: center; gap: 4px; padding: 5px 11px; border-radius: 999px;
      background: rgba(148, 163, 184, 0.1); border: 1px solid var(--border); color: var(--text-soft); font-size: 12px; font-weight: 500;
    }}
    .pill-link:hover {{ border-color: var(--accent); color: var(--accent); text-decoration: none; }}

    /* Hero */
    .hero {{ margin-bottom: 24px; }}
    .hero h1 {{ margin: 0 0 10px; font-size: clamp(26px, 4vw, 40px); line-height: 1.15; letter-spacing: -0.03em; }}
    .hero h1 span {{ color: var(--accent); }}
    .hero p {{ margin: 0 0 16px; color: var(--text-soft); max-width: 760px; font-size: 15.5px; }}
    .principles {{ display: flex; flex-wrap: wrap; gap: 8px; }}
    .principle {{ font-size: 12px; color: var(--text-muted); background: var(--bg-elev); border: 1px solid var(--border); padding: 5px 12px; border-radius: 999px; }}

    /* Controls */
    .controls {{
      background: var(--bg-elev); border: 1px solid var(--border); border-radius: 16px; padding: 16px; margin-bottom: 20px;
    }}
    .control-row {{ display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 14px; }}
    .search-input {{
      flex: 1 1 280px; min-width: 0; padding: 10px 14px; border-radius: 10px;
      border: 1px solid var(--border); background: var(--bg); color: var(--text); font-size: 14px; outline: none;
    }}
    .search-input:focus {{ border-color: var(--accent); }}
    select.ctrl-select {{
      padding: 10px 12px; border-radius: 10px; border: 1px solid var(--border); background: var(--bg); color: var(--text); font-size: 13px; outline: none;
    }}
    .chips {{ display: flex; gap: 8px; flex-wrap: wrap; }}
    .chip {{
      border: 1px solid var(--border); background: var(--bg); color: var(--text-soft);
      padding: 6px 12px; border-radius: 999px; font-size: 12px; font-weight: 600; cursor: pointer; transition: 0.14s ease;
    }}
    .chip:hover {{ border-color: var(--accent); color: var(--text); }}
    .chip.active {{ background: var(--accent); color: #061321; border-color: var(--accent); }}
    .chip .cnt {{ opacity: 0.72; font-family: var(--mono); margin-left: 3px; font-weight: 500; }}

    .result-meta {{ display: flex; justify-content: space-between; align-items: center; color: var(--text-muted); font-size: 13px; margin-bottom: 14px; }}

    /* Grid */
    .grid {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; }}
    @media (max-width: 980px) {{ .grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} }}
    @media (max-width: 640px) {{ .grid {{ grid-template-columns: 1fr; }} }}

    .card {{
      display: flex; flex-direction: column; gap: 10px;
      background: var(--bg-card); border: 1px solid var(--border); border-radius: 14px; padding: 16px;
      transition: transform 0.14s ease, border-color 0.14s ease, background 0.14s ease;
    }}
    .card:hover {{ border-color: rgba(56, 189, 248, 0.42); background: var(--bg-card-hover); transform: translateY(-2px); }}
    .card-head {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; }}
    .card-repo {{ font-family: var(--mono); font-size: 13px; font-weight: 700; color: var(--text); word-break: break-word; margin: 0; }}
    .card-title {{ margin: 0; font-size: 14px; font-weight: 600; color: var(--text-soft); line-height: 1.4; }}
    .card-start {{
      font-size: 12px; color: var(--text-muted); background: rgba(11, 17, 32, 0.55); border: 1px solid var(--border);
      border-radius: 8px; padding: 7px 9px; font-family: var(--mono); line-height: 1.35;
    }}
    .card-start strong {{ font-family: var(--sans); color: var(--accent); font-weight: 600; }}
    .card-actions {{ margin-top: auto; display: flex; gap: 8px; padding-top: 4px; }}
    .card-actions .btn {{ flex: 1; padding: 7px 10px; font-size: 12px; }}

    .empty {{ text-align: center; padding: 48px 20px; color: var(--text-muted); border: 1px dashed var(--border); border-radius: 14px; grid-column: 1 / -1; }}

    /* Footer */
    .footer {{
      margin-top: 52px; padding-top: 28px; border-top: 1px solid var(--border);
      display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 22px;
      color: var(--text-muted); font-size: 13px;
    }}
    .footer h3 {{ margin: 0 0 10px; font-size: 14px; color: var(--text); }}
    .footer ul {{ list-style: none; padding: 0; margin: 0; display: grid; gap: 6px; }}
    .toast {{
      position: fixed; bottom: 20px; left: 50%; transform: translateX(-50%);
      background: #0f172a; color: var(--green); border: 1px solid rgba(52, 211, 153, 0.4);
      padding: 9px 16px; border-radius: 999px; font-size: 13px; font-weight: 600;
      opacity: 0; pointer-events: none; transition: opacity 0.2s ease; z-index: 60;
    }}
    .toast.show {{ opacity: 1; }}
  </style>
</head>
<body>
  <header class="topbar">
    <div class="topbar-inner">
      <a class="brand" href="./" id="brand-home">
        <img src="./assets/techcraft-logo.png" alt="TechCraft logo" />
        <span>Awesome Engineering<small id="sub-brand">Curated by TechCraft · Truth &gt; Virality</small></span>
      </a>
      <div class="nav-actions">
        <div class="lang-toggle" role="group" aria-label="Language switch">
          <button type="button" id="btn-en" class="active">EN</button>
          <button type="button" id="btn-vi">VI</button>
        </div>
        <a class="btn" href="{GH_ORG_URL}" target="_blank" rel="noopener noreferrer" id="btn-org">TechCraft Org</a>
        <a class="btn btn-star" href="{GH_REPO_URL}" target="_blank" rel="noopener noreferrer" id="btn-star">★ Star on GitHub</a>
      </div>
    </div>
  </header>

  <main class="container">
    <section id="spotlight" class="spotlight" aria-live="polite"></section>

    <section class="hero">
      <h1 id="hero-title">{total} High-Signal Repos for <span>Production Engineers</span></h1>
      <p id="hero-desc">Stop bookmarking giant repositories without knowing where to start. Every entry includes a concrete <strong>Start Here</strong> entry point, TechCraft&apos;s production lens, and a real-world thought experiment.</p>
      <div class="principles">
        <span class="principle" id="p1">Curated, not dumped</span>
        <span class="principle" id="p2">Exact &ldquo;Start Here&rdquo; path</span>
        <span class="principle" id="p3">Production trade-offs &gt; hype</span>
        <span class="principle" id="p4">Updated 2026-12-28</span>
      </div>
    </section>

    <section class="controls">
      <div class="control-row">
        <input id="search" class="search-input" type="search" placeholder="Search repos, topics, Postgres, caching, K8s, RAG..." autocomplete="off" />
        <select id="level-filter" class="ctrl-select" aria-label="Filter by level">
          <option value="all">All Levels</option>
          <option value="Foundation">Foundation</option>
          <option value="Mid -> Senior">Mid → Senior</option>
          <option value="Production / Deep Dive">Production / Deep Dive</option>
        </select>
        <select id="sort-by" class="ctrl-select" aria-label="Sort repositories">
          <option value="curated">Curated Order</option>
          <option value="stars">Most Stars</option>
          <option value="alpha">A → Z</option>
        </select>
      </div>
      <div id="chips" class="chips"></div>
    </section>

    <div class="result-meta">
      <span id="result-count"></span>
      <a href="{GH_REPO_URL}/blob/main/CONTRIBUTING.md" target="_blank" rel="noopener noreferrer" id="propose-link">Propose a repo →</a>
    </div>

    <section id="grid" class="grid"></section>

    <footer class="footer">
      <div>
        <h3 id="ft-repos-h">TechCraft Core Repos (Vietnamese)</h3>
        <ul>
          <li><a href="{GH_ORG_URL}/backend-engineering-roadmap" target="_blank" rel="noopener noreferrer">backend-engineering-roadmap</a></li>
          <li><a href="{GH_ORG_URL}/database-internals" target="_blank" rel="noopener noreferrer">database-internals</a></li>
          <li><a href="{GH_ORG_URL}/system-design-visualized" target="_blank" rel="noopener noreferrer">system-design-visualized</a></li>
          <li><a href="{GH_ORG_URL}/production-incident-handbook" target="_blank" rel="noopener noreferrer">production-incident-handbook</a></li>
          <li><a href="{GH_ORG_URL}/distributed-systems-patterns" target="_blank" rel="noopener noreferrer">distributed-systems-patterns</a></li>
          <li><a href="{GH_ORG_URL}/engineering-cheatsheets" target="_blank" rel="noopener noreferrer">engineering-cheatsheets</a></li>
        </ul>
      </div>
      <div>
        <h3 id="ft-di-h">TechCraft Dev Insider (Deep-Dive Series)</h3>
        <ul>
          <li><a href="{DI_URLS['HOME'][1]}" target="_blank" rel="noopener noreferrer">{DI_URLS['HOME'][0]}</a></li>
          <li><a href="{DI_URLS['BE'][1]}" target="_blank" rel="noopener noreferrer">{DI_URLS['BE'][0]}</a></li>
          <li><a href="{DI_URLS['DBI'][1]}" target="_blank" rel="noopener noreferrer">{DI_URLS['DBI'][0]}</a></li>
          <li><a href="{DI_URLS['DBO'][1]}" target="_blank" rel="noopener noreferrer">{DI_URLS['DBO'][0]}</a></li>
        </ul>
      </div>
      <div>
        <h3 id="ft-ud-h">Structured Video Courses (Udemy · VI)</h3>
        <ul>
          <li><a href="{UD_URLS['BE'][1]}" target="_blank" rel="noopener noreferrer">{UD_URLS['BE'][0]}</a></li>
          <li><a href="{UD_URLS['DBI'][1]}" target="_blank" rel="noopener noreferrer">{UD_URLS['DBI'][0]}</a></li>
          <li><a href="{UD_URLS['PDD'][1]}" target="_blank" rel="noopener noreferrer">{UD_URLS['PDD'][0]}</a></li>
          <li style="margin-top:6px;"><a href="https://www.youtube.com/@TechCraftOfficial?source=github" target="_blank" rel="noopener noreferrer">YouTube</a> · <a href="https://www.facebook.com/techcraft.official?source=github" target="_blank" rel="noopener noreferrer">Facebook</a> · <a href="{GH_REPO_URL}" target="_blank" rel="noopener noreferrer">MIT License</a></li>
        </ul>
      </div>
    </footer>
  </main>

  <div id="toast" class="toast" role="status">Copied link!</div>

  <script id="repos-data" type="application/json">{safe_json}</script>
  <script>
    (function () {{
      const payload = JSON.parse(document.getElementById("repos-data").textContent);
      const repos = payload.repos || [];
      const cats = payload.categories || [];
      const bySlug = new Map(repos.map(r => [r.slug, r]));
      const urlParams = new URLSearchParams(window.location.search);

      let lang = (urlParams.get("lang") || "en").toLowerCase() === "vi" ? "vi" : "en";
      let activeCat = "all";
      let activeLevel = "all";
      let sortBy = "curated";
      let query = "";
      let activeSlug = urlParams.get("repo") || "";

      const UI = {{
        en: {{
          subBrand: "Curated by TechCraft · Truth > Virality",
          org: "TechCraft Org",
          star: "★ Star on GitHub",
          heroTitle: `{total} High-Signal Repos for <span>Production Engineers</span>`,
          heroDesc: `Stop bookmarking giant repositories without knowing where to start. Every entry includes a concrete <strong>Start Here</strong> entry point, TechCraft&apos;s production lens, and a real-world thought experiment.`,
          p1: "Curated, not dumped",
          p2: 'Exact "Start Here" path',
          p3: "Production trade-offs > hype",
          p4: "Updated " + payload.updated_at,
          searchPh: "Search repos, topics, Postgres, caching, K8s, RAG...",
          allLevels: "All Levels",
          sortCurated: "Curated Order",
          sortStars: "Most Stars",
          sortAlpha: "A → Z",
          allChip: "All",
          showing: (n, t) => `Showing ${{n}} of ${{t}} repositories`,
          propose: "Propose a repo →",
          startHere: "Start here",
          openGuide: "Guide & Notes",
          openGh: "GitHub ↗",
          spotOpenGh: "Open on GitHub ↗",
          spotOpenRead: "Open Suggested Reading ↗",
          spotCopy: "Copy Share Link",
          spotStartH: "Where to Start",
          spotLensH: "Why TechCraft Selected This",
          spotScenarioH: "Production Thought Experiment",
          spotDeeper: "Go deeper:",
          copied: "Share link copied!",
          empty: "No repositories matched your filter. Try clearing the search or picking another pillar.",
          ftRepos: "TechCraft Core Repos (Vietnamese)",
          ftDi: "TechCraft Dev Insider (Deep-Dive Series)",
          ftUd: "Structured Video Courses (Udemy · VI)",
        }},
        vi: {{
          subBrand: "Tuyển chọn bởi TechCraft · Truth > Virality",
          org: "GitHub TechCraft",
          star: "★ Star trên GitHub",
          heroTitle: `{total} Repo Đáng Đọc Cho <span>Production Engineer</span>`,
          heroDesc: `Thay vì lưu hàng chục repo rồi không biết mở tab nào, mỗi mục ở đây đều chỉ sẵn <strong>mục nên đọc trước</strong>, góc nhìn thực chiến và tình huống Production của TechCraft.`,
          p1: "Tuyển chọn, không nhồi link",
          p2: "Chỉ rõ mục đọc đầu tiên",
          p3: "Trade-off thực tế > trào lưu",
          p4: "Cập nhật " + payload.updated_at,
          searchPh: "Tìm repo, Postgres, caching, K8s, RAG (có/không dấu)...",
          allLevels: "Mọi mức độ",
          sortCurated: "Thứ tự tuyển chọn",
          sortStars: "Nhiều sao nhất",
          sortAlpha: "A → Z",
          allChip: "Tất cả",
          showing: (n, t) => `Đang hiển thị ${{n}} / ${{t}} repo`,
          propose: "Đề xuất thêm repo →",
          startHere: "Mở trước",
          openGuide: "Xem ghi chú",
          openGh: "GitHub ↗",
          spotOpenGh: "Mở Repo gốc trên GitHub ↗",
          spotOpenRead: "Mở bài đọc gợi ý ↗",
          spotCopy: "Sao chép link chia sẻ",
          spotStartH: "Nên mở mục nào trước",
          spotLensH: "Góc nhìn từ TechCraft",
          spotScenarioH: "Tình huống thực chiến",
          spotDeeper: "Đào sâu hơn:",
          copied: "Đã sao chép link chia sẻ!",
          empty: "Không tìm thấy repo phù hợp. Thử xóa từ khóa hoặc chọn danh mục khác.",
          ftRepos: "6 Repo kỹ thuật gốc của TechCraft",
          ftDi: "TechCraft Dev Insider (Series chuyên sâu)",
          ftUd: "Khóa học Video trên Udemy",
        }},
      }};

      const el = (id) => document.getElementById(id);
      const esc = (s) => String(s || "").replace(/[&<>"']/g, m => ({{ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }}[m]));
      const norm = (s) => String(s || "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/đ/g, "d");

      function showToast(msg) {{
        const t = el("toast");
        t.textContent = msg;
        t.classList.add("show");
        setTimeout(() => t.classList.remove("show"), 1800);
      }}

      function syncUrl() {{
        const p = new URLSearchParams(window.location.search);
        if (activeSlug) p.set("repo", activeSlug); else p.delete("repo");
        if (lang === "vi") p.set("lang", "vi"); else p.delete("lang");
        const qs = p.toString();
        history.replaceState(null, "", qs ? `?${{qs}}` : window.location.pathname);
      }}

      function renderSpotlight() {{
        const box = el("spotlight");
        const r = bySlug.get(activeSlug);
        if (!r) {{
          box.classList.remove("open");
          box.innerHTML = "";
          return;
        }}
        const t = UI[lang];
        const catName = lang === "vi" ? r.category_name_vi : r.category_name_en;
        const title = lang === "vi" ? r.title_vi : r.title_en;
        const summary = lang === "vi" ? r.summary_vi : r.summary_en;
        const readFirst = lang === "vi" ? r.read_first_vi : r.read_first_en;
        const scenario = lang === "vi" ? r.scenario_vi : r.scenario_en;
        const shareUrl = `${{payload.site_url}}?repo=${{encodeURIComponent(r.slug)}}${{lang === "vi" ? "&lang=vi" : ""}}`;

        const readingBtn = r.reading_url
          ? `<a class="btn" href="${{esc(r.reading_url)}}" target="_blank" rel="noopener noreferrer">${{esc(t.spotOpenRead)}}</a>`
          : "";

        const scenarioHtml = scenario
          ? `<div class="spot-box scenario"><h4>${{esc(t.spotScenarioH)}}</h4><p>${{esc(scenario)}}</p></div>`
          : "";

        box.innerHTML = `
          <div class="spot-top">
            <div class="badges">
              <span class="badge">${{esc(catName)}}</span>
              <span class="badge badge-star">★ ${{esc(r.stars_display || "—")}}</span>
              <span class="badge badge-level">${{esc(r.level.replace("->", "→"))}}</span>
            </div>
            <button type="button" class="spot-close" id="spot-close" aria-label="Close">×</button>
          </div>
          <h2 class="spot-repo">${{esc(r.repository)}}</h2>
          <p class="spot-title">${{esc(title)}}</p>
          <div class="spot-cta-row">
            <a class="btn btn-primary" href="${{esc(r.url)}}" target="_blank" rel="noopener noreferrer">${{esc(t.spotOpenGh)}}</a>
            ${{readingBtn}}
            <button type="button" class="btn" id="spot-copy">${{esc(t.spotCopy)}}</button>
          </div>
          <div class="spot-grid">
            <div class="spot-box"><h4>${{esc(t.spotStartH)}}</h4><p class="mono-path">${{esc(readFirst)}}</p></div>
            <div class="spot-box"><h4>${{esc(t.spotLensH)}}</h4><p>${{esc(summary)}}</p></div>
            ${{scenarioHtml}}
          </div>
          <div class="spot-funnel">
            <span>${{esc(t.spotDeeper)}}</span>
            <a class="pill-link" href="${{esc(r.related_tc_repo.url)}}" target="_blank" rel="noopener noreferrer">${{esc(r.related_tc_repo.name)}}</a>
            <a class="pill-link" href="${{esc(r.funnel.di_url)}}" target="_blank" rel="noopener noreferrer">${{esc(r.funnel.di_label)}}</a>
            <a class="pill-link" href="${{esc(r.funnel.ud_url)}}" target="_blank" rel="noopener noreferrer">${{esc(r.funnel.ud_label)}}</a>
          </div>
        `;
        box.classList.add("open");
        el("spot-close").addEventListener("click", () => {{
          activeSlug = "";
          renderSpotlight();
          syncUrl();
        }});
        el("spot-copy").addEventListener("click", () => {{
          if (navigator.clipboard && navigator.clipboard.writeText) {{
            navigator.clipboard.writeText(shareUrl).then(() => showToast(t.copied)).catch(() => showToast(shareUrl));
          }} else {{
            showToast(shareUrl);
          }}
        }});
      }}

      function renderChips() {{
        const t = UI[lang];
        const counts = {{}};
        repos.forEach(r => counts[r.category_id] = (counts[r.category_id] || 0) + 1);
        const chips = [`<button type="button" class="chip ${{activeCat === "all" ? "active" : ""}}" data-cat="all">${{esc(t.allChip)}}<span class="cnt">${{repos.length}}</span></button>`];
        cats.forEach(c => {{
          const label = lang === "vi" ? c.name_vi : c.name_en;
          chips.push(`<button type="button" class="chip ${{activeCat === c.id ? "active" : ""}}" data-cat="${{esc(c.id)}}">${{esc(label)}}<span class="cnt">${{counts[c.id] || 0}}</span></button>`);
        }});
        el("chips").innerHTML = chips.join("");
        el("chips").querySelectorAll("button").forEach(btn => {{
          btn.addEventListener("click", () => {{
            activeCat = btn.dataset.cat;
            renderChips();
            renderGrid();
          }});
        }});
      }}

      function getFiltered() {{
        const qn = norm(query.trim());
        let list = repos.filter(r => {{
          if (activeCat !== "all" && r.category_id !== activeCat) return false;
          if (activeLevel !== "all" && r.level !== activeLevel) return false;
          if (!qn) return true;
          const hay = norm([
            r.repository, r.slug, r.title_en, r.summary_en, r.read_first_en,
            r.title_vi, r.summary_vi, r.category_name_en, r.category_name_vi, r.level
          ].join(" "));
          return hay.includes(qn);
        }});
        if (sortBy === "stars") list = [...list].sort((a, b) => (b.stars_num || 0) - (a.stars_num || 0));
        else if (sortBy === "alpha") list = [...list].sort((a, b) => a.repository.localeCompare(b.repository));
        return list;
      }}

      function renderGrid() {{
        const t = UI[lang];
        const list = getFiltered();
        el("result-count").textContent = t.showing(list.length, repos.length);
        const grid = el("grid");
        if (!list.length) {{
          grid.innerHTML = `<div class="empty">${{esc(t.empty)}}</div>`;
          return;
        }}
        grid.innerHTML = list.map(r => {{
          const title = lang === "vi" ? r.title_vi : r.title_en;
          const readFirst = lang === "vi" ? r.read_first_vi : r.read_first_en;
          const catName = lang === "vi" ? r.category_name_vi : r.category_name_en;
          return `
            <article class="card">
              <div class="card-head">
                <span class="badge">${{esc(catName.split("&")[0].trim())}}</span>
                <span class="badge badge-star">★ ${{esc(r.stars_display || "—")}}</span>
              </div>
              <h3 class="card-repo">${{esc(r.repository)}}</h3>
              <p class="card-title">${{esc(title)}}</p>
              <div class="card-start"><strong>${{esc(t.startHere)}}:</strong> ${{esc(readFirst)}}</div>
              <div class="card-actions">
                <button type="button" class="btn btn-primary" data-open="${{esc(r.slug)}}">${{esc(t.openGuide)}}</button>
                <a class="btn" href="${{esc(r.url)}}" target="_blank" rel="noopener noreferrer">${{esc(t.openGh)}}</a>
              </div>
            </article>
          `;
        }}).join("");

        grid.querySelectorAll("button[data-open]").forEach(btn => {{
          btn.addEventListener("click", () => {{
            activeSlug = btn.dataset.open;
            renderSpotlight();
            syncUrl();
            window.scrollTo({{ top: 0, behavior: "smooth" }});
          }});
        }});
      }}

      function applyLang() {{
        const t = UI[lang];
        document.documentElement.lang = lang;
        el("btn-en").classList.toggle("active", lang === "en");
        el("btn-vi").classList.toggle("active", lang === "vi");
        el("sub-brand").textContent = t.subBrand;
        el("btn-org").textContent = t.org;
        el("btn-star").textContent = t.star;
        el("hero-title").innerHTML = t.heroTitle;
        el("hero-desc").innerHTML = t.heroDesc;
        el("p1").textContent = t.p1;
        el("p2").textContent = t.p2;
        el("p3").textContent = t.p3;
        el("p4").textContent = t.p4;
        el("search").placeholder = t.searchPh;
        el("level-filter").options[0].textContent = t.allLevels;
        el("sort-by").options[0].textContent = t.sortCurated;
        el("sort-by").options[1].textContent = t.sortStars;
        el("sort-by").options[2].textContent = t.sortAlpha;
        el("propose-link").textContent = t.propose;
        el("ft-repos-h").textContent = t.ftRepos;
        el("ft-di-h").textContent = t.ftDi;
        el("ft-ud-h").textContent = t.ftUd;
        renderChips();
        renderSpotlight();
        renderGrid();
      }}

      el("btn-en").addEventListener("click", () => {{ lang = "en"; applyLang(); syncUrl(); }});
      el("btn-vi").addEventListener("click", () => {{ lang = "vi"; applyLang(); syncUrl(); }});
      el("search").addEventListener("input", (e) => {{ query = e.target.value; renderGrid(); }});
      el("level-filter").addEventListener("change", (e) => {{ activeLevel = e.target.value; renderGrid(); }});
      el("sort-by").addEventListener("change", (e) => {{ sortBy = e.target.value; renderGrid(); }});
      el("brand-home").addEventListener("click", (e) => {{
        e.preventDefault();
        activeSlug = ""; activeCat = "all"; activeLevel = "all"; query = ""; el("search").value = ""; el("level-filter").value = "all";
        renderChips(); renderSpotlight(); renderGrid(); syncUrl();
      }});

      applyLang();
    }})();
  </script>
</body>
</html>
"""

def build_comment_links_md(payload: dict) -> str:
    repos = payload["repos"]
    lines = [
        "# TechCraft — Bảng Link Comment `awesome-engineering` (101 Repo)",
        "",
        f"> **Trang web live:** `{SITE_URL}` *(mặc định tiếng Anh cho reach quốc tế; thêm `&lang=vi` nếu muốn mở sẵn ghi chú tiếng Việt)*",
        "> **Quy tắc mới khi đăng bài share repo (Facebook / Threads / LinkedIn / YT Community):** Giữ thân bài sạch không link; đặt deep-link TechCraft ở bình luận đầu tiên thay vì dẫn thẳng sang repo ngoài.",
        "",
        "## Mẫu bình luận chuẩn cho bài `system-design-primer`",
        "",
        "```text",
        "⭐ System Design Primer — Repo gốc, bài thiết kế Pastebin và gợi ý xử lý tình huống cuối bài:",
        f"{SITE_URL}?repo=system-design-primer&lang=vi",
        "",
        "(Kèm thư viện 101 repo Backend / System Design / Database / DevOps đã phân loại theo mục nên đọc trước.)",
        "```",
        "",
        "## Danh sách đầy đủ 101 Deep-Link",
        "",
        "| # | Repository | Danh mục | Link comment (EN mặc định) | Link comment (VI sẵn) |",
        "|---:|---|---|---|---|",
    ]
    for r in repos:
        en_url = f"{SITE_URL}?repo={r['slug']}"
        vi_url = f"{SITE_URL}?repo={r['slug']}&lang=vi"
        lines.append(f"| {r['order']} | `{r['repository']}` | {r['category_name_en']} | `{en_url}` | `{vi_url}` |")
    lines.append("")
    return "\n".join(lines)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--extract", action="store_true", help="Re-extract data/repos.json from local TechCraft toolbox")
    args = parser.parse_args()

    if args.extract or not DATA_PATH.exists():
        payload = extract_all()
        print(f"EXTRACTED total_repos={payload['total_repos']} -> {DATA_PATH}")
    else:
        payload = json.loads(DATA_PATH.read_text(encoding="utf-8"))

    README_PATH.write_text(build_readme(payload), encoding="utf-8", newline="\n")
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    HTML_PATH.write_text(build_html(payload), encoding="utf-8", newline="\n")
    NOJEKYLL_PATH.write_text("", encoding="utf-8")

    # Local comment helper saved OUTSIDE awesome-engineering repo (never pushed publicly)
    comment_md = REPO_ROOT.parent.parent / "AWESOME_COMMENT_LINKS.md"
    comment_md.write_text(build_comment_links_md(payload), encoding="utf-8", newline="\n")

    print(f"BUILT README.md ({README_PATH.stat().st_size} bytes)")
    print(f"BUILT docs/index.html ({HTML_PATH.stat().st_size} bytes)")
    print(f"BUILT local AWESOME_COMMENT_LINKS.md ({comment_md.stat().st_size} bytes)")

if __name__ == "__main__":
    main()
