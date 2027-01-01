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
from hashlib import sha256
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
GTM_HEAD = (SCRIPT_DIR / "gtm.html").read_text(encoding="utf8").strip()
ANALYTICS = (SCRIPT_DIR / "analytics.js").read_text(encoding="utf8").strip()
GTM_FRAME = ('<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=GTM-TWMX5Q8W" '
             'height="0" width="0" style="display:none;visibility:hidden" title="Google Tag Manager"></iframe></noscript>')
DATA_PATH = REPO_ROOT / "data" / "repos.json"
README_PATH = REPO_ROOT / "README.md"
DOCS_DIR = REPO_ROOT / "docs"
HTML_PATH = DOCS_DIR / "index.html"
NOJEKYLL_PATH = DOCS_DIR / ".nojekyll"

SITE_URL = "https://techcraft-official.github.io/awesome-engineering/"
GH_REPO_URL = "https://github.com/techcraft-official/awesome-engineering"
MEMBERSHIP_URL = "https://www.patreon.com/cw/techcraft_official/membership"
GH_ORG_URL = "https://github.com/techcraft-official"

DI_CTA_URL = "https://www.patreon.com/posts/155821288?collection=2114789"

DI_URLS = {
    "AI": ("AI-Proof Engineer", "https://www.patreon.com/collection/2160616"),
    "INT": ("System Design Interview", "https://www.patreon.com/collection/2126081"),
    "API":  ("API Design Patterns", "https://www.patreon.com/collection/2291707"),
    "DS":   ("Distributed Systems", "https://www.patreon.com/collection/2318606"),
    "HOME": ("TechCraft Dev Insider (Backend P01 · VI)", DI_CTA_URL),
    "BE":   ("Backend Internals (Dev Insider)", "https://www.patreon.com/collection/2114789"),
    "DBI":  ("Database Internals (Dev Insider)", "https://www.patreon.com/collection/2115129"),
    "PDD":  ("Production Database Design (Dev Insider · P1–P35)", "https://www.patreon.com/collection/2489303"),
    "DBO":  ("Database Optimization (Dev Insider)", "https://www.patreon.com/collection/2555584"),
    "ES":   ("Event Sourcing & CQRS (Dev Insider · P1–P30)", "https://www.patreon.com/collection/2388709"),
    "DA":   ("Data Architecture (Dev Insider · P1–P20)", "https://www.patreon.com/collection/2451327"),
}

PAYMENT_EN = "https://dub.sh/payment-udemy-en"
UD_URLS = {
    "PAY": ("Payment System (Udemy)", "https://dub.sh/payment-udemy"),
    "BE":  ("Backend Engineering for Production (Udemy, VI)", "https://dub.sh/backend-udemy"),
    "DBI": ("Database Internals (Udemy, VI)", "https://dub.sh/database-udemy"),
    "PDD": ("Production Database Design (Udemy, VI)", "https://dub.sh/db-design-udemy"),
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


def apply_routes(payload):
    routes = json.loads((DATA_PATH.parent / "guide_routes.json").read_text(encoding="utf8"))
    curriculum = json.loads((DATA_PATH.parent / "lessons.json").read_text(encoding="utf8"))
    payload["paths"] = curriculum["paths"]
    previews = json.loads((DATA_PATH.parent / "previews.json").read_text(encoding="utf8"))
    worked = json.loads((DATA_PATH.parent / "cases.json").read_text(encoding="utf8"))
    for repo in payload["repos"]:
        route = routes.get(repo["slug"], {})
        if repo["slug"] in previews:
            assert route.get("series", "HOME") != "HOME"
            repo["preview"] = previews[repo["slug"]]
        for locale, text in route.get("perspective", {}).items():
            repo["summary_" + locale] = text
        if "next_step" in route:
            repo["next_step"] = route["next_step"]
        if "practice" in route:
            repo["practice"] = route["practice"]
        if route.get("companion"):
            name = route["companion"]
            repo["related_tc_repo"] = dict(name=name, url="https://github.com/techcraft-official/" + name)
        if route.get("reading_url"):
            repo["reading_url"] = route["reading_url"]
        for locale, (headline, _) in route.get("social", {}).items():
            repo["title_" + locale] = headline
        if "reading_label" in route:
            for locale in ("vi", "en"):
                repo["read_first_" + locale] = route["reading_label"][locale]
        if "discussion" in route:
            repo["discussion"] = route["discussion"]
        if repo["slug"] == "api-guidelines":
            repo["read_first_en"] = "Azure REST API Guidelines (Errors, Pagination, Long-Running Operations)"
            repo["read_first_vi"] = "Azure REST API Guidelines · lỗi, phân trang và tác vụ chạy lâu"
        lesson = curriculum["lessons"].get(repo["slug"], {})
        for language, prompt in lesson.get("scenario", {}).items():
            repo["scenario_" + language] = prompt
        for part in ("hint", "mistake", "limit", "exercise"):
            if part in lesson:
                repo["discussion" if part == "hint" else part] = lesson[part]
        if repo["slug"] in worked:
            repo["worked"] = worked[repo["slug"]]
        key = route.get("series", "HOME")
        label, url = DI_URLS[key]
        if "follow_up" in route:
            repo["follow_up"] = route["follow_up"]
            url = route["follow_up"]["url"]
        # A lesson may point to a more specific course without changing its Dev Insider series.
        course = route.get("udemy") or {"DBO": "DBI", "DBI": "DBI", "PDD": "PDD", "BE": "BE"}.get(key)
        ud_label, ud_url = UD_URLS[course] if course else (
            "Udemy video courses", "https://techcraft-official.github.io/#udemy")
        repo["funnel"].update(di_key=key, di_label=label, di_url=url, ud_label=ud_label, ud_url=ud_url)
    return payload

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
            if key.lower() == "github/spec-kit":
                summary_vi = "Khách muốn hủy đơn. Đơn đã đóng gói có được hủy không? Trước khi nhờ AI viết code, hãy chốt hai trường hợp cho phép và một trường hợp phải từ chối."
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
                    "di_key": di_key,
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
    apply_routes(payload)
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    DATA_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return payload

def md_escape(s: str) -> str:
    return s.replace("|", "\\|").replace("\n", " ").strip()

def anchor_for(cat_id: str, name_en: str, count: int) -> str:
    # Match GitHub's github-slugger exactly: drop punctuation WITHOUT collapsing spaces,
    # then convert each space 1-for-1 to '-' (so ' & ' becomes '--').
    raw = f"{name_en} ({count})".strip().lower()
    slug = re.sub(r"[^a-z0-9 _-]+", "", raw)
    return slug.replace(" ", "-")

def build_readme(payload: dict) -> str:
    repos = payload["repos"]
    cats = payload["categories"]
    by_cat: dict[str, list[dict]] = {c["id"]: [] for c in cats}
    for r in repos:
        by_cat[r["category_id"]].append(r)

    lines = [
        f"# Awesome Engineering — {len(repos)} High-Signal Repositories for Production Engineers",
        "",
        f"**[Tiếng Việt · 101 bài thực hành]({SITE_URL}vi/?utm_source=github)** · **[English · 101 guides]({SITE_URL}en/?utm_source=github)**",
        "",
        "> A curated, production-first directory of repositories worth your time — complete with **exact \"Start Here\" entry points** and **real-world thought experiments** from **TechCraft**.",
        "",
        f"**[Thử {len(PLAYGROUNDS)} bài tương tác](https://techcraft-official.github.io/vi/?utm_source=github#labs)** · **[Explore {len(PLAYGROUNDS)} interactive challenges](https://techcraft-official.github.io/en/?utm_source=github#labs)**",
        "",
        "**[Try one in 5 minutes · Connection pool](https://techcraft-official.github.io/playgrounds/connection-pool/en/?utm_source=github)**",
        "",
        f"**[TechCraft Open-Source Org]({GH_ORG_URL})** · **[Contribute](./CONTRIBUTING.md)**",
        "",
        f"**Try a lesson** · [Cache invalidation]({SITE_URL}repo/system-design-primer/?utm_source=github) · [Buffer pool eviction]({SITE_URL}repo/bustub/?utm_source=github) · [Tracing]({SITE_URL}repo/opentelemetry-demo/?utm_source=github)",
        "",
        "[Đơn Pending · Thử webhook](https://techcraft-official.github.io/cases/payment-pending/vi/?utm_source=github&utm_medium=referral&utm_campaign=production-cases) · [Replay a payment webhook](https://techcraft-official.github.io/cases/payment-pending/en/?utm_source=github&utm_medium=referral&utm_campaign=production-cases)",
        "",
        "[Chạy 6 lab bằng Python](https://github.com/techcraft-official/production-incident-handbook/tree/main/production-failure-labs) · [Run the six labs](https://github.com/techcraft-official/production-incident-handbook/blob/main/production-failure-labs/README.en.md) · Cache stampede · 8 → 1 lượt đọc nguồn trong mô hình thử nghiệm / origin reads in the simulation.",
        "",
        "[Cách chọn repo và 7 mẫu miễn phí](./REVIEW.md) · [Review method and 7 free templates](./REVIEW.en.md)",
        "",
        "**Ví dụ · Worked example**",
        "",
        "Đơn đã đóng gói có được hủy? Nếu mốc chốt là lúc bàn giao cho hãng vận chuyển, hãy kiểm tra cả trường hợp hai lệnh đến cùng lúc. "
        f"[Thử 3 ca hủy đơn]({SITE_URL}repo/spec-kit/vi/?utm_source=github) · "
        f"[Test three cancellations before and after carrier handoff]({SITE_URL}repo/spec-kit/en/?utm_source=github)",
        "",
        "Star là số liệu tại lần kiểm tra từng repo. · Star counts are snapshots from each repository review.",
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
            if r.get("reading_url"):
                start = f"[{start}]({r['reading_url']})"
            deep_url = f"{SITE_URL}repo/{r['slug']}/"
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
        f"- **TechCraft Dev Insider (Patreon · articles in Vietnamese):** [{DI_URLS['HOME'][0]}]({DI_URLS['HOME'][1]}) · [Backend Internals]({DI_URLS['BE'][1]}) · [Database Internals]({DI_URLS['DBI'][1]}) · [Database Optimization]({DI_URLS['DBO'][1]})",
        f"- **Video Courses on Udemy:** [{UD_URLS['BE'][0]}]({UD_URLS['BE'][1]}) · [{UD_URLS['DBI'][0]}]({UD_URLS['DBI'][1]}) · [{UD_URLS['PDD'][0]}]({UD_URLS['PDD'][1]}) · Payment System [EN]({PAYMENT_EN}) / [VI]({UD_URLS['PAY'][1]})",
        "",
        "### Community & Contributions",
        "",
        "Found a high-signal repository with a clear \"Start Here\" path? Read [CONTRIBUTING.md](./CONTRIBUTING.md) and open an issue or pull request.",
        "",
        f"YouTube: [TechCraft Official](https://www.youtube.com/@TechCraftOfficial?source=github) · Facebook: [TechCraft](https://www.facebook.com/techcraft.official?source=github) · Threads / IG: `@techcraft7.official` · [All 8 Official Channels](https://techcraft-official.github.io/#channels) · License: [MIT](./LICENSE)",
        "",
    ])
    return "\n".join(lines)

COURSES = (
    ('https://dub.sh/backend-udemy', 'Udemy: Backend Engineering (VI)', 'Udemy: Backend Engineering'),
    ('https://dub.sh/database-udemy', 'Udemy: Database Internals (VI)', 'Udemy: Database Internals'),
    ('https://dub.sh/db-design-udemy', 'Udemy: Production DB Design (VI)', 'Udemy: Prod DB Design'),
    (UD_URLS["PAY"][1], 'Udemy: Payment System (EN)', 'Udemy: Payment System'),
)


def site_header(hub_url, total, cat_count, lang="", switches=""):
    """Directory controls run in place. Standalone learning paths use native links."""
    vi = lang == "vi"
    switcher = """        <div class="seg-control" role="group" aria-label="Language switch">
          <button type="button" id="btn-en" class="active">EN</button>
          <button type="button" id="btn-vi">VI</button>
        </div>"""
    theme_attrs = ' aria-label="Toggle theme" title="Toggle theme"'
    tablist = ' role="tablist"'
    tab_end = "</button>"
    dir_open = '<button type="button" class="gh-tab active" id="tab-dir" role="tab" aria-selected="true" aria-controls="directory-section">'
    pillars_open = '<button type="button" class="gh-tab" id="tab-pillars" role="tab" aria-selected="false" aria-controls="pillars-view">'
    if lang:
        switcher = f'<nav class="seg-control path-lang" aria-label="{"Ngôn ngữ" if vi else "Language"}">{switches}</nav>'
        theme_attrs = ' hidden aria-label="Đổi giao diện"' if vi else ' hidden aria-label="Change theme"'
        tablist = ""
        tab_end = "</a>"
        dir_open = f'<a class="gh-tab active" id="tab-dir" href="{SITE_URL}{lang}/" aria-current="location">'
        pillars_open = f'<a class="gh-tab" id="tab-pillars" href="{SITE_URL}{lang}/?tab=pillars">'
    return f"""  <header class="gh-header">
    <div class="gh-header-inner">
      <div class="gh-crumb">
        <a href="{hub_url}" id="brand-home" class="gh-brand-link">
          <img class="gh-logo" src="/awesome-engineering/assets/techcraft-logo.png" alt="TechCraft" />
          <span>techcraft-official</span>
        </a>
        <span class="label-pill" id="hub-pill">Engineering Hub</span>
      </div>
      <div class="gh-header-right">
        <button type="button" class="gh-theme-btn" id="btn-theme"{theme_attrs}></button>
{switcher}
        <a class="gh-star-btn" href="{GH_REPO_URL}" target="_blank" rel="noopener noreferrer" id="btn-star" aria-label="Star awesome-engineering on GitHub">
          <svg class="ico ico-sm" viewBox="0 0 16 16"><path d="M8 .25a.75.75 0 0 1 .673.418l1.882 3.815 4.21.612a.75.75 0 0 1 .416 1.279l-3.046 2.97.719 4.192a.751.751 0 0 1-1.088.791L8 12.347l-3.766 1.98a.75.75 0 0 1-1.088-.79l.72-4.194L.818 6.374a.75.75 0 0 1 .416-1.28l4.21-.611L7.327.668A.75.75 0 0 1 8 .25Z"></path></svg>
          <span id="star-label">{"Star trên GitHub ↗" if vi else "Star on GitHub ↗"}</span>
        </a>
      </div>
    </div>
  </header>

  <nav class="gh-tabs" aria-label="TechCraft navigation">
    <div class="gh-tabs-inner"{tablist}>
      <a class="gh-tab" id="tab-overview" href="{hub_url}">
        <svg class="ico" viewBox="0 0 16 16"><path d="M6.906.664a1.749 1.749 0 0 1 2.187 0l5.25 4.2c.415.332.657.835.657 1.367v7.019A1.75 1.75 0 0 1 13.25 15h-3.5a.75.75 0 0 1-.75-.75V9H7v5.25a.75.75 0 0 1-.75.75h-3.5A1.75 1.75 0 0 1 1 13.25V6.23c0-.531.242-1.034.657-1.366l5.25-4.2Z"></path></svg>
        <span id="tab-overview-lbl">{"Tổng quan" if vi else "Overview"}</span>
      </a>
      {dir_open}
        <svg class="ico" viewBox="0 0 16 16"><path d="M2 2.5A2.5 2.5 0 0 1 4.5 0h8.75a.75.75 0 0 1 .75.75v12.5a.75.75 0 0 1-.75.75h-2.5a.75.75 0 0 1 0-1.5h1.75v-2h-8a1 1 0 0 0-.714 1.7.75.75 0 1 1-1.072 1.05A2.495 2.495 0 0 1 2 11.5Zm10.5-1h-8a1 1 0 0 0-1 1v6.708A2.486 2.486 0 0 1 4.5 9h8ZM5 12.25a.25.25 0 0 1 .25-.25h3.5a.25.25 0 0 1 .25.25v3.25a.25.25 0 0 1-.4.2l-1.45-1.087a.249.249 0 0 0-.3 0L5.4 15.7a.25.25 0 0 1-.4-.2Z"></path></svg>
        <span id="tab-dir-lbl">{"Danh bạ" if vi else "Directory"}</span>
        <span class="counter">{total}</span>
      {tab_end}
      {pillars_open}
        <svg class="ico" viewBox="0 0 16 16"><path d="M1 2.5A1.5 1.5 0 0 1 2.5 1h3A1.5 1.5 0 0 1 7 2.5v3A1.5 1.5 0 0 1 5.5 7h-3A1.5 1.5 0 0 1 1 5.5Zm8 0A1.5 1.5 0 0 1 10.5 1h3A1.5 1.5 0 0 1 15 2.5v3A1.5 1.5 0 0 1 13.5 7h-3A1.5 1.5 0 0 1 9 5.5Zm-8 8A1.5 1.5 0 0 1 2.5 9h3A1.5 1.5 0 0 1 7 10.5v3A1.5 1.5 0 0 1 5.5 15h-3A1.5 1.5 0 0 1 1 13.5Zm8 0A1.5 1.5 0 0 1 10.5 9h3a1.5 1.5 0 0 1 1.5 1.5v3a1.5 1.5 0 0 1-1.5 1.5h-3A1.5 1.5 0 0 1 9 13.5Z"></path></svg>
        <span id="tab-pil-lbl">{"Trụ cột" if vi else "Pillars"}</span>
        <span class="counter">{cat_count}</span>
      {tab_end}
      <a class="gh-tab gh-tab-org" href="https://github.com/techcraft-official" target="_blank" rel="noopener noreferrer">
        <svg class="ico" viewBox="0 0 16 16"><path d="M8 0c4.42 0 8 3.58 8 8a8.013 8.013 0 0 1-5.45 7.59c-.4.08-.55-.17-.55-.38 0-.27.01-1.13.01-2.2 0-.75-.25-1.23-.54-1.48 1.78-.2 3.65-.88 3.65-3.95 0-.88-.31-1.59-.82-2.15.08-.2.36-1.02-.08-2.12 0 0-.67-.22-2.2.82-.64-.18-1.32-.27-2-.27-.68 0-1.36.09-2 .27-1.53-1.03-2.2-.82-2.2-.82-.44 1.1-.16 1.92-.08 2.12-.51.56-.82 1.28-.82 2.15 0 3.06 1.86 3.75 3.64 3.95-.23.2-.44.55-.51 1.07-.46.21-1.61.55-2.33-.66-.15-.24-.6-.83-1.23-.82-.67.01-.27.38.01.53.34.19.73.9.82 1.13.16.45.68 1.31 2.69.94 0 .67.01 1.3.01 1.49 0 .21-.15.45-.55.38A7.995 7.995 0 0 1 0 8c0-4.42 3.58-8 8-8Z"></path></svg>
        <span id="tab-org-lbl">GitHub Org ↗</span>
      </a>
      <a class="gh-tab gh-tab-di" href="{MEMBERSHIP_URL}" target="_blank" rel="noopener noreferrer">
        <svg class="ico" viewBox="0 0 16 16"><path d="M0 1.75A.75.75 0 0 1 .75 1h4.253c1.227 0 2.317.59 3 1.501A3.743 3.743 0 0 1 11.006 1h4.245a.75.75 0 0 1 .75.75v10.5a.75.75 0 0 1-.75.75h-4.507a2.25 2.25 0 0 0-1.591.659l-.622.621a.75.75 0 0 1-1.06 0l-.622-.621A2.25 2.25 0 0 0 5.258 13H.75a.75.75 0 0 1-.75-.75Z"></path></svg>
        <span id="tab-di-lbl">Dev Insider ↗</span>
      </a>
      <a class="gh-tab gh-tab-ud" id="tab-udemy" href="{hub_url}#udemy">
        <svg class="ico" viewBox="0 0 16 16"><path d="M8 0a8 8 0 1 1 0 16A8 8 0 0 1 8 0ZM1.5 8a6.5 6.5 0 1 0 13 0 6.5 6.5 0 0 0-13 0Zm4.879-2.773 4.264 2.559a.25.25 0 0 1 0 .428l-4.264 2.559A.25.25 0 0 1 6 10.559V5.442a.25.25 0 0 1 .379-.215Z"></path></svg>
        <span id="tab-udemy-lbl">{"Udemy" if lang else "Udemy Courses"}</span>
        <span class="counter">{len(COURSES)}</span>
      </a>
    </div>
  </nav>"""


def course_url(url, lang):
    return PAYMENT_EN if lang == "en" and url == UD_URLS["PAY"][1] else url


def product_box(hub_url, lang=""):
    vi = lang == "vi"
    links = "".join(
        f'<a class="sb-ud-link" href="{course_url(url, lang)}" target="_blank" rel="noopener noreferrer">'
        f'<span>{html.escape(vn if vi else en)}</span><span>↗</span></a>'
        for url, en, vn in COURSES
    ) if lang else ""
    return f"""      <div class="sb-section sb-products">
        <div class="sb-cta-box">
          <h2 class="sb-title" id="sb-eco-h">{"Hệ sinh thái đào sâu" if vi else "Deep-Dive Ecosystem"}</h2>
          <a class="btn btn-insider-solid" id="sb-di-cta" href="{DI_CTA_URL}" target="_blank" rel="noopener noreferrer">{"Đọc miễn phí · Backend P01 ↗" if vi else "Read Backend P01 (VI) ↗"}</a>
          <div class="sb-ud-head"><span id="sb-ud-h">{"Khóa học Udemy" if vi else "Udemy Courses"}</span><span class="label-pill label-pill-offer" id="sb-ud-offer">{len(COURSES)} {"khóa học" if vi else "courses"}</span></div>
          <div class="sb-ud-list" id="sb-ud-links">{links}</div>
          <a class="btn btn-sm" id="sb-open-about" href="{hub_url}#channels" style="width:100%;">{"TechCraft · 8 kênh chính thức →" if vi else "TechCraft · 8 Official Channels →"}</a>
        </div>
      </div>"""


PLAYGROUNDS = json.loads((DATA_PATH.parent / "playgrounds.json").read_text(encoding="utf8"))


def build_html(payload: dict, locale: str = "") -> str:
    topics = json.loads((REPO_ROOT / "data/search_topics.json").read_text(encoding="utf8"))
    groups = json.loads((REPO_ROOT / "data/insider_collections.json").read_text(encoding="utf8"))
    resources = [item + topics[str(item[0])] for group in groups for item in group[2]]
    slugs = {row["slug"] for row in payload["repos"]}
    if any(row[4] not in slugs for row in resources):
        raise ValueError("Unknown practice guide in search_topics")
    courses = [[name, UD_URLS[key][1], collection, topics[str(collection)][0]]
               for key, name, collection in [("BE","Backend Engineering",2114789),
                   ("DBI","Database Internals",2115129),("PDD","Production Database Design",2489303),
                   ("PAY","Payment System",2186651)]]
    course_rows = "\n".join(
        '        { url: "%s", en: "%s", vi: "%s" },' % course for course in COURSES
    )
    safe_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    total = payload["total_repos"]
    cat_count = len(payload["categories"])
    hub_url = "https://techcraft-official.github.io/"
    language = locale or "en"
    page_url = SITE_URL + (locale + "/" if locale else "")
    page_title = "101 bài tập thực tế từ GitHub · TechCraft" if language == "vi" else "101 GitHub engineering exercises · TechCraft"
    description = "Tìm tài liệu gốc, thử giải 101 tình huống thực tế và khám phá 18 lộ trình kỹ thuật." if language == "vi" else "Find original sources and tackle 101 production scenarios across 18 learning paths."
    card = SITE_URL + "assets/social/directory-" + language + ".jpg"
    return f"""<!DOCTYPE html>
<html lang="{language}">
<head>
  <meta charset="UTF-8" />
  {GTM_HEAD}
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{page_title}</title>
  <meta name="description" content="{description}" />
  <link rel="canonical" href="{page_url}" />
  <link rel="alternate" hreflang="vi" href="{SITE_URL}vi/" />
  <link rel="alternate" hreflang="en" href="{SITE_URL}en/" />
  <link rel="alternate" hreflang="x-default" href="{SITE_URL}" />
  <meta property="og:title" content="{page_title}" />
  <meta property="og:description" content="{description}" />
  <meta property="og:image" content="{card}" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta property="og:locale" content="{"vi_VN" if language == "vi" else "en_US"}" />
  <meta property="og:url" content="{page_url}" />
  <meta property="og:type" content="website" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:image" content="{card}" />
  <link rel="icon" type="image/png" href="/awesome-engineering/assets/techcraft-logo.png" />
  <script>(function(){{try{{var t=localStorage.getItem("tc_theme");if(t==="light"||t==="dark"){{document.documentElement.setAttribute("data-theme",t);}}}}catch(_){{}}}})();</script>
  <style>
    :root {{
      color-scheme: dark;
      --hero-bg: linear-gradient(180deg, rgba(22, 27, 34, 0.92) 0%, rgba(13, 17, 23, 1) 100%);
      --hero-stats-bg: rgba(1, 4, 9, 0.35);
      --spot-next-bg: linear-gradient(135deg, rgba(31, 111, 235, 0.16) 0%, rgba(22, 27, 34, 0.96) 58%, rgba(210, 153, 34, 0.10) 100%);
      --spot-next-h-fg: #f0f6fc;
      --spot-next-d-fg: #c9d1d9;
      --spot-badge-bg: rgba(56, 139, 253, 0.18);
      --spot-badge-border: rgba(88, 166, 255, 0.55);
      --spot-badge-fg: #79c0ff;
      --udemy-hl-bg: rgba(210, 153, 34, 0.15);
      --udemy-hl-hover-bg: rgba(210, 153, 34, 0.25);
      --udemy-hl-border: rgba(227, 179, 65, 0.55);
      --udemy-hl-fg: #f2cc60;
      --udemy-hl-hover-fg: #fae17d;
      --insider-bg: rgba(56, 139, 253, 0.14);
      --insider-hover-bg: rgba(56, 139, 253, 0.24);
      --insider-border: rgba(56, 139, 253, 0.55);
      --insider-fg: #79c0ff;
      --insider-hover-fg: #a5d6ff;
      --insider-solid-bg: #1f6feb;
      --insider-solid-hover: #388bfd;
      --learn-di-bg: linear-gradient(180deg, rgba(31, 111, 235, 0.11) 0%, var(--canvas-default) 52%);
      --learn-ud-bg: linear-gradient(180deg, rgba(210, 153, 34, 0.09) 0%, var(--canvas-default) 52%);
      --alert-bg: rgba(22, 27, 34, 0.55);
      --row-hover: rgba(22, 27, 34, 0.6);
      --tab-hover: rgba(177, 186, 196, 0.08);
      --counter-bg: rgba(110, 118, 129, 0.35);
      --pill-accent-fg: #79c0ff;
      --pill-planned-fg: #e3b341;
      --path-dir-fg: #56d364;
      --path-dir-hover-fg: #7ee787;
      --path-di-fg: #79c0ff;
      --path-di-hover-fg: #a5d6ff;
      --star-ico: #e3b341;
      --toast-shadow: 0 8px 24px rgba(1, 4, 9, 0.7);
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
    html[data-theme="light"] {{
      color-scheme: light;
      --canvas-inset: #f6f8fa;
      --canvas-default: #ffffff;
      --canvas-subtle: #f6f8fa;
      --border-default: #d0d7de;
      --border-muted: #d8dee4;
      --fg-default: #1f2328;
      --fg-muted: #656d76;
      --fg-subtle: #6e7781;
      --accent-fg: #0969da;
      --accent-emphasis: #0969da;
      --success-emphasis: #1f883d;
      --success-emphasis-hover: #1a7f37;
      --success-fg: #1a7f37;
      --attention-fg: #9a6700;
      --attention-subtle: #fff8c5;
      --attention-border: rgba(212, 167, 44, 0.55);
      --done-underline: #fd8c73;
      --btn-bg: #f6f8fa;
      --btn-hover-bg: #eaeef2;
      --btn-border: rgba(31, 35, 40, 0.15);
      --btn-hover-border: #8c959f;
      --topic-bg: #ddf4ff;
      --topic-fg: #0969da;
      --topic-hover-bg: #0969da;
      --hero-bg: linear-gradient(180deg, #f6f8fa 0%, #ffffff 100%);
      --hero-stats-bg: #f6f8fa;
      --spot-next-bg: linear-gradient(135deg, #edf6ff 0%, #f6f8fa 58%, #fff8e6 100%);
      --spot-next-h-fg: #1f2328;
      --spot-next-d-fg: #424a53;
      --spot-badge-bg: #ddf4ff;
      --spot-badge-border: rgba(9, 105, 218, 0.35);
      --spot-badge-fg: #0969da;
      --udemy-hl-bg: #fff8c5;
      --udemy-hl-hover-bg: #fae17d;
      --udemy-hl-border: #d4a72c;
      --udemy-hl-fg: #7d4e00;
      --udemy-hl-hover-fg: #5c3800;
      --insider-bg: #ddf4ff;
      --insider-hover-bg: #b6e3ff;
      --insider-border: rgba(9, 105, 218, 0.45);
      --insider-fg: #0969da;
      --insider-hover-fg: #0550ae;
      --insider-solid-bg: #0969da;
      --insider-solid-hover: #0550ae;
      --learn-di-bg: linear-gradient(180deg, rgba(9, 105, 218, 0.06) 0%, #ffffff 52%);
      --learn-ud-bg: linear-gradient(180deg, rgba(212, 167, 44, 0.10) 0%, #ffffff 52%);
      --alert-bg: #f6f8fa;
      --row-hover: #f6f8fa;
      --tab-hover: rgba(208, 215, 222, 0.32);
      --counter-bg: rgba(175, 184, 193, 0.32);
      --pill-accent-fg: #0969da;
      --pill-planned-fg: #9a6700;
      --path-dir-fg: #1a7f37;
      --path-dir-hover-fg: #116329;
      --path-di-fg: #0969da;
      --path-di-hover-fg: #0550ae;
      --star-ico: #bf8700;
      --toast-shadow: 0 8px 24px rgba(31, 35, 40, 0.14);
    }}
    * {{ box-sizing: border-box; }}
    html {{ overflow-y: scroll; scrollbar-gutter: stable; scroll-behavior: smooth; }}
    html, body {{
      margin: 0; padding: 0;
      background: var(--canvas-default);
      color: var(--fg-default);
      font-family: var(--sans);
      font-size: 14px;
      line-height: 1.5;
      -webkit-font-smoothing: antialiased;
    }}
    a, button {{ touch-action: manipulation; }}
    a {{ color: var(--accent-fg); text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    :focus-visible {{ outline: 2px solid var(--accent-fg); outline-offset: 2px; border-radius: 4px; }}
    .ico {{ width: 16px; height: 16px; fill: currentColor; flex-shrink: 0; display: inline-block; vertical-align: text-bottom; }}
    .ico-sm {{ width: 14px; height: 14px; }}

    /* ===== SHARED GLOBAL SHELL (Header, Nav, Footer) ===== */
    .gh-header {{ background: var(--canvas-inset); border-bottom: 1px solid var(--border-muted); }}
    .gh-header-inner {{
      max-width: 1280px; margin: 0 auto; padding: 12px 24px; min-height: 56px;
      display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
    }}
    .gh-crumb {{ display: flex; align-items: center; gap: 8px; min-width: 0; font-size: 14px; flex-wrap: wrap; }}
    .gh-brand-link {{ display: inline-flex; align-items: center; gap: 8px; color: var(--fg-default); font-weight: 600; text-decoration: none; }}
    .gh-brand-link:hover {{ color: var(--fg-default); text-decoration: none; opacity: 0.92; }}
    .gh-logo {{ width: 28px; height: 28px; border-radius: 6px; border: 1px solid var(--border-default); flex-shrink: 0; display: block; }}
    .label-pill {{
      display: inline-flex; align-items: center;
      font-size: 12px; font-weight: 500; line-height: 18px;
      padding: 0 7px; border-radius: 999px;
      border: 1px solid var(--border-default); color: var(--fg-muted);
      white-space: nowrap;
    }}
    .label-pill-accent {{
      border-color: var(--insider-border); color: var(--pill-accent-fg); background: var(--insider-bg);
    }}
    .label-pill-planned {{
      border-color: var(--udemy-hl-border); color: var(--pill-planned-fg); background: var(--udemy-hl-bg);
    }}
    .label-pill-offer {{
      border-color: rgba(63, 185, 80, 0.5); color: var(--path-dir-fg); background: rgba(46, 160, 67, 0.14); font-weight: 600;
    }}
    .gh-header-right {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
    .seg-control {{
      display: inline-flex; border: 1px solid var(--border-default); border-radius: 6px; overflow: hidden; height: 32px; background: var(--btn-bg);
    }}
    .seg-control button {{
      border: 0; background: transparent; color: var(--fg-muted);
      padding: 0 10px; font-size: 12px; font-weight: 600; cursor: pointer; display: inline-flex; align-items: center; gap: 5px;
      font-family: var(--sans);
    }}
    .seg-control button + button {{ border-left: 1px solid var(--border-default); }}
    .seg-control button:hover {{ color: var(--fg-default); background: var(--btn-hover-bg); }}
    .seg-control button.active {{ background: var(--accent-emphasis); color: #ffffff; }}
    .gh-theme-btn {{
      display: inline-flex; align-items: center; justify-content: center;
      width: 32px; height: 32px; padding: 0; border-radius: 6px;
      border: 1px solid var(--border-default); background: var(--btn-bg); color: var(--fg-muted);
      cursor: pointer; flex-shrink: 0; transition: background 0.12s ease, border-color 0.12s ease, color 0.12s ease;
    }}
    .gh-theme-btn:hover {{ background: var(--btn-hover-bg); border-color: var(--btn-hover-border); color: var(--fg-default); }}
    .gh-star-btn {{
      display: inline-flex; align-items: center; gap: 6px; height: 32px; padding: 0 11px;
      border-radius: 6px; border: 1px solid var(--border-default); background: var(--btn-bg);
      color: var(--fg-default); font-size: 12px; font-weight: 500; white-space: nowrap;
      transition: background 0.12s ease, border-color 0.12s ease; text-decoration: none;
    }}
    .gh-star-btn .ico {{ color: var(--star-ico); }}
    .gh-star-btn:hover {{ text-decoration: none; border-color: var(--btn-hover-border); background: var(--btn-hover-bg); color: var(--fg-default); }}

    .gh-tabs {{ position: relative; background: var(--canvas-inset); border-bottom: 1px solid var(--border-default); }}
    .gh-tabs-inner {{
      max-width: 1280px; margin: 0 auto; padding: 0 24px; height: 43px;
      display: flex; align-items: center; gap: 6px; overflow-x: auto; -webkit-overflow-scrolling: touch;
      scrollbar-width: none;
    }}
    .gh-tabs-inner::-webkit-scrollbar {{ display: none; }}
    .gh-tab {{
      display: inline-flex; align-items: center; gap: 7px; height: 43px;
      padding: 0 12px; margin: 0; font-family: var(--sans); font-size: 14px; line-height: 20px; font-weight: 400; color: var(--fg-default);
      border: 0; border-bottom: 2px solid transparent; white-space: nowrap; cursor: pointer;
      background: transparent; flex-shrink: 0; text-decoration: none;
    }}
    .gh-tab .ico {{ color: var(--fg-muted); }}
    .gh-tab:hover {{ text-decoration: none; background: var(--tab-hover); border-radius: 6px 6px 0 0; color: var(--fg-default); }}
    .gh-tab.active {{ font-weight: 600; border-bottom-color: var(--done-underline); }}
    .gh-tab.active .ico {{ color: var(--fg-default); }}
    .counter {{
      display: inline-block; padding: 0 6px; font-size: 12px; font-weight: 500; line-height: 18px;
      border-radius: 999px; background: var(--counter-bg); color: var(--fg-default);
    }}

    .gh-footer {{
      max-width: 1280px; margin: 0 auto; padding: 24px 24px 40px; border-top: 1px solid var(--border-muted);
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px;
      font-size: 12px; color: var(--fg-muted);
    }}
    .gh-footer-left {{ display: flex; align-items: center; gap: 10px; }}
    .gh-footer-left img {{ width: 20px; height: 20px; border-radius: 4px; opacity: 0.85; display: block; }}
    .gh-footer-links {{ display: flex; flex-wrap: wrap; gap: 14px; }}
    .gh-footer-links a {{ color: var(--fg-muted); }}
    .gh-footer-links a:hover {{ color: var(--accent-fg); }}

    @media (max-width: 960px) {{
      .gh-header-inner, .gh-tabs-inner {{ padding-left: 16px; padding-right: 16px; }}
    }}
    @media (max-width: 640px) {{
      .gh-header-inner {{ padding: 8px 12px; min-height: 0; gap: 6px; flex-wrap: nowrap; }}
      .gh-crumb {{ flex: 1; min-width: 0; flex-wrap: nowrap; font-size: 13px; gap: 6px; }}
      #hub-pill {{ display: none; }}
      .gh-header-right {{ width: auto; justify-content: flex-end; flex-shrink: 0; gap: 6px; flex-wrap: nowrap; }}
      #star-label {{ display: none; }}
      .gh-theme-btn {{ width: 36px; height: 36px; }}
      .gh-star-btn {{ padding: 0 9px; font-size: 12px; height: 36px; min-width: 36px; justify-content: center; }}
      .seg-control {{ height: 36px; }}
      .seg-control button {{ padding: 0 9px; font-size: 12px; }}
      .gh-logo {{ width: 24px; height: 24px; }}
      .gh-footer {{ padding: 20px 16px calc(36px + env(safe-area-inset-bottom)); }}
      .gh-footer-links a {{ padding: 6px 0; }}
    }}
    /* ===== END SHARED GLOBAL SHELL ===== */

    /* Main 2-column Layout (1280px unified) */
    .gh-page {{
      max-width: 1280px; margin: 0 auto; padding: 24px 24px 56px;
      display: grid; grid-template-columns: minmax(0, 1fr) 296px; gap: 24px; align-items: start;
    }}
    .gh-main {{ min-width: 0; }}

    /* Pillars Tab View (inside .gh-main) */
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

    /* Invalid Repo Notice Banner */
    .notice-banner {{
      display: none; align-items: center; justify-content: space-between; gap: 12px;
      margin-bottom: 14px; padding: 10px 14px; border-radius: 6px;
      background: var(--attention-subtle); border: 1px solid var(--attention-border);
      color: var(--fg-default); font-size: 13px;
    }}
    .notice-banner.open {{ display: flex; }}
    .notice-banner strong {{ font-family: var(--mono); font-size: 12.5px; color: var(--attention-fg); }}
    .notice-close {{
      width: 26px; height: 26px; border-radius: 6px; border: 1px solid transparent;
      background: transparent; color: var(--fg-muted); font-size: 17px; line-height: 1; cursor: pointer; flex-shrink: 0;
    }}
    .notice-close:hover {{ background: var(--btn-hover-bg); color: var(--fg-default); }}

    /* Remove early page-specific media queries (moved cleanly to the bottom of <style>) */

    /* Buttons (Primer) */
    .btn {{
      display: inline-flex; align-items: center; justify-content: center; gap: 6px;
      height: 32px; padding: 0 12px; border-radius: 6px;
      font-size: 13px; font-weight: 500; line-height: 20px;
      border: 1px solid var(--border-default); background: var(--btn-bg); color: var(--fg-default);
      cursor: pointer; white-space: nowrap; transition: background 0.12s ease, border-color 0.12s ease;
      max-width: 100%; font-family: var(--sans); text-decoration: none;
    }}
    .btn:hover {{ background: var(--btn-hover-bg); border-color: var(--btn-hover-border); text-decoration: none; color: var(--fg-default); }}
    .btn-sm {{ height: 28px; padding: 0 10px; font-size: 12px; }}
    .btn-primary {{
      background: var(--success-emphasis); border-color: var(--btn-border); color: #ffffff; font-weight: 600;
    }}
    .btn-primary:hover {{ background: var(--success-emphasis-hover); border-color: rgba(240, 246, 252, 0.18); color: #ffffff; }}
    .btn-insider {{
      background: var(--insider-bg); border-color: var(--insider-border); color: var(--insider-fg); font-weight: 600;
    }}
    .btn-insider:hover {{ background: var(--insider-hover-bg); border-color: var(--accent-fg); color: var(--insider-hover-fg); }}
    .btn-insider-solid {{
      height: 36px; padding: 0 15px; font-size: 13px; font-weight: 600;
      background: var(--insider-solid-bg); border-color: var(--btn-border); color: #ffffff;
      box-shadow: 0 1px 6px rgba(31, 111, 235, 0.35);
    }}
    .btn-insider-solid:hover {{ background: var(--insider-solid-hover); border-color: var(--accent-fg); color: #ffffff; }}
    .btn-udemy-hl {{
      height: 36px; padding: 0 15px; font-size: 13px; font-weight: 600;
      background: var(--udemy-hl-bg); border-color: var(--udemy-hl-border); color: var(--udemy-hl-fg);
    }}
    .btn-udemy-hl:hover {{ background: var(--udemy-hl-hover-bg); border-color: var(--attention-fg); color: var(--udemy-hl-hover-fg); }}

    /* Spotlight Box */
    #directory-section {{ scroll-margin-top: 16px; }}
    .spotlight {{
      display: none; margin-bottom: 18px; scroll-margin-top: 16px;
      border: 1px solid var(--border-default); border-radius: 6px; background: var(--canvas-default); overflow: hidden;
    }}
    .spotlight.open {{ display: block; }}
    .spot-head {{
      background: var(--canvas-subtle); border-bottom: 1px solid var(--border-default);
      padding: 12px 16px; display: flex; align-items: flex-start; justify-content: space-between; gap: 10px; flex-wrap: nowrap;
    }}
    .spot-head-left {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; min-width: 0; }}
    .spot-repo-name {{ font-family: var(--mono); font-size: 14px; font-weight: 600; color: var(--fg-default); word-break: break-word; }}
    .spot-star-tag {{ display: inline-flex; align-items: center; gap: 4px; font-size: 12px; font-family: var(--mono); color: var(--fg-muted); }}
    .spot-star-tag .ico {{ color: var(--star-ico); }}
    .spot-close {{
      width: 28px; height: 28px; border-radius: 6px; border: 1px solid transparent;
      background: transparent; color: var(--fg-muted); font-size: 18px; line-height: 1; cursor: pointer; flex-shrink: 0;
    }}
    .spot-close:hover {{ background: var(--btn-hover-bg); border-color: var(--border-default); color: var(--fg-default); }}
    .spot-body {{ padding: 20px; }}
    .spot-hero-grid {{
      display: grid; grid-template-columns: minmax(0, 1fr) 310px; gap: 18px; align-items: start; margin-bottom: 16px;
    }}
    .spot-hero-left {{ min-width: 0; }}
    .spot-title {{ margin: 0 0 14px; font-size: 19px; font-weight: 600; color: var(--fg-default); line-height: 1.35; letter-spacing: -0.01em; }}
    .spot-actions {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 0; }}
    .spot-og-wrap {{
      display: block; aspect-ratio: 2 / 1; border-radius: 8px; overflow: hidden;
      border: 1px solid var(--border-default); background: var(--canvas-subtle);
      transition: border-color 0.15s ease, transform 0.15s ease;
    }}
    .spot-og-wrap:hover {{ border-color: var(--accent-fg); transform: translateY(-1px); text-decoration: none; }}
    .spot-og-img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
    @media (max-width: 760px) {{
      .spot-hero-grid {{ grid-template-columns: 1fr; gap: 14px; }}
      .spot-og-wrap {{ max-width: 100%; }}
    }}

    .md-alert {{
      border-left: 3px solid var(--border-default); padding: 8px 14px; margin-bottom: 12px; border-radius: 0 6px 6px 0;
      background: var(--alert-bg);
    }}
    .md-alert:last-of-type {{ margin-bottom: 0; }}
    .md-alert-title {{ display: flex; align-items: center; gap: 7px; font-size: 13px; font-weight: 600; margin-bottom: 4px; }}
    .md-alert p {{ margin: 0; font-size: 13.5px; color: var(--fg-default); word-break: break-word; }}
    .md-alert .mono-path {{ font-family: var(--mono); font-size: 12.5px; color: var(--fg-default); word-break: break-word; }}
    .md-alert-tip {{ border-left-color: var(--success-fg); }}
    .md-alert-tip .md-alert-title {{ color: var(--success-fg); }}
    .md-alert-note {{ border-left-color: #2f81f7; }}
    .md-alert-note .md-alert-title {{ color: var(--accent-fg); }}
    .md-alert-important {{ border-left-color: var(--attention-fg); }}
    .md-alert-important .md-alert-title {{ color: var(--attention-fg); }}

    .spot-next-step {{
      position: relative;
      background: var(--spot-next-bg);
      border-top: 2px solid var(--accent-emphasis);
      border-left: 3px solid var(--accent-fg);
      box-shadow: inset 0 1px 0 rgba(88, 166, 255, 0.25);
      padding: 18px 20px;
    }}
    .spot-next-head {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; margin-bottom: 6px; }}
    .spot-next-badge {{
      display: inline-flex; align-items: center; gap: 5px;
      font-size: 11px; font-weight: 600; letter-spacing: 0.02em; text-transform: uppercase;
      padding: 2px 8px; border-radius: 999px;
      background: var(--spot-badge-bg); border: 1px solid var(--spot-badge-border); color: var(--spot-badge-fg);
    }}
    .spot-next-h {{ margin: 0; font-size: 15.5px; font-weight: 600; color: var(--spot-next-h-fg); }}
    .spot-next-d {{ margin: 0 0 14px; font-size: 13px; color: var(--spot-next-d-fg); line-height: 1.5; max-width: 760px; }}
    .spot-next-btns {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 10px; }}
    .spot-next-meta {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px; font-size: 12px; color: var(--fg-muted); }}

    /* README Intro Strip */
    .intro-box {{
      border: 1px solid var(--border-default); border-radius: 6px; margin-bottom: 16px; background: var(--canvas-default); overflow: hidden;
    }}
    .intro-head {{
      background: var(--canvas-subtle); border-bottom: 1px solid var(--border-default);
      padding: 9px 16px; display: flex; align-items: center; justify-content: space-between; gap: 10px;
      font-size: 12px; font-weight: 600; color: var(--fg-default);
    }}
    .intro-head > span:first-child {{ min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; display: inline-flex; align-items: center; }}
    .intro-head span.meta {{ font-weight: 400; color: var(--fg-muted); flex-shrink: 0; white-space: nowrap; }}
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
    .toolbar-search-wrap {{
      position: relative; flex: 1 1 220px; min-width: 0; display: flex; align-items: center;
      background: var(--canvas-default); border: 1px solid var(--border-default); border-radius: 6px;
      padding: 0 8px 0 10px; height: 32px; transition: border-color 0.15s ease;
    }}
    .toolbar-search-wrap:focus-within {{ border-color: var(--accent-fg); box-shadow: 0 0 0 2px rgba(31, 111, 235, 0.25); }}
    .toolbar-search-wrap .ico {{ color: var(--fg-muted); margin-right: 7px; }}
    .toolbar-search {{
      flex: 1; min-width: 0; border: 0; outline: 0; background: transparent;
      color: var(--fg-default); font-size: 13px; padding: 0;
    }}
    .toolbar-search:focus-visible {{ outline: none; }}
    .toolbar-search::placeholder {{ color: var(--fg-muted); }}
    .kbd-slash {{
      font-family: var(--mono); font-size: 11px; color: var(--fg-muted);
      border: 1px solid var(--border-default); border-radius: 4px; padding: 0 5px; line-height: 17px; flex-shrink: 0;
    }}
    @media (max-width: 960px) {{ .kbd-slash {{ display: none; }} }}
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
    .toolbar-meta-left {{ display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }}
    .btn-clear-filter {{
      display: none; align-items: center; gap: 4px; border: 1px solid var(--border-default);
      background: var(--canvas-default); color: var(--accent-fg); border-radius: 6px;
      padding: 2px 8px; font-size: 11.5px; font-weight: 500; cursor: pointer; font-family: var(--sans);
    }}
    .btn-clear-filter.show {{ display: inline-flex; }}
    .btn-clear-filter:hover {{ background: var(--btn-hover-bg); border-color: var(--btn-hover-border); }}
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
    .repo-row:hover {{ background: var(--row-hover); }}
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

    .sb-meta-inline {{
      display: flex; align-items: center; flex-wrap: wrap; gap: 6px; font-size: 12px; color: var(--fg-muted); margin-top: 4px;
    }}
    .sb-meta-inline a {{ color: var(--fg-muted); }}
    .sb-meta-inline a:hover {{ color: var(--accent-fg); }}
    .sb-cta-box {{
      border: 1px solid var(--border-default); border-top: 2px solid var(--accent-emphasis);
      border-radius: 8px; background: var(--spot-next-bg); padding: 14px;
      display: flex; flex-direction: column; gap: 9px;
    }}
    .sb-cta-box .sb-title {{ margin: 0; font-size: 13.5px; }}
    .sb-ud-head {{ display: flex; align-items: center; justify-content: space-between; gap: 6px; font-size: 12px; font-weight: 600; color: var(--fg-muted); margin-top: 2px; }}
    .sb-ud-list {{ display: flex; flex-direction: column; gap: 6px; }}
    .sb-ud-link {{
      display: flex; align-items: center; justify-content: space-between; gap: 6px;
      font-size: 12px; font-weight: 500; color: var(--udemy-hl-fg);
      background: var(--udemy-hl-bg); border: 1px solid var(--udemy-hl-border);
      border-radius: 6px; padding: 6px 9px; text-decoration: none;
    }}
    .sb-ud-link:hover {{ background: var(--udemy-hl-hover-bg); color: var(--udemy-hl-hover-fg); text-decoration: none; }}
    .sb-cta-box .btn-insider-solid {{ width: 100%; height: 34px; font-size: 12.5px; padding: 0 10px; }}

    .toast {{
      position: fixed; bottom: 20px; left: 50%; transform: translateX(-50%);
      background: var(--canvas-subtle); color: var(--success-fg); border: 1px solid rgba(63, 185, 80, 0.45);
      padding: 8px 16px; border-radius: 6px; font-size: 13px; font-weight: 500;
      box-shadow: var(--toast-shadow);
      opacity: 0; pointer-events: none; transition: opacity 0.18s ease; z-index: 60;
    }}
    .toast.show {{ opacity: 1; }}

    .spot-answer summary {{ min-height:40px; line-height:1.5; padding:9px 0; }}
    .practice {{ margin:12px 0; padding:12px; border:1px solid var(--border-default); border-radius:8px; line-height:1.5 }}
    .practice .btn,.insight-preview a {{ display:inline-flex; align-items:center; min-height:44px; white-space:normal; height:auto }}
    #spotlight .spot-next-btns .btn {{white-space:normal;height:auto;min-height:54px;overflow-wrap:anywhere;line-height:1.45}}
    #spotlight .spot-next-btns .btn:only-child {{grid-column:1/-1}}
    details.insight-preview {{ border:1px solid var(--border-default); border-radius:9px; padding:4px 14px; margin:14px 0; background:var(--canvas-subtle); line-height:1.55 }}
    details.insight-preview summary {{ color:var(--fg-default); min-height:52px; padding:10px 0; font-size:15px }}
    details.insight-preview summary small {{ color:var(--accent-fg); font-size:13px }}
    details.insight-preview a {{ display:flex; align-items:center; min-height:44px; padding-bottom:6px }}
    .lab-community summary {{ padding:12px 0; color:var(--fg-muted); cursor:pointer; min-height:44px; font-size:14px }}
    .lab-community a {{ display:inline-flex; padding:12px 0 }}
    #lab-next {{ overflow-wrap:anywhere; white-space:normal; line-height:1.4 }}
    #lab-success .lesson-tools {{ margin:10px 0 }}
    #lab-success textarea {{ width:100%; padding:8px; background:var(--canvas-default); color:var(--fg-default) }}
    .spot-answer + .spot-answer {{ margin-top:1px; padding-top:0; }}
    .spot-answer[open] p {{ padding-bottom:10px; }}
    .lesson-path {{ margin-top:14px; font-size:14px; }}
    .lesson-path span {{ color:var(--fg-muted); margin-left:8px; font-variant-numeric:tabular-nums; }}
    .lesson-path div,.lesson-tools,#shelf {{ display:flex; flex-wrap:wrap; align-items:center; gap:7px; }}
    .lesson-path div {{ margin-top:7px; }}
    .lesson-path a {{ padding:8px 11px; font-size:13px; border:1px solid var(--border-default); border-radius:6px; overflow-wrap:anywhere; }}
    .lesson-path a:hover,#save-lesson[aria-pressed=true] {{ background:var(--canvas-subtle); border-color:var(--accent-fg); color:var(--accent-fg); }}
    .lesson-tools .btn,.lesson-path a {{ min-height:40px; display:inline-flex; align-items:center; }}
    .spot-next-btns a:only-child {{ grid-column:1/-1; }}
    #shelf {{ scroll-margin-top:12px; }}
    .query-tips {{ display:flex;flex-wrap:wrap;gap:6px;margin:0 0 12px; }}
    .query-tips button {{ font:inherit;font-size:13px;min-height:36px;color:var(--accent-fg);background:var(--canvas-subtle);padding:4px 10px;border-radius:18px;border:1px solid var(--border-default);cursor:pointer; }}
    #shelf {{ margin:0 0 14px; padding:10px; border:1px solid var(--border-default); border-radius:8px; background:var(--canvas-subtle); font-size:14px; }}
    #shelf:empty,#shelf details:not([open]) > :not(summary) {{ display:none; }}
    #shelf #clear-history {{ white-space:normal; max-width:100%; }}
    #shelf summary {{ cursor:pointer; font-weight:600; padding:10px 6px; }}
    #shelf > details[open] {{ flex-basis:100%; order:1; border-top:1px solid var(--border-default); }}
    #shelf a {{ display:block; padding:10px 6px; overflow-wrap:anywhere; }}
    #shelf ol {{ padding-left:28px; }}
    #shelf .btn {{ min-height:40px; }}
    #surprise {{ margin-left:auto; }}
    @media(max-width:600px) {{
      #shelf {{ display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:4px; }}
      #shelf > details[open] {{ grid-column:1/-1; }}
      #shelf summary,#shelf .btn {{ font-size:13px; padding:10px 4px; white-space:normal; }}
      #surprise {{ margin:0; }}
      .lesson-path a {{ font-size:12px; }}
    }}
    /* Page-specific responsive rules (ALWAYS at the very bottom of <style>) */
    @media (max-width: 960px) {{
      .gh-page {{ grid-template-columns: minmax(0, 1fr); padding: 14px 16px 40px; }}
    }}
    @media (max-width: 680px) {{
      .pillars-grid {{ grid-template-columns: 1fr; }}
    }}
    @media (max-width: 480px) {{
      .spot-public-pill {{ display: none; }}
    }}
    @media (max-width: 640px) {{
      .intro-box {{ margin-bottom: 12px; }}
      .intro-head {{ padding: 7px 12px; }}
      .intro-body {{ padding: 12px 14px; }}
      .intro-body h1 {{ font-size: 17px; margin-bottom: 4px; }}
      .intro-body p {{ font-size: 12.5px; line-height: 1.4; }}
      .intro-bullets {{ gap: 5px; margin-top: 8px; }}
      .intro-bullets li {{ font-size: 11px; padding: 1px 7px; }}
      .repo-box-header {{ padding: 10px 12px; }}
      .toolbar-search-wrap {{ height: 40px; }}
      .toolbar-search {{ font-size: 16px; }}
      .gh-select {{ flex: 1 1 calc(50% - 4px); min-width: 0; height: 38px; font-size: 13px; }}
      .chips {{
        flex-wrap: nowrap; overflow-x: auto; -webkit-overflow-scrolling: touch;
        scrollbar-width: none; margin-top: 8px; gap: 6px; padding-bottom: 2px; padding-right: 20px;
        mask-image: linear-gradient(90deg, #000 90%, transparent);
        -webkit-mask-image: linear-gradient(90deg, #000 90%, transparent);
      }}
      .chips::-webkit-scrollbar {{ display: none; }}
      .chip {{ flex-shrink: 0; height: 34px; padding: 0 12px; font-size: 12.5px; }}
      .spot-head {{ padding: 10px 12px; }}
      .spot-close {{ width: 36px; height: 36px; font-size: 20px; }}
      .spot-body {{ padding: 14px 14px; }}
      .spot-hero-grid {{ gap: 12px; margin-bottom: 12px; }}
      .spot-title {{ font-size: 17.5px; margin-bottom: 10px; }}
      .spot-next-step {{ padding: 14px 14px; }}
      .spot-actions .btn {{
        flex: 1 1 auto; height: auto; min-height: 40px; padding: 8px 10px;
        white-space: normal; text-align: center; line-height: 1.3; font-size: 13px;
      }}
      .spot-actions .btn-primary {{
        width: 100%; height: auto; min-height: 42px; padding: 9px 12px;
        white-space: normal; text-align: center; line-height: 1.3; font-size: 13.5px;
      }}
      .spot-next-btns .btn {{ width: 100%; justify-content: flex-start; text-align: left; white-space: normal; height: auto; min-height: 42px; padding: 9px 12px; }}
      .repo-start-inline {{ white-space: normal; word-break: break-word; }}
      .topic-pill {{ height: 32px; padding: 0 11px; font-size: 12px; }}
    }}
    @media (max-width: 380px) {{
      .gh-page {{ padding: 12px 10px 32px; }}
      .gh-header-inner {{ padding: 6px 10px; gap: 4px; }}
      .gh-crumb {{ font-size: 12px; gap: 5px; }}
      .gh-theme-btn, .gh-star-btn {{ width: 32px; height: 32px; min-width: 32px; padding: 0 7px; }}
      .seg-control {{ height: 32px; }}
      .seg-control button {{ padding: 0 7px; font-size: 11.5px; }}
      .spot-actions .btn, .spot-actions .btn-primary {{ font-size: 12.5px; padding: 8px 10px; }}
    }}

    :focus-visible {{ outline: 3px solid var(--accent-fg); outline-offset: 2px; }}
    .btn-insider-solid:hover {{ background: #125bc4; }}
    @media (max-width:960px) {{
      .gh-tabs-inner {{
        display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); align-items:stretch;
        gap:0 4px; height:auto; padding:0 8px; overflow:visible;
      }}
      .gh-tabs-inner .gh-tab {{
        min-width:0; height:auto; min-height:44px; justify-content:center; gap:5px;
        padding:4px 2px; font-size:13px; line-height:1.25; text-align:center; white-space:normal;
        overflow-wrap:anywhere; border-radius:0;
      }}
      .gh-tabs-inner .gh-tab.active {{color:var(--accent-fg); background:var(--canvas-subtle)}}
      .gh-tab .counter {{font-size:11px; line-height:16px; padding:0 5px; flex:none}}
      .gh-tab .ico {{width:14px; height:14px; flex:none}}
      .gh-tab-di, .gh-tab-ud {{font-weight:600}}
      .gh-tab-di,.gh-tab-di .ico {{color:var(--insider-fg)}}
      .gh-tab-ud,.gh-tab-ud .ico {{color:var(--udemy-hl-fg)}}
    }}
    @media (min-width:760px) and (max-width:960px) {{
      .gh-tabs-inner {{grid-template-columns:repeat(6,minmax(0,1fr))}}
    }}
    @media (max-width:399px) {{
      .gh-tabs-inner {{padding:0 4px;gap:0 2px}}
      .gh-tabs-inner .gh-tab {{gap:3px;font-size:12px}}
      .gh-tab .counter {{font-size:10px;padding:0 4px}}
      .gh-tab .ico {{width:12px;height:12px}}
    }}
    @media (max-width:359px) {{
      .gh-tabs-inner .gh-tab .ico {{display:none}}
    }}
    @media(max-width:360px) {{
      .spot-actions .btn {{ font-size:12.5px; }}
      .spot-title {{ font-size:18px; }}
      .spot-body {{ padding:10px; }}
    }}
    @media (prefers-reduced-motion:reduce) {{ html {{ scroll-behavior:auto; }} * {{ transition:none !important; }} }}

    #filters-toggle {{ display:none; }}
    .spot-title {{ text-wrap:balance; overflow-wrap:anywhere; }}
    .spot-actions .btn,.spot-next-btns .btn {{ min-height:42px; height:auto; white-space:normal; }}
    .spot-next-step {{ border:1px solid var(--border-default); border-radius:10px; margin:15px 0; padding:16px; }}
    .spot-next-btns {{ display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); margin:0; }}
    .spot-next-btns .btn {{ align-items:flex-start; text-align:left; flex-direction:column; line-height:1.4; padding:10px 13px; gap:2px; }}
    .spot-next-btns strong {{ font-size:15px; }}
    .spot-next-btns small {{ font-size:13px; font-weight:500; }}
    .spot-next-meta {{ margin-top:15px; }}
    .spot-hero-grid {{ grid-template-columns:minmax(0,1fr) minmax(225px,34%); align-items:center; }}
    .spot-og-wrap {{ width:100%; margin:0; }}
    .spot-hero-left .md-alert-tip {{ margin:12px 0 0; }}
    .spotlight .md-alert p {{ line-height:1.57; font-size:14px; }}
    .spotlight .spot-next-step {{ margin:16px 0 0; background:var(--canvas-subtle); padding:12px 14px; }}
    .spotlight .spot-next-btns .btn {{ padding:9px 12px; }}
    .spot-next-meta {{ justify-content:space-between; font-size:13px; }}
    .spot-related {{ display:flex; align-items:baseline; gap:6px; flex-wrap:wrap; min-width:0; overflow-wrap:anywhere; }}
    .spot-next-meta #spot-copy {{ min-height:38px; }}
    .spotlight .reading-path {{ color:var(--fg-default); text-decoration:underline; text-decoration-color:var(--fg-muted); text-underline-offset:3px; }}
    .spotlight .reading-path:hover {{ color:var(--accent-fg); }}

    .spot-answer {{ border-top:1px solid var(--border-muted); margin-top:10px; padding-top:8px; }}
    .spot-answer summary {{ cursor:pointer; color:var(--accent-fg); font-weight:600; font-size:14px; padding:4px 0; }}
    .spot-answer[open] summary {{ margin-bottom:6px; }}
    .share-manual {{ width:100%; min-width:0; padding:9px; font-size:16px; background:var(--canvas-default); color:var(--fg-default); border:1px solid var(--border-default); border-radius:6px; }}
    @media(max-width:760px) {{
      .spot-hero-grid {{ grid-template-columns:minmax(0,1fr); }}
      .spot-og-wrap {{ display:none; }}
      .spot-next-meta {{ gap:6px; margin-top:8px; }}
      .spotlight .spot-next-step {{ padding:10px; margin-top:10px; }}
      .spotlight .spot-next-btns {{ grid-template-columns:repeat(2,minmax(0,1fr)); }}
      .spotlight .spot-next-btns .btn {{ padding:8px; justify-content:flex-start; }}
      .spotlight .spot-next-btns strong {{ font-size:14px; }}
      .spotlight .spot-next-btns small {{ font-size:12px; overflow-wrap:anywhere; }}
    }}
    .spotlight .md-alert p {{ overflow-wrap:anywhere; }}
    .spot-head-left {{ row-gap:5px; }}
    .spot-head-left .spot-repo-name {{ overflow-wrap:anywhere; }}
    @media(max-width:700px) {{
      .intro-head,.intro-bullets,.spot-head-left>.ico,.spot-head-left>.label-pill:last-child {{ display:none; }}
      .intro-body h1 {{ font-size:21px; line-height:1.25; margin-bottom:8px; }}
      .intro-body p {{ font-size:14px; }}
      .toolbar-row {{ display:grid; grid-template-columns:minmax(0,1fr) auto; }}
      .toolbar-row .toolbar-search-wrap {{ min-width:0; width:100%; }}
      #filters-toggle {{ display:inline-flex; height:40px; }}
      .toolbar-row:not(.expanded) :is(.gh-select,.seg-control) {{ display:none; }}
      .toolbar-row :is(.gh-select,.seg-control) {{ grid-column:1/-1; width:100%; min-height:40px; }}
      .toolbar-row .seg-control button {{ flex:1; }}
      #repo-container .btn {{ min-height:40px; }}
      .spot-head {{ padding:9px 12px; }}
      .spot-head .spot-repo-name {{ width:100%; font-size:13px; }}
      .spot-head-left {{ gap:5px; }}
      .spot-title {{ font-size:20px; line-height:1.25; }}
      .spot-actions {{ display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:8px; }}
      .spot-actions .btn {{ width:100%; min-width:0; font-size:13px; padding:7px 4px; justify-content:center; }}
      .spot-next-step {{ padding:10px; margin:12px 0; }}
      .spot-next-btns {{ gap:7px; }}
      .spot-next-btns .btn {{ padding:8px 12px; text-align:left; }}
      .spot-next-head {{ margin-bottom:8px; }}
      .spot-next-h {{ font-size:14px; }}
      .spot-next-meta #spot-copy {{ min-height:40px; }}
      .spot-body {{ padding:12px; }}
      .spotlight .md-alert p {{ font-size:14px; }}
    }}
    {(SCRIPT_DIR / "study.css").read_text(encoding="utf8").strip()}
  </style>
</head>
<body>
  {GTM_FRAME}
{site_header(hub_url, total, cat_count)}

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
            awesome-engineering/README.md
          </span>
          <span class="meta" id="p4">Updated {payload["updated_at"]}</span>
        </div>
        <div class="intro-body">
          <h1 id="hero-title">{"101 repo cho kỹ sư phần mềm" if language == "vi" else "101 repositories for production engineers"}</h1>
          <p id="hero-desc">{description}</p>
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
            <div class="toolbar-search-wrap" title="Press / to search">
              <svg class="ico ico-sm" viewBox="0 0 16 16"><path d="M10.68 11.74a6 6 0 0 1-7.922-8.982 6 6 0 0 1 8.982 7.922l3.04 3.04a.749.749 0 0 1-.326 1.275.749.749 0 0 1-.734-.215ZM11.5 7a4.499 4.499 0 1 0-8.997 0A4.499 4.499 0 0 0 11.5 7Z"></path></svg>
              <input id="search" maxlength="120" class="toolbar-search" type="search" placeholder="Search repos, Redis…" autocomplete="off" aria-label="Search repositories" />
              <span class="kbd-slash">/</span>
            </div>
            <button type="button" id="filters-toggle" class="btn" aria-expanded="false" aria-controls="level-filter sort-by view-list view-cards">Filters</button>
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
          <div id="shelf"></div>
          <div class="query-tips" id="query-tips"></div>
          <div class="toolbar-meta">
            <div class="toolbar-meta-left">
              <span id="result-count"></span>
              <button type="button" id="btn-clear-filters" class="btn-clear-filter">Clear filters ×</button>
            </div>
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
        <div class="sb-meta-inline">
          <a href="{GH_REPO_URL}#readme" target="_blank" rel="noopener noreferrer" id="sb-readme-lnk">Readme</a>
          <span>·</span>
          <a href="{GH_REPO_URL}/blob/main/LICENSE" target="_blank" rel="noopener noreferrer" id="sb-license-lnk">MIT license</a>
          <span>·</span>
          <a href="{GH_REPO_URL}/blob/main/CONTRIBUTING.md" target="_blank" rel="noopener noreferrer" id="sb-contrib-lnk">Contributing</a>
        </div>
      </div>

{product_box(hub_url)}

      <div class="sb-section">
        <h2 class="sb-title" id="sb-pillars-h">Pillars</h2>
        <div id="lang-bar" class="lang-bar" aria-label="Pillar distribution"></div>
        <div id="lang-legend" class="lang-legend"></div>
      </div>

      <div class="sb-section">
        <h2 class="sb-title" id="sb-repos-h">TechCraft Core Repos</h2>
        <ul class="sb-repo-list" id="sb-core-repos"></ul>
      </div>
    </aside>
  </main>

  <footer class="gh-footer">
    <div class="gh-footer-left">
      <img src="/awesome-engineering/assets/techcraft-logo.png" alt="TechCraft" />
      <span>© 2026 TechCraft · Engineering Education Platform · Truth &gt; Virality</span>
    </div>
    <div class="gh-footer-links">
      <a href="{hub_url}" id="ft-overview">Overview</a>
      <a href="{SITE_URL}" id="ft-dir">Directory</a>
      <a href="{SITE_URL}?tab=pillars" id="ft-pillars">Pillars</a>
      <a href="{GH_ORG_URL}" target="_blank" rel="noopener noreferrer">GitHub Org</a>
      <a href="https://www.youtube.com/@TechCraftOfficial?source=github" target="_blank" rel="noopener noreferrer">YouTube</a>
      <a href="https://www.facebook.com/techcraft.official?source=github" target="_blank" rel="noopener noreferrer">Facebook</a>
      <a href="{MEMBERSHIP_URL}" target="_blank" rel="noopener noreferrer">Dev Insider ↗</a>
      <a href="{hub_url}#udemy" id="ft-udemy">Udemy Courses</a>
    </div>
  </footer>

  <div id="toast" class="toast" role="status">Copied link!</div>

  <script id="repos-data" type="application/json">{safe_json}</script>
  <script>
    (function () {{
      const HUB_URL = "{hub_url}";
      const SITE_URL = "{SITE_URL}";

      function resolveInitialLang() {{
        const q = (location.pathname.match(/^[/]awesome-engineering[/](vi|en)[/]?$/)?.[1] || new URLSearchParams(window.location.search).get("lang") || "").toLowerCase();
        if (q === "vi" || q === "en") {{
          try {{ localStorage.setItem("tc_lang", q); }} catch (_) {{}}
          return q;
        }}
        try {{
          const saved = localStorage.getItem("tc_lang");
          if (saved === "vi" || saved === "en") return saved;
        }} catch (_) {{}}
        return navigator.language.toLowerCase().startsWith("vi") ? "vi" : "en";
      }}

      const ICO_SUN = `<svg class="ico ico-sm" viewBox="0 0 16 16"><path d="M8 12a4 4 0 1 1 0-8 4 4 0 0 1 0 8Zm0-1.5a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5Zm5.657-8.157a.75.75 0 0 1 0 1.061l-1.061 1.06a.749.749 0 0 1-1.275-.326.749.749 0 0 1 .215-.734l1.06-1.06a.75.75 0 0 1 1.06 0Zm-9.193 9.193a.75.75 0 0 1 0 1.06l-1.06 1.061a.75.75 0 1 1-1.061-1.06l1.06-1.061a.75.75 0 0 1 1.061 0ZM8 0a.75.75 0 0 1 .75.75v1.5a.75.75 0 0 1-1.5 0V.75A.75.75 0 0 1 8 0ZM3 8a.75.75 0 0 1-.75.75H.75a.75.75 0 0 1 0-1.5h1.5A.75.75 0 0 1 3 8Zm13 0a.75.75 0 0 1-.75.75h-1.5a.75.75 0 0 1 0-1.5h1.5A.75.75 0 0 1 16 8Zm-8 5a.75.75 0 0 1 .75.75v1.5a.75.75 0 0 1-1.5 0v-1.5A.75.75 0 0 1 8 13Zm3.536-1.464a.75.75 0 0 1 1.06 0l1.061 1.06a.75.75 0 0 1-1.06 1.061l-1.061-1.06a.75.75 0 0 1 0-1.061ZM2.343 2.343a.75.75 0 0 1 1.061 0l1.06 1.061a.751.751 0 0 1-.018 1.042.751.751 0 0 1-1.042.018l-1.06-1.06a.75.75 0 0 1 0-1.06Z"></path></svg>`;
      const ICO_MOON = `<svg class="ico ico-sm" viewBox="0 0 16 16"><path d="M9.598 1.591a.749.749 0 0 1 .785-.175 7.001 7.001 0 1 1-8.967 8.967.75.75 0 0 1 .961-.96 5.5 5.5 0 0 0 7.046-7.046.75.75 0 0 1 .175-.786Zm1.616 1.945a7 7 0 0 1-7.678 7.678 5.499 5.499 0 1 0 7.678-7.678Z"></path></svg>`;
      let theme = document.documentElement.getAttribute("data-theme") === "light" ? "light" : "dark";
      function applyTheme() {{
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
      }}

      let lang = resolveInitialLang();

      // Seamless redirect for legacy ?tab=about bookmarks -> unified Hub Overview
      if ((new URLSearchParams(window.location.search).get("tab") || "").toLowerCase() === "about") {{
        window.location.replace(lang === "vi" ? `${{HUB_URL}}?lang=vi` : HUB_URL);
        return;
      }}

      const payload = JSON.parse(document.getElementById("repos-data").textContent);
      const repos = payload.repos || [];
      const cats = payload.categories || [];
      const catIds = new Set(cats.map(c => c.id));
      const labs = {json.dumps(PLAYGROUNDS,ensure_ascii=False)};
      const bySlug = new Map(repos.map(r => [r.slug, r]));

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

      const DI_LABELS_BY_KEY = {{
        "HOME": {{
          en: "TechCraft Dev Insider (Backend P01 · VI)",
          vi: "TechCraft Dev Insider (Đọc thử Backend P01)",
        }},
        "BE": {{
          en: "Dev Insider: Backend Internals",
          vi: "Dev Insider: Backend Internals",
        }},
        "DBI": {{
          en: "Dev Insider: Database Internals",
          vi: "Dev Insider: Database Internals",
        }},
        "DBO": {{
          en: "Dev Insider: Database Optimization",
          vi: "Dev Insider: Tối ưu Database",
        }},
        "PDD": {{
          en: "Dev Insider: Production Database Design (P1–P35)",
          vi: "Dev Insider: Production Database Design (P1–P35)",
        }},
        "DA": {{
          en: "Dev Insider: Data Architecture (P1–P20)",
          vi: "Dev Insider: Data Architecture (P1–P20)",
        }},
        "ES": {{
          en: "Dev Insider: Event Sourcing & CQRS (P1–P30)",
          vi: "Dev Insider: Event Sourcing & CQRS (P1–P30)",
        }},
      }};


      const SB_UD_LINKS = [
{course_rows}
      ];

      const CORE_REPOS = [
        {{ name: "backend-engineering-roadmap", url: "{GH_ORG_URL}/backend-engineering-roadmap" }},
        {{ name: "database-internals", url: "{GH_ORG_URL}/database-internals" }},
        {{ name: "system-design-visualized", url: "{GH_ORG_URL}/system-design-visualized" }},
        {{ name: "production-incident-handbook", url: "{GH_ORG_URL}/production-incident-handbook" }},
        {{ name: "distributed-systems-patterns", url: "{GH_ORG_URL}/distributed-systems-patterns" }},
        {{ name: "engineering-cheatsheets", url: "{GH_ORG_URL}/engineering-cheatsheets" }},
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
      {ANALYTICS}
      function product(a) {{
        if (a.matches(".review-method")) return "";
        if (a.matches(".spot-related a")) return "companion";
        if (a.matches(".spot-actions a:nth-child(2)")) return "reading_guide";
        if (a.matches(".spot-actions a:first-child") || a.hostname === "github.com") return "github_repo";
        if ((a.origin === location.origin && a.hash === "#udemy") ||
            (a.hostname === "dub.sh" && (a.pathname.endsWith("-udemy") || a.pathname === "/payment-udemy-en")) ||
            a.hostname === "www.udemy.com") return "udemy";
        if (a.hostname === "www.patreon.com" || /cta-insider|#dev-insider/.test(a.href)) return "dev_insider";
        return "";
      }}
      function placement(a) {{
        if (a.closest(".resource-matches")) return "catalog_search";
        if (a.closest(".insight-preview")) return "preview";
        if (a.closest(".spot-next-step")) return "guide_end";
        if (a.closest("#di-items")) return "collection_list";
        if (a.closest("#udemy-list")) return "course_list";
        if (a.closest("#dev-insider")) return "hub_insider";
        return a.closest("#lab") ? "playground" : a.closest(".spotlight") ? "guide" :
          a.closest(".gh-tabs") ? "nav" : a.closest(".hero-actions") ? "hero" :
          a.closest("aside") ? "sidebar" : a.closest("footer") ? "footer" : "content";
      }}
      const visible = typeof IntersectionObserver === "function" && new IntersectionObserver(entries => {{
        for (const entry of entries) {{
          if (entry.intersectionRatio < 0.5 || seen.has(entry.target)) continue;
          seen.add(entry.target);
          const a = entry.target;
          if (a.closest("#lab-success")) report("tc_lab_offer_view",currentRepo(),{{click_target:product(a)}});
          trackOfferView(a);
          emit("cta_impression", {{repo: currentRepo(), product:product(a), placement:placement(a)}});
          visible.unobserve(a);
        }}
      }},{{threshold:0.5}});
      function observeLinks() {{
        if (!visible) return;
        visible.disconnect();
        for (const a of document.querySelectorAll("a[href]")) {{
          if (product(a) && !seen.has(a)) visible.observe(a);
        }}
      }}
      let milestones = new Set();
      window.addEventListener("scroll", () => {{
        const guide = document.querySelector(".spotlight.open");
        const end = guide ? guide.getBoundingClientRect().bottom + scrollY : document.documentElement.scrollHeight;
        for (const depth of [25,50,75,100]) {{
          if ((scrollY + innerHeight + 1) * 100 >= end * depth && !milestones.has(depth)) {{
            milestones.add(depth);
            emit("scroll_depth", {{repo:currentRepo(), depth}});
          }}
        }}
      }},{{passive:true}});

      let invalidSlug = "";
      let visibleLimit = 20;

      const UI = {{
        en: {{
          docTitleDefault: `techcraft-official/awesome-engineering: {total} Curated GitHub Repos for Production Engineers`,
          docTitlePillars: `{cat_count} Engineering Pillars | TechCraft Awesome Engineering`,
          hubPill: "Engineering Hub",
          starLabel: "Star on GitHub ↗",
          tabOverview: "Overview",
          tabDir: "Directory",
          tabPil: "Pillars",
          tabOrg: "GitHub Org ↗",
          tabDi: "Dev Insider ↗",
          tabUdemy: "Udemy",
          heroTitle: `{total} High-Signal Repos for Production Engineers`,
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
          showing: (shown, totalFiltered, totalAll) => shown < totalFiltered ? `Showing ${{shown}} of ${{totalFiltered}} repositories` : `${{totalFiltered}} of ${{totalAll}} repositories`,
          showMore: (n) => `Show ${{n}} more`,
          showAll: (n) => `Show all (${{n}})`,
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
          sbContrib: "Contributing",
          sbPillars: "Pillars",
          sbRepos: "TechCraft Core Repos",
          sbEco: "Deep-Dive Ecosystem",
          sbDiCta: "Read Backend P01 (VI) ↗",
          sbUdH: "Udemy Courses",
          sbUdOffer: "{len(COURSES)} courses",
          sbOpenOverview: "TechCraft · 8 Official Channels →",
          ftOverview: "Overview",
          ftDir: "Directory",
          ftPillars: "Pillars",
          ftUdemy: "Udemy Courses",
        }},
        vi: {{
          docTitleDefault: `techcraft-official/awesome-engineering: {total} Repo Đáng Đọc Cho Production Engineer`,
          docTitlePillars: `{cat_count} Trụ cột Kỹ thuật | TechCraft Awesome Engineering`,
          hubPill: "Engineering Hub",
          starLabel: "Star trên GitHub ↗",
          tabOverview: "Tổng quan",
          tabDir: "Danh bạ",
          tabPil: "Trụ cột",
          tabOrg: "GitHub Org ↗",
          tabDi: "Dev Insider ↗",
          tabUdemy: "Udemy",
          heroTitle: `{total} repo cho kỹ sư phần mềm`,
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
          showing: (shown, totalFiltered, totalAll) => shown < totalFiltered ? `Đang hiển thị ${{shown}} / ${{totalFiltered}} repo` : `${{totalFiltered}} / ${{totalAll}} repo`,
          showMore: (n) => `Xem thêm ${{n}} repo`,
          showAll: (n) => `Hiện tất cả (${{n}})`,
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
          invalidRepo: (slug) => `Không tìm thấy repo <strong>${{esc(slug)}}</strong> trong danh bạ. Đang hiển thị toàn bộ {total} repo bên dưới.`,
          pilTitle: `{cat_count} Trụ cột Kỹ thuật`,
          pilDesc: `Khám phá {total} repo tuyển chọn theo từng miền Production. Mở nhanh repo nổi bật hoặc bấm lọc danh bạ theo đúng trụ cột.`,
          pilRepos: (n) => `${{n}} repo`,
          pilFilterBtn: (n) => `Lọc ${{n}} repo →`,
          pilTopLabel: "Nhiều sao nhất trong trụ cột",
          pilCompanion: "Repo gốc:",
          sbAbout: "Giới thiệu",
          sbAboutD: `Danh bạ tuyển chọn theo góc nhìn Production gồm {total} GitHub repo chất lượng cao cho Backend, System Design, Database Internals, SRE, DevOps & AI Engineer.`,
          sbReadme: "README",
          sbLicense: "MIT",
          sbContrib: "Đóng góp",
          sbPillars: "8 Trụ cột",
          sbRepos: "6 Repo gốc của TechCraft",
          sbEco: "Hệ sinh thái đào sâu",
          sbDiCta: "Đọc miễn phí · Backend P01 ↗",
          sbUdH: "Khóa học Udemy",
          sbUdOffer: "{len(COURSES)} khóa học",
          sbOpenOverview: "TechCraft · 8 kênh chính thức →",
          ftOverview: "Tổng quan",
          ftDir: "Danh bạ",
          ftPillars: "Trụ cột",
          ftUdemy: "Khóa học Udemy",
        }},
      }};

      const el = (id) => document.getElementById(id);
      const esc = (s) => String(s || "").replace(/[&<>"']/g, m => ({{ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }}[m]));
      const norm = (s) => String(s || "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/đ/g, "d");
      const diText = (funnel) => (funnel && funnel.di_key && DI_LABELS_BY_KEY[funnel.di_key] && DI_LABELS_BY_KEY[funnel.di_key][lang]) || (funnel && funnel.di_label) || "";

      const hubUrl = () => HUB_URL + lang + "/";
      const hubChannelsUrl = () => `${{hubUrl()}}#channels`;
      const courseUrl = url => lang === "en" && url === "{UD_URLS['PAY'][1]}" ? "{PAYMENT_EN}" : url;
      const hubUdemyUrl = () => `${{hubUrl()}}#udemy`;
      const siteUrl = (extra = "") => {{
        const parts = [];
        if (extra) parts.push(extra);
        if (lang === "vi") parts.push("lang=vi");
        return parts.length ? `${{SITE_URL}}?${{parts.join("&")}}` : SITE_URL;
      }};

      function showToast(msg) {{
        const t = el("toast");
        t.textContent = msg;
        t.classList.add("show");
        setTimeout(() => t.classList.remove("show"), 1800);
      }}

      function readStateFromUrl() {{
        const p = new URLSearchParams(window.location.search);
        const direct = location.pathname.match(/^[/]playgrounds[/]([a-z0-9-]+)[/](vi|en)[/]?$/);
        const lab = labs.find(l => l.id === direct?.[1]);
        const route = lab ? [null,lab.slug,direct[2]] : location.pathname.match(/[/]repo[/]([a-z0-9-]+)[/](?:(vi|en)[/]?)?$/);
        const qLang = (route?.[2] || location.pathname.match(/^[/]awesome-engineering[/](vi|en)[/]?$/)?.[1] || p.get("lang") || (route ? "en" : "")).toLowerCase();
        if (qLang === "vi" || qLang === "en") {{
          lang = qLang;
          try {{ localStorage.setItem("tc_lang", lang); }} catch (_) {{}}
        }} else {{
          try {{
            const saved = localStorage.getItem("tc_lang");
            if (saved === "vi" || saved === "en") lang = saved;
          }} catch (_) {{}}
        }}
        query = (p.get("q") || "").slice(0,120);
        el("search").value = query;
        const tabRaw = (p.get("tab") || "").toLowerCase();
        if (tabRaw === "about") {{
          window.location.replace(hubUrl());
          return;
        }}
        activeTab = tabRaw === "pillars" ? "pillars" : "directory";
        const catRaw = p.get("cat") || "all";
        activeCat = catIds.has(catRaw) ? catRaw : "all";
        const repoRaw = lab?.slug || p.get("repo") || route?.[1] || "";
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
        if (activeTab === "pillars") {{
          p.set("tab", "pillars");
        }} else {{
          if (activeSlug) p.set("repo", activeSlug);
          if (query.trim()) p.set("q", query.trim());
          if (activeCat !== "all") p.set("cat", activeCat);
        }}
        if (lang === "vi" && activeSlug) p.set("lang", "vi");
        const qs = p.toString();
        const path = new URL(SITE_URL).pathname;
        if (activeTab === "directory" && activeSlug && bySlug.has(activeSlug)) {{
          const cat = activeCat === "all" ? "" : "?cat=" + encodeURIComponent(activeCat);
          const prefix = path + "repo/" + encodeURIComponent(activeSlug) + "/";
          const explicitEn = location.pathname.replace(/[/]$/, "") === prefix + "en";
          return prefix + (lang === "vi" ? "vi/" : explicitEn ? "en/" : "") + cat;
        }}
        return path + lang + "/" + (qs ? "?" + qs : "");
      }}

      function syncUrl(push = false, lab = false) {{
        const target = lab ? labUrl(activeSlug) : buildUrlString();
        const current = window.location.pathname + window.location.search + location.hash;
        if (push && target !== current) {{
          history.pushState(visitState(activeSlug), "", target);
        }} else if (target !== current) {{
          history.replaceState(visitState(activeSlug), "", target);
        }}
      }}

      function syncCrossSiteLinks() {{
        el("brand-home").href = hubUrl();
        el("tab-overview").href = hubUrl();
        el("sb-open-about").href = hubChannelsUrl();
        el("tab-udemy").href = hubUdemyUrl();
        el("ft-overview").href = hubUrl();
        el("ft-dir").href = siteUrl();
        el("ft-pillars").href = siteUrl("tab=pillars");
        el("ft-udemy").href = hubUdemyUrl();
      }}

      function updateDocTitle() {{
        trackView();
        const t = UI[lang];
        if (document.body.classList.contains("lab-mode")) {{
          document.title = el("lab").querySelector("h1").textContent + " · TechCraft";
          document.querySelector('link[rel="canonical"]').href = new URL(labUrl(activeSlug), SITE_URL).href;
          return;
        }}
        const page = activeSlug && bySlug.has(activeSlug) ? "repo/" + activeSlug + "/" + (lang === "vi" ? "vi/" : "") : "";
        document.querySelector('link[rel="canonical"]').href = SITE_URL + (page || lang + "/");
        if (activeTab === "pillars") {{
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

        el("tab-dir").classList.toggle("active", isDir);
        el("tab-dir").setAttribute("aria-selected", String(isDir));
        el("tab-pillars").classList.toggle("active", isPil);
        el("tab-pillars").setAttribute("aria-selected", String(isPil));

        el("pillars-view").classList.toggle("open", isPil);
        el("directory-section").style.display = isDir ? "" : "none";
        el("shelf").style.display = isDir ? "" : "none";
        el("query-tips").style.display = isDir ? "" : "none";
        el("query-tips").innerHTML = ["API timeout",label("Truy vấn chậm","Slow query"),"Redis",label("Hàng đợi","Queue")].map(t=>'<button type="button">'+t+'</button>').join("");
        el("query-tips").onclick = e=>{{ if(e.target.tagName==="BUTTON") syncSearchInputs(e.target.textContent); }};
        if (isDir && !activeSlug) {{ renderShelf(); renderList(); }}

        if (isPil) {{
          document.body.classList.remove("is-guide","lab-mode");
          el("spotlight").classList.remove("open");
          el("intro-box").style.display = "none";
          el("invalid-repo-banner").classList.remove("open");
          renderPillars();
        }} else {{
          renderInvalidBanner();
          renderSpotlight();
        }}
      }}

      function switchTab(tab, push = true, opts = {{}}) {{
        if (!opts.preserveSlug) listOrigin = null;
        activeTab = tab;
        if (tab === "pillars") {{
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
        query = val.slice(0,120);
        visibleLimit = 20;
        if (el("search").value !== query) el("search").value = query;
        if ((activeSlug || activeTab !== "directory") && val.trim()) {{
          switchTab("directory", true, {{ noScroll: true }});
        }}
        renderList();
        if (!activeSlug) syncUrl(false);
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

      const label = (vi, en) => lang === "vi" ? vi : en;
      const guideUrl = slug => SITE_URL + "repo/" + slug + "/" + (lang === "vi" ? "vi/" : "");
      const readingPath = slug => payload.paths.find(path => path.slugs.includes(slug));
      const memory = {{}};
      function getList(key) {{
        try {{
          const list = JSON.parse(localStorage.getItem("tc_" + key) || "[]");
          return Array.isArray(list) ? [...new Set(list.filter(s => bySlug.has(s)))] : [];
        }} catch {{ return []; }}
      }}
      function putList(key, list) {{
        memory[key] = list;
        try {{ localStorage.setItem("tc_" + key, JSON.stringify(list)); }}
        catch {{ showToast(label("Chỉ lưu trong tab này", "Saved in this tab only")); }}
      }}
      memory.saved = getList("saved");
      memory.recent = getList("recent");
      {(SCRIPT_DIR / "study.js").read_text(encoding="utf8").strip()}
      function lessonMarkup(r) {{
        const blocks = [
          ["discussion", "Cách tiếp cận", "Approach"],
          ["mistake", "Lỗi dễ mắc", "Common pitfall"],
          ["limit", "Khi nào cần đổi cách làm?", "When does this break down?"],
          ["exercise", "Thử áp dụng", "Try it yourself"]
        ];
        return '<details class="spot-answer" data-part="discussion"><summary>'+label("Xem bài giải","Show solution")+'</summary>'+(r.worked?.[lang]?.focus ? [] : blocks).filter(([k]) => r[k]?.[lang]).map(([k, vi, en]) =>
          '<h3>'+label(vi,en)+'</h3><p>'+esc(r[k][lang])+'</p>').join("")+'</details>';
      }}
      function guideLink(slug, origin, text) {{
        return '<a data-guide="'+slug+'" data-origin="'+origin+'" href="'+guideUrl(slug)+'">'+esc(text || bySlug.get(slug)["title_"+lang])+'</a>';
      }}
      const topicUrl = path => SITE_URL + "topics/" + (path ? path.en.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") + "/" : "") + (lang === "vi" ? "vi/" : "");
      function pathMarkup(r) {{
        const path = readingPath(r.slug);
        const i = path.slugs.indexOf(r.slug);
        const others = path.slugs.slice(i+1).concat(path.slugs.slice(0,i)).slice(0,3);
        return '<nav class="lesson-path" aria-label="'+label("Bài liên quan","Related lessons")+'"><strong>'+
          label("Đọc tiếp","Keep reading")+' · <a href="'+topicUrl(path)+'">'+esc(path[lang])+'</a></strong><span>'+(i+1)+' / '+path.slugs.length+'</span><div>'+
          others.map(slug => guideLink(slug,"related",slug)).join("")+'</div></nav>';
      }}
      function savedLabel() {{
        return memory.saved.includes(activeSlug) ? label("Đã lưu ✓","Saved ✓") : label("Lưu bài","Save");
      }}
      function renderShelf() {{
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
        selected.forEach(id=>{{if(id && el(id)) el(id).open=true;}});
        el("surprise").onclick=()=>{{
          const pool = repos.filter(r=>r.slug!==activeSlug);
          const slug = pool[Math.floor(Math.random()*pool.length)].slug;
          emit("lesson_open",{{repo:currentRepo(),destination:slug,origin:"random"}});
          openRepoSpotlight(slug);
        }};
        if(el("clear-history")) el("clear-history").onclick=()=>{{
          putList("recent",[]);
          try {{localStorage.removeItem("tc_focus_v2");localStorage.removeItem("tc_read_part")}} catch {{}}
          renderShelf();el("shelf-recent").querySelector("summary").focus();
        }};
      }}
      {(SCRIPT_DIR / "labs.js").read_text(encoding="utf8").strip()}
      function bindLesson(r, box) {{
        mountLab(r,box);
        if (document.body.classList.contains("lab-mode")) return;
        bindStudy(r,box);
        if (memory.recent[0]!==r.slug) putList("recent",[r.slug,...memory.recent.filter(s=>s!==r.slug)].slice(0,10));
        const save = el("save-lesson");
        save.onclick=()=>{{
          const saved = !memory.saved.includes(r.slug);
          putList("saved",saved ? [r.slug,...memory.saved] : memory.saved.filter(s=>s!==r.slug));
          save.textContent=savedLabel();
          save.setAttribute("aria-pressed",String(saved));
          emit("lesson_save",{{repo:r.slug,saved}});
          renderShelf();
        }};
        box.querySelectorAll(".spot-answer").forEach(d=>d.ontoggle=()=>{{
          if(d.dataset.restored) {{delete d.dataset.restored;return;}}
          if(!d.isConnected)return;
          if(d.open) rememberTopic("answer",r.slug);
          if(d.open) emit("lesson_expand",{{repo:r.slug,part:d.dataset.part}});
          const reading = d.open ? d : box.querySelector("details[data-part][open]");
          try {{
            if(reading) localStorage.setItem("tc_read_part",r.slug+"/"+reading.dataset.part);
            else localStorage.removeItem("tc_read_part");
          }} catch {{}}
        }});
        if (location.hash==="#continue") {{
          let saved="";
          try {{saved=localStorage.getItem("tc_read_part")}} catch {{}}
          const section=[...box.querySelectorAll("details[data-part]")].find(d=>saved===r.slug+"/"+d.dataset.part);
          if(section) {{
            section.open=true;
            requestAnimationFrame(()=>section.scrollIntoView({{block:"start",behavior:"instant"}}));
          }}
          history.replaceState(history.state,"",location.pathname+location.search);
        }}
        box.querySelectorAll(".review-method").forEach(a=>{{
          a.href="https://github.com/techcraft-official/awesome-engineering/blob/main/REVIEW"+(lang==="en"?".en":"")+".md";
        }});
      }}
      document.addEventListener("click", e=>{{
        const a=e.target.closest("a[data-guide]");
        if (!a || e.defaultPrevented || e.button!==0 || e.ctrlKey || e.metaKey || e.altKey || e.shiftKey) return;
        e.preventDefault();
        emit("lesson_open",{{repo:currentRepo(),destination:a.dataset.guide,origin:a.dataset.origin}});
        openRepoSpotlight(a.dataset.guide);
      }});
      function renderSpotlight() {{
        document.body.classList.remove("lab-mode");
        document.body.classList.toggle("is-guide", !!activeSlug && activeTab==="directory");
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
        const free = r.funnel.di_url === "{DI_CTA_URL}";
        const destination = free ? label("Đọc miễn phí","Free lesson in Vietnamese")
          : r.follow_up ? label("Mở bài trên Patreon","Read in Vietnamese on Patreon")
          : label("Xem bộ bài trên Patreon","Browse collection in Vietnamese");
        const udHome = r.funnel.ud_url.endsWith("#udemy");
        const udLink = udHome ? hubUdemyUrl() : courseUrl(r.funnel.ud_url);
        const udLbl = udHome ? (lang === "vi" ? "Xem {len(COURSES)} khóa video" : "Browse all {len(COURSES)} courses")
          : r.funnel.ud_url === "{UD_URLS['PAY'][1]}" ? label("Payment System", "Payment System · English")
          : r.funnel.ud_label.split(" (")[0].replace(" for Production", lang === "vi" ? " thực chiến" : " for Production") + (lang === "en" ? " (VI)" : "");

        const nextStep = r.next_step?.[lang];
        const access = r.slug==="spec-kit" ? label("P05 mở cho khách. P09 về đối soát cần mở khóa.","P05 is public. P09 on reconciliation requires unlocking. Both are in Vietnamese.")
          : r.slug==="papers-we-love" ? label("Xem P04 trên Patreon và kiểm tra quyền đọc tại đó.","View P04 in Vietnamese on Patreon for access details.")
          : r.funnel.di_url.endsWith("/2160616")
          ? label("Cả 16 bài dành cho hội viên miễn phí và trả phí.","All 16 lessons are open to free and paid members.")
          : r.funnel.di_url.endsWith("/2126081")
          ? label("Bài 1–5 miễn phí. Bài 6–15 dành cho hội viên trả phí.","Lessons 1–5 are free. Lessons 6–15 require paid membership.") : "";
        const bridge = {{
          "ai-agents-for-beginners":["awesome-distributed-systems","Kiểm tra thiết kế khi một dịch vụ ngừng phản hồi","Test the design when a service stops responding"],
          "claude-cookbooks":["tech-interview-handbook","Giải thích quyết định kỹ thuật khi phỏng vấn","Defend your technical decision in an interview"],
          "awesome-mcp-servers":["public-apis","Kiểm tra retry khi công cụ gọi API","Test retries when a tool calls an API"]
        }}[r.slug];
        const labPractice = {{
          "spec-kit":["payment-pending","Thử webhook trễ và trùng","Test delayed and duplicate webhooks"],
          "prompt-engineering-guide":["payment-pending","Thử quy tắc xử lý thanh toán","Test payment rules"],
          "papers-we-love":["index-scan","Khi nào quét bảng nhanh hơn?","When does a table scan win?"],
          "computer-science":["queue","Thử tăng tốc độ nhận việc","Increase the arrival rate"]
        }}[r.slug];
        const tryNext = labPractice ? '<div class="bridge-next"><a href="/'+(labPractice[0]==="payment-pending"?"cases":"playgrounds")+'/'+labPractice[0]+'/'+lang+'/">'+label("Thử miễn phí · ","Free lab · ")+label(labPractice[1],labPractice[2])+' →</a></div>' : bridge ? '<div class="bridge-next"><small>'+label("Thử áp dụng miễn phí","Free practice")+'</small>'+guideLink(bridge[0],"ai_practice",label(bridge[1],bridge[2])+" →")+'</div>' : "";
        const memberLink = `<a class="membership-link" href="https://www.patreon.com/cw/techcraft_official/membership" target="_blank" rel="noopener noreferrer">${{label("Xem quyền lợi hội viên","View membership benefits")}} ↗</a>`;
        const readingBtn = r.reading_url
          ? `<a class="btn" href="${{esc(r.reading_url)}}" target="_blank" rel="noopener noreferrer">${{esc(t.spotOpenRead)}}</a>`
          : "";
        const hint = lessonMarkup(r);
        const scenarioHtml = scenario
          ? `<div class="md-alert md-alert-important"><div class="md-alert-title">${{ICO_IMP}}${{esc(t.spotScenarioH)}}</div><p>${{esc(scenario)}}</p>${{hint}}</div>`
          : "";

        box.innerHTML = `
          <div class="spot-source">
            <button type="button" class="back-link" id="spot-close" aria-label="${{label('Về danh bạ','Back to directory')}}">←<span> ${{label("Danh bạ","Directory")}}</span></button>
            <div class="spot-head">
              <div class="spot-head-left">
                ${{ICO_REPO}}
                <span class="spot-repo-name" title="${{esc(r.repository)}}"><span class="spot-owner">${{esc(r.repository.split("/")[0])}}/</span>${{esc(r.repository.split("/").pop())}}</span>
                <span class="label-pill spot-public-pill">Public</span>
                <span class="spot-star-tag" title="${{esc(r.checked)}}">${{ICO_STAR}}${{esc(r.stars_display || "—")}}</span>
                <span class="label-pill"><span class="pdot-lg" style="width:8px;height:8px;background:${{catColor}};margin-right:5px;"></span>${{esc(catName)}}</span>
                <span class="label-pill">${{esc(r.level.replace("->", "→"))}}</span>
              </div>
            </div>
          </div>
          <div class="spot-body">
            <div class="spot-hero-grid">
              <div class="spot-hero-left">
                <h1 class="spot-title" tabindex="-1">${{esc(title)}}</h1>
                <div class="spot-actions">
                  <a class="btn btn-primary" href="${{esc(r.url)}}" target="_blank" rel="noopener noreferrer">${{esc(t.spotOpenGh)}}</a>
                  ${{readingBtn}}
                </div>
              </div>
            </div>
            ${{scenarioHtml}}
            <div class="md-alert md-alert-note">
              <div class="md-alert-title">${{ICO_NOTE}}${{esc(t.spotLensH)}}</div>
              <p>${{esc(summary)}}</p>
            </div>
            <div class="md-alert md-alert-tip">
              <div class="md-alert-title">${{ICO_TIP}}${{esc(t.spotStartH)}}</div>
              <p class="mono-path">${{esc(readFirst)}}</p>
            </div>
            <p class="source-credit">TechCraft · ${{label("Kiểm tra nguồn","Source checked")}} ${{esc(r.checked)}} · <a class="review-method" target="_blank" rel="noopener noreferrer">${{label("Cách chọn bài","Review method")}} ↗</a></p>
            <p class="spot-source-info">${{esc(r.repository)}} · ${{esc(catName)}} · ${{esc(r.level.replace("->","→"))}}</p>
            ${{r.practice ? `<div class="practice"><p>${{esc(r.practice[lang][0])}}</p><a class="btn" href="${{esc(r.practice[lang][2])}}">${{esc(r.practice[lang][1])}} →</a></div>` : ""}}
            ${{r.preview ? `<details class="spot-answer insight-preview" data-part="insider_preview">
              <summary><small>${{label("Ví dụ miễn phí từ TechCraft","Free worked example by TechCraft")}}</small><br>${{esc(r.preview[lang][0])}}</summary>
              <p>${{esc(r.preview[lang][1])}}</p>
              ${{nextStep ? "" : memberLink}}
            </details>` : ""}}
            ${{general ? tryNext : `<section class="spot-next-step">
              <div class="spot-next-head"><h2 class="spot-next-h">${{esc(nextStep ? nextStep[0] : t.nextH)}}</h2></div>
              ${{nextStep ? `<p class="step-reason">${{esc(nextStep[1])}}</p>` : ""}}
              ${{tryNext}}
              ${{access ? '<p class="step-access">'+esc(access)+'</p>' : ""}}
              <div class="spot-next-btns">
                <a class="btn btn-insider-solid" href="${{esc(r.funnel.di_url)}}" target="_blank" rel="noopener noreferrer">
                  ${{nextStep
                    ? `<strong>${{label("Đọc thử","Preview")}} ${{esc(diLbl)}} ↗</strong><small>Dev Insider · ${{label(r.follow_up?"Bài trên Patreon":"Bộ bài trên Patreon","In Vietnamese on Patreon")}}</small>`
                    : `<strong>Dev Insider · ${{esc(destination)}} ↗</strong><small>${{esc(diLbl)}}</small>`}}
                </a>
                ${{udHome ? "" : `<a class="btn btn-udemy-hl" href="${{esc(udLink)}}" target="_blank" rel="noopener noreferrer">
                  <strong>Udemy · ${{label("Xem giáo trình","View syllabus")}} ↗</strong><small>${{esc(udLbl)}}</small>
                </a>`}}
              </div>
              ${{r.slug==="spec-kit" ? '<a class="membership-link" target="_blank" rel="noopener noreferrer" href="https://www.patreon.com/posts/161106747">'+label("Xem trước P09 · Đối soát","Preview P09 · Reconciliation · VI")+' ↗</a>' : nextStep ? memberLink : ""}}
            </section>`}}
            <div class="spot-next-meta">
              <span class="spot-related">${{esc(t.nextCompanion)}} <a href="${{esc(r.related_tc_repo.url)}}" target="_blank" rel="noopener noreferrer">${{esc(r.related_tc_repo.name)}} ↗</a></span>
              <details class="lesson-options"><summary>${{label("Lưu, chia sẻ và đánh dấu đã học","Save, share and track progress")}}</summary>
              <div class="lesson-tools">
                <button type="button" class="btn" id="save-lesson" aria-pressed="${{memory.saved.includes(r.slug)}}">${{savedLabel()}}</button>
                <button type="button" class="btn" id="spot-copy">${{esc(t.spotCopy)}}</button>
              </div>
              <input class="share-manual" id="manual-link" readonly hidden aria-label="${{esc(t.spotCopy)}}" value="${{esc(shareUrl)}}">
              </details>
            </div>
            <p class="lab-note"><a href="https://github.com/techcraft-official/awesome-engineering/blob/main/CONTRIBUTING.md" target="_blank" rel="noopener noreferrer">${{label("Góp ý bài học","Suggest a correction")}} ↗</a></p>
            ${{pathMarkup(r)}}
            <button type="button" class="back-link" id="back-end">← ${{label("Về danh bạ","Back to directory")}}</button>
          </div>
        `;
        bindLesson(r,box);
        box.classList.add("open");

        milestones.clear();
        emit("spotlight_view",{{repo:activeSlug}});
        requestAnimationFrame(observeLinks);
        if (document.body.classList.contains("lab-mode")) return;
        el("spot-close").addEventListener("click", () => {{
          activeSlug = "";
          invalidSlug = "";
          syncTabUI();
          const origin = listOrigin;
          listOrigin = null;
          const trigger = origin && document.querySelector('#repo-container [data-open="' + origin.slug + '"]');
          (trigger || el("tab-dir")).focus({{preventScroll:true}});
          window.scrollTo({{top:trigger ? origin.top : 0, behavior:"instant"}});
          updateDocTitle();
          syncUrl(true);
        }});
        el("back-end").onclick=()=>el("spot-close").click();
        el("spot-copy").addEventListener("click", async () => {{
          try {{
            await navigator.clipboard.writeText(shareUrl);
            emit("lesson_share",{{repo:r.slug,method:"copy"}});
            showToast(t.copied);
          }} catch {{
            const input = el("manual-link");
            input.value = shareUrl;
            input.hidden = false;
            input.focus();
            input.select();
            emit("lesson_share",{{repo:r.slug,method:"manual_prompt"}});
            showToast(lang === "vi" ? "Hãy sao chép đường dẫn đã chọn" : "Copy the selected URL");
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

        el("sb-ud-links").innerHTML = SB_UD_LINKS.map(u =>
          `<a class="sb-ud-link" href="${{esc(courseUrl(u.url))}}" target="_blank" rel="noopener noreferrer"><span>${{esc(lang === "vi" ? u.vi : u.en)}}</span><span>↗</span></a>`
        ).join("");
      }}

      function selectCat(catId, forceSet = false) {{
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
        el("directory-section").scrollIntoView({{ behavior: "smooth", block: "start" }});
      }}

      const glossary = [
        ["database","co so du lieu","db"], ["postgresql","postgres"], ["k8s","kubernetes"],
        ["cache","bo nho dem"], ["hang doi","queue"], ["truy van","query"], ["cham","slow"],
        ["timeout","het thoi gian cho"], ["chi muc","index"],
        ["replica","ban sao"], ["retry","thu lai"], ["ket noi","connection"]
      ];
      const searchable = text => norm(text).replace(/[^a-z0-9+#]+/g," ").trim();
      const equivalents = [["hang doi","queue"],["truy van cham","slow query"],["co so du lieu","database"]];
      const searchIndex = new Map(repos.map(r => {{
        const path = payload.paths.find(p=>p.slugs.includes(r.slug));
        const fields = ["title","summary","read_first","scenario","category_name"].flatMap(k=>[r[k+"_vi"],r[k+"_en"]]);
        const notes = ["discussion","mistake","limit","exercise"].flatMap(k=>Object.values(r[k] || {{}}));
        const title = searchable([r.repository, r.slug,r.title_vi,r.title_en].join(" "));
        const lab = labs.find(l=>l.slug===r.slug);
        const extra = lab ? [...lab.terms,lab.title_vi,lab.title_en,lab.summary_vi,lab.summary_en] : [];
        const body = searchable([title,...fields,...notes,...extra,r.follow_up?.vi,r.follow_up?.en,r.level,path.vi,path.en].join(" "));
        return [r.slug,{{title,body,expanded:body+" "+glossary.filter(g=>g.some(x=>(" "+body+" ").includes(" "+x+" "))).flat().join(" ")}}];
      }}));
      function featuredResult(q) {{
        if (!q) return;
        return labs.find(l=>l.terms.some(t=>searchable(t)===q)) ||
          (q==='cache stampede' ? {{slug:'awesome-redis',title_vi:'50.000 khóa cache cùng hết hạn',title_en:'50,000 cache keys expire at once'}} : null);
      }}
      const resources = {json.dumps(resources,ensure_ascii=False)};
      const courses = {json.dumps(courses,ensure_ascii=False)};
      {(SCRIPT_DIR / "resources.js").read_text(encoding="utf8").strip()}
      function getFiltered() {{
        const qn = searchable(query), terms = qn.split(" ").filter(Boolean);
        const exact = exactRepo(qn);
        const scores = new Map();
        let list = repos.filter(r => {{
          if (activeCat !== "all" && r.category_id !== activeCat) return false;
          if (activeLevel !== "all" && r.level !== activeLevel) return false;
          if (!qn) return true;
          if (r===exact) {{ scores.set(r,10000); return true; }}
          const {{title,body,expanded}} = searchIndex.get(r.slug);
          const aliases = equivalents.find(pair=>pair.includes(qn));
          if (aliases && !aliases.some(t=>(" "+body+" ").includes(" "+t+" "))) return false;
          if (!terms.every(t=>t.length<=3 ? (" "+expanded+" ").includes(" "+t+" ") : expanded.includes(t))) return false;
          scores.set(r,(featuredResult(qn)?.slug===r.slug?500:0)+(title.includes(qn)?200:0)+(body.includes(qn)?100:0)+terms.reduce((n,t)=>n+(title.includes(t)?3:body.includes(t)?1:0),0));
          return true;
        }});
        if (qn && sortBy === "curated") list.sort((a,b)=>scores.get(b)-scores.get(a));
        if (sortBy === "stars") list = [...list].sort((a, b) => (b.stars_num || 0) - (a.stars_num || 0));
        else if (sortBy === "alpha") list = [...list].sort((a, b) => a.repository.localeCompare(b.repository));
        return list;
      }}

      let listOrigin;
      function openRepoSpotlight(slug) {{
        if (!activeSlug && activeTab==="directory") listOrigin = {{slug,top:window.scrollY}};
        activeSlug = slug;
        invalidSlug = "";
        if (activeTab !== "directory") {{
          activeTab = "directory";
          syncTabUI();
        }} else {{
          renderSpotlight();
        }}
        syncUrl(true);
        updateDocTitle();
        el("spotlight").querySelector("h1").focus({{preventScroll:true}});
        window.scrollTo({{ top: 0, behavior: "instant" }});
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
        el("query-tips").hidden = !!list.length;
        el("result-count").textContent = t.showing(shown.length, list.length, repos.length);
        const clearBtn = el("btn-clear-filters");
        if (clearBtn) {{
          clearBtn.textContent = t.clearFilters;
          clearBtn.classList.toggle("show", activeCat !== "all" || activeLevel !== "all" || query.trim() !== "");
        }}
        const container = el("repo-container");
        const suggestions = findResources();
        if (!list.length) {{
          el("query-tips").hidden = !!suggestions;
          if (suggestions) el("result-count").textContent = label("Có tài liệu liên quan","Related resources found");
          requestAnimationFrame(observeLinks);
          container.innerHTML = suggestions || `<div class="empty">${{esc(t.empty)}}</div>`;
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
                  ${{query.trim() ? '<p class="repo-desc">'+esc(r["scenario_"+lang])+'</p>' : ""}}
                <div class="pin-card-foot">
                  <button type="button" class="btn btn-sm" data-open="${{esc(r.slug)}}">${{esc(t.openGuide)}}</button>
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
                  ${{query.trim() ? '<p class="repo-desc">'+esc(r["scenario_"+lang])+'</p>' : ""}}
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

        const match = featuredResult(searchable(query));
        if (match && !exactRepo(searchable(query)) && list[0]?.slug===match.slug) {{
          const url = match.id ? labUrl(match.slug) : guideUrl(match.slug);
          const action = match.id ? label("Thử ngay","Try now") : label("Xem bài giải","Explore case");
          html = '<a class="lab-start search-match" href="'+url+'"><span>'+esc(match["title_"+lang])+
            '<small>'+esc(list[0].repository)+'</small></span><b>'+action+' →</b></a>'+html;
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

        container.innerHTML = suggestions + html;
        requestAnimationFrame(observeLinks);
        container.querySelectorAll("button[data-open]").forEach(btn => {{
          btn.addEventListener("click", () => openRepoSpotlight(btn.dataset.open));
        }});
        const moreBtn = el("btn-show-more");
        const allBtn = el("btn-show-all");
        if (moreBtn) moreBtn.addEventListener("click", () => {{ visibleLimit += 20; renderList(); }});
        if (allBtn) allBtn.addEventListener("click", () => {{ visibleLimit = list.length; renderList(); }});
      }}

      function applyLang() {{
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
      }}

      function setLang(next) {{
        if(next===lang)return;
        const sections = [...document.querySelectorAll("#spotlight details[data-part][open]")];
        const parts = sections.map(d=>d.dataset.part);
        const anchor = sections.filter(d=>d.getBoundingClientRect().top<=innerHeight).pop() || sections.at(-1);
        const y = anchor?.getBoundingClientRect().top;
        lang = next;
        try {{ localStorage.setItem("tc_lang", lang); }} catch (_) {{}}
        applyLang();
        syncUrl(true, document.body.classList.contains("lab-mode"));
        for (const d of document.querySelectorAll("#spotlight details[data-part]")) {{
          if (!parts.includes(d.dataset.part)) continue;
          d.dataset.restored="1";
          d.open=true;
          if (d.dataset.part===anchor?.dataset.part) {{
            const offset=y<innerHeight ? y : 120;
            window.scrollBy({{top:d.getBoundingClientRect().top-offset,behavior:"instant"}});
          }}
        }}
      }}

      el("btn-theme").addEventListener("click", () => {{ theme = theme === "dark" ? "light" : "dark"; try {{ localStorage.setItem("tc_theme", theme); }} catch (_) {{}} applyTheme(); }});
      el("btn-en").addEventListener("click", () => setLang("en"));
      el("btn-vi").addEventListener("click", () => setLang("vi"));
      el("filters-toggle").addEventListener("click", e => {{
        const open = e.currentTarget.closest(".toolbar-row").classList.toggle("expanded");
        e.currentTarget.setAttribute("aria-expanded",String(open));
      }});
      let searchTimer;
      el("search").addEventListener("input", e => {{
        syncSearchInputs(e.target.value);
        clearTimeout(searchTimer);
        if (query.trim()) searchTimer = setTimeout(() => emit("directory_search",{{results:getFiltered().length}}),500);
      }});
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
      el("btn-clear-filters").addEventListener("click", () => {{
        activeCat = "all";
        activeLevel = "all";
        query = "";
        visibleLimit = 20;
        el("search").value = "";
        el("level-filter").value = "all";
        renderChipsAndSidebar();
        renderList();
        syncUrl(true);
      }});
      el("invalid-repo-close").addEventListener("click", () => {{
        invalidSlug = "";
        el("invalid-repo-banner").classList.remove("open");
        syncUrl(false);
      }});
      el("tab-dir").addEventListener("click", () => switchTab("directory", true));
      el("tab-pillars").addEventListener("click", () => switchTab("pillars", true));

      el("sb-topics").querySelectorAll(".topic-pill").forEach(btn => {{
        btn.addEventListener("click", () => {{
          syncSearchInputs(btn.dataset.q || "");
          el("directory-section").scrollIntoView({{ behavior: "smooth", block: "start" }});
        }});
      }});

      document.addEventListener("keydown", (e) => {{
        if (e.key === "/" && !["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement.tagName)) {{
          e.preventDefault();
          if (activeSlug || activeTab !== "directory") switchTab("directory", true, {{ noScroll: true }});
          el("search").focus();
        }}
      }});

      window.addEventListener("popstate", () => {{
        readStateFromUrl();
        applyLang();
      }});

      function jumpToDirectoryIfNeeded() {{
        if (!activeSlug && activeTab === "directory" && (query.trim() || activeCat !== "all" || window.location.hash === "#directory-section")) {{
          el("directory-section").scrollIntoView({{ behavior: "instant", block: "start" }});
        }}
      }}

      readStateFromUrl();
      applyLang();
      if(query.trim() && !activeSlug) emit("directory_search",{{results:getFiltered().length}});
      requestAnimationFrame(jumpToDirectoryIfNeeded);
      window.addEventListener("load", () => requestAnimationFrame(jumpToDirectoryIfNeeded));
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
  <script>(function(){{try{{var t=localStorage.getItem("tc_theme");if(t==="light"||t==="dark"){{document.documentElement.setAttribute("data-theme",t);}}}}catch(_){{}}}})();</script>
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
    html[data-theme="light"] {{
      --canvas-inset: #f6f8fa;
      --canvas-default: #ffffff;
      --canvas-subtle: #f6f8fa;
      --border-default: #d0d7de;
      --fg-default: #1f2328;
      --fg-muted: #656d76;
      --success-emphasis: #1f883d;
      --success-emphasis-hover: #1a7f37;
    }}
    html[data-theme="light"] .btn {{ background: #f6f8fa; color: #1f2328; border-color: #d0d7de; }}
    html[data-theme="light"] .btn:hover {{ background: #eaeef2; border-color: #8c959f; }}
    html[data-theme="light"] .btn-primary {{ background: #1f883d; color: #fff; border-color: rgba(31,35,40,0.15); }}
    html[data-theme="light"] .btn-primary:hover {{ background: #1a7f37; }}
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
    .head {{ overflow-wrap: anywhere; }}
    .actions {{ display: flex; flex-wrap: wrap; gap: 10px; }}
    .btn {{
      display: inline-flex; align-items: center; justify-content: center; min-height: 44px; padding: 0 14px;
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
      <h1 data-vi="Không tìm thấy trang" data-en="Page not found">Page not found</h1>
      <p data-vi="Liên kết có thể đã cũ. Bạn có thể tìm bài theo tên repo hoặc chủ đề." data-en="This link may be outdated. Search by repository name or topic.">This link may be outdated. Search by repository name or topic.</p>
      <div class="actions">
        <a class="btn btn-primary" href="{SITE_URL}en/" data-vi="Mở danh bạ" data-en="Browse the directory">Browse the directory</a>
        <a class="btn" href="{hub_url}en/" data-vi="Về TechCraft Hub" data-en="Back to TechCraft Hub">Back to TechCraft Hub</a>
        <a class="btn" href="{GH_ORG_URL}">GitHub ↗</a>
      </div>
      <button type="button" class="btn" id="language" style="margin-top:16px;cursor:pointer">Tiếng Việt</button>
      <script>
        const toggle = document.getElementById('language');
        const supported = lang => ['vi','en'].includes(lang);
        const explicit = location.pathname.split('/').filter(Boolean).pop();
        let lang = supported(explicit) ? explicit : new URLSearchParams(location.search).get('lang');
        if (!supported(lang)) try {{ lang = localStorage.getItem('tc_lang'); }} catch {{}}
        if (!supported(lang)) lang = navigator.language.startsWith('vi') ? 'vi' : 'en';
        function render() {{
          document.documentElement.lang = lang;
          document.querySelectorAll('[data-vi]').forEach(node => {{
            node.textContent = node.dataset[lang];
            if (node.tagName === 'A') node.href = node.href.slice(0, -3) + lang + '/';
          }});
          document.title = document.querySelector('h1').textContent + ' · TechCraft';
          toggle.textContent = lang === 'vi' ? 'English' : 'Tiếng Việt';
        }}
        toggle.onclick = () => {{ lang = lang === 'vi' ? 'en' : 'vi'; render(); }};
        render();
      </script>
    </div>
  </main>
</body>
</html>
"""


def learning_metadata(title, description, url, image, lang, kind):
    resource = {"@context":"https://schema.org", "@type":"LearningResource",
                "name": title, "description": description, "inLanguage": lang,
                "learningResourceType": kind, "url": url, "image": image,
                "publisher": {"@type":"Organization", "name":"TechCraft",
                              "url":"https://techcraft-official.github.io/"}}
    return '<script type="application/ld+json">' + json.dumps(resource, ensure_ascii=False).replace("<", r"\u003c") + '</script>'


def build_guides(payload, page, hub=None):
    """Publish bilingual HTML with a usable first read even without JavaScript."""
    assets = DOCS_DIR / "assets"
    assets.mkdir(exist_ok=True)
    def save(path, text):
        path.write_text("\n".join(line.rstrip() for line in text.strip().splitlines()) + "\n", encoding="utf8", newline="\n")
    styles = page.split("<style>", 1)[1].split("</style>", 1)[0]
    app = page.rsplit("<script>", 1)[1].split("</script>", 1)[0]
    save(assets / "guide.css", styles)
    save(assets / "guide.js", app.replace('JSON.parse(document.getElementById("repos-data").textContent)', "window.techcraftDirectory"))
    save(assets / "directory.js", "window.techcraftDirectory = " + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";\n")
    revision = sha256(b"".join((assets / file).read_bytes() for file in ("guide.js", "guide.css", "directory.js"))).hexdigest()[:12]
    body = page.split("<body>", 1)[1].split('<script id="repos-data"', 1)[0]
    body = body.replace('./assets/', '/awesome-engineering/assets/')
    body = body.replace('id="intro-box"', 'id="intro-box" style="display:none"')
    shell = page.split('<script>',1)[1].split('</script>',1)[0]
    esc = html.escape
    from topics import topic_id, build_topics
    sitemap = [SITE_URL, SITE_URL+"vi/", SITE_URL+"en/"] + build_topics(
        payload, DOCS_DIR, SITE_URL, GTM_HEAD, GTM_FRAME, ANALYTICS, save, site_header, product_box
    )
    routes = json.loads((DATA_PATH.parent / "guide_routes.json").read_text(encoding="utf8"))
    for r in payload["repos"]:
        slug = r["slug"]
        if not re.fullmatch("[a-z0-9-]+", slug):
            raise ValueError(slug)
        base = SITE_URL + "repo/" + slug + "/"
        for lang in ("en", "vi"):
            vi = lang == "vi"
            folder = DOCS_DIR / "repo" / slug
            if vi:
                folder = folder / "vi"
            folder.mkdir(parents=True, exist_ok=True)
            url = base + ("vi/" if vi else "")
            sitemap.append(url)
            title = esc(r["title_" + lang])
            repo = esc(r["repository"])
            summary = esc(r["summary_" + lang])
            intro = esc(r["read_first_" + lang])
            scenario = esc(r["scenario_" + lang])
            image = SITE_URL + f"assets/social/{slug}-{lang}.jpg"
            social = routes[slug].get("social", {}).get(lang)
            share_title = title if social else f"{title} | {repo}"
            share_desc = esc(social[1]) if social else summary
            if social:
                card = assets / "social" / f"{slug}-{lang}.jpg"
                image += "?v=" + sha256(card.read_bytes()).hexdigest()[:12]
            first = esc(r.get("reading_url") or r["url"])
            hint = esc(r.get("discussion", {}).get(lang, ""))
            prompt = "Xem gợi ý của TechCraft" if vi else "See a suggested approach"
            detail = f"<details><summary>{prompt}</summary><p>{hint}</p></details>" if hint else ""
            for key, vi_text, en_text in (("mistake", "Lỗi dễ mắc", "Common pitfall"),
                                          ("limit", "Khi nào cần đổi cách làm?", "When does this break down?"),
                                          ("exercise", "Thử áp dụng", "Try it yourself")):
                if key in r:
                    detail += f"<details><summary>{vi_text if vi else en_text}</summary><p>{esc(r[key][lang])}</p></details>"
            example = r.get("worked", {}).get(lang, {})
            if example.get("focus"):
                detail += "<details><summary>" + esc(example["focus"]) + "</summary>" + "".join(
                    "<p>" + esc(example[k]) + "</p>" for k in ("baseline","change","cost")) + "</details>"
            path = next(p for p in payload["paths"] if slug in p["slugs"])
            order = path["slugs"]
            i = order.index(slug)
            related = " · ".join(f'<a href="{SITE_URL}repo/{s}/{"vi/" if vi else ""}">{s}</a>'
                                  for s in (order[i+1:] + order[:i])[:3])
            links = []
            if r["funnel"]["di_key"] != "HOME":
                links.append(f'<a href="{esc(r["funnel"]["di_url"])}">Dev Insider</a>')
                if not r["funnel"]["ud_url"].endswith("#udemy"):
                    course_name = "Udemy"
                    if r["funnel"]["ud_url"] == UD_URLS["PAY"][1]:
                        course_name = "Udemy · Payment System" if vi else "Udemy · Payment System (English)"
                    links.append(f'<a href="{esc(course_url(r["funnel"]["ud_url"], lang))}">{course_name}</a>')
            schema = learning_metadata(r["title_"+lang],r["summary_"+lang],url,image,lang,"exercise")
            extras = ""
            if "practice" in r:
                note, action, dest = r["practice"][lang]
                extras += f'<p>{esc(note)} <a href="{esc(dest)}">{esc(action)}</a></p>'
            if "preview" in r:
                q, a = r["preview"][lang]
                extras += f'<details><summary>Dev Insider · {esc(q)}</summary><p>{esc(a)}</p></details>'
            if "next_step" in r:
                question, reason = r["next_step"][lang]
                extras += f"<h2>{esc(question)}</h2><p>{esc(reason)}</p>"
                links.append('<a href="https://www.patreon.com/cw/techcraft_official/membership">' +
                             ("Xem quyền lợi hội viên" if vi else "View membership benefits") + "</a>")
            article = f"""<section id="spotlight" class="spotlight open" aria-live="polite">
  <div class="spot-body"><h1>{title}</h1>
    <p><a href="{esc(r['url'])}">{repo}</a></p>
    <p>{scenario}</p>{detail}
    <p>{summary}</p><p><a href="{first}">{intro}</a></p>{extras}
    <nav><strong><a href="{SITE_URL}topics/{topic_id(path)}/{"vi/" if vi else ""}">{esc(path[lang])}</a></strong> · {related}</nav>
    <p>{" · ".join(links)}</p>
  </div></section>"""
            content = body.replace('<section id="spotlight" class="spotlight" aria-live="polite"></section>', article)
            assert article in content
            save(folder / "index.html", f"""<!DOCTYPE html>
<html lang="{lang}"><head>
  <meta charset="utf-8">
  {GTM_HEAD}
  <meta name="viewport" content="width=device-width, initial-scale=1">
  {schema}
  <title>{title} | {repo} · TechCraft</title>
  <meta name="description" content="{summary}">
  <link rel="canonical" href="{url}">
  <link rel="alternate" hreflang="vi" href="{base}vi/">
  <link rel="alternate" hreflang="en" href="{base}">
  <meta property="og:title" content="{share_title}">
  <meta property="og:description" content="{share_desc}">
  <meta property="og:image" content="{image}">
  <meta property="og:url" content="{url}">
  <meta property="og:type" content="article">
  <meta property="og:site_name" content="TechCraft">
  <meta property="og:locale" content="{"vi_VN" if vi else "en_US"}">
  <meta property="og:image:alt" content="{title} · TechCraft">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:title" content="{title} | TechCraft">
  <meta name="twitter:description" content="{share_desc}">
  <meta name="twitter:image" content="{image}">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="/awesome-engineering/assets/techcraft-logo.png">
  <script>{shell}</script>
  <link rel="stylesheet" href="/awesome-engineering/assets/guide.css?v={revision}">
</head><body>{content}
  <script src="/awesome-engineering/assets/directory.js?v={revision}"></script>
  <script src="/awesome-engineering/assets/guide.js?v={revision}"></script>
</body></html>
""")
            lab = next((item for item in PLAYGROUNDS if item["slug"] == slug), None)
            if lab and hub:
                lab_base = SITE_URL.split("/awesome-engineering/")[0] + "/playgrounds/" + lab["id"] + "/"
                target = lab_base + lang + "/"
                heading = esc(lab["title_" + lang])
                desc = esc(lab["summary_" + lang])
                poster = SITE_URL + f"assets/social/lab-{lab['id']}-{lang}.jpg"
                fallback = (f'<section id="spotlight" class="spotlight open"><div class="spot-body"><h1>{heading}</h1>'
                            f'<p>{desc}</p><p>{"Bật JavaScript để thử." if vi else "Enable JavaScript to try it."}</p>'
                            f'<a href="{url}">{"Xem bài nền" if vi else "Background guide"}</a></div></section>')
                page_html = (folder / "index.html").read_text(encoding="utf8").replace(article, fallback)
                meta, rest = page_html.split("</head>", 1)
                meta = meta.replace(schema, learning_metadata(lab["title_"+lang],lab["summary_"+lang],target,poster,lang,"simulation"))
                meta = (meta.replace(f"{title} | {repo}", heading).replace(summary, desc)
                        .replace(f"{title} · TechCraft", f"{heading} · TechCraft").replace(image, poster)
                        .replace(f'href="{base}vi/"', f'href="{lab_base}vi/"')
                        .replace(f'hreflang="en" href="{base}"', f'hreflang="en" href="{lab_base}en/"')
                        .replace(f'rel="canonical" href="{url}"', f'rel="canonical" href="{target}"')
                        .replace(f'property="og:url" content="{url}"', f'property="og:url" content="{target}"'))
                dest = hub / "playgrounds" / lab["id"] / lang
                dest.mkdir(parents=True, exist_ok=True)
                save(dest / "index.html", meta + "</head>" + rest)
            # Explicit /en/ also serves the English document. Keep one canonical URL.
            if not vi:
                alias = folder / "en"
                alias.mkdir(exist_ok=True)
                (alias / "index.html").write_bytes((folder / "index.html").read_bytes())
    save(DOCS_DIR / "sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
         "".join("<url><loc>" + esc(u) + "</loc></url>\n" for u in sitemap) + "</urlset>\n")


def build_comment_links_md(payload: dict) -> str:
    repos = payload["repos"]
    lines = [
        "# TechCraft — Bảng Link Comment `awesome-engineering` (101 Repo)",
        "",
        f"> **Trang web live:** `{SITE_URL}` *(dùng cột VI cho bình luận tiếng Việt)*",
        "> **Quy tắc mới khi đăng bài share repo (Facebook / Threads / LinkedIn / YT Community):** Giữ thân bài sạch không link; đặt deep-link TechCraft ở bình luận đầu tiên thay vì dẫn thẳng sang repo ngoài.",
        "",
        "## Mẫu bình luận chuẩn cho bài `system-design-primer`",
        "",
        "```text",
        "⭐ System Design Primer — Repo gốc, bài thiết kế Pastebin và gợi ý xử lý tình huống cuối bài:",
        f"{SITE_URL}repo/system-design-primer/vi/",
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
        en_url = f"{SITE_URL}repo/{r['slug']}/"
        vi_url = f"{en_url}vi/"
        lines.append(f"| {r['order']} | `{r['repository']}` | {r['category_name_en']} | `{en_url}` | `{vi_url}` |")
    lines.append("")
    return "\n".join(lines)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--extract", action="store_true", help="Re-extract data/repos.json from local TechCraft toolbox")
    parser.add_argument("--hub", type=Path, help="Export the bilingual playground landing pages to the Hub checkout")
    parser.add_argument("--profile", type=Path, help="Optional directory with the organization profile README")
    args = parser.parse_args()
    if args.hub and not (args.hub / "scripts/build_hub.py").is_file():
        parser.error("Expected a TechCraft Hub checkout")

    if args.extract or not DATA_PATH.exists():
        payload = extract_all()
        print(f"EXTRACTED total_repos={payload['total_repos']} -> {DATA_PATH}")
    else:
        payload = json.loads(DATA_PATH.read_text(encoding="utf-8"))

    if args.hub:
        catalog = (args.hub / "scripts/insider_collections.json").read_text(encoding="utf8")
        (REPO_ROOT / "data/insider_collections.json").write_text(catalog, encoding="utf8", newline="\n")
    apply_routes(payload)
    for checkout in (args.hub, args.profile):
        if checkout:
            destination = checkout / "README.md"
            content = destination.read_text(encoding="utf8")
            for prefix, suffix in [("Thử ", " bài tương tác"), ("Explore ", " interactive challenges")]:
                content, count = re.subn(r"\[" + prefix + r"\d+" + suffix + r"\]", f"[{prefix}{len(PLAYGROUNDS)}{suffix}]", content)
                if count != 1:
                    parser.error(f"Expected one challenge link in {destination} for {prefix}")
            destination.write_text(content, encoding="utf8", newline="\n")
    if args.hub:
        learning = {"paths": payload["paths"],
                    "labs": [{"id": lab["id"], **{k:lab["title_"+k] for k in ("vi","en")}} for lab in PLAYGROUNDS],
                    "titles": {r["slug"]:{k:r["title_"+k] for k in ("vi","en")} for r in payload["repos"]}}
        # Use explicit topic overrides where the guide links to a single post.
        targets = {
            2160616: ["prompt-engineering-guide","ai-agents-for-beginners","awesome-mcp-servers","claude-cookbooks"],
            2126081: ["tech-interview-handbook","system-design-interview"],
            2555584: ["awesome-postgres","awesome-db-tools","awesome-mysql"],
            2115129: ["papers-we-love","bustub","build-your-own-x","awesome-database-learning"],
            2186651: ["system-design-101","spec-kit"],
            2116449: ["system-design-primer","awesome-redis"],
            2291707: ["api-guidelines","public-apis"],
            2351128: ["awesome-scalability"],
            2318606: ["awesome-distributed-systems","awesome-microservices"],
        }
        recommendations = {}
        for row in payload["repos"]:
            match = re.fullmatch(r"https://www.patreon.com/collection/([0-9]+)/?", row["funnel"]["di_url"])
            if match:
                recommendations[row["slug"]] = int(match[1])
        recommendations.update({slug: key for key, items in targets.items() for slug in items})
        # Validated series for topic-aware recommendations on the Hub.
        for r in payload["repos"]:
            if r["slug"] not in recommendations and r.get("follow_up"):
                cid=re.search(r"collection=(\d+)",r["follow_up"]["url"])
                if cid: recommendations[r["slug"]]=int(cid[1])
        for slug in ["llm-course","rag-techniques","llms-from-scratch","awesome-llm-apps","ml-for-beginners"]:
            if slug in learning["titles"]:recommendations[slug]=2160616
        learning["recommendations"] = recommendations
        # The Hub reuses only examples already published in free guides.
        topics = json.loads((DATA_PATH.parent / "search_topics.json").read_text(encoding="utf8"))
        learning["topicGuide"] = {cid: row[0] for cid, row in topics.items()}
        learning["labGuide"] = {item["id"]: item["slug"] for item in PLAYGROUNDS}
        sample_slugs = set(learning["labGuide"].values()) | set(learning["topicGuide"].values())
        sample_slugs.update(["spec-kit", "papers-we-love"])
        learning["samples"] = {row["slug"]: row["preview"] for row in payload["repos"]
                               if row["slug"] in sample_slugs and row.get("preview")}
        (args.hub / "scripts/learning.json").write_text(json.dumps(learning, ensure_ascii=False, indent=2) + "\n", encoding="utf8", newline="\n")
    README_PATH.write_text(build_readme(payload), encoding="utf-8", newline="\n")
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    HTML_PATH.write_text(build_html(payload), encoding="utf-8", newline="\n")
    NOTFOUND_PATH = DOCS_DIR / "404.html"
    NOTFOUND_PATH.write_text(build_404_html(payload), encoding="utf-8", newline="\n")
    for locale in ("vi", "en"):
        dest = DOCS_DIR / locale
        dest.mkdir(exist_ok=True)
        (dest / "index.html").write_text(build_html(payload, locale), encoding="utf8", newline="\n")
    build_guides(payload, HTML_PATH.read_text(encoding="utf8"), args.hub)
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
