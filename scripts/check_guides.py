"""Offline release checks. Run after build_directory.py."""
from pathlib import Path
import json
import re
import xml.etree.ElementTree as ET
from hashlib import sha256
from html import escape
from urllib.parse import urlparse
from check_locales import check as check_locales

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
data = json.loads((ROOT / "data/repos.json").read_text(encoding="utf8"))
routes = json.loads((ROOT / "data/guide_routes.json").read_text(encoding="utf8"))
readme = (ROOT / "README.md").read_text(encoding="utf8")
home = (DOCS / "index.html").read_text(encoding="utf8")
bundled = (DOCS / "assets/directory.js").read_text(encoding="utf8")
live = json.loads(home.split('id="repos-data" type="application/json">')[1].split("</script>")[0])
assert live == json.loads(bundled.split(" = ", 1)[1].strip().rstrip(";"))
check_locales(None, None)
assert len(live["repos"]) == data["total_repos"] == 101
assert len({r["slug"] for r in live["repos"]}) == 101
assert set(routes) == {r["slug"] for r in live["repos"]}
def check_menu(html):
    insider = re.findall('<a class="gh-tab gh-tab-di"[^>]*>', html)
    assert len(insider) == 1
    assert 'href="https://www.patreon.com/cw/techcraft_official/membership"' in insider[0]
    assert 'target="_blank"' in insider[0] and 'rel="noopener noreferrer"' in insider[0]
    udemy = re.findall('<a class="gh-tab gh-tab-ud"[^>]*>', html)
    assert len(udemy) == 1 and '#udemy"' in udemy[0] and 'target=' not in udemy[0]


check_menu(home)
for script in (home, (DOCS / "assets/guide.js").read_text(encoding="utf8")):
    assert script.index('${scenarioHtml}') < script.index('class="spot-next-step"') < script.index('class="spot-next-meta"')
    assert script.index('class="spot-actions"') < script.index('${scenarioHtml}') < script.index('class="md-alert md-alert-note"') < script.index('class="md-alert md-alert-tip"')
assert ".gh-sidebar .sb-products { display:none" not in (DOCS / "assets/guide.css").read_text(encoding="utf8")
paths = live["paths"]
slugs = [s for p in paths for s in p["slugs"]]
assert len(paths) == 18 and len(slugs) == len(set(slugs)) == 101 and set(slugs) == set(routes)
assert all(len(p["slugs"]) >= 4 and p["vi"] and p["en"] for p in paths)
assert sum("mistake" in r for r in live["repos"]) == 101
assert sum("worked" in r for r in live["repos"]) == 20
assert len({r["follow_up"]["url"] for r in live["repos"] if "follow_up" in r}) == 25
urls = set()
for r in live["repos"]:
    slug = r["slug"]
    assert re.fullmatch("[a-z0-9-]+", slug)
    assert r["reading_url"] != r["url"]
    assert urlparse(r["reading_url"]).scheme == "https", slug
    assert r["reading_url"] in readme, slug
    assert r["funnel"]["di_key"] == routes[slug]["series"]
    if "follow_up" in r:
        assert r["funnel"]["di_url"] == routes[slug]["follow_up"]["url"]
        assert re.fullmatch(r"https://www.patreon.com/posts/\d+(?:\?collection=\d+)?", r["funnel"]["di_url"])
    elif r["funnel"]["di_key"] != "HOME":
        assert r["funnel"]["di_url"].startswith("https://www.patreon.com/collection/"), slug
    for lang in ("en", "vi"):
        suffix = "repo/" + slug + "/" + ("vi/" if lang == "vi" else "")
        url = data["site_url"] + suffix
        urls.add(url)
        html = (DOCS / suffix / "index.html").read_text(encoding="utf8")
        if lang == "en":
            assert html == (DOCS / suffix / "en/index.html").read_text(encoding="utf8")
        image = f"assets/social/{slug}-{lang}.jpg"
        assert (DOCS / image).is_file()
        if "social" in routes[slug]:
            title, description = routes[slug]["social"][lang]
            assert title == r["title_" + lang] and len(title) <= 65
            assert f'property="og:title" content="{escape(title)}"' in html
            assert f'property="og:description" content="{escape(description)}"' in html
            image += "?v=" + sha256((DOCS / image).read_bytes()).hexdigest()[:12]
            if "practice" in r:
                assert "next_step" not in r
            else:
                assert all(escape(text) in html for text in r["next_step"][lang])
                assert "membership" in html
        assert f'property="og:image" content="{data["site_url"]}{image}"' in html
        check_menu(html)
        assert 'id="sb-eco-h"' in html and 'id="sb-ud-links"' in html
        for field in (["discussion", "mistake", "limit"] if "mistake" in r else ["exercise"]):
            assert r[field][lang] and escape(r[field][lang]) in html
        example = r.get("worked", {}).get(lang, {})
        if example.get("focus"):
            for field in ("focus","baseline","change","cost"):
                assert escape(example[field]) in html, (slug, lang, field)
        article = html.split('id="spotlight"', 1)[1].split("</section>", 1)[0]
        related = re.findall(r'/repo/([a-z0-9-]+)/(?:vi/)?"', article)
        assert len(set(related)) == 3 and slug not in related and set(related) <= set(routes)
        assert ('>Dev Insider</a>' in article) == (r["funnel"]["di_key"] != "HOME")
        course_links = re.findall(r'<a href="([^"]+)">Udemy(?: · [^<]*)?</a>', article)
        course_url = r["funnel"]["ud_url"]
        if lang == "en" and course_url == "https://dub.sh/payment-udemy":
            course_url += "-en"
        assert course_links == ([] if course_url.endswith("#udemy") else [escape(course_url)])
        for key, text in (("di_url","Dev Insider"), ("ud_url","Udemy")):
            if f">{text}</a>" in article:
                assert escape(r["funnel"][key]) in article
        for marker in [f'lang="{lang}"', f'rel="canonical" href="{url}"',
                       f'property="og:url" content="{url}"', 'property="og:image"',
                       escape(r["title_" + lang]), escape(r["read_first_" + lang]),
                       escape(r["reading_url"]), escape(r["scenario_" + lang]), "/assets/guide.js"]:
            assert marker in html, (slug, lang, marker)
locs = {loc.text for loc in ET.parse(DOCS / "sitemap.xml").iterfind(".//{*}loc")}
from topics import topic_id
topics = set()
for path in [None, *paths]:
    for suffix in ("", "vi/"):
        route = "topics/" + (topic_id(path) + "/" if path else "") + suffix
        target = data["site_url"] + route
        topics.add(target)
        page = (DOCS / route / "index.html").read_text(encoding="utf8")
        assert f'rel="canonical" href="{target}"' in page
        locale = "vi" if suffix else "en"
        hub = f"https://techcraft-official.github.io/{locale}/"
        assert 'class="gh-header"' in page and 'class="gh-tabs"' in page
        assert f'id="tab-udemy" href="{hub}#udemy"' in page
        assert 'class="gh-tab gh-tab-di" href="https://www.patreon.com/cw/techcraft_official/membership" target="_blank"' in page
        assert 'class="gh-page path-layout"' in page and 'class="gh-sidebar"' in page
        assert page.index('id="path-progress"') < page.index('id="sb-eco-h"')
        assert page.count('class="sb-ud-link"') == 4
        expected = "https://dub.sh/payment-udemy" + ("-en" if locale == "en" else "")
        assert f'href="{expected}"' in page
        assert ('Hệ sinh thái đào sâu' if suffix else 'Deep-Dive Ecosystem') in page
        cards = [path] if path else paths
        assert page.count('class="path-main"') == len(cards)
        assert page.count("<details>") == (0 if path else len(paths))
        def lesson_href(slug):
            return data["site_url"] + "repo/" + slug + "/" + suffix
        assert re.findall(r'class="path-main" href="([^"]+)"', page) == [
            lesson_href(card["slugs"][0]) for card in cards
        ]
        assert re.findall(r'class="step" data-slug="[^"]+" href="([^"]+)"', page) == [
            lesson_href(slug) for card in cards for slug in card["slugs"]
        ]
        assert "assets/guide.css?v=" in page
        assert page.count("GTM-TWMX5Q8W") == 2
        for link in re.findall('href="([^"]+)"', page):
            if link.startswith(data["site_url"]):
                assert (DOCS / link[len(data["site_url"]):].split("?")[0] / "index.html").exists(), link
assert len(topics) == 38 and urls | topics | {data["site_url"] + suffix for suffix in ("", "en/", "vi/")} == locs
print(f"Verified {len(routes)} repositories, {len(urls)} guides, {len(locs)} sitemap entries")

for lang in ("vi", "en"):
    variant = (DOCS / lang / "index.html").read_text(encoding="utf8")
    assert f'<html lang="{lang}">' in variant and f'assets/social/directory-{lang}.jpg' in variant
    assert 'id="shelf"' in variant and 'id="query-tips"' in variant
for route in topics:
    page = (DOCS / route.removeprefix(data["site_url"]) / "index.html").read_text(encoding="utf8")
    image = re.search(r'property="og:image" content="([^"]+)"', page)[1]
    assert (DOCS / image.removeprefix(data["site_url"])).is_file()
for item in live["repos"]:
    if "worked" in item:
        for lesson in item["worked"].values():
            assert set(lesson) - {"focus"} == {"flow","baseline","change","cost","question","correct","incorrect","reason"}
            assert all(lesson.values()) and lesson["correct"] != lesson["incorrect"]

labs = json.loads((ROOT / "data/playgrounds.json").read_text(encoding="utf8"))
assert {item["id"] for item in labs} >= {'connection-pool', 'cache', 'queue', 'load-balancer', 'replica-lag', 'rate-limit', 'idempotency', 'index-scan', 'retry', 'stampede'}
for item in labs:
    repo = next(r for r in live["repos"] if r["slug"] == item["slug"])
    assert repo["follow_up"] and not repo["funnel"]["ud_url"].endswith("#udemy")
    for lang in ("vi", "en"):
        assert item["title_"+lang] and item["summary_"+lang]
        assert (DOCS / "assets/social" / f"lab-{item['id']}-{lang}.jpg").is_file()

previews = json.loads((ROOT / "data/previews.json").read_text(encoding="utf8"))
assert set(previews) == {slug for slug, route in routes.items() if route["series"] != "HOME"}
for slug, preview in previews.items():
    item = next(r for r in live["repos"] if r["slug"] == slug)
    assert preview == item["preview"]
    assert item["funnel"]["di_url"].startswith("https://www.patreon.com/")
    for lang in ("vi", "en"):
        question, explanation = preview[lang]
        assert question and explanation
        html = (DOCS / "repo" / slug / lang / "index.html").read_text(encoding="utf8")
        assert escape(question) in html and escape(explanation) in html
assert len(labs) == len({lab["slug"] for lab in labs}) == len({lab["id"] for lab in labs})
for lab in labs:
    if "range" in lab:
        lo, hi, step, initial = lab["range"]
        assert all(lo <= n <= hi and (n-lo) % step == 0 for n in (initial, lab["sample"]))
        assert initial != lab["sample"]
print(f"Verified {len(previews)} bilingual previews and {len(labs)} playground definitions")

# Only explicitly selected lessons may switch their recommendation to Payment.
payment_url = "https://dub.sh/payment-udemy"
targets = {slug for slug, route in routes.items() if route.get("udemy") == "PAY"}
assert {"public-apis", "system-design-101", "microservices-demo", "eng-practices"} <= targets
assert {r["slug"] for r in live["repos"] if r["funnel"]["ud_url"] == payment_url} == targets
assert readme.count(f"({payment_url})") == readme.count(f"({payment_url}-en)") == 1
for lang in ("vi", "en"):
    for page in [(DOCS / lang / "index.html"), DOCS / "repo" / "system-design-101" / lang / "index.html"]:
        html = page.read_text(encoding="utf8")
        menu = html.split('id="tab-udemy"', 1)[1].split("</a>", 1)[0]
        assert '<span class="counter">4</span>' in menu
        assert payment_url + ("-en" if lang == "en" else "") in html
print(f"Verified 4 courses and {len(targets)} contextual Payment links")


# Public Patreon post IDs and titles reviewed together. An HTTP 200 alone is insufficient.
verified = json.loads((ROOT / "data/verified_posts.json").read_text(encoding="utf8"))
targets_by_slug = {**routes, **{"lab:" + l["id"]: l for l in labs}}
assert set(verified) == {k for k, v in targets_by_slug.items() if "follow_up" in v}
for slug, record in verified.items():
    ref = targets_by_slug[slug]["follow_up"]
    assert ref["url"] == f'https://www.patreon.com/posts/{record["post"]}' + (f'?collection={record["collection"]}' if record["collection"] else ""), slug
    assert ref["part"] == record["part"] and f'P{ref["part"]:02d} ' in record["title"], slug
    for term in ("WAL", "Rate limiting"):
        if term.lower() in ref["en"].lower():
            assert term.lower() in record["title"].lower(), slug
for slug in ("build-your-own-x", "awesome-postgres"):
    assert verified[slug]["post"] == "155839122"
for slug in ("computer-science", "ui-ux-pro-max-skill"):
    for lang in ("vi", "en"):
        assert routes[slug]["practice"][lang][2] in (DOCS / "repo" / slug / lang / "index.html").read_text(encoding="utf8")
print(f"Verified post identities for {len(verified)} links")

# Optional online comparison for a release that adds or changes Patreon targets.
import sys
if "--check-patreon" in sys.argv:
    import html
    import requests  # Optional dependency for live checks only
    import time
    for url, expected in {targets_by_slug[k]["follow_up"]["url"]: v["title"] for k,v in verified.items()}.items():
        page = requests.get(url, timeout=25)
        page.raise_for_status()
        markup = page.content.decode("utf-8")
        title = re.search(r"<title[^>]*>(.*?)</title>", markup, re.S | re.I)
        assert title and html.unescape(title[1]).split(" | TechCraft")[0].strip() == expected, url
        print("Matched", url, flush=True)
        time.sleep(1)
