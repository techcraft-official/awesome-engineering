"""Verify bilingual destinations after building both Pages sites."""
import argparse
import json
import re
from pathlib import Path
from html import unescape

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


def read(path):
    return path.read_text(encoding="utf8")


def check_index(path, count):
    content = read(path)
    for lang, label in [("vi", f"Thử {count} bài tương tác"), ("en", f"Explore {count} interactive challenges")]:
        assert f"[{label}](https://techcraft-official.github.io/{lang}/?utm_source=github#labs)" in content, (path, lang)


def check(hub, profile):
    labs = json.loads(read(ROOT / "data/playgrounds.json"))
    count = len(labs)
    check_index(ROOT / "README.md", count)
    if profile:
        check_index(profile / "README.md", count)
    for page in (DOCS / "topics").rglob("index.html"):
        lang = "vi" if page.parent.name == "vi" else "en"
        locale = {"vi": "vi_VN", "en": "en_US"}[lang]
        html = read(page)
        assert f'property="og:locale" content="{locale}"' in html, page
        assert f'-{lang}.jpg' in html, page
    for locale in ("vi", "en"):
        assert f'lang="{locale}"' in read(DOCS / locale / "index.html")
    if not hub:
        return
    check_index(hub / "README.md", count)
    learning = json.loads(read(hub / "scripts/learning.json"))
    assert read(ROOT / "scripts/analytics.js") == read(hub / "scripts/analytics.js")
    groups = json.loads(read(hub / "scripts/insider_collections.json"))
    assert json.loads(read(ROOT / "data/insider_collections.json")) == groups
    ids = {row[0] for group in groups for row in group[2]}
    topics = json.loads(read(ROOT / "data/search_topics.json"))
    assert set(topics) == {str(key) for key in ids}
    assert set(learning["recommendations"]) <= learning["titles"].keys()
    assert set(learning["recommendations"].values()) <= ids
    assert all(slug in learning["titles"] for slug, aliases in topics.values())
    for slug, expected in {"spec-kit":2186651, "papers-we-love":2115129, "prompt-engineering-guide":2160616}.items():
        assert learning["recommendations"][slug] == expected
    assert learning["recommendations"]["system-design-101"] == 2186651
    assert learning["labs"] == [
        {"id": row["id"], "vi": row["title_vi"], "en": row["title_en"]} for row in labs
    ]
    for lang in ("vi", "en"):
        home = read(hub / lang / "index.html")
        assert 'Xem 3 chương trình học' not in home
        assert f'id="lab-more">{count - 1} ' in home
        assert re.findall(r'href="/playgrounds/([^/]+)/' + lang + '/"', home.split('id="labs"', 1)[1].split("</section>", 1)[0]) == [lab["id"] for lab in labs]
        for lab in labs:
            key = lab["id"]
            route = f'/playgrounds/{key}/{lang}/'
            assert f'href="{route}"' in home, route
            html = read(hub / route.strip("/") / "index.html")
            assert f'lang="{lang}"' in html and f'lab-{key}-{lang}.jpg' in html, route
            assert (DOCS / f"assets/social/lab-{key}-{lang}.jpg").is_file()
        for slug, titles in learning["titles"].items():
            html = read(DOCS / "repo" / slug / lang / "index.html")
            assert titles[lang] in unescape(html), slug
    cases = json.loads(read(hub / "scripts/incidents.json"))
    assert set(cases) == {"pending","pool","vacuum"}
    sitemap = read(hub / "hub-sitemap.xml")
    for key, case in cases.items():
        for lang in ("vi", "en"):
            slug = case["slug"]
            url = f"https://techcraft-official.github.io/cases/{slug}/{lang}/"
            page = read(hub / "cases" / slug / lang / "index.html")
            assert f'<link rel="canonical" href="{url}"' in page and url in sitemap
            assert f'property="og:url" content="{url}"' in page
            assert case[lang][0] in unescape(page) and case["source"] in page
            image = f"assets/social/{slug}-{lang}.jpg"
            assert image in page and (hub / image).is_file()
            assert page.count('class="btn btn-primary case-origin"') == 1
            assert 'class="case-model"' in page and f'id="case-{key}"' in page
            if key == "pending":
                assert all(f"/posts/{post}" in page for post in ("160402749","161106747"))
                payment = "payment-udemy-en" if lang == "en" else "payment-udemy"
                assert f'href="https://dub.sh/{payment}"' in page
    for page in (DOCS / "404.html", hub / "404.html"):
        assert 'data-vi=' in read(page) and 'data-en=' in read(page), page


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hub", type=Path)
    parser.add_argument("--profile", type=Path)
    args = parser.parse_args()
    check(args.hub, args.profile)
    print("Bilingual link and metadata checks passed")
