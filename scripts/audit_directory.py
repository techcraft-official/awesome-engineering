"""Check public reading links and prepare a reviewable snapshot of star counts."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
from time import sleep
from urllib.error import HTTPError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / 'data/repos.json'


def probe(url):
    if urlparse(url).scheme != 'https' or urlparse(url).hostname not in {
            'github.com', 'www.promptingguide.ai', 'bytebytego.com', 'cstack.github.io'}:
        return 'unverified', 'review host'
    for attempt in range(2):
        try:
            request = Request(url, method='GET', headers={'User-Agent': 'TechCraft-directory-link-check/1.0'})
            with urlopen(request, timeout=12) as response:
                return 'ok', response.status
        except HTTPError as exc:
            code = exc.code
            exc.close()
            if code in (403, 429):
                break
        except OSError:
            code = 'network error'
        if not attempt:
            sleep(1)
    return ('broken' if code in (404, 410) else 'unverified'), code


def audit(repo):
    sleep(0.4)
    status, code = probe(repo['reading_url'])
    return dict(slug=repo['slug'], url=repo['reading_url'], status=status, code=code)


def update(data, stars, date):
    assert set(stars) == {r['slug'] for r in data['repos']}
    for repo in data['repos']:
        value = stars[repo['slug']]
        assert type(value) is int and value >= 0
        repo.update(stars_num=value, stars_display=f'{value / 1000:.1f}k' if value >= 1000 else str(value), checked=date)
    data['updated_at'] = date


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('--stars', type=Path, help='Update local catalog only with a complete snapshot')
    cli.add_argument('--report', type=Path, default=Path('links.json'))
    args = cli.parse_args()
    data = json.loads(CATALOG.read_text('utf8'))
    bundled = (ROOT / 'docs/assets/directory.js').read_text('utf8')
    repos = json.loads(bundled.split(' = ', 1)[1].strip().rstrip(';'))['repos']
    assert {r['slug'] for r in repos} == {r['slug'] for r in data['repos']}
    with ThreadPoolExecutor(3) as pool:
        checks = list(pool.map(audit, repos))
    args.report.write_text(json.dumps(checks, indent=2) + '\n', encoding='utf8')
    counts = Counter(c['status'] for c in checks)
    print(dict(counts))
    if args.stars:
        update(data, json.loads(args.stars.read_text('utf8')), datetime.now(timezone.utc).date().isoformat())
        CATALOG.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf8', newline='\n')
    if counts['broken'] or counts['unverified']:
        raise SystemExit('Review links.json for broken or unverified URLs')


if __name__ == '__main__':
    main()
