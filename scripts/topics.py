"""Static bilingual reading paths. Keep all navigation usable without scripts."""
from html import escape as e
import re


def topic_id(path):
    return re.sub("[^a-z0-9]+", "-", path["en"].lower()).strip("-")


def build_topics(data, docs, site, head, frame, analytics, save):
    paths = data["paths"]
    repos = {r["slug"]: r for r in data["repos"]}
    base = site + "topics/"
    urls = []
    for path in [None, *paths]:
        key = topic_id(path) + "/" if path else ""
        for lang in ("vi", "en"):
            vi = lang == "vi"
            suffix = "vi/" if vi else ""
            other = "" if vi else "vi/"
            url = base + key + suffix
            urls.append(url)
            home = "Lộ trình học" if vi else "Learning paths"
            label = "Danh bạ" if vi else "Directory"
            units = "bài" if vi else "lessons"
            title = e(path[lang]) if path else home
            n = len(path["slugs"]) if path else len(repos)
            lead = ("Thử tự giải từng tình huống, sau đó mở gợi ý và kiểm tra giới hạn của cách làm." if vi else
                    "Try each scenario first, then compare your answer with a suggested approach and its limits.")
            if not path:
                lead = ("Chọn một trong 18 chủ đề để bắt đầu với tình huống thực tế từ các dự án mã nguồn mở." if vi else
                        "Choose one of 18 topics to practise engineering decisions with open source projects.")
            cards = []
            for i, item in enumerate(path["slugs"] if path else paths, 1):
                if path:
                    r = repos[item]
                    tag = r["repository"]
                    text = r["scenario_" + lang]
                    name = r["title_" + lang]
                    href = site + "repo/" + item + "/" + suffix
                else:
                    tag = f'{len(item["slugs"])} {units}'
                    name = item[lang]
                    text = repos[item["slugs"][0]]["title_" + lang]
                    href = base + topic_id(item) + "/" + suffix
                cards.append(f'<li><a href="{href}"><small>{i:02} · {e(tag)}</small><h2>{e(name)} →</h2><p>{e(text)}</p></a></li>')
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
<style>
:root {{color-scheme:light dark;--bg:#f7f9fa;--card:white;--ink:#172838;--muted:#45596a;--accent:#00685d;--line:#d0dbe1}}
@media(prefers-color-scheme:dark){{:root{{--bg:#0d1117;--card:#161b22;--ink:#edf3f9;--muted:#b3c1ce;--accent:#62ddc8;--line:#303b49}}}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 system-ui,sans-serif;overflow-wrap:anywhere}}
main{{max-width:950px;margin:auto;padding:0 5% 3rem}}
nav{{display:flex;align-items:center;flex-wrap:wrap;gap:0 1rem;border-bottom:1px solid var(--line)}}
a{{color:var(--accent);text-decoration:none;display:block;font-weight:650;padding:.9rem 0}}
nav a:first-child{{margin-right:auto;color:var(--ink)}}
a:hover,a:focus-visible{{text-decoration:underline}}
h1,h2{{line-height:1.25;margin:.5em 0;text-wrap:balance}}
h1{{font-size:clamp(1.8rem,5vw,2.8rem);margin-top:1em}}h2{{font-size:1.16rem;color:var(--ink)}}
p{{color:var(--muted);font-weight:400;margin:.25rem 0}}
ol{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,23rem),1fr));padding:0;gap:1rem;list-style:none;margin-top:1.7rem}}
li{{border-radius:12px;border:1px solid var(--line);background:var(--card)}}
li:hover{{border-color:var(--accent)}}li a{{box-sizing:border-box;padding:1.2rem;height:100%}}
</style></head><body>
{frame}
<main><nav><a href="/?lang={lang}">TechCraft</a><a href="{site}?lang={lang}">{label}</a>
<a href="{base}{suffix}">{home}</a><a href="{base}{key}{other}">{"English" if vi else "Tiếng Việt"}</a></nav>
<h1>{title} · {n} {units}</h1><p>{lead}</p>
<ol>{"".join(cards)}</ol><a href="{base}{suffix}">{home} ↑</a></main>
<script>
(() => {{
const lang = "{lang}", currentRepo = () => null, product = () => null, placement = () => "content";
{analytics}
}})();
</script></body></html>""")
    return urls
