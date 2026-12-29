"""Offline release checks. Run after build_directory.py."""
from pathlib import Path
import json
import re
import xml.etree.ElementTree as ET
from html import escape
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
data = json.loads((ROOT / "data/repos.json").read_text(encoding="utf8"))
routes = json.loads((ROOT / "data/guide_routes.json").read_text(encoding="utf8"))
readme = (ROOT / "README.md").read_text(encoding="utf8")
home = (DOCS / "index.html").read_text(encoding="utf8")
bundled = (DOCS / "assets/directory.js").read_text(encoding="utf8")
live = json.loads(home.split('id="repos-data" type="application/json">')[1].split("</script>")[0])
assert live == json.loads(bundled.split(" = ", 1)[1].strip().rstrip(";"))
assert len(live["repos"]) == data["total_repos"] == 101
assert len({r["slug"] for r in live["repos"]}) == 101
assert set(routes) == {r["slug"] for r in live["repos"]}
urls = set()
for r in live["repos"]:
    slug = r["slug"]
    assert re.fullmatch("[a-z0-9-]+", slug)
    assert r["reading_url"] != r["url"]
    assert urlparse(r["reading_url"]).scheme == "https", slug
    assert r["reading_url"] in readme, slug
    assert r["funnel"]["di_key"] == routes[slug]["series"]
    if r["funnel"]["di_key"] != "HOME":
        assert r["funnel"]["di_url"].startswith("https://www.patreon.com/collection/"), slug
    for lang in ("en", "vi"):
        suffix = "repo/" + slug + "/" + ("vi/" if lang == "vi" else "")
        url = data["site_url"] + suffix
        urls.add(url)
        html = (DOCS / suffix / "index.html").read_text(encoding="utf8")
        for marker in [f'lang="{lang}"', f'rel="canonical" href="{url}"',
                       f'property="og:url" content="{url}"', 'property="og:image"',
                       escape(r["title_" + lang]), escape(r["read_first_" + lang]),
                       escape(r["reading_url"]), escape(r["funnel"]["di_url"]),
                       escape(r["funnel"]["ud_url"]), "/assets/guide.js"]:
            assert marker in html, (slug, lang, marker)
locs = {loc.text for loc in ET.parse(DOCS / "sitemap.xml").iterfind(".//{*}loc")}
assert urls | {data["site_url"]} == locs
print(f"Verified {len(routes)} repositories, {len(urls)} guides, {len(locs)} sitemap entries")
