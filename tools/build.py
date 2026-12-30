"""Build an offline-readable portfolio with normal links and useful HTML before JS."""
from __future__ import annotations

import json
import re
from pathlib import Path
from urllib.parse import urlsplit
from xml.sax.saxutils import escape
from jinja2 import Environment, FileSystemLoader, StrictUndefined

ROOT = Path(__file__).resolve().parents[1]
URL = 'https://just404it.github.io/just404it-site/'
HOME = 'https://www.just404it.com/'
SITE_NAME = 'James Earl Cox III'
HIGHLIGHTS = [
    'echeese-zone', 'temporality', 'bundle-kitt',
    'dont-kill-the-cow', 'you-must-be-18-or-older-to-enter',
]
TEMPLATES = Environment(
    loader=FileSystemLoader(ROOT / 'templates'),
    undefined=StrictUndefined, autoescape=True, trim_blocks=True, lstrip_blocks=True,
)
TEMPLATES.globals.update(site=URL, home=HOME, author=SITE_NAME)


def save(filename: str, body: str) -> None:
    path = (ROOT / filename).resolve()
    if not path.is_relative_to(ROOT):
        raise ValueError('Invalid output path')
    path.parent.mkdir(exist_ok=True, parents=True)
    payload = (body.rstrip() + '\n').encode()
    if not path.exists() or path.read_bytes() != payload:
        path.write_bytes(payload)


def portfolio():
    entries = json.loads((ROOT / 'data/portfolio.json').read_text('utf-8'))
    index, numbers = {}, set()
    for item in entries:
        slug = item['slug']
        if not re.fullmatch(r'[a-z0-9_-]+', slug) or slug in index:
            raise ValueError(f'Invalid project slug: {slug}')
        if not item['title'] or not item['description']:
            raise ValueError(f'Missing copy for {slug}')
        if item['image']:
            img = item['image']
            if not re.fullmatch(r'assets/work/[a-z0-9_-]+\.webp', img) or not (ROOT / img).is_file():
                raise ValueError(f'Invalid art for {slug}')
        for target in item['links']:
            url = urlsplit(target['url'])
            if url.scheme != 'https' or url.hostname not in {
                'store.steampowered.com', 'just404it.itch.io',
                'seeminglypointless.itch.io', 'gamejolt.com',
            }:
                raise ValueError(f'Invalid destination for {slug}')
        ids = item['numbers']
        if any(n in numbers or not 1 <= n <= 100 for n in ids):
            raise ValueError(f'Invalid series number for {slug}')
        numbers.update(ids)
        item['number'] = max(ids, default=0)
        item['display'] = f'{min(ids):02}–{max(ids):02}' if len(ids) > 1 else str(item['number']).zfill(2)
        item['type'] = item['category'].split('·')[-1].strip()
        item['path'] = f'games/{slug}/'
        item['origin'] = HOME + item['path']
        index[slug] = item
    return index


def main() -> None:
    projects = portfolio()
    archive = sorted((p for p in projects.values() if p['number']),
                     key=lambda game: -game['number'])
    featured = [projects[s] for s in HIGHLIGHTS]
    pages = []

    def render(view, path, title, description, canonical=None, public=True, **data):
        base = '../' * path.count('/')
        error = path == '404.html'
        address = URL + path
        html = TEMPLATES.get_template(view + '.html').render(
            base=URL if error else base, view=view, path=path, here=address, title=title,
            description=description, public=public, canonical=canonical or address, **data,
        )
        save(path if error else path + 'index.html', html)
        if public and (not canonical or canonical == address):
            pages.append(address)

    render('home', '', 'James Earl Cox III — Games, writing & creative technology',
           'Play my games, explore audience-driven stories and browse 100 Games in 5 Years.',
           featured=featured, archive=archive, projects=projects)

    render('featured', 'featured/', 'Featured games · James Earl Cox III',
           'Explore eCheese Zone, Temporality, Bundle Kitt, Don’t Kill the Cow and You Must Be 18 or Older to Enter.', featured=featured)

    render('archive', 'archive/', '100 Games in 5 Years · James Earl Cox III',
           'Browse my five-year game project by title, number, year or format.',
           archive=archive, years=sorted({item['year'] for item in archive}, reverse=True))

    for game in projects.values():
        series = archive if game['number'] else featured
        nxt = series[(series.index(game) + 1) % len(series)] if game in series else featured[0]
        render('game', game['path'], game['title'] + ' · James Earl Cox III',
               game['description'], canonical=game['origin'], public=game.get('canonical') is True,
               game=game, next_game=nxt)

    # Some older bookmarks no longer have a public entry. Preserve their URLs.
    for folder in (ROOT / 'games').iterdir():
        if folder.is_dir() and folder.name not in projects and (folder / 'index.html').is_file():
            if 'name="robots" content="noindex,follow"' not in (folder / 'index.html').read_text('utf-8'):
                raise ValueError(f'Unlisted page with live content: {folder.name}')
            render('fallback', f'games/{folder.name}/', 'Game archive · James Earl Cox III',
                   'Explore the games.', public=False, error=False)

    render('fallback', '404.html', 'Page not found · James Earl Cox III',
           'Browse games, writing and research.', public=False, error=True)
    save('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n'
         '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
         ''.join(f'  <url><loc>{escape(url)}</loc></url>\n' for url in pages) + '</urlset>')
    print(f'{len(projects)} project pages, {len(archive)} archive entries, {len(pages)} standalone pages')


if __name__ == '__main__':
    main()
