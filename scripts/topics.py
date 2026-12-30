"""Static bilingual reading paths. Keep all navigation usable without scripts."""
from html import escape as e
from hashlib import sha256
from pathlib import Path
import re


def topic_id(path):
    return re.sub("[^a-z0-9]+", "-", path["en"].lower()).strip("-")


def render_card(path, repos, site, lang, single):
    vi = lang == "vi"
    suffix = "vi/" if vi else ""
    slugs = path["slugs"]
    steps = []
    for i, slug in enumerate(slugs, 1):
        title = e(repos[slug]["title_" + lang])
        href = f"{site}repo/{slug}/{suffix}"
        steps.append(f'<a class="step" data-slug="{slug}" href="{href}"><span>{i:02}</span><b>{title}</b></a>')
    first = slugs[0]
    name = "" if single else f'<h2>{e(path[lang])}</h2>'
    first_title = e(repos[first]["title_" + lang])
    start = "Bắt đầu · Bài 1 →" if vi else "Start · Lesson 1 →"
    main = (f'<a class="path-main" href="{site}repo/{first}/{suffix}">{name}'
            f'<small>{first_title}</small><span class="path-go">{start}</span></a>')
    menu = "".join(steps)
    if not single:
        label = f"Xem {len(slugs)} bài" if vi else f"View {len(slugs)} lessons"
        separate = "Mở trang lộ trình →" if vi else "Open path page →"
        menu = (f'<details><summary>{label}</summary>{menu}'
                f'<a class="path-link" href="{site}topics/{topic_id(path)}/{suffix}">{separate}</a></details>')
    return f'<li class="path-tile">{main}{menu}</li>'


def build_topics(data, docs, site, head, frame, analytics, save):
    paths = data["paths"]
    repos = {r["slug"]: r for r in data["repos"]}
    base = site + "topics/"
    styles = Path(__file__).with_suffix(".css").read_text(encoding="utf8")
    script = Path(__file__).with_suffix(".js").read_text(encoding="utf8")
    revision = sha256((docs / "assets/guide.css").read_bytes()).hexdigest()[:12]
    urls = []
    for path in [None, *paths]:
        key = topic_id(path) + "/" if path else ""
        for lang in ("vi", "en"):
            vi = lang == "vi"
            suffix = "vi/" if vi else ""
            url = base + key + suffix
            urls.append(url)
            home = f"{len(paths)} lộ trình" if vi else f"{len(paths)} learning paths"
            label = "Danh bạ" if vi else "Directory"
            units = "bài" if vi else "lessons"
            title = e(path[lang]) if path else home
            n = len(path["slugs"]) if path else len(repos)
            lead = f"{n} {units}" if path else (
                "Chọn lộ trình để vào học ngay. Bạn cũng có thể xem từng bài trước khi chọn." if vi else
                "Choose a path to start now, or preview its lessons first.")
            cards = [render_card(item, repos, site, lang, bool(path)) for item in ([path] if path else paths)]
            back = base + suffix if path else site + lang + "/"
            switches = []
            for locale, ending in (("en", ""), ("vi", "vi/")):
                current = ' aria-current="page"' if locale == lang else ""
                switches.append(f'<a href="{base}{key}{ending}" hreflang="{locale}"{current}>{locale.upper()}</a>')
            folder = docs / "topics" / key / suffix
            folder.mkdir(parents=True, exist_ok=True)
            desc = e(repos[path["slugs"][0]]["scenario_" + lang]) if path else lead
            image = site + "assets/social/" + ("path-" + topic_id(path) if path else "topics") + "-" + lang + ".jpg"
            save(folder / "index.html", f"""<!doctype html>
<html lang="{lang}"><head>
<meta charset="utf-8">
{head}
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · {n} {units} | TechCraft</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{base}{key}">
<link rel="alternate" hreflang="vi" href="{base}{key}vi/">
<meta property="og:title" content="{title} · TechCraft">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{image}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
<script>try{{if(localStorage.getItem("tc_theme")==="light")document.documentElement.dataset.theme="light"}}catch{{}}</script>
<link rel="stylesheet" href="/awesome-engineering/assets/guide.css?v={revision}">
<style>{styles}</style></head><body>
{frame}
<header class="gh-header"><div class="gh-header-inner">
  <div class="gh-crumb">
    <a class="gh-brand-link" href="/{lang}/">
      <img class="gh-logo" src="/awesome-engineering/assets/techcraft-logo.png" alt="TechCraft">techcraft-official
    </a>
  </div>
  <div class="gh-header-right">
    <button type="button" class="gh-theme-btn" id="btn-theme" hidden aria-label="{"Đổi giao diện" if vi else "Change theme"}">☼</button>
    <nav class="seg-control path-lang" aria-label="{"Ngôn ngữ" if vi else "Language"}">{"".join(switches)}</nav>
  </div>
</div></header>
<main class="path-page{" path-single" if path else ""}">
  <nav><a href="{back}">← {home if path else label}</a></nav>
  <h1>{title}</h1><p>{lead}</p>
  <ol class="path-grid">{"".join(cards)}</ol>
</main>
<script>
(() => {{
const lang = "{lang}", currentRepo = () => null, product = () => null, placement = () => "content";
{analytics}
{script}
}})();
</script></body></html>""")
    return urls
