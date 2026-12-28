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
    cat_count = len(payload["categories"])
    hub_url = "https://techcraft-official.github.io/"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>techcraft-official/awesome-engineering: {total} Curated GitHub Repos for Production Engineers</title>
  <meta name="description" content="A production-first curated directory of {total} high-signal GitHub repositories for Backend, System Design, Database Internals, SRE, DevOps & AI Engineers — with where-to-start guides and real-world scenarios by TechCraft." />
  <link rel="canonical" href="{SITE_URL}" />
  <meta property="og:title" content="techcraft-official/awesome-engineering — {total} Curated Repos" />
  <meta property="og:description" content="Stop bookmarking giant repos without knowing where to start. Explore {total} vetted engineering repositories with start-here paths and production thought experiments." />
  <meta property="og:image" content="{SITE_URL}assets/techcraft-logo.png" />
  <meta property="og:url" content="{SITE_URL}" />
  <meta property="og:type" content="website" />
  <meta name="twitter:card" content="summary" />
  <link rel="icon" type="image/png" href="./assets/techcraft-logo.png" />
  <style>
    :root {{
      --canvas-inset: #010409;
      --canvas-default: #0d1117;
      --canvas-subtle: #161b22;
      --border-default: #30363d;
      --border-muted: #21262d;
      --fg-default: #e6edf3;
      --fg-muted: #8b949e;
      --fg-subtle: #6e7681;
      --accent-fg: #58a6ff;
      --accent-emphasis: #1f6feb;
      --success-emphasis: #238636;
      --success-emphasis-hover: #2ea043;
      --success-fg: #3fb950;
      --attention-fg: #d29922;
      --attention-subtle: rgba(187, 128, 9, 0.12);
      --attention-border: rgba(210, 153, 34, 0.45);
      --done-underline: #f78166;
      --btn-bg: #21262d;
      --btn-hover-bg: #30363d;
      --btn-border: rgba(240, 246, 252, 0.1);
      --btn-hover-border: #8b949e;
      --topic-bg: rgba(56, 139, 253, 0.1);
      --topic-fg: #58a6ff;
      --topic-hover-bg: #1f6feb;
      --mono: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, "Liberation Mono", monospace;
      --sans: -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif;
    }}
    * {{ box-sizing: border-box; }}
    html, body {{
      margin: 0; padding: 0;
      background: var(--canvas-default);
      color: var(--fg-default);
      font-family: var(--sans);
      font-size: 14px;
      line-height: 1.5;
      -webkit-font-smoothing: antialiased;
    }}
    a {{ color: var(--accent-fg); text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    :focus-visible {{ outline: 2px solid var(--accent-fg); outline-offset: 2px; border-radius: 4px; }}
    .ico {{ width: 16px; height: 16px; fill: currentColor; flex-shrink: 0; display: inline-block; vertical-align: text-bottom; }}
    .ico-sm {{ width: 14px; height: 14px; }}

    /* GitHub Global Header */
    .gh-header {{ background: var(--canvas-inset); border-bottom: 1px solid var(--border-muted); }}
    .gh-header-inner {{
      max-width: 1280px; margin: 0 auto; padding: 12px 24px;
      display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
    }}
    .gh-crumb {{ display: flex; align-items: center; gap: 6px; min-width: 0; font-size: 14px; flex-wrap: wrap; }}
    .gh-logo {{ width: 28px; height: 28px; border-radius: 6px; border: 1px solid var(--border-default); flex-shrink: 0; }}
    .gh-crumb a {{ color: var(--fg-default); }}
    .gh-crumb .sep {{ color: var(--fg-subtle); }}
    .gh-crumb strong {{ color: var(--fg-default); font-weight: 600; }}
    .label-pill {{
      display: inline-flex; align-items: center;
      font-size: 12px; font-weight: 500; line-height: 18px;
      padding: 0 7px; border-radius: 999px;
      border: 1px solid var(--border-default); color: var(--fg-muted);
      white-space: nowrap;
    }}

    .gh-header-right {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
    .gh-quick-search {{
      position: relative; display: flex; align-items: center;
      background: var(--canvas-default); border: 1px solid var(--border-default); border-radius: 6px;
      padding: 0 8px 0 10px; height: 32px; width: 228px; transition: border-color 0.15s ease;
    }}
    .gh-quick-search:focus-within {{ border-color: var(--accent-fg); box-shadow: 0 0 0 2px rgba(31, 111, 235, 0.25); }}
    .gh-quick-search .ico {{ color: var(--fg-muted); margin-right: 8px; }}
    .gh-quick-search input {{
      border: 0; outline: 0; background: transparent; color: var(--fg-default);
      font-size: 13px; width: 100%; min-width: 0;
    }}
    .gh-quick-search input:focus-visible {{ outline: none; }}
    .gh-quick-search input::placeholder {{ color: var(--fg-muted); }}
    .kbd-slash {{
      font-family: var(--mono); font-size: 11px; color: var(--fg-muted);
      border: 1px solid var(--border-default); border-radius: 4px; padding: 0 5px; line-height: 17px; flex-shrink: 0;
    }}

    .seg-control {{
      display: inline-flex; border: 1px solid var(--border-default); border-radius: 6px; overflow: hidden; height: 32px; background: var(--btn-bg);
    }}
    .seg-control button {{
      border: 0; background: transparent; color: var(--fg-muted);
      padding: 0 10px; font-size: 12px; font-weight: 600; cursor: pointer; display: inline-flex; align-items: center; gap: 5px;
    }}
    .seg-control button + button {{ border-left: 1px solid var(--border-default); }}
    .seg-control button:hover {{ color: var(--fg-default); background: var(--btn-hover-bg); }}
    .seg-control button.active {{ background: var(--accent-emphasis); color: #ffffff; }}

    .gh-star-btn {{
      display: inline-flex; align-items: center; gap: 6px; height: 32px; padding: 0 11px;
      border-radius: 6px; border: 1px solid var(--border-default); background: var(--btn-bg);
      color: var(--fg-default); font-size: 12px; font-weight: 500; white-space: nowrap;
      transition: background 0.12s ease, border-color 0.12s ease;
    }}
    .gh-star-btn .ico {{ color: #e3b341; }}
    .gh-star-btn:hover {{ text-decoration: none; border-color: var(--btn-hover-border); background: var(--btn-hover-bg); }}

    /* Underline Nav */
    .gh-tabs {{ position: relative; background: var(--canvas-inset); border-bottom: 1px solid var(--border-default); }}
    .gh-tabs-inner {{
      max-width: 1280px; margin: 0 auto; padding: 0 24px;
      display: flex; align-items: center; gap: 6px; overflow-x: auto; -webkit-overflow-scrolling: touch;
      scrollbar-width: none;
    }}
    .gh-tabs-inner::-webkit-scrollbar {{ display: none; }}
    .gh-tab {{
      display: inline-flex; align-items: center; gap: 7px;
      padding: 10px 12px; font-size: 14px; font-weight: 400; color: var(--fg-default);
      border-bottom: 2px solid transparent; white-space: nowrap; cursor: pointer;
      background: transparent; border-top: 0; border-left: 0; border-right: 0; flex-shrink: 0;
      font-family: var(--sans);
    }}
    .gh-tab .ico {{ color: var(--fg-muted); }}
    .gh-tab:hover {{ text-decoration: none; background: rgba(177, 186, 196, 0.08); border-radius: 6px 6px 0 0; }}
    .gh-tab.active {{ font-weight: 600; border-bottom-color: var(--done-underline); }}
    .gh-tab.active .ico {{ color: var(--fg-default); }}
    .counter {{
      display: inline-block; padding: 0 6px; font-size: 12px; font-weight: 500; line-height: 18px;
      border-radius: 999px; background: rgba(110, 118, 129, 0.35); color: var(--fg-default);
    }}

    @media (max-width: 760px) {{
      .gh-tabs::after {{
        content: ""; position: absolute; top: 0; right: 0; bottom: 0; width: 32px;
        pointer-events: none;
        background: linear-gradient(90deg, transparent, var(--canvas-inset));
      }}
      .gh-tabs-inner {{ padding-right: 36px; }}
    }}

    /* Main 2-column Layout (1280px unified) */
    .gh-page {{
      max-width: 1280px; margin: 0 auto; padding: 24px 24px 56px;
      display: grid; grid-template-columns: minmax(0, 1fr) 296px; gap: 24px; align-items: start;
    }}
    .gh-main {{ min-width: 0; }}

    /* Pillars Tab View (inside .gh-main — rock-steady 1280px 2-col layout) */
    .pillars-view {{ display: none; }}
    .pillars-view.open {{ display: block; }}
    .pillars-head-box {{
      border: 1px solid var(--border-default); border-radius: 6px; background: var(--canvas-subtle);
      padding: 16px 20px; margin-bottom: 16px;
    }}
    .pillars-head-box h1 {{ margin: 0 0 4px; font-size: 20px; font-weight: 600; line-height: 1.3; letter-spacing: -0.015em; }}
    .pillars-head-box p {{ margin: 0; font-size: 13.5px; color: var(--fg-muted); }}
    .pillars-grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }}
    .pillar-card {{
      border: 1px solid var(--border-default); border-radius: 6px; background: var(--canvas-default);
      padding: 16px; display: flex; flex-direction: column; gap: 10px; min-width: 0;
      transition: border-color 0.12s ease;
    }}
    .pillar-card:hover {{ border-color: #8b949e; }}
    .pillar-card-head {{ display: flex; align-items: flex-start; justify-content: space-between; gap: 8px; }}
    .pillar-card-title {{ margin: 0; font-size: 15px; font-weight: 600; color: var(--fg-default); display: flex; align-items: center; gap: 8px; line-height: 1.35; }}
    .pillar-share {{ height: 6px; border-radius: 999px; background: var(--border-muted); overflow: hidden; }}
    .pillar-share > span {{ display: block; height: 100%; border-radius: 999px; }}
    .pillar-tagline {{ margin: 0; font-size: 12.5px; color: var(--fg-muted); line-height: 1.45; }}
    .pillar-top-list {{ list-style: none; margin: 0; padding: 8px 10px; background: var(--canvas-subtle); border: 1px solid var(--border-muted); border-radius: 6px; display: grid; gap: 5px; }}
    .pillar-top-list li {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; min-width: 0; font-size: 12px; }}
    .pillar-top-btn {{
      border: 0; background: transparent; padding: 0; margin: 0; cursor: pointer;
      font-family: var(--mono); font-size: 12px; color: var(--accent-fg); text-align: left;
      overflow: hidden; text-overflow: ellipsis; white-space: nowrap; min-width: 0; flex: 1;
    }}
    .pillar-top-btn:hover {{ text-decoration: underline; }}
    .pillar-top-stars {{ font-family: var(--mono); font-size: 11px; color: var(--fg-muted); flex-shrink: 0; }}
    .pillar-card-foot {{
      margin-top: auto; padding-top: 6px; display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap;
      font-size: 12px; color: var(--fg-muted);
    }}
    .pillar-comp {{ font-family: var(--mono); font-size: 11.5px; color: var(--fg-muted); }}
    .pillar-comp a {{ color: var(--accent-fg); }}

    /* About TechCraft View (UNIFIED 1280px flush with header/nav/footer) */
    .about-view {{
      display: none;
      max-width: 1280px; margin: 0 auto; padding: 24px 24px 56px;
    }}
    .about-view.open {{ display: block; }}
    .about-hero {{
      border: 1px solid var(--border-default); border-radius: 6px; background: var(--canvas-default); overflow: hidden; margin-bottom: 20px;
    }}
    .about-hero-body {{
      padding: 24px; display: flex; gap: 20px; align-items: flex-start; flex-wrap: wrap;
    }}
    .about-avatar {{
      width: 68px; height: 68px; border-radius: 10px; border: 1px solid var(--border-default); flex-shrink: 0;
    }}
    .about-hero-info {{ flex: 1 1 260px; min-width: 0; }}
    .about-hero-info h1 {{ margin: 0 0 6px; font-size: 22px; font-weight: 600; line-height: 1.3; }}
    .about-hero-info p {{ margin: 0 0 12px; color: var(--fg-muted); font-size: 14px; max-width: 780px; }}
    .about-hero-actions {{ display: flex; flex-wrap: wrap; gap: 8px; }}
    .about-section {{ margin-bottom: 24px; }}
    .about-section-h {{ margin: 0 0 12px; font-size: 16px; font-weight: 600; color: var(--fg-default); display: flex; align-items: center; gap: 8px; }}
    .about-2col {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }}
    .about-3col {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; }}
    .about-4col {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; }}
    .ab-card {{
      border: 1px solid var(--border-default); border-radius: 6px; background: var(--canvas-default);
      padding: 18px; display: flex; flex-direction: column; gap: 10px; min-width: 0;
    }}
    .ab-card h3 {{ margin: 0; font-size: 15px; font-weight: 600; color: var(--fg-default); display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
    .ab-card p {{ margin: 0; font-size: 13px; color: var(--fg-muted); line-height: 1.5; }}
    .ab-links {{ display: flex; flex-wrap: wrap; gap: 6px; margin-top: 2px; }}
    .ab-card-foot {{ margin-top: auto; padding-top: 6px; }}
    .ch-card {{
      border: 1px solid var(--border-default); border-radius: 6px; background: var(--canvas-default);
      padding: 14px 16px; display: flex; flex-direction: column; gap: 6px; min-width: 0; transition: border-color 0.12s ease;
    }}
    .ch-card:hover {{ border-color: #8b949e; text-decoration: none; }}
    .ch-head {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; }}
    .ch-name {{ font-size: 14px; font-weight: 600; color: var(--fg-default); display: inline-flex; align-items: center; gap: 6px; }}
    .ch-handle {{ font-family: var(--mono); font-size: 11.5px; color: var(--accent-fg); word-break: break-word; }}
    .ch-desc {{ margin: 0; font-size: 12.5px; color: var(--fg-muted); line-height: 1.45; }}

    /* Invalid Repo Notice Banner */
    .notice-banner {{
      display: none; align-items: center; justify-content: space-between; gap: 12px;
      margin-bottom: 14px; padding: 10px 14px; border-radius: 6px;
      background: var(--attention-subtle); border: 1px solid var(--attention-border);
      color: var(--fg-default); font-size: 13px;
    }}
    .notice-banner.open {{ display: flex; }}
    .notice-banner strong {{ font-family: var(--mono); font-size: 12.5px; color: #e3b341; }}
    .notice-close {{
      width: 26px; height: 26px; border-radius: 6px; border: 1px solid transparent;
      background: transparent; color: var(--fg-muted); font-size: 17px; line-height: 1; cursor: pointer; flex-shrink: 0;
    }}
    .notice-close:hover {{ background: var(--btn-hover-bg); color: var(--fg-default); }}

    @media (max-width: 960px) {{
      .gh-page {{ grid-template-columns: minmax(0, 1fr); padding: 14px 16px 40px; }}
      .about-view {{ padding: 14px 16px 40px; }}
      .gh-quick-search {{ display: none; }}
      .gh-header-inner, .gh-tabs-inner {{ padding-left: 16px; padding-right: 16px; }}
      .about-3col, .about-4col {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
    }}
    @media (max-width: 680px) {{
      .pillars-grid {{ grid-template-columns: 1fr; }}
    }}
    @media (max-width: 640px) {{
      .gh-header-inner {{ padding: 8px 14px; gap: 8px; }}
      .gh-header-right {{ width: 100%; justify-content: space-between; gap: 6px; }}
      .gh-star-btn {{ padding: 0 9px; font-size: 11.5px; height: 28px; }}
      .seg-control {{ height: 28px; }}
      .seg-control button {{ padding: 0 8px; font-size: 11.5px; }}
      .gh-crumb {{ font-size: 13px; gap: 5px; }}
      .gh-logo {{ width: 24px; height: 24px; }}
      .about-2col, .about-3col, .about-4col {{ grid-template-columns: 1fr; }}
      .intro-box {{ margin-bottom: 12px; }}
      .intro-head {{ padding: 7px 12px; }}
      .intro-body {{ padding: 12px 14px; }}
      .intro-body h1 {{ font-size: 17px; margin-bottom: 4px; }}
      .intro-body p {{ font-size: 12.5px; line-height: 1.4; }}
      .intro-bullets {{ gap: 5px; margin-top: 8px; }}
      .intro-bullets li {{ font-size: 11px; padding: 1px 7px; }}
      .repo-box-header {{ padding: 10px 12px; }}
      .chips {{ margin-top: 8px; gap: 5px; }}
      .spot-body {{ padding: 14px 16px; }}
      .spot-next-step {{ padding: 14px 16px; }}
      .spot-actions .btn {{ flex: 1 1 auto; }}
      .spot-next-btns .btn {{ width: 100%; justify-content: flex-start; text-align: left; white-space: normal; height: auto; padding: 8px 12px; }}
      .repo-start-inline {{ white-space: normal; word-break: break-word; }}
      .gh-footer {{ padding: 20px 16px 36px; }}
    }}

    /* Buttons (Primer) */
    .btn {{
      display: inline-flex; align-items: center; justify-content: center; gap: 6px;
      height: 32px; padding: 0 12px; border-radius: 6px;
      font-size: 13px; font-weight: 500; line-height: 20px;
      border: 1px solid var(--border-default); background: var(--btn-bg); color: var(--fg-default);
      cursor: pointer; white-space: nowrap; transition: background 0.12s ease, border-color 0.12s ease;
      max-width: 100%; font-family: var(--sans);
    }}
    .btn:hover {{ background: var(--btn-hover-bg); border-color: var(--btn-hover-border); text-decoration: none; }}
    .btn-sm {{ height: 28px; padding: 0 10px; font-size: 12px; }}
    .btn-primary {{
      background: var(--success-emphasis); border-color: var(--btn-border); color: #ffffff; font-weight: 600;
    }}
    .btn-primary:hover {{ background: var(--success-emphasis-hover); border-color: rgba(240, 246, 252, 0.18); color: #ffffff; }}
    .btn-insider {{
      background: rgba(56, 139, 253, 0.12); border-color: rgba(56, 139, 253, 0.5); color: #79c0ff; font-weight: 600;
    }}
    .btn-insider:hover {{ background: rgba(56, 139, 253, 0.22); border-color: #58a6ff; color: #a5d6ff; }}

    /* Spotlight Box */
    .spotlight {{
      display: none; margin-bottom: 18px;
      border: 1px solid var(--border-default); border-radius: 6px; background: var(--canvas-default); overflow: hidden;
    }}
    .spotlight.open {{ display: block; }}
    .spot-head {{
      background: var(--canvas-subtle); border-bottom: 1px solid var(--border-default);
      padding: 12px 16px; display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap;
    }}
    .spot-head-left {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; min-width: 0; }}
    .spot-repo-name {{ font-family: var(--mono); font-size: 14px; font-weight: 600; color: var(--fg-default); word-break: break-word; }}
    .spot-star-tag {{ display: inline-flex; align-items: center; gap: 4px; font-size: 12px; font-family: var(--mono); color: var(--fg-muted); }}
    .spot-star-tag .ico {{ color: #e3b341; }}
    .spot-close {{
      width: 28px; height: 28px; border-radius: 6px; border: 1px solid transparent;
      background: transparent; color: var(--fg-muted); font-size: 18px; line-height: 1; cursor: pointer; flex-shrink: 0;
    }}
    .spot-close:hover {{ background: var(--btn-hover-bg); border-color: var(--border-default); color: var(--fg-default); }}
    .spot-body {{ padding: 20px; }}
    .spot-title {{ margin: 0 0 14px; font-size: 19px; font-weight: 600; color: var(--fg-default); line-height: 1.35; letter-spacing: -0.01em; }}
    .spot-actions {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 18px; }}

    .md-alert {{
      border-left: 3px solid var(--border-default); padding: 8px 14px; margin-bottom: 12px; border-radius: 0 6px 6px 0;
      background: rgba(22, 27, 34, 0.55);
    }}
    .md-alert:last-of-type {{ margin-bottom: 0; }}
    .md-alert-title {{ display: flex; align-items: center; gap: 7px; font-size: 13px; font-weight: 600; margin-bottom: 4px; }}
    .md-alert p {{ margin: 0; font-size: 13.5px; color: var(--fg-default); word-break: break-word; }}
    .md-alert .mono-path {{ font-family: var(--mono); font-size: 12.5px; color: var(--fg-default); word-break: break-word; }}
    .md-alert-tip {{ border-left-color: var(--success-fg); }}
    .md-alert-tip .md-alert-title {{ color: var(--success-fg); }}
    .md-alert-note {{ border-left-color: #2f81f7; }}
    .md-alert-note .md-alert-title {{ color: #58a6ff; }}
    .md-alert-important {{ border-left-color: var(--attention-fg); }}
    .md-alert-important .md-alert-title {{ color: #e3b341; }}

    .spot-next-step {{
      background: var(--canvas-subtle); border-top: 1px solid var(--border-default);
      padding: 16px 20px;
    }}
    .spot-next-h {{ margin: 0 0 4px; font-size: 13.5px; font-weight: 600; color: var(--fg-default); }}
    .spot-next-d {{ margin: 0 0 12px; font-size: 12.5px; color: var(--fg-muted); line-height: 1.45; max-width: 760px; }}
    .spot-next-btns {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 10px; }}
    .spot-next-meta {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px; font-size: 12px; color: var(--fg-muted); }}
    .spot-next-meta a, .spot-next-meta button.inline-lnk {{
      background: transparent; border: 0; padding: 0; color: var(--accent-fg); font-size: 12px; cursor: pointer; font-family: var(--sans);
    }}
    .spot-next-meta button.inline-lnk:hover {{ text-decoration: underline; }}

    /* README Intro Strip */
    .intro-box {{
      border: 1px solid var(--border-default); border-radius: 6px; margin-bottom: 16px; background: var(--canvas-default); overflow: hidden;
    }}
    .intro-head {{
      background: var(--canvas-subtle); border-bottom: 1px solid var(--border-default);
      padding: 9px 16px; display: flex; align-items: center; justify-content: space-between; gap: 8px;
      font-size: 12px; font-weight: 600; color: var(--fg-default);
    }}
    .intro-head span.meta {{ font-weight: 400; color: var(--fg-muted); }}
    .intro-body {{ padding: 14px 16px; }}
    .intro-body h1 {{ margin: 0 0 6px; font-size: 20px; font-weight: 600; line-height: 1.3; letter-spacing: -0.015em; }}
    .intro-body p {{ margin: 0; font-size: 13.5px; color: var(--fg-muted); }}
    .intro-bullets {{ margin: 10px 0 0; padding: 0; list-style: none; display: flex; flex-wrap: wrap; gap: 8px; }}
    .intro-bullets li {{
      font-size: 12px; color: var(--fg-muted); background: var(--canvas-subtle); border: 1px solid var(--border-default);
      padding: 2px 9px; border-radius: 999px;
    }}

    /* Filter Toolbar + Repo Box */
    .repo-box-header {{
      background: var(--canvas-subtle); border: 1px solid var(--border-default); border-radius: 6px 6px 0 0;
      padding: 12px 16px;
    }}
    .toolbar-row {{ display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }}
    .toolbar-search {{
      flex: 1 1 200px; min-width: 0; height: 32px; padding: 0 10px;
      background: var(--canvas-default); border: 1px solid var(--border-default); border-radius: 6px;
      color: var(--fg-default); font-size: 13px; outline: none;
    }}
    .toolbar-search:focus {{ border-color: var(--accent-fg); box-shadow: 0 0 0 2px rgba(31, 111, 235, 0.25); }}
    .gh-select {{
      height: 32px; padding: 0 10px; border-radius: 6px; font-size: 12px; font-weight: 500;
      border: 1px solid var(--border-default); background: var(--btn-bg); color: var(--fg-default); outline: none; cursor: pointer;
    }}
    .gh-select:hover {{ border-color: var(--btn-hover-border); }}
    .toolbar-meta {{
      display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap;
      margin-top: 10px; padding-top: 10px; border-top: 1px solid var(--border-muted);
      font-size: 12px; color: var(--fg-muted);
    }}
    .chips {{ display: flex; gap: 6px; flex-wrap: wrap; margin-top: 10px; }}
    .chip {{
      display: inline-flex; align-items: center; gap: 5px;
      height: 24px; padding: 0 9px; border-radius: 999px; font-size: 11.5px; font-weight: 500;
      border: 1px solid var(--border-default); background: var(--canvas-default); color: var(--fg-muted); cursor: pointer;
      font-family: var(--sans);
    }}
    .chip:hover {{ border-color: var(--fg-muted); color: var(--fg-default); }}
    .chip.active {{ background: var(--topic-bg); border-color: rgba(88, 166, 255, 0.55); color: var(--accent-fg); font-weight: 600; }}
    .chip .pdot {{ width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }}
    .chip .cnt {{ font-family: var(--mono); opacity: 0.8; }}

    /* List View */
    .repo-list-wrap {{
      border: 1px solid var(--border-default); border-top: 0; border-radius: 0 0 6px 6px;
      background: var(--canvas-default); overflow: hidden;
    }}
    .repo-row {{
      padding: 16px 20px; border-bottom: 1px solid var(--border-muted);
      display: flex; justify-content: space-between; align-items: flex-start; gap: 16px;
      transition: background 0.1s ease;
    }}
    .repo-row:hover {{ background: rgba(22, 27, 34, 0.6); }}
    .repo-row-main {{ min-width: 0; flex: 1; }}
    .repo-row-title {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; margin-bottom: 4px; }}
    .repo-link-btn {{
      border: 0; background: transparent; padding: 0; margin: 0; cursor: pointer;
      display: inline-flex; align-items: center; gap: 6px;
      font-family: var(--mono); font-size: 15px; font-weight: 600; color: var(--accent-fg); text-align: left; word-break: break-word; max-width: 100%;
    }}
    .repo-link-btn:hover {{ text-decoration: underline; }}
    .repo-link-btn .ico {{ color: var(--fg-muted); }}
    .repo-desc {{ margin: 0 0 8px; font-size: 13.5px; color: var(--fg-muted); max-width: 720px; }}
    .repo-start-inline {{
      display: inline-block; margin-bottom: 8px; font-size: 12px; color: var(--fg-muted);
      background: var(--canvas-subtle); border: 1px solid var(--border-muted); border-radius: 6px; padding: 2px 8px;
      font-family: var(--mono); max-width: 100%; overflow: hidden; text-overflow: ellipsis;
    }}
    .repo-start-inline strong {{ font-family: var(--sans); color: var(--fg-default); font-weight: 500; }}
    .repo-meta-line {{ display: flex; align-items: center; gap: 12px; flex-wrap: wrap; font-size: 12px; color: var(--fg-muted); }}
    .repo-meta-item {{ display: inline-flex; align-items: center; gap: 5px; }}
    .pdot-lg {{ width: 10px; height: 10px; border-radius: 50%; display: inline-block; flex-shrink: 0; }}
    .repo-row-actions {{ display: flex; gap: 6px; flex-shrink: 0; padding-top: 2px; }}
    @media (max-width: 640px) {{
      .repo-row {{ flex-direction: column; padding: 14px 16px; }}
      .repo-row-actions {{ width: 100%; }}
      .repo-row-actions .btn {{ flex: 1; }}
    }}

    /* Cards View */
    .repo-cards-grid {{
      display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; padding: 16px;
    }}
    @media (max-width: 680px) {{ .repo-cards-grid {{ grid-template-columns: 1fr; }} }}
    .pin-card {{
      display: flex; flex-direction: column; gap: 8px; min-width: 0;
      border: 1px solid var(--border-default); border-radius: 6px; padding: 16px; background: var(--canvas-default);
    }}
    .pin-card:hover {{ border-color: #8b949e; }}
    .pin-card-head {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap; }}
    .pin-card .repo-link-btn {{ font-size: 14px; }}
    .pin-card .repo-desc {{ margin: 0; font-size: 12.5px; }}
    .pin-card-foot {{ margin-top: auto; display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap; padding-top: 6px; }}

    /* Pagination Bar */
    .load-more-bar {{
      padding: 14px 16px; background: var(--canvas-subtle); border-top: 1px solid var(--border-muted);
      display: flex; align-items: center; justify-content: center; gap: 10px; flex-wrap: wrap;
    }}

    .empty {{ padding: 48px 20px; text-align: center; color: var(--fg-muted); font-size: 14px; }}

    /* Right Sidebar */
    .gh-sidebar {{ display: flex; flex-direction: column; min-width: 0; }}
    .sb-section {{ padding: 16px 0; border-bottom: 1px solid var(--border-muted); }}
    .sb-section:first-child {{ padding-top: 0; }}
    .sb-section:last-child {{ border-bottom: 0; }}
    .sb-title {{ margin: 0 0 10px; font-size: 14px; font-weight: 600; color: var(--fg-default); display: flex; align-items: center; justify-content: space-between; }}
    .sb-desc {{ margin: 0 0 12px; font-size: 13.5px; color: var(--fg-default); line-height: 1.5; }}
    .sb-link-row {{ display: flex; align-items: center; gap: 8px; font-size: 13px; color: var(--fg-muted); margin-bottom: 7px; word-break: break-word; }}
    .sb-link-row a {{ color: var(--fg-muted); }}
    .sb-link-row a:hover {{ color: var(--accent-fg); }}
    .sb-link-row strong a {{ color: var(--fg-default); font-weight: 600; }}

    .topic-pills {{ display: flex; flex-wrap: wrap; gap: 5px; margin: 10px 0 12px; }}
    .topic-pill {{
      display: inline-flex; align-items: center; padding: 0 9px; height: 22px; border-radius: 999px;
      background: var(--topic-bg); color: var(--topic-fg); font-size: 11.5px; font-weight: 500;
      border: 0; cursor: pointer; text-decoration: none; font-family: var(--sans);
    }}
    .topic-pill:hover {{ background: var(--topic-hover-bg); color: #ffffff; text-decoration: none; }}

    /* GitHub Languages-style Pillar Bar */
    .lang-bar {{
      display: flex; height: 8px; border-radius: 999px; overflow: hidden; background: var(--border-muted); margin-bottom: 12px; gap: 2px;
    }}
    .lang-bar button {{ border: 0; padding: 0; height: 100%; cursor: pointer; transition: opacity 0.12s ease; }}
    .lang-bar button:hover {{ opacity: 0.78; }}
    .lang-legend {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 6px 10px; }}
    .lang-item {{
      border: 0; background: transparent; padding: 2px 0; cursor: pointer;
      display: flex; align-items: center; gap: 6px; font-size: 12px; color: var(--fg-default); text-align: left; min-width: 0;
      font-family: var(--sans);
    }}
    .lang-item:hover .lang-name {{ color: var(--accent-fg); }}
    .lang-name {{ white-space: nowrap; }}
    .lang-pct {{ color: var(--fg-muted); font-family: var(--mono); font-size: 11px; margin-left: auto; flex-shrink: 0; }}

    .sb-repo-list {{ list-style: none; padding: 0; margin: 0; display: grid; gap: 7px; }}
    .sb-repo-list a {{ display: flex; align-items: center; gap: 6px; font-family: var(--mono); font-size: 12px; color: var(--accent-fg); word-break: break-word; }}
    .sb-repo-list .ico {{ color: var(--fg-muted); }}

    .gh-footer {{
      max-width: 1280px; margin: 0 auto; padding: 24px 24px 40px; border-top: 1px solid var(--border-muted);
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px;
      font-size: 12px; color: var(--fg-muted);
    }}
    .gh-footer-left {{ display: flex; align-items: center; gap: 10px; }}
    .gh-footer-left img {{ width: 20px; height: 20px; border-radius: 4px; opacity: 0.85; }}
    .gh-footer-links {{ display: flex; flex-wrap: wrap; gap: 14px; }}
    .gh-footer-links a {{ color: var(--fg-muted); }}
    .gh-footer-links a:hover {{ color: var(--accent-fg); }}

    .toast {{
      position: fixed; bottom: 20px; left: 50%; transform: translateX(-50%);
      background: var(--canvas-subtle); color: var(--success-fg); border: 1px solid rgba(63, 185, 80, 0.45);
      padding: 8px 16px; border-radius: 6px; font-size: 13px; font-weight: 500;
      box-shadow: 0 8px 24px rgba(1, 4, 9, 0.7);
      opacity: 0; pointer-events: none; transition: opacity 0.18s ease; z-index: 60;
    }}
    .toast.show {{ opacity: 1; }}
  </style>
</head>
<body>
  <header class="gh-header">
    <div class="gh-header-inner">
      <div class="gh-crumb">
        <a href="{hub_url}" id="brand-home" title="TechCraft Engineering Hub" style="display:inline-flex;align-items:center;gap:8px;">
          <img class="gh-logo" src="./assets/techcraft-logo.png" alt="TechCraft" />
          <span>techcraft-official</span>
        </a>
        <span class="sep">/</span>
        <a href="./" id="crumb-repo"><strong>awesome-engineering</strong></a>
        <span class="label-pill">Public</span>
      </div>
      <div class="gh-header-right">
        <div class="gh-quick-search" title="Press / to search">
          <svg class="ico ico-sm" viewBox="0 0 16 16"><path d="M10.68 11.74a6 6 0 0 1-7.922-8.982 6 6 0 0 1 8.982 7.922l3.04 3.04a.749.749 0 0 1-.326 1.275.749.749 0 0 1-.734-.215ZM11.5 7a4.499 4.499 0 1 0-8.997 0A4.499 4.499 0 0 0 11.5 7Z"></path></svg>
          <input id="top-search" type="search" placeholder="Type / to search" autocomplete="off" aria-label="Quick search" />
          <span class="kbd-slash">/</span>
        </div>
        <div class="seg-control" role="group" aria-label="Language switch">
          <button type="button" id="btn-en" class="active">EN</button>
          <button type="button" id="btn-vi">VI</button>
        </div>
        <a class="gh-star-btn" href="{GH_REPO_URL}" target="_blank" rel="noopener noreferrer" id="btn-star">
          <svg class="ico ico-sm" viewBox="0 0 16 16"><path d="M8 .25a.75.75 0 0 1 .673.418l1.882 3.815 4.21.612a.75.75 0 0 1 .416 1.279l-3.046 2.97.719 4.192a.751.751 0 0 1-1.088.791L8 12.347l-3.766 1.98a.75.75 0 0 1-1.088-.79l.72-4.194L.818 6.374a.75.75 0 0 1 .416-1.28l4.21-.611L7.327.668A.75.75 0 0 1 8 .25Z"></path></svg>
          <span id="star-label">Star on GitHub ↗</span>
        </a>
      </div>
    </div>
  </header>

  <nav class="gh-tabs" aria-label="Repository navigation">
    <div class="gh-tabs-inner" role="tablist">
      <button type="button" class="gh-tab active" id="tab-dir" role="tab" aria-selected="true" aria-controls="directory-view">
        <svg class="ico" viewBox="0 0 16 16"><path d="M2 2.5A2.5 2.5 0 0 1 4.5 0h8.75a.75.75 0 0 1 .75.75v12.5a.75.75 0 0 1-.75.75h-2.5a.75.75 0 0 1 0-1.5h1.75v-2h-8a1 1 0 0 0-.714 1.7.75.75 0 1 1-1.072 1.05A2.495 2.495 0 0 1 2 11.5Zm10.5-1h-8a1 1 0 0 0-1 1v6.708A2.486 2.486 0 0 1 4.5 9h8ZM5 12.25a.25.25 0 0 1 .25-.25h3.5a.25.25 0 0 1 .25.25v3.25a.25.25 0 0 1-.4.2l-1.45-1.087a.249.249 0 0 0-.3 0L5.4 15.7a.25.25 0 0 1-.4-.2Z"></path></svg>
        <span id="tab-dir-lbl">Directory</span>
        <span class="counter">{total}</span>
      </button>
      <button type="button" class="gh-tab" id="tab-pillars" role="tab" aria-selected="false" aria-controls="pillars-view">
        <svg class="ico" viewBox="0 0 16 16"><path d="M1 2.5A1.5 1.5 0 0 1 2.5 1h3A1.5 1.5 0 0 1 7 2.5v3A1.5 1.5 0 0 1 5.5 7h-3A1.5 1.5 0 0 1 1 5.5Zm8 0A1.5 1.5 0 0 1 10.5 1h3A1.5 1.5 0 0 1 15 2.5v3A1.5 1.5 0 0 1 13.5 7h-3A1.5 1.5 0 0 1 9 5.5Zm-8 8A1.5 1.5 0 0 1 2.5 9h3A1.5 1.5 0 0 1 7 10.5v3A1.5 1.5 0 0 1 5.5 15h-3A1.5 1.5 0 0 1 1 13.5Zm8 0A1.5 1.5 0 0 1 10.5 9h3a1.5 1.5 0 0 1 1.5 1.5v3a1.5 1.5 0 0 1-1.5 1.5h-3A1.5 1.5 0 0 1 9 13.5Z"></path></svg>
        <span id="tab-pil-lbl">Pillars</span>
        <span class="counter">{cat_count}</span>
      </button>
      <button type="button" class="gh-tab" id="tab-about" role="tab" aria-selected="false" aria-controls="about-view">
        <svg class="ico" viewBox="0 0 16 16"><path d="M1.75 16A1.75 1.75 0 0 1 0 14.25V1.75C0 .784.784 0 1.75 0h8.5C11.216 0 12 .784 12 1.75v12.5c0 .085-.006.168-.018.25h2.268a.25.25 0 0 0 .25-.25V8.285a.25.25 0 0 0-.111-.208l-1.055-.703a.749.749 0 1 1 .832-1.248l1.055.703c.487.325.779.871.779 1.456v5.965A1.75 1.75 0 0 1 14.25 16h-3.5a.766.766 0 0 1-.197-.026c-.099.017-.2.026-.303.026h-3a.75.75 0 0 1-.75-.75V14h-1v1.25a.75.75 0 0 1-.75.75Zm-.25-1.75c0 .138.112.25.25.25H4v-1.25a.75.75 0 0 1 .75-.75h2.5a.75.75 0 0 1 .75.75v1.25h2.25a.25.25 0 0 0 .25-.25V1.75a.25.25 0 0 0-.25-.25h-8.5a.25.25 0 0 0-.25.25Z"></path></svg>
        <span id="tab-about-lbl">About TechCraft</span>
      </button>
      <a class="gh-tab" href="{GH_ORG_URL}" target="_blank" rel="noopener noreferrer">
        <svg class="ico" viewBox="0 0 16 16"><path d="M8 0c4.42 0 8 3.58 8 8a8.013 8.013 0 0 1-5.45 7.59c-.4.08-.55-.17-.55-.38 0-.27.01-1.13.01-2.2 0-.75-.25-1.23-.54-1.48 1.78-.2 3.65-.88 3.65-3.95 0-.88-.31-1.59-.82-2.15.08-.2.36-1.02-.08-2.12 0 0-.67-.22-2.2.82-.64-.18-1.32-.27-2-.27-.68 0-1.36.09-2 .27-1.53-1.03-2.2-.82-2.2-.82-.44 1.1-.16 1.92-.08 2.12-.51.56-.82 1.28-.82 2.15 0 3.06 1.86 3.75 3.64 3.95-.23.2-.44.55-.51 1.07-.46.21-1.61.55-2.33-.66-.15-.24-.6-.83-1.23-.82-.67.01-.27.38.01.53.34.19.73.9.82 1.13.16.45.68 1.31 2.69.94 0 .67.01 1.3.01 1.49 0 .21-.15.45-.55.38A7.995 7.995 0 0 1 0 8c0-4.42 3.58-8 8-8Z"></path></svg>
        <span id="tab-org-lbl">GitHub Org ↗</span>
      </a>
      <a class="gh-tab" href="{DI_URLS['HOME'][1]}" target="_blank" rel="noopener noreferrer">
        <svg class="ico" viewBox="0 0 16 16"><path d="M0 1.75A.75.75 0 0 1 .75 1h4.253c1.227 0 2.317.59 3 1.501A3.743 3.743 0 0 1 11.006 1h4.245a.75.75 0 0 1 .75.75v10.5a.75.75 0 0 1-.75.75h-4.507a2.25 2.25 0 0 0-1.591.659l-.622.621a.75.75 0 0 1-1.06 0l-.622-.621A2.25 2.25 0 0 0 5.258 13H.75a.75.75 0 0 1-.75-.75Z"></path></svg>
        <span id="tab-di-lbl">Dev Insider ↗</span>
      </a>
    </div>
  </nav>

  <!-- DIRECTORY + PILLARS VIEW (Unified 1280px 2-col layout) -->
  <main id="directory-view" class="gh-page">
    <div class="gh-main">
      <div id="invalid-repo-banner" class="notice-banner" role="alert">
        <span id="invalid-repo-text"></span>
        <button type="button" class="notice-close" id="invalid-repo-close" aria-label="Dismiss">×</button>
      </div>

      <section id="spotlight" class="spotlight" aria-live="polite"></section>

      <section id="intro-box" class="intro-box">
        <div class="intro-head">
          <span>
            <svg class="ico ico-sm" viewBox="0 0 16 16" style="margin-right:5px;color:var(--fg-muted);"><path d="M0 1.75A.75.75 0 0 1 .75 1h4.253c1.227 0 2.317.59 3 1.501A3.743 3.743 0 0 1 11.006 1h4.245a.75.75 0 0 1 .75.75v10.5a.75.75 0 0 1-.75.75h-4.507a2.25 2.25 0 0 0-1.591.659l-.622.621a.75.75 0 0 1-1.06 0l-.622-.621A2.25 2.25 0 0 0 5.258 13H.75a.75.75 0 0 1-.75-.75Z"></path></svg>
            README.md
          </span>
          <span class="meta" id="p4">Updated {payload["updated_at"]}</span>
        </div>
        <div class="intro-body">
          <h1 id="hero-title">{total} High-Signal Repos for Production Engineers</h1>
          <p id="hero-desc">Stop bookmarking giant repositories without knowing where to start. Every entry pairs a concrete <strong>Start Here</strong> path with TechCraft&apos;s production lens and a real-world thought experiment.</p>
          <ul class="intro-bullets">
            <li id="p1">Curated, not dumped</li>
            <li id="p2">Exact &ldquo;Start Here&rdquo; path</li>
            <li id="p3">Production trade-offs &gt; hype</li>
          </ul>
        </div>
      </section>

      <section id="directory-section">
        <div class="repo-box-header">
          <div class="toolbar-row">
            <input id="search" class="toolbar-search" type="search" placeholder="Find a repository, Postgres, caching, K8s, RAG..." autocomplete="off" aria-label="Search repositories" />
            <select id="level-filter" class="gh-select" aria-label="Filter by level">
              <option value="all">Level: All</option>
              <option value="Foundation">Foundation</option>
              <option value="Mid -> Senior">Mid → Senior</option>
              <option value="Production / Deep Dive">Production / Deep Dive</option>
            </select>
            <select id="sort-by" class="gh-select" aria-label="Sort repositories">
              <option value="curated">Sort: Curated</option>
              <option value="stars">Sort: Most stars</option>
              <option value="alpha">Sort: Name A–Z</option>
            </select>
            <div class="seg-control" role="group" aria-label="View mode">
              <button type="button" id="view-list" class="active" title="List view">List</button>
              <button type="button" id="view-cards" title="Pinned cards view">Cards</button>
            </div>
          </div>
          <div id="chips" class="chips"></div>
          <div class="toolbar-meta">
            <span id="result-count"></span>
            <a href="{GH_REPO_URL}/blob/main/CONTRIBUTING.md" target="_blank" rel="noopener noreferrer" id="propose-link">Propose a repo →</a>
          </div>
        </div>
        <div id="repo-container" class="repo-list-wrap"></div>
      </section>

      <!-- PILLARS TAB VIEW (?tab=pillars) -->
      <section id="pillars-view" class="pillars-view" role="tabpanel" aria-labelledby="tab-pillars" aria-live="polite"></section>
    </div>

    <aside class="gh-sidebar" aria-label="Repository sidebar">
      <div class="sb-section">
        <h2 class="sb-title" id="sb-about-h">About</h2>
        <p class="sb-desc" id="sb-about-d">A production-first curated directory of {total} high-signal GitHub repositories for Backend, System Design, Database Internals, SRE, DevOps &amp; AI Engineers.</p>
        <div class="sb-link-row">
          <svg class="ico ico-sm" viewBox="0 0 16 16"><path d="m7.775 3.275 1.25-1.25a3.5 3.5 0 1 1 4.95 4.95l-2.5 2.5a3.5 3.5 0 0 1-4.95 0 .751.751 0 0 1 .018-1.042.751.751 0 0 1 1.042-.018 1.998 1.998 0 0 0 2.83 0l2.5-2.5a2.002 2.002 0 0 0-2.83-2.83l-1.25 1.25a.751.751 0 0 1-1.042-.018.751.751 0 0 1-.018-1.042Zm-4.69 9.64a1.998 1.998 0 0 0 2.83 0l1.25-1.25a.751.751 0 0 1 1.042.018.751.751 0 0 1 .018 1.042l-1.25 1.25a3.5 3.5 0 1 1-4.95-4.95l2.5-2.5a3.5 3.5 0 0 1 4.95 0 .751.751 0 0 1-.018 1.042.751.751 0 0 1-1.042.018 1.998 1.998 0 0 0-2.83 0l-2.5 2.5a1.998 1.998 0 0 0 0 2.83Z"></path></svg>
          <strong><a href="{GH_REPO_URL}" target="_blank" rel="noopener noreferrer">github.com/techcraft-official/awesome-engineering</a></strong>
        </div>
        <div class="topic-pills" id="sb-topics">
          <button type="button" class="topic-pill" data-q="system design">system-design</button>
          <button type="button" class="topic-pill" data-q="postgres">postgresql</button>
          <button type="button" class="topic-pill" data-q="kubernetes">kubernetes</button>
          <button type="button" class="topic-pill" data-q="sre">sre</button>
          <button type="button" class="topic-pill" data-q="redis">redis</button>
          <button type="button" class="topic-pill" data-q="rag">rag</button>
          <button type="button" class="topic-pill" data-q="security">security</button>
        </div>
        <div class="sb-link-row">
          <svg class="ico ico-sm" viewBox="0 0 16 16"><path d="M0 1.75A.75.75 0 0 1 .75 1h4.253c1.227 0 2.317.59 3 1.501A3.743 3.743 0 0 1 11.006 1h4.245a.75.75 0 0 1 .75.75v10.5a.75.75 0 0 1-.75.75h-4.507a2.25 2.25 0 0 0-1.591.659l-.622.621a.75.75 0 0 1-1.06 0l-.622-.621A2.25 2.25 0 0 0 5.258 13H.75a.75.75 0 0 1-.75-.75Z"></path></svg>
          <a href="{GH_REPO_URL}#readme" target="_blank" rel="noopener noreferrer" id="sb-readme-lnk">Readme</a>
        </div>
        <div class="sb-link-row">
          <svg class="ico ico-sm" viewBox="0 0 16 16"><path d="M8.75.75V2h.985c.304 0 .603.08.867.231l1.29.736c.038.022.08.033.124.033h2.234a.75.75 0 0 1 0 1.5h-.427l2.111 4.692a.75.75 0 0 1-.154.838l-.53-.53.53.53-.001.002-.002.002-.006.006-.016.015-.045.04a3.514 3.514 0 0 1-.686.45A4.492 4.492 0 0 1 13 11c-.88 0-1.556-.22-2.023-.454a3.515 3.515 0 0 1-.686-.45l-.045-.04-.016-.015-.006-.006-.004-.004v-.001a.75.75 0 0 1-.154-.838L12.178 4.5h-.162c-.305 0-.604-.079-.868-.231l-1.29-.736a.245.245 0 0 0-.124-.033H8.75V13h2.5a.75.75 0 0 1 0 1.5h-6.5a.75.75 0 0 1 0-1.5h2.5V3.5h-.984a.245.245 0 0 0-.124.033l-1.289.737c-.265.15-.564.23-.869.23h-.162l2.112 4.692a.75.75 0 0 1-.154.838l-.53-.53.53.53-.001.002-.002.002-.006.006-.016.015-.045.04a3.517 3.517 0 0 1-.686.45A4.492 4.492 0 0 1 3 11c-.88 0-1.556-.22-2.023-.454a3.512 3.512 0 0 1-.686-.45l-.045-.04-.016-.015-.006-.006-.004-.004v-.001a.75.75 0 0 1-.154-.838L2.178 4.5H1.75a.75.75 0 0 1 0-1.5h2.234a.249.249 0 0 0 .125-.033l1.288-.737c.265-.15.564-.23.869-.23h.984V.75a.75.75 0 0 1 1.5 0Zm2.945 8.477c.285.135.718.273 1.305.273s1.02-.138 1.305-.273L13 6.327Zm-10 0c.285.135.718.273 1.305.273s1.02-.138 1.305-.273L3 6.327Z"></path></svg>
          <a href="{GH_REPO_URL}/blob/main/LICENSE" target="_blank" rel="noopener noreferrer" id="sb-license-lnk">MIT license</a>
        </div>
        <div class="sb-link-row">
          <svg class="ico ico-sm" viewBox="0 0 16 16"><path d="M8 .25a.75.75 0 0 1 .673.418l1.882 3.815 4.21.612a.75.75 0 0 1 .416 1.279l-3.046 2.97.719 4.192a.751.751 0 0 1-1.088.791L8 12.347l-3.766 1.98a.75.75 0 0 1-1.088-.79l.72-4.194L.818 6.374a.75.75 0 0 1 .416-1.28l4.21-.611L7.327.668A.75.75 0 0 1 8 .25Z"></path></svg>
          <span id="sb-count-txt">{total} curated repositories</span>
        </div>
        <div class="sb-link-row">
          <svg class="ico ico-sm" viewBox="0 0 16 16"><path d="M5.5 3.5a2 2 0 1 0 0 4 2 2 0 0 0 0-4ZM2 5.5a3.5 3.5 0 1 1 5.898 2.549 5.508 5.508 0 0 1 3.034 4.084.75.75 0 1 1-1.482.235 4 4 0 0 0-7.9 0 .75.75 0 0 1-1.482-.236A5.507 5.507 0 0 1 3.102 8.05 3.493 3.493 0 0 1 2 5.5ZM11 4a.75.75 0 1 0 0 1.5 1.5 1.5 0 0 1 .666 2.844.75.75 0 0 0-.416.672v.352a.75.75 0 0 0 .574.73c1.2.289 2.162 1.2 2.522 2.372a.75.75 0 1 0 1.434-.44 5.01 5.01 0 0 0-2.56-3.012A3 3 0 0 0 11 4Z"></path></svg>
          <a href="{GH_REPO_URL}/blob/main/CONTRIBUTING.md" target="_blank" rel="noopener noreferrer" id="sb-contrib-lnk">Contributing guidelines</a>
        </div>
      </div>

      <div class="sb-section">
        <h2 class="sb-title" id="sb-pillars-h">Pillars</h2>
        <div id="lang-bar" class="lang-bar" aria-label="Pillar distribution"></div>
        <div id="lang-legend" class="lang-legend"></div>
      </div>

      <div class="sb-section">
        <h2 class="sb-title" id="sb-repos-h">TechCraft Core Repos</h2>
        <ul class="sb-repo-list" id="sb-core-repos"></ul>
      </div>

      <div class="sb-section">
        <h2 class="sb-title" id="sb-eco-h">Deep-Dive Ecosystem</h2>
        <div id="sb-eco-links"></div>
        <div style="margin-top:8px;">
          <button type="button" class="btn btn-sm" id="sb-open-about" style="width:100%;">Explore About TechCraft →</button>
        </div>
      </div>
    </aside>
  </main>

  <!-- ABOUT TECHCRAFT VIEW (?tab=about, unified 1280px) -->
  <section id="about-view" class="about-view" role="tabpanel" aria-labelledby="tab-about" aria-live="polite"></section>

  <footer class="gh-footer">
    <div class="gh-footer-left">
      <img src="./assets/techcraft-logo.png" alt="TechCraft" />
      <span>© 2026 TechCraft · Engineering Education Platform · Truth &gt; Virality</span>
    </div>
    <div class="gh-footer-links">
      <a href="{hub_url}">TechCraft Hub</a>
      <a href="./?tab=about" id="ft-about-lnk">About TechCraft</a>
      <a href="{GH_REPO_URL}" target="_blank" rel="noopener noreferrer" id="ft-src-lnk">Source</a>
      <a href="{GH_REPO_URL}/blob/main/CONTRIBUTING.md" target="_blank" rel="noopener noreferrer" id="ft-contrib-lnk">Contributing</a>
      <a href="{GH_REPO_URL}/blob/main/LICENSE" target="_blank" rel="noopener noreferrer" id="ft-license-lnk">MIT License</a>
      <a href="https://www.youtube.com/@TechCraftOfficial?source=github" target="_blank" rel="noopener noreferrer">YouTube</a>
      <a href="https://www.facebook.com/techcraft.official?source=github" target="_blank" rel="noopener noreferrer">Facebook</a>
      <a href="{DI_URLS['HOME'][1]}" target="_blank" rel="noopener noreferrer">Dev Insider</a>
    </div>
  </footer>

  <div id="toast" class="toast" role="status">Copied link!</div>

  <script id="repos-data" type="application/json">{safe_json}</script>
  <script>
    (function () {{
      const payload = JSON.parse(document.getElementById("repos-data").textContent);
      const repos = payload.repos || [];
      const cats = payload.categories || [];
      const catIds = new Set(cats.map(c => c.id));
      const bySlug = new Map(repos.map(r => [r.slug, r]));
      const HUB_URL = "{hub_url}";

      const CAT_COLORS = {{
        "system-design": "#3178c6",
        "database-caching": "#336791",
        "backend-api-security": "#3fb950",
        "reliability-sre-testing": "#f78166",
        "devops-cloud-linux": "#e3b341",
        "clean-code-internals": "#a371f7",
        "cs-roadmap-career": "#58a6ff",
        "ai-engineering": "#ec6cb9",
      }};

      const CAT_SHORT = {{
        en: {{
          "system-design": "System Design",
          "database-caching": "Databases",
          "backend-api-security": "Backend & API",
          "reliability-sre-testing": "SRE & Testing",
          "devops-cloud-linux": "DevOps & Linux",
          "clean-code-internals": "Clean Code",
          "cs-roadmap-career": "CS & Career",
          "ai-engineering": "AI & LLMs",
        }},
        vi: {{
          "system-design": "System Design",
          "database-caching": "Database",
          "backend-api-security": "Backend & API",
          "reliability-sre-testing": "SRE & Testing",
          "devops-cloud-linux": "DevOps & Linux",
          "clean-code-internals": "Clean Code",
          "cs-roadmap-career": "CS & Lộ trình",
          "ai-engineering": "AI & LLMs",
        }},
      }};

      const CAT_TAGLINES_VI = {{
        "system-design": "Đánh đổi thiết kế, case study mở rộng hệ thống, ranh giới module và đồng thuận phân tán từ nguyên lý gốc.",
        "database-caching": "Storage engine, B+Tree, MVCC, vận hành Redis, migration không downtime và chẩn đoán execution plan.",
        "backend-api-security": "Hợp đồng API, bảo mật OWASP, bản chất networking, graceful shutdown và kiến trúc backend thực chiến.",
        "reliability-sre-testing": "Post-mortem thực tế, SLO, tracing với OpenTelemetry, playbook trực sự cố và kiểm thử giá trị cao.",
        "devops-cloud-linux": "Bảo mật container, bản chất Kubernetes, Terraform an toàn, nhân Linux và làm chủ công cụ CLI.",
        "clean-code-internals": "Kỷ luật code review, design pattern thực dụng, runtime ngôn ngữ và kỹ nghệ frontend/systems.",
        "cs-roadmap-career": "Khoa học máy tính cốt lõi, bài lab tự xây từ đầu, paper kinh điển, lộ trình học và tư duy leadership.",
        "ai-engineering": "Prompt có cấu trúc, đánh giá RAG, công cụ MCP, bản chất transformer và workflow lập trình spec-driven với AI.",
      }};

      const TC_BY_KEY = {{
        "roadmap": ["backend-engineering-roadmap", "{GH_ORG_URL}/backend-engineering-roadmap"],
        "database": ["database-internals", "{GH_ORG_URL}/database-internals"],
        "sysdesign": ["system-design-visualized", "{GH_ORG_URL}/system-design-visualized"],
        "incidents": ["production-incident-handbook", "{GH_ORG_URL}/production-incident-handbook"],
        "distributed": ["distributed-systems-patterns", "{GH_ORG_URL}/distributed-systems-patterns"],
        "cheatsheets": ["engineering-cheatsheets", "{GH_ORG_URL}/engineering-cheatsheets"],
      }};

      const DI_LABELS = {{
        "https://www.patreon.com/cw/techcraft_official?source=github": {{
          en: "TechCraft Dev Insider (Free P01–P05 previews)",
          vi: "TechCraft Dev Insider (Mở đọc thử P01–P05)",
        }},
        "https://www.patreon.com/collection/2114789?view=expanded&source=github": {{
          en: "Dev Insider: Backend Internals (Free P01–P05)",
          vi: "Dev Insider: Backend Internals (Miễn phí P01–P05)",
        }},
        "https://www.patreon.com/collection/2115129?view=expanded&source=github": {{
          en: "Dev Insider: Database Internals (Free P01–P05)",
          vi: "Dev Insider: Database Internals (Miễn phí P01–P05)",
        }},
        "https://www.patreon.com/collection/2555584?view=expanded&source=github": {{
          en: "Dev Insider: Database Optimization (Free P01–P05)",
          vi: "Dev Insider: Tối ưu Database (Miễn phí P01–P05)",
        }},
        "https://www.patreon.com/collection/2489303?view=expanded&source=github": {{
          en: "Dev Insider: Production Database Design (P1–P35)",
          vi: "Dev Insider: Production Database Design (P1–P35)",
        }},
        "https://www.patreon.com/collection/2451327?view=expanded&source=github": {{
          en: "Dev Insider: Data Architecture (P1–P20)",
          vi: "Dev Insider: Data Architecture (P1–P20)",
        }},
        "https://www.patreon.com/collection/2388709?view=expanded&source=github": {{
          en: "Dev Insider: Event Sourcing & CQRS (P1–P30)",
          vi: "Dev Insider: Event Sourcing & CQRS (P1–P30)",
        }},
      }};

      const UD_LABELS = {{
        "https://www.udemy.com/course/backend-engineering-hieu-sau-server-api-chuan-production/?couponCode=TECHCRAFT_BE_DEC13": {{
          en: "Udemy Course: Backend Engineering (VI)",
          vi: "Khóa Udemy: Backend Engineering chuẩn Production",
        }},
        "https://dub.sh/database-udemy": {{
          en: "Udemy Course: Database Internals (VI · Free P01–P02)",
          vi: "Khóa Udemy: Database Internals (Xem trước P01–P02)",
        }},
        "https://dub.sh/db-design-udemy": {{
          en: "Udemy Course: Production DB Design (VI · Free P01–P02)",
          vi: "Khóa Udemy: Production Database Design (Xem trước P01–P02)",
        }},
      }};

      const CORE_REPOS = [
        {{ name: "backend-engineering-roadmap", url: "{GH_ORG_URL}/backend-engineering-roadmap", color: "#3fb950",
           en: "5-stage Backend & Internals learning roadmap grounded in real production behavior.",
           vi: "Lộ trình 5 giai đoạn Backend & Internals từ nền tảng tới vận hành Production." }},
        {{ name: "database-internals", url: "{GH_ORG_URL}/database-internals", color: "#336791",
           en: "6 core modules: Storage Pages/B+Tree, MVCC, WAL, Isolation Levels, EXPLAIN & Zero-Downtime Migrations.",
           vi: "6 chuyên đề lõi: Storage/B+Tree, MVCC, WAL, Isolation Levels, EXPLAIN & Migration không downtime." }},
        {{ name: "system-design-visualized", url: "{GH_ORG_URL}/system-design-visualized", color: "#3178c6",
           en: "8 Mermaid architecture diagrams paired with trade-off tables and production pitfalls.",
           vi: "8 sơ đồ kiến trúc Mermaid kèm bảng đánh đổi (trade-off) và cạm bẫy Production." }},
        {{ name: "production-incident-handbook", url: "{GH_ORG_URL}/production-incident-handbook", color: "#f78166",
           en: "8 on-call incident playbooks and a 1-page blameless post-mortem template.",
           vi: "8 playbook chẩn đoán sự cố Production & mẫu Blameless Post-mortem 1 trang." }},
        {{ name: "distributed-systems-patterns", url: "{GH_ORG_URL}/distributed-systems-patterns", color: "#a371f7",
           en: "6 production resilience patterns: Idempotency, Outbox/CDC, Retry Jitter, Circuit Breaker, Saga & Fencing Tokens.",
           vi: "6 pattern chịu lỗi hệ thống phân tán: Idempotency, Outbox/CDC, Retry Jitter, Circuit Breaker, Saga & Fencing." }},
        {{ name: "engineering-cheatsheets", url: "{GH_ORG_URL}/engineering-cheatsheets", color: "#e3b341",
           en: "6 read-only checklists covering PostgreSQL diagnostics, HTTP timeouts, Redis, K8s shutdown, PR review & SQL.",
           vi: "6 cheat sheet tra cứu nhanh: PostgreSQL, HTTP/Timeouts, Redis, K8s Shutdown, Code Review & SQL." }},
      ];

      const CHANNELS = [
        {{ name: "GitHub", handle: "techcraft-official", url: "{GH_ORG_URL}", color: "#e6edf3",
           en: "Open-source roadmaps, Mermaid diagrams, incident playbooks & this curated directory.",
           vi: "Kho mã nguồn mở: lộ trình học, sơ đồ kiến trúc, playbook sự cố & danh bạ 101 repo." }},
        {{ name: "Patreon · Dev Insider", handle: "techcraft_official", url: "{DI_URLS['HOME'][1]}", color: "#f78166",
           en: "20–41 part deep-dive series with diagrams, audio/video & worked production labs (free P01–P05 previews).",
           vi: "Chuỗi bài chuyên sâu 20–41 phần kèm sơ đồ, Audio/Video & bài thực hành Production (mở đọc thử P01–P05)." }},
        {{ name: "YouTube", handle: "@TechCraftOfficial", url: "https://www.youtube.com/@TechCraftOfficial?source=github", color: "#ff4e45",
           en: "Long-form visual explanations and concise Shorts on backend, databases & system design.",
           vi: "Video giải thích trực quan chuyên sâu & Shorts ngắn về Backend, Database và System Design." }},
        {{ name: "Facebook Page", handle: "techcraft.official", url: "https://www.facebook.com/techcraft.official?source=github", color: "#58a6ff",
           en: "Production case studies, mental models, GitHub spotlights & approachable dev discussions.",
           vi: "Case study Production, tư duy hệ thống, chia sẻ repo GitHub & nội dung dễ tiếp cận mọi level." }},
        {{ name: "TikTok", handle: "@techcraft.official", url: "https://www.tiktok.com/@techcraft.official", color: "#ec6cb9",
           en: "60-second engineering breakdowns, real bug stories & crisp backend trade-offs.",
           vi: "Video 60 giây cô đọng về bản chất backend, lỗi Production thực tế và trade-off thiết kế." }},
        {{ name: "Instagram", handle: "@techcraft7.official", url: "https://www.instagram.com/techcraft7.official/", color: "#d2a8ff",
           en: "Visualized architecture carousels, quick checklists & Reels for rapid daily revision.",
           vi: "Carousel kiến trúc trực quan, checklist tra cứu nhanh và Reels ôn lại kiến thức mỗi ngày." }},
        {{ name: "Threads", handle: "@techcraft7.official", url: "https://www.threads.com/@techcraft7.official", color: "#8b949e",
           en: "Daily production questions, architectural debates & sharp senior-engineer reflections.",
           vi: "Câu hỏi tình huống Production, tranh luận kiến trúc và góc nhìn ngắn gọn hằng ngày." }},
        {{ name: "LinkedIn", handle: "techcraft-vn", url: "https://www.linkedin.com/in/techcraft-vn/", color: "#3178c6",
           en: "System design decisions, engineering leadership & sustainable software career growth.",
           vi: "Phân tích quyết định kiến trúc, tư duy Senior/Lead và phát triển sự nghiệp kỹ thuật bền vững." }},
      ];

      const ICO_REPO = `<svg class="ico ico-sm" viewBox="0 0 16 16"><path d="M2 2.5A2.5 2.5 0 0 1 4.5 0h8.75a.75.75 0 0 1 .75.75v12.5a.75.75 0 0 1-.75.75h-2.5a.75.75 0 0 1 0-1.5h1.75v-2h-8a1 1 0 0 0-.714 1.7.75.75 0 1 1-1.072 1.05A2.495 2.495 0 0 1 2 11.5Zm10.5-1h-8a1 1 0 0 0-1 1v6.708A2.486 2.486 0 0 1 4.5 9h8ZM5 12.25a.25.25 0 0 1 .25-.25h3.5a.25.25 0 0 1 .25.25v3.25a.25.25 0 0 1-.4.2l-1.45-1.087a.249.249 0 0 0-.3 0L5.4 15.7a.25.25 0 0 1-.4-.2Z"></path></svg>`;
      const ICO_STAR = `<svg class="ico ico-sm" viewBox="0 0 16 16"><path d="M8 .25a.75.75 0 0 1 .673.418l1.882 3.815 4.21.612a.75.75 0 0 1 .416 1.279l-3.046 2.97.719 4.192a.751.751 0 0 1-1.088.791L8 12.347l-3.766 1.98a.75.75 0 0 1-1.088-.79l.72-4.194L.818 6.374a.75.75 0 0 1 .416-1.28l4.21-.611L7.327.668A.75.75 0 0 1 8 .25Z"></path></svg>`;
      const ICO_TIP = `<svg class="ico ico-sm" viewBox="0 0 16 16"><path d="M8 1.5c-2.363 0-4 1.69-4 3.75 0 .984.424 1.625.984 2.304l.214.253c.223.264.47.556.673.848.284.411.537.896.621 1.49a.75.75 0 0 1-1.484.211c-.04-.282-.163-.547-.37-.847a8.456 8.456 0 0 0-.542-.68c-.084-.1-.173-.205-.268-.32C3.201 7.75 2.5 6.766 2.5 5.25 2.5 2.31 4.863 0 8 0s5.5 2.31 5.5 5.25c0 1.516-.701 2.5-1.328 3.259-.095.115-.184.22-.268.319-.207.245-.383.453-.541.681-.208.3-.33.565-.37.847a.751.751 0 0 1-1.485-.212c.084-.593.337-1.078.621-1.489.203-.292.45-.584.673-.848.075-.088.147-.173.213-.253.561-.679.985-1.32.985-2.304 0-2.06-1.637-3.75-4-3.75ZM5.75 12h4.5a.75.75 0 0 1 0 1.5h-4.5a.75.75 0 0 1 0-1.5ZM6 15.25a.75.75 0 0 1 .75-.75h2.5a.75.75 0 0 1 0 1.5h-2.5a.75.75 0 0 1-.75-.75Z"></path></svg>`;
      const ICO_NOTE = `<svg class="ico ico-sm" viewBox="0 0 16 16"><path d="M0 8a8 8 0 1 1 16 0A8 8 0 0 1 0 8Zm8-6.5a6.5 6.5 0 1 0 0 13 6.5 6.5 0 0 0 0-13ZM6.5 7.75A.75.75 0 0 1 7.25 7h1a.75.75 0 0 1 .75.75v2.75h.25a.75.75 0 0 1 0 1.5h-2a.75.75 0 0 1 0-1.5h.25v-2h-.25a.75.75 0 0 1-.75-.75ZM8 6a1 1 0 1 1 0-2 1 1 0 0 1 0 2Z"></path></svg>`;
      const ICO_IMP = `<svg class="ico ico-sm" viewBox="0 0 16 16"><path d="M0 1.75C0 .784.784 0 1.75 0h12.5C15.216 0 16 .784 16 1.75v9.5A1.75 1.75 0 0 1 14.25 13H8.06l-2.573 2.573A1.458 1.458 0 0 1 3 14.543V13H1.75A1.75 1.75 0 0 1 0 11.25Zm1.75-.25a.25.25 0 0 0-.25.25v9.5c0 .138.112.25.25.25h2a.75.75 0 0 1 .75.75v2.19l2.72-2.72a.749.749 0 0 1 .53-.22h6.5a.25.25 0 0 0 .25-.25v-9.5a.25.25 0 0 0-.25-.25Zm7 2.25v2.5a.75.75 0 0 1-1.5 0v-2.5a.75.75 0 0 1 1.5 0ZM9 9a1 1 0 1 1-2 0 1 1 0 0 1 2 0Z"></path></svg>`;

      let lang = "en";
      let activeTab = "directory";
      let activeCat = "all";
      let activeLevel = "all";
      let sortBy = "curated";
      let viewMode = "list";
      let query = "";
      let activeSlug = "";
      let invalidSlug = "";
      let visibleLimit = 20;

      const UI = {{
        en: {{
          docTitleDefault: `techcraft-official/awesome-engineering: {total} Curated GitHub Repos for Production Engineers`,
          docTitlePillars: `{cat_count} Engineering Pillars | TechCraft Awesome Engineering`,
          docTitleAbout: `About TechCraft — Ecosystem & Official Channels`,
          topSearchPh: "Type / to search",
          starLabel: "Star on GitHub ↗",
          tabDir: "Directory",
          tabAbout: "About TechCraft",
          tabPil: "Pillars",
          tabOrg: "GitHub Org ↗",
          tabDi: "Dev Insider ↗",
          heroTitle: `{total} High-Signal Repos for Production Engineers`,
          heroDesc: `Stop bookmarking giant repositories without knowing where to start. Every entry pairs a concrete <strong>Start Here</strong> path with TechCraft&apos;s production lens and a real-world thought experiment.`,
          p1: "Curated, not dumped",
          p2: 'Exact "Start Here" path',
          p3: "Production trade-offs > hype",
          p4: "Updated " + payload.updated_at,
          searchPh: "Find a repo, Postgres, caching, K8s, RAG...",
          allLevels: "Level: All",
          sortCurated: "Sort: Curated",
          sortStars: "Sort: Most stars",
          sortAlpha: "Sort: Name A–Z",
          viewList: "List",
          viewCards: "Cards",
          allChip: "All",
          showing: (shown, totalFiltered, totalAll) => shown < totalFiltered ? `Showing ${{shown}} of ${{totalFiltered}} repositories` : `${{totalFiltered}} of ${{totalAll}} repositories`,
          showMore: (n) => `Show ${{n}} more`,
          showAll: (n) => `Show all (${{n}})`,
          propose: "Propose a repo →",
          startHere: "Start here",
          openGuide: "Guide",
          openGh: "GitHub ↗",
          verified: "Verified",
          spotOpenGh: "Open on GitHub ↗",
          spotOpenRead: "Open Suggested Reading ↗",
          spotCopy: "Copy Share Link",
          spotStartH: "Tip — Where to Start",
          spotLensH: "Note — Why TechCraft Selected This",
          spotScenarioH: "Important — Production Thought Experiment",
          nextH: "Want the full production deep dive?",
          nextD: "External repos give great breadth. TechCraft breaks down the underlying internals, real trade-offs, and failure labs step by step:",
          nextCompanion: "Companion repo:",
          nextAbout: "About TechCraft & all 8 channels →",
          copied: "Share link copied!",
          empty: "No repositories matched your filter. Try clearing the search or selecting another pillar.",
          invalidRepo: (slug) => `Repository <strong>${{esc(slug)}}</strong> was not found in this directory. Showing all {total} repositories below.`,
          pilTitle: `{cat_count} Engineering Pillars`,
          pilDesc: `Explore {total} curated repositories grouped by production domain. Open any standout repo directly or filter the full directory by pillar.`,
          pilRepos: (n) => `${{n}} repos`,
          pilFilterBtn: (n) => `Filter ${{n}} repos →`,
          pilTopLabel: "Top starred in this pillar",
          pilCompanion: "Companion:",
          sbAbout: "About",
          sbAboutD: `A production-first curated directory of {total} high-signal GitHub repositories for Backend, System Design, Database Internals, SRE, DevOps & AI Engineers.`,
          sbReadme: "Readme",
          sbLicense: "MIT license",
          sbCount: `{total} curated repositories`,
          sbContrib: "Contributing guidelines",
          sbPillars: "Pillars",
          sbRepos: "TechCraft Core Repos",
          sbEco: "Deep-Dive Ecosystem",
          sbOpenAbout: "Explore About TechCraft →",
          ftAbout: "About TechCraft",
          ftSrc: "Source",
          ftContrib: "Contributing",
          ftLicense: "MIT License",
          abTitle: "TechCraft — Engineering Education Platform",
          abDesc: "Helping software engineers move past surface-level tutorials to understand underlying internals, real-world trade-offs, and calm production decision making.",
          abBack: "← Browse 101 Curated Repos",
          abHubCta: "TechCraft Hub (techcraft-official.github.io) ↗",
          abDiH: "TechCraft Dev Insider",
          abDiBadge: "Patreon",
          abDiD: "Structured 20–41 part engineering series combining deep articles, visual diagrams, audio/video walkthroughs, and production practice labs with worked solutions. Core series open P01–P05 free to preview.",
          abDiCta: "Explore Dev Insider (Free P01–P05) ↗",
          abUdH: "Structured Video Courses",
          abUdBadge: "Udemy · Vietnamese",
          abUdD: "Complete end-to-end video tracks moving cleanly from foundational internals to production decisions — with free preview lessons at the start of each course.",
          abCoreH: "6 Core Open-Source Repositories (Vietnamese)",
          abChH: "Official Channels — Follow TechCraft Everywhere",
          abRepoLang: "Vietnamese",
        }},
        vi: {{
          docTitleDefault: `techcraft-official/awesome-engineering: {total} Repo Đáng Đọc Cho Production Engineer`,
          docTitlePillars: `{cat_count} Trụ cột Kỹ thuật | TechCraft Awesome Engineering`,
          docTitleAbout: `Về TechCraft — Hệ sinh thái & 8 Kênh chính thức`,
          topSearchPh: "Nhấn / để tìm nhanh",
          starLabel: "Star trên GitHub ↗",
          tabDir: "Danh bạ",
          tabAbout: "Về TechCraft",
          tabPil: "Trụ cột",
          tabOrg: "GitHub Org ↗",
          tabDi: "Dev Insider ↗",
          heroTitle: `{total} Repo Đáng Đọc Cho Production Engineer`,
          heroDesc: `Thay vì lưu hàng chục repo rồi không biết mở tab nào, mỗi mục đều chỉ sẵn <strong>mục nên đọc trước</strong>, góc nhìn thực chiến và tình huống Production của TechCraft.`,
          p1: "Tuyển chọn, không nhồi link",
          p2: "Chỉ rõ mục đọc đầu tiên",
          p3: "Trade-off thực tế > trào lưu",
          p4: "Cập nhật " + payload.updated_at,
          searchPh: "Tìm repo, Postgres, K8s, RAG...",
          allLevels: "Mức độ: Tất cả",
          sortCurated: "Sắp xếp: Tuyển chọn",
          sortStars: "Sắp xếp: Nhiều sao",
          sortAlpha: "Sắp xếp: A–Z",
          viewList: "Danh sách",
          viewCards: "Thẻ",
          allChip: "Tất cả",
          showing: (shown, totalFiltered, totalAll) => shown < totalFiltered ? `Đang hiển thị ${{shown}} / ${{totalFiltered}} repo` : `${{totalFiltered}} / ${{totalAll}} repo`,
          showMore: (n) => `Xem thêm ${{n}} repo`,
          showAll: (n) => `Hiện tất cả (${{n}})`,
          propose: "Đề xuất thêm repo →",
          startHere: "Mở trước",
          openGuide: "Ghi chú",
          openGh: "GitHub ↗",
          verified: "Đã kiểm tra",
          spotOpenGh: "Mở Repo gốc trên GitHub ↗",
          spotOpenRead: "Mở bài đọc gợi ý ↗",
          spotCopy: "Sao chép link chia sẻ",
          spotStartH: "Tip — Nên mở mục nào trước",
          spotLensH: "Note — Góc nhìn từ TechCraft",
          spotScenarioH: "Important — Tình huống thực chiến",
          nextH: "Muốn đào sâu trọn bộ chuẩn Production?",
          nextD: "Repo ngoài giúp mở rộng góc nhìn. TechCraft đi sâu cơ chế bên dưới, số liệu thực tế và bài lab xử lý sự cố theo lộ trình:",
          nextCompanion: "Repo gốc liên quan:",
          nextAbout: "Về TechCraft & 8 kênh chính thức →",
          copied: "Đã sao chép link chia sẻ!",
          empty: "Không tìm thấy repo phù hợp. Thử xóa từ khóa hoặc chọn trụ cột khác.",
          invalidRepo: (slug) => `Không tìm thấy repo <strong>${{esc(slug)}}</strong> trong danh bạ. Đang hiển thị toàn bộ {total} repo bên dưới.`,
          pilTitle: `{cat_count} Trụ cột Kỹ thuật`,
          pilDesc: `Khám phá {total} repo tuyển chọn theo từng miền Production. Mở nhanh repo nổi bật hoặc bấm lọc danh bạ theo đúng trụ cột.`,
          pilRepos: (n) => `${{n}} repo`,
          pilFilterBtn: (n) => `Lọc ${{n}} repo →`,
          pilTopLabel: "Nhiều sao nhất trong trụ cột",
          pilCompanion: "Repo gốc:",
          sbAbout: "Giới thiệu",
          sbAboutD: `Danh bạ tuyển chọn theo góc nhìn Production gồm {total} GitHub repo chất lượng cao cho Backend, System Design, Database Internals, SRE, DevOps & AI Engineer.`,
          sbReadme: "Tài liệu README",
          sbLicense: "Giấy phép MIT",
          sbCount: `{total} repo đã tuyển chọn`,
          sbContrib: "Hướng dẫn đóng góp",
          sbPillars: "8 Trụ cột",
          sbRepos: "6 Repo gốc của TechCraft",
          sbEco: "Hệ sinh thái đào sâu",
          sbOpenAbout: "Xem trang Về TechCraft →",
          ftAbout: "Về TechCraft",
          ftSrc: "Mã nguồn",
          ftContrib: "Đóng góp",
          ftLicense: "Giấy phép MIT",
          abTitle: "TechCraft — Engineering Education Platform",
          abDesc: "Nền tảng giáo dục kỹ thuật phần mềm giúp Developer hiểu bản chất bên dưới, nhìn rõ đánh đổi (trade-off) và xử lý bài toán Production một cách có căn cứ.",
          abBack: "← Quay lại danh bạ 101 repo",
          abHubCta: "TechCraft Hub (techcraft-official.github.io) ↗",
          abDiH: "TechCraft Dev Insider",
          abDiBadge: "Patreon",
          abDiD: "Chuỗi bài chuyên sâu 20–41 phần/series kết hợp bài phân tích dài, sơ đồ minh họa, Audio/Video và bài thực hành Production có lời giải đối chiếu. Các series cốt lõi mở đọc thử miễn phí P01–P05.",
          abDiCta: "Khám phá Dev Insider (Miễn phí P01–P05) ↗",
          abUdH: "Khóa học Video trọn bộ",
          abUdBadge: "Udemy · Tiếng Việt",
          abUdD: "Lộ trình video đóng gói từ cơ chế nền tảng tới quyết định kiến trúc & vận hành Production — có sẵn bài xem trước miễn phí ở đầu mỗi khóa.",
          abCoreH: "6 Repository Mã Nguồn Mở của TechCraft",
          abChH: "Hệ sinh thái 8 kênh chính thức của TechCraft",
          abRepoLang: "Tiếng Việt",
        }},
      }};

      const el = (id) => document.getElementById(id);
      const esc = (s) => String(s || "").replace(/[&<>"']/g, m => ({{ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }}[m]));
      const norm = (s) => String(s || "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/đ/g, "d");
      const diText = (url, fallback) => (DI_LABELS[url] && DI_LABELS[url][lang]) || fallback;
      const udText = (url, fallback) => (UD_LABELS[url] && UD_LABELS[url][lang]) || fallback;

      function showToast(msg) {{
        const t = el("toast");
        t.textContent = msg;
        t.classList.add("show");
        setTimeout(() => t.classList.remove("show"), 1800);
      }}

      function readStateFromUrl() {{
        const p = new URLSearchParams(window.location.search);
        lang = (p.get("lang") || "en").toLowerCase() === "vi" ? "vi" : "en";
        const tabRaw = (p.get("tab") || "").toLowerCase();
        if (tabRaw === "about" || tabRaw === "pillars") {{
          activeTab = tabRaw;
        }} else {{
          activeTab = "directory";
        }}
        const catRaw = p.get("cat") || "all";
        activeCat = catIds.has(catRaw) ? catRaw : "all";
        const repoRaw = p.get("repo") || "";
        if (activeTab === "directory" && repoRaw) {{
          if (bySlug.has(repoRaw)) {{
            activeSlug = repoRaw;
            invalidSlug = "";
          }} else {{
            activeSlug = "";
            invalidSlug = repoRaw;
          }}
        }} else {{
          activeSlug = "";
          invalidSlug = "";
        }}
      }}

      function buildUrlString() {{
        const p = new URLSearchParams();
        if (activeTab === "about") {{
          p.set("tab", "about");
        }} else if (activeTab === "pillars") {{
          p.set("tab", "pillars");
        }} else {{
          if (activeSlug) p.set("repo", activeSlug);
          if (activeCat !== "all") p.set("cat", activeCat);
        }}
        if (lang === "vi") p.set("lang", "vi");
        const qs = p.toString();
        return qs ? `${{window.location.pathname}}?${{qs}}` : window.location.pathname;
      }}

      function syncUrl(push = false) {{
        const target = buildUrlString();
        const current = window.location.pathname + window.location.search;
        if (push && target !== current) {{
          history.pushState(null, "", target);
        }} else if (target !== current) {{
          history.replaceState(null, "", target);
        }}
      }}

      function updateDocTitle() {{
        const t = UI[lang];
        if (activeTab === "about") {{
          document.title = t.docTitleAbout;
        }} else if (activeTab === "pillars") {{
          document.title = t.docTitlePillars;
        }} else if (activeSlug && bySlug.has(activeSlug)) {{
          const r = bySlug.get(activeSlug);
          const ttl = lang === "vi" ? r.title_vi : r.title_en;
          document.title = `${{r.repository}} — ${{ttl}} | TechCraft Awesome Engineering`;
        }} else {{
          document.title = t.docTitleDefault;
        }}
      }}

      function syncTabUI() {{
        const isDir = activeTab === "directory";
        const isPil = activeTab === "pillars";
        const isAbout = activeTab === "about";

        el("tab-dir").classList.toggle("active", isDir);
        el("tab-dir").setAttribute("aria-selected", String(isDir));
        el("tab-pillars").classList.toggle("active", isPil);
        el("tab-pillars").setAttribute("aria-selected", String(isPil));
        el("tab-about").classList.toggle("active", isAbout);
        el("tab-about").setAttribute("aria-selected", String(isAbout));

        el("directory-view").style.display = isAbout ? "none" : "";
        el("about-view").classList.toggle("open", isAbout);
        el("pillars-view").classList.toggle("open", isPil);
        el("directory-section").style.display = isDir ? "" : "none";

        if (isPil) {{
          el("spotlight").classList.remove("open");
          el("intro-box").style.display = "none";
          el("invalid-repo-banner").classList.remove("open");
          renderPillars();
        }} else if (isAbout) {{
          renderAbout();
        }} else {{
          renderInvalidBanner();
          renderSpotlight();
        }}
      }}

      function switchTab(tab, push = true, opts = {{}}) {{
        activeTab = tab;
        if (tab === "about" || tab === "pillars") {{
          activeSlug = "";
          invalidSlug = "";
        }} else if (!opts.preserveSlug) {{
          activeSlug = "";
          invalidSlug = "";
        }}
        syncTabUI();
        updateDocTitle();
        syncUrl(push);
        if (!opts.noScroll) window.scrollTo({{ top: 0, behavior: "smooth" }});
      }}

      function syncSearchInputs(val) {{
        query = val;
        visibleLimit = 20;
        if (el("search").value !== val) el("search").value = val;
        if (el("top-search").value !== val) el("top-search").value = val;
        if (activeTab !== "directory" && val.trim()) {{
          switchTab("directory", true, {{ noScroll: true }});
        }}
        renderList();
      }}

      function renderInvalidBanner() {{
        const banner = el("invalid-repo-banner");
        if (activeTab !== "directory" || !invalidSlug) {{
          banner.classList.remove("open");
          return;
        }}
        el("invalid-repo-text").innerHTML = UI[lang].invalidRepo(invalidSlug);
        banner.classList.add("open");
      }}

      function renderSpotlight() {{
        const box = el("spotlight");
        const intro = el("intro-box");
        if (activeTab !== "directory") {{
          box.classList.remove("open");
          box.innerHTML = "";
          return;
        }}
        const r = bySlug.get(activeSlug);
        if (!r) {{
          box.classList.remove("open");
          box.innerHTML = "";
          intro.style.display = "";
          return;
        }}
        intro.style.display = "none";
        const t = UI[lang];
        const catName = lang === "vi" ? r.category_name_vi : r.category_name_en;
        const catColor = CAT_COLORS[r.category_id] || "#58a6ff";
        const title = lang === "vi" ? r.title_vi : r.title_en;
        const summary = lang === "vi" ? r.summary_vi : r.summary_en;
        const readFirst = lang === "vi" ? r.read_first_vi : r.read_first_en;
        const scenario = lang === "vi" ? r.scenario_vi : r.scenario_en;
        const shareUrl = `${{payload.site_url}}?repo=${{encodeURIComponent(r.slug)}}${{lang === "vi" ? "&lang=vi" : ""}}`;
        const diLbl = diText(r.funnel.di_url, r.funnel.di_label);
        const udLbl = udText(r.funnel.ud_url, r.funnel.ud_label);

        const readingBtn = r.reading_url
          ? `<a class="btn" href="${{esc(r.reading_url)}}" target="_blank" rel="noopener noreferrer">${{esc(t.spotOpenRead)}}</a>`
          : "";
        const scenarioHtml = scenario
          ? `<div class="md-alert md-alert-important"><div class="md-alert-title">${{ICO_IMP}}${{esc(t.spotScenarioH)}}</div><p>${{esc(scenario)}}</p></div>`
          : "";

        box.innerHTML = `
          <div class="spot-head">
            <div class="spot-head-left">
              ${{ICO_REPO}}
              <span class="spot-repo-name">${{esc(r.repository)}}</span>
              <span class="label-pill">Public</span>
              <span class="spot-star-tag">${{ICO_STAR}}${{esc(r.stars_display || "—")}}</span>
              <span class="label-pill"><span class="pdot-lg" style="width:8px;height:8px;background:${{catColor}};margin-right:5px;"></span>${{esc(catName)}}</span>
              <span class="label-pill">${{esc(r.level.replace("->", "→"))}}</span>
            </div>
            <button type="button" class="spot-close" id="spot-close" aria-label="Close">×</button>
          </div>
          <div class="spot-body">
            <h2 class="spot-title">${{esc(title)}}</h2>
            <div class="spot-actions">
              <a class="btn btn-primary" href="${{esc(r.url)}}" target="_blank" rel="noopener noreferrer">${{esc(t.spotOpenGh)}}</a>
              ${{readingBtn}}
              <button type="button" class="btn" id="spot-copy">${{esc(t.spotCopy)}}</button>
            </div>
            <div class="md-alert md-alert-tip">
              <div class="md-alert-title">${{ICO_TIP}}${{esc(t.spotStartH)}}</div>
              <p class="mono-path">${{esc(readFirst)}}</p>
            </div>
            <div class="md-alert md-alert-note">
              <div class="md-alert-title">${{ICO_NOTE}}${{esc(t.spotLensH)}}</div>
              <p>${{esc(summary)}}</p>
            </div>
            ${{scenarioHtml}}
          </div>
          <div class="spot-next-step">
            <h3 class="spot-next-h">${{esc(t.nextH)}}</h3>
            <p class="spot-next-d">${{esc(t.nextD)}}</p>
            <div class="spot-next-btns">
              <a class="btn btn-insider" href="${{esc(r.funnel.di_url)}}" target="_blank" rel="noopener noreferrer">${{esc(diLbl)}} ↗</a>
              <a class="btn" href="${{esc(r.funnel.ud_url)}}" target="_blank" rel="noopener noreferrer">${{esc(udLbl)}} ↗</a>
            </div>
            <div class="spot-next-meta">
              <span>${{esc(t.nextCompanion)}} <a href="${{esc(r.related_tc_repo.url)}}" target="_blank" rel="noopener noreferrer">${{esc(r.related_tc_repo.name)}}</a></span>
              <span>·</span>
              <button type="button" class="inline-lnk" id="spot-about-lnk">${{esc(t.nextAbout)}}</button>
            </div>
          </div>
        `;
        box.classList.add("open");
        el("spot-close").addEventListener("click", () => {{
          activeSlug = "";
          invalidSlug = "";
          renderSpotlight();
          updateDocTitle();
          syncUrl(true);
        }});
        el("spot-about-lnk").addEventListener("click", () => switchTab("about", true));
        el("spot-copy").addEventListener("click", () => {{
          if (navigator.clipboard && navigator.clipboard.writeText) {{
            navigator.clipboard.writeText(shareUrl).then(() => showToast(t.copied)).catch(() => showToast(shareUrl));
          }} else {{
            showToast(shareUrl);
          }}
        }});
      }}

      function renderChipsAndSidebar() {{
        const t = UI[lang];
        const counts = {{}};
        repos.forEach(r => counts[r.category_id] = (counts[r.category_id] || 0) + 1);

        const chips = [`<button type="button" class="chip ${{activeCat === "all" ? "active" : ""}}" data-cat="all">${{esc(t.allChip)}} <span class="cnt">${{repos.length}}</span></button>`];
        cats.forEach(c => {{
          const label = (CAT_SHORT[lang] && CAT_SHORT[lang][c.id]) || c.name_en;
          const col = CAT_COLORS[c.id] || "#58a6ff";
          chips.push(`<button type="button" class="chip ${{activeCat === c.id ? "active" : ""}}" data-cat="${{esc(c.id)}}"><span class="pdot" style="background:${{col}}"></span>${{esc(label)}} <span class="cnt">${{counts[c.id] || 0}}</span></button>`);
        }});
        el("chips").innerHTML = chips.join("");
        el("chips").querySelectorAll("button").forEach(btn => {{
          btn.addEventListener("click", () => {{
            activeCat = btn.dataset.cat;
            visibleLimit = 20;
            renderChipsAndSidebar();
            renderList();
            syncUrl(true);
          }});
        }});

        const sortedCats = [...cats].sort((a, b) => (counts[b.id] || 0) - (counts[a.id] || 0));
        el("lang-bar").innerHTML = sortedCats.map(c => {{
          const cnt = counts[c.id] || 0;
          const pct = (cnt / repos.length * 100).toFixed(1);
          const col = CAT_COLORS[c.id] || "#58a6ff";
          const label = lang === "vi" ? c.name_vi : c.name_en;
          return `<button type="button" data-cat="${{esc(c.id)}}" style="width:${{pct}}%;background:${{col}};" title="${{esc(label)}} (${{cnt}} — ${{pct}}%)"></button>`;
        }}).join("");
        el("lang-legend").innerHTML = sortedCats.map(c => {{
          const cnt = counts[c.id] || 0;
          const pct = (cnt / repos.length * 100).toFixed(1);
          const col = CAT_COLORS[c.id] || "#58a6ff";
          const label = (CAT_SHORT[lang] && CAT_SHORT[lang][c.id]) || c.name_en;
          return `<button type="button" class="lang-item" data-cat="${{esc(c.id)}}"><span class="pdot" style="background:${{col}};width:8px;height:8px;border-radius:50%;flex-shrink:0;"></span><span class="lang-name">${{esc(label)}}</span><span class="lang-pct">${{pct}}%</span></button>`;
        }}).join("");
        el("lang-bar").querySelectorAll("button").forEach(btn => btn.addEventListener("click", () => selectCat(btn.dataset.cat)));
        el("lang-legend").querySelectorAll("button").forEach(btn => btn.addEventListener("click", () => selectCat(btn.dataset.cat)));

        el("sb-core-repos").innerHTML = CORE_REPOS.map(cr => `<li><a href="${{esc(cr.url)}}" target="_blank" rel="noopener noreferrer">${{ICO_REPO}}<span>${{esc(cr.name)}}</span></a></li>`).join("");

        const ecoLinks = [
          ["{DI_URLS['HOME'][1]}", diText("{DI_URLS['HOME'][1]}", "")],
          ["{DI_URLS['BE'][1]}", diText("{DI_URLS['BE'][1]}", "")],
          ["{DI_URLS['DBI'][1]}", diText("{DI_URLS['DBI'][1]}", "")],
          ["{UD_URLS['BE'][1]}", udText("{UD_URLS['BE'][1]}", "")],
          ["{UD_URLS['DBI'][1]}", udText("{UD_URLS['DBI'][1]}", "")],
          ["{UD_URLS['PDD'][1]}", udText("{UD_URLS['PDD'][1]}", "")],
        ];
        el("sb-eco-links").innerHTML = ecoLinks.map(([u, lbl]) => `<div class="sb-link-row"><a href="${{esc(u)}}" target="_blank" rel="noopener noreferrer">${{esc(lbl)}}</a></div>`).join("");
      }}

      function selectCat(catId, forceSet = false) {{
        activeCat = forceSet ? catId : (activeCat === catId ? "all" : catId);
        visibleLimit = 20;
        activeSlug = "";
        invalidSlug = "";
        if (activeTab !== "directory") {{
          activeTab = "directory";
          syncTabUI();
        }}
        renderChipsAndSidebar();
        renderList();
        updateDocTitle();
        syncUrl(true);
        el("directory-section").scrollIntoView({{ behavior: "smooth", block: "start" }});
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

      function openRepoSpotlight(slug) {{
        activeSlug = slug;
        invalidSlug = "";
        if (activeTab !== "directory") {{
          activeTab = "directory";
          syncTabUI();
        }} else {{
          renderSpotlight();
        }}
        updateDocTitle();
        syncUrl(true);
        window.scrollTo({{ top: 0, behavior: "smooth" }});
      }}

      function renderPillars() {{
        const t = UI[lang];
        const byCat = {{}};
        cats.forEach(c => byCat[c.id] = []);
        repos.forEach(r => {{
          if (byCat[r.category_id]) byCat[r.category_id].push(r);
        }});

        const cardsHtml = cats.map(c => {{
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
                <h2 class="pillar-card-title"><span class="pdot-lg" style="background:${{col}}"></span><span>${{esc(name)}}</span></h2>
                <span class="label-pill">${{esc(t.pilRepos(cnt))}}</span>
              </div>
              <div class="pillar-share" title="${{pct}}%">
                <span style="width:${{Math.max(4, Number(pct))}}%;background:${{col}};"></span>
              </div>
              <p class="pillar-tagline">${{esc(tagline)}}</p>
              <ul class="pillar-top-list" aria-label="${{esc(t.pilTopLabel)}}">
                ${{top3.map(r => `
                  <li>
                    <button type="button" class="pillar-top-btn" data-open="${{esc(r.slug)}}">${{esc(r.repository)}}</button>
                    <span class="pillar-top-stars">${{ICO_STAR}}${{esc(r.stars_display || "—")}}</span>
                  </li>
                `).join("")}}
              </ul>
              <div class="pillar-card-foot">
                <span class="pillar-comp">${{esc(t.pilCompanion)}} <a href="${{esc(tcPair[1])}}" target="_blank" rel="noopener noreferrer">${{esc(tcPair[0])}}</a></span>
                <button type="button" class="btn btn-sm" data-filter-cat="${{esc(c.id)}}">${{esc(t.pilFilterBtn(cnt))}}</button>
              </div>
            </article>
          `;
        }}).join("");

        el("pillars-view").innerHTML = `
          <div class="pillars-head-box">
            <h1>${{esc(t.pilTitle)}}</h1>
            <p>${{esc(t.pilDesc)}}</p>
          </div>
          <div class="pillars-grid">${{cardsHtml}}</div>
        `;
        el("pillars-view").querySelectorAll("button[data-open]").forEach(btn => {{
          btn.addEventListener("click", () => openRepoSpotlight(btn.dataset.open));
        }});
        el("pillars-view").querySelectorAll("button[data-filter-cat]").forEach(btn => {{
          btn.addEventListener("click", () => selectCat(btn.dataset.filterCat, true));
        }});
      }}

      function renderList() {{
        const t = UI[lang];
        const list = getFiltered();
        const shown = list.slice(0, visibleLimit);
        el("result-count").textContent = t.showing(shown.length, list.length, repos.length);
        const container = el("repo-container");
        if (!list.length) {{
          container.innerHTML = `<div class="empty">${{esc(t.empty)}}</div>`;
          return;
        }}
        let html = "";
        if (viewMode === "cards") {{
          html = `<div class="repo-cards-grid">` + shown.map(r => {{
            const title = lang === "vi" ? r.title_vi : r.title_en;
            const catName = (CAT_SHORT[lang] && CAT_SHORT[lang][r.category_id]) || r.category_name_en;
            const col = CAT_COLORS[r.category_id] || "#58a6ff";
            return `
              <article class="pin-card">
                <div class="pin-card-head">
                  <button type="button" class="repo-link-btn" data-open="${{esc(r.slug)}}">${{ICO_REPO}}<span>${{esc(r.repository)}}</span></button>
                  <span class="label-pill">${{esc(r.level.split("/")[0].replace("->", "→").trim())}}</span>
                </div>
                <p class="repo-desc">${{esc(title)}}</p>
                <div class="pin-card-foot">
                  <div class="repo-meta-line">
                    <span class="repo-meta-item"><span class="pdot-lg" style="background:${{col}}"></span>${{esc(catName)}}</span>
                    <span class="repo-meta-item">${{ICO_STAR}}${{esc(r.stars_display || "—")}}</span>
                  </div>
                  <a class="btn btn-sm" href="${{esc(r.url)}}" target="_blank" rel="noopener noreferrer">${{esc(t.openGh)}}</a>
                </div>
              </article>
            `;
          }}).join("") + `</div>`;
        }} else {{
          html = shown.map(r => {{
            const title = lang === "vi" ? r.title_vi : r.title_en;
            const readFirst = lang === "vi" ? r.read_first_vi : r.read_first_en;
            const catName = lang === "vi" ? r.category_name_vi : r.category_name_en;
            const col = CAT_COLORS[r.category_id] || "#58a6ff";
            return `
              <article class="repo-row">
                <div class="repo-row-main">
                  <div class="repo-row-title">
                    <button type="button" class="repo-link-btn" data-open="${{esc(r.slug)}}">${{ICO_REPO}}<span>${{esc(r.repository)}}</span></button>
                    <span class="label-pill">${{esc(r.level.replace("->", "→"))}}</span>
                  </div>
                  <p class="repo-desc">${{esc(title)}}</p>
                  <div class="repo-start-inline"><strong>${{esc(t.startHere)}}:</strong> ${{esc(readFirst)}}</div>
                  <div class="repo-meta-line">
                    <span class="repo-meta-item"><span class="pdot-lg" style="background:${{col}}"></span>${{esc(catName)}}</span>
                    <span class="repo-meta-item">${{ICO_STAR}}${{esc(r.stars_display || "—")}}</span>
                    <span class="repo-meta-item">${{esc(t.verified)}} ${{esc(r.checked || payload.updated_at)}}</span>
                  </div>
                </div>
                <div class="repo-row-actions">
                  <button type="button" class="btn btn-sm" data-open="${{esc(r.slug)}}">${{esc(t.openGuide)}}</button>
                  <a class="btn btn-sm" href="${{esc(r.url)}}" target="_blank" rel="noopener noreferrer">${{esc(t.openGh)}}</a>
                </div>
              </article>
            `;
          }}).join("");
        }}

        const remaining = list.length - shown.length;
        if (remaining > 0) {{
          const step = Math.min(20, remaining);
          html += `
            <div class="load-more-bar">
              <button type="button" class="btn btn-sm" id="btn-show-more">${{esc(t.showMore(step))}}</button>
              <button type="button" class="btn btn-sm btn-primary" id="btn-show-all">${{esc(t.showAll(list.length))}}</button>
            </div>
          `;
        }}

        container.innerHTML = html;
        container.querySelectorAll("button[data-open]").forEach(btn => {{
          btn.addEventListener("click", () => openRepoSpotlight(btn.dataset.open));
        }});
        const moreBtn = el("btn-show-more");
        const allBtn = el("btn-show-all");
        if (moreBtn) moreBtn.addEventListener("click", () => {{ visibleLimit += 20; renderList(); }});
        if (allBtn) allBtn.addEventListener("click", () => {{ visibleLimit = list.length; renderList(); }});
      }}

      function renderAbout() {{
        const t = UI[lang];
        const diCollections = [
          ["{DI_URLS['BE'][1]}", "Backend Internals"],
          ["{DI_URLS['DBI'][1]}", "Database Internals"],
          ["{DI_URLS['DBO'][1]}", "Database Optimization"],
          ["{DI_URLS['PDD'][1]}", "Production DB Design"],
          ["{DI_URLS['DA'][1]}", "Data Architecture"],
          ["{DI_URLS['ES'][1]}", "Event Sourcing & CQRS"],
        ];
        const udCourses = [
          ["{UD_URLS['BE'][1]}", udText("{UD_URLS['BE'][1]}", "")],
          ["{UD_URLS['DBI'][1]}", udText("{UD_URLS['DBI'][1]}", "")],
          ["{UD_URLS['PDD'][1]}", udText("{UD_URLS['PDD'][1]}", "")],
        ];
        el("about-view").innerHTML = `
          <div class="about-hero">
            <div class="intro-head">
              <span>${{ICO_REPO}} .github/profile/README.md</span>
              <span class="meta">TechCraft Official</span>
            </div>
            <div class="about-hero-body">
              <img class="about-avatar" src="./assets/techcraft-logo.png" alt="TechCraft" />
              <div class="about-hero-info">
                <h1>${{esc(t.abTitle)}}</h1>
                <p>${{esc(t.abDesc)}}</p>
                <ul class="intro-bullets" style="margin-bottom:14px;">
                  <li>Truth &gt; Virality</li>
                  <li>Understanding &gt; Memorization</li>
                  <li>Decision Making &gt; Definitions</li>
                  <li>Production &gt; Theory</li>
                  <li>Long-term Thinking &gt; Short-term Trends</li>
                </ul>
                <div class="about-hero-actions">
                  <button type="button" class="btn btn-sm btn-primary" id="ab-back-btn">${{esc(t.abBack)}}</button>
                  <a class="btn btn-sm" href="${{HUB_URL}}${{lang === "vi" ? "?lang=vi" : ""}}">${{esc(t.abHubCta)}}</a>
                </div>
              </div>
            </div>
          </div>

          <div class="about-section about-2col">
            <article class="ab-card">
              <h3>${{esc(t.abDiH)}} <span class="label-pill">${{esc(t.abDiBadge)}}</span></h3>
              <p>${{esc(t.abDiD)}}</p>
              <div class="ab-links">
                ${{diCollections.map(([u, name]) => `<a class="topic-pill" href="${{esc(u)}}" target="_blank" rel="noopener noreferrer">${{esc(name)}} ↗</a>`).join("")}}
              </div>
              <div class="ab-card-foot">
                <a class="btn btn-primary" href="{DI_URLS['HOME'][1]}" target="_blank" rel="noopener noreferrer">${{esc(t.abDiCta)}}</a>
              </div>
            </article>
            <article class="ab-card">
              <h3>${{esc(t.abUdH)}} <span class="label-pill">${{esc(t.abUdBadge)}}</span></h3>
              <p>${{esc(t.abUdD)}}</p>
              <div style="display:grid;gap:8px;margin-top:2px;">
                ${{udCourses.map(([u, lbl]) => `<a class="btn btn-sm" style="justify-content:flex-start;height:auto;padding:7px 12px;white-space:normal;text-align:left;" href="${{esc(u)}}" target="_blank" rel="noopener noreferrer">${{esc(lbl)}} ↗</a>`).join("")}}
              </div>
            </article>
          </div>

          <div class="about-section">
            <h2 class="about-section-h">${{ICO_REPO}} ${{esc(t.abCoreH)}}</h2>
            <div class="about-3col">
              ${{CORE_REPOS.map(cr => `
                <article class="pin-card">
                  <div class="pin-card-head">
                    <a class="repo-link-btn" href="${{esc(cr.url)}}" target="_blank" rel="noopener noreferrer">${{ICO_REPO}}<span>${{esc(cr.name)}}</span></a>
                    <span class="label-pill">Public</span>
                  </div>
                  <p class="repo-desc">${{esc(lang === "vi" ? cr.vi : cr.en)}}</p>
                  <div class="repo-meta-line">
                    <span class="repo-meta-item"><span class="pdot-lg" style="background:${{cr.color}}"></span>MIT</span>
                    <span class="repo-meta-item">${{esc(t.abRepoLang)}}</span>
                  </div>
                </article>
              `).join("")}}
            </div>
          </div>

          <div class="about-section">
            <h2 class="about-section-h">${{esc(t.abChH)}}</h2>
            <div class="about-4col">
              ${{CHANNELS.map(ch => `
                <a class="ch-card" href="${{esc(ch.url)}}" target="_blank" rel="noopener noreferrer">
                  <div class="ch-head">
                    <span class="ch-name"><span class="pdot-lg" style="background:${{ch.color}}"></span>${{esc(ch.name)}}</span>
                    <span style="color:var(--fg-muted);font-size:12px;">↗</span>
                  </div>
                  <span class="ch-handle">${{esc(ch.handle)}}</span>
                  <p class="ch-desc">${{esc(lang === "vi" ? ch.vi : ch.en)}}</p>
                </a>
              `).join("")}}
            </div>
          </div>
        `;
        el("ab-back-btn").addEventListener("click", () => switchTab("directory", true));
      }}

      function applyLang() {{
        const t = UI[lang];
        document.documentElement.lang = lang;
        el("btn-en").classList.toggle("active", lang === "en");
        el("btn-vi").classList.toggle("active", lang === "vi");
        el("top-search").placeholder = t.topSearchPh;
        el("star-label").textContent = t.starLabel;
        el("tab-dir-lbl").textContent = t.tabDir;
        el("tab-about-lbl").textContent = t.tabAbout;
        el("tab-pil-lbl").textContent = t.tabPil;
        el("tab-org-lbl").textContent = t.tabOrg;
        el("tab-di-lbl").textContent = t.tabDi;
        el("hero-title").textContent = t.heroTitle;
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
        el("view-list").textContent = t.viewList;
        el("view-cards").textContent = t.viewCards;
        el("propose-link").textContent = t.propose;
        el("sb-about-h").textContent = t.sbAbout;
        el("sb-about-d").textContent = t.sbAboutD;
        el("sb-readme-lnk").textContent = t.sbReadme;
        el("sb-license-lnk").textContent = t.sbLicense;
        el("sb-count-txt").textContent = t.sbCount;
        el("sb-contrib-lnk").textContent = t.sbContrib;
        el("sb-pillars-h").textContent = t.sbPillars;
        el("sb-repos-h").textContent = t.sbRepos;
        el("sb-eco-h").textContent = t.sbEco;
        el("sb-open-about").textContent = t.sbOpenAbout;
        el("ft-about-lnk").textContent = t.ftAbout;
        el("ft-src-lnk").textContent = t.ftSrc;
        el("ft-contrib-lnk").textContent = t.ftContrib;
        el("ft-license-lnk").textContent = t.ftLicense;
        renderChipsAndSidebar();
        renderList();
        syncTabUI();
        updateDocTitle();
      }}

      el("btn-en").addEventListener("click", () => {{ lang = "en"; applyLang(); syncUrl(true); }});
      el("btn-vi").addEventListener("click", () => {{ lang = "vi"; applyLang(); syncUrl(true); }});
      el("search").addEventListener("input", (e) => syncSearchInputs(e.target.value));
      el("top-search").addEventListener("input", (e) => syncSearchInputs(e.target.value));
      el("level-filter").addEventListener("change", (e) => {{ activeLevel = e.target.value; visibleLimit = 20; renderList(); }});
      el("sort-by").addEventListener("change", (e) => {{ sortBy = e.target.value; visibleLimit = 20; renderList(); }});
      el("view-list").addEventListener("click", () => {{
        viewMode = "list";
        el("view-list").classList.add("active");
        el("view-cards").classList.remove("active");
        renderList();
      }});
      el("view-cards").addEventListener("click", () => {{
        viewMode = "cards";
        el("view-cards").classList.add("active");
        el("view-list").classList.remove("active");
        renderList();
      }});
      el("invalid-repo-close").addEventListener("click", () => {{
        invalidSlug = "";
        el("invalid-repo-banner").classList.remove("open");
        syncUrl(false);
      }});
      el("tab-dir").addEventListener("click", () => switchTab("directory", true));
      el("tab-pillars").addEventListener("click", () => switchTab("pillars", true));
      el("tab-about").addEventListener("click", () => switchTab("about", true));
      el("sb-open-about").addEventListener("click", () => switchTab("about", true));
      el("ft-about-lnk").addEventListener("click", (e) => {{ e.preventDefault(); switchTab("about", true); }});

      el("sb-topics").querySelectorAll(".topic-pill").forEach(btn => {{
        btn.addEventListener("click", () => {{
          syncSearchInputs(btn.dataset.q || "");
          el("directory-section").scrollIntoView({{ behavior: "smooth", block: "start" }});
        }});
      }});

      el("crumb-repo").addEventListener("click", (e) => {{
        e.preventDefault();
        activeTab = "directory";
        activeSlug = "";
        invalidSlug = "";
        activeCat = "all";
        activeLevel = "all";
        visibleLimit = 20;
        el("level-filter").value = "all";
        syncSearchInputs("");
        renderChipsAndSidebar();
        syncTabUI();
        updateDocTitle();
        syncUrl(true);
        window.scrollTo({{ top: 0, behavior: "smooth" }});
      }});

      document.addEventListener("keydown", (e) => {{
        if (e.key === "/" && !["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement.tagName)) {{
          e.preventDefault();
          const topSearch = el("top-search");
          if (topSearch.offsetParent !== null) {{
            topSearch.focus();
          }} else {{
            if (activeTab !== "directory") switchTab("directory", true, {{ noScroll: true }});
            el("search").focus();
          }}
        }}
      }});

      window.addEventListener("popstate", () => {{
        readStateFromUrl();
        applyLang();
      }});

      readStateFromUrl();
      applyLang();
    }})();
  </script>
</body>
</html>
"""


def build_404_html(payload: dict) -> str:
    total = payload["total_repos"]
    hub_url = "https://techcraft-official.github.io/"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Page Not Found — techcraft-official/awesome-engineering</title>
  <link rel="icon" type="image/png" href="{SITE_URL}assets/techcraft-logo.png" />
  <style>
    :root {{
      --canvas-inset: #010409;
      --canvas-default: #0d1117;
      --canvas-subtle: #161b22;
      --border-default: #30363d;
      --fg-default: #e6edf3;
      --fg-muted: #8b949e;
      --accent-fg: #58a6ff;
      --success-emphasis: #238636;
      --success-emphasis-hover: #2ea043;
      --mono: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, monospace;
      --sans: -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0; min-height: 100vh; display: flex; flex-direction: column; align-items: center; justify-content: center;
      padding: 24px; background: var(--canvas-default); color: var(--fg-default); font-family: var(--sans);
    }}
    .card {{
      width: 100%; max-width: 560px; border: 1px solid var(--border-default); border-radius: 6px;
      background: var(--canvas-subtle); overflow: hidden;
    }}
    .head {{
      padding: 12px 18px; background: var(--canvas-inset); border-bottom: 1px solid var(--border-default);
      display: flex; align-items: center; gap: 8px; font-family: var(--mono); font-size: 13px; color: var(--fg-muted);
    }}
    .head img {{ width: 22px; height: 22px; border-radius: 4px; border: 1px solid var(--border-default); }}
    .body {{ padding: 28px 24px; }}
    .code {{ font-family: var(--mono); font-size: 40px; font-weight: 700; color: var(--fg-muted); line-height: 1; margin: 0 0 10px; }}
    h1 {{ margin: 0 0 8px; font-size: 20px; font-weight: 600; }}
    p {{ margin: 0 0 20px; font-size: 14px; color: var(--fg-muted); line-height: 1.5; }}
    .actions {{ display: flex; flex-wrap: wrap; gap: 10px; }}
    .btn {{
      display: inline-flex; align-items: center; justify-content: center; height: 34px; padding: 0 14px;
      border-radius: 6px; font-size: 13px; font-weight: 500; text-decoration: none;
      border: 1px solid var(--border-default); background: #21262d; color: var(--fg-default);
    }}
    .btn:hover {{ background: #30363d; border-color: #8b949e; }}
    .btn-primary {{ background: var(--success-emphasis); border-color: rgba(240,246,252,0.1); color: #fff; font-weight: 600; }}
    .btn-primary:hover {{ background: var(--success-emphasis-hover); }}
  </style>
</head>
<body>
  <main class="card">
    <div class="head">
      <img src="{SITE_URL}assets/techcraft-logo.png" alt="TechCraft" />
      <span>techcraft-official / awesome-engineering</span>
    </div>
    <div class="body">
      <p class="code">404</p>
      <h1>This page doesn&apos;t exist</h1>
      <p>The link may be outdated or mistyped. Head back to the curated directory of {total} engineering repositories or explore the main TechCraft Hub.</p>
      <div class="actions">
        <a class="btn btn-primary" href="{SITE_URL}">← Back to Directory ({total} Repos)</a>
        <a class="btn" href="{hub_url}">TechCraft Hub</a>
        <a class="btn" href="{GH_ORG_URL}">GitHub Org ↗</a>
      </div>
    </div>
  </main>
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
    NOTFOUND_PATH = DOCS_DIR / "404.html"
    NOTFOUND_PATH.write_text(build_404_html(payload), encoding="utf-8", newline="\n")
    NOJEKYLL_PATH.write_text("", encoding="utf-8")

    # Local comment helper saved OUTSIDE awesome-engineering repo (never pushed publicly)
    comment_md = REPO_ROOT.parent.parent / "AWESOME_COMMENT_LINKS.md"
    comment_md.write_text(build_comment_links_md(payload), encoding="utf-8", newline="\n")

    print(f"BUILT README.md ({README_PATH.stat().st_size} bytes)")
    print(f"BUILT docs/index.html ({HTML_PATH.stat().st_size} bytes)")
    print(f"BUILT docs/404.html ({NOTFOUND_PATH.stat().st_size} bytes)")
    print(f"BUILT local AWESOME_COMMENT_LINKS.md ({comment_md.stat().st_size} bytes)")

if __name__ == "__main__":
    main()
