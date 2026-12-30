"""Validate generated routes, fragments, illustrations and references."""
from pathlib import Path
from urllib.parse import urlsplit, unquote
from unicodedata import normalize
import xml.etree.ElementTree as ET
import re
from bs4 import BeautifulSoup
from PIL import Image


def validate(root, files):
    errors = []
    links = []
    ids = {}
    assets = set()
    articles = set()
    base = 'https://' + (root/'CNAME').read_text().strip() + '/'
    expected = {base, base+'about.html', *(base+n for n in files)}
    locations = [loc.text for loc in ET.parse(root/'sitemap.xml').iterfind('.//{*}loc')]
    if set(locations) != expected or len(locations) != len(expected):
        errors.append('Sitemap differs from canonical inventory')
    for path in root.rglob('*.html'):
        route = path.relative_to(root).as_posix()
        html = path.read_text()
        if re.search(r'adsbygoogle|googlesyndication|google-analytics|googletagmanager|file://', html):
            errors.append(f'{route}: obsolete script or local URL')
        soup = BeautifulSoup(html, 'html.parser')
        if route != '404.html':
            refresh = soup.select_one('meta[http-equiv="refresh"]')
            dest = urlsplit(refresh['content'].split('url=',1)[1]).path.lstrip('/') if refresh else route
            target_url = base + ('' if dest == 'index.html' else dest)
            tags = soup.select('link[rel="canonical"]')
            if target_url not in expected or [t.get('href') for t in tags] != [target_url]:
                errors.append(f'{route}: invalid canonical destination')
        ids[route] = {node['id'] for node in soup.select('[id]')}
        if route in files:
            articles.add(route)
            body = soup.select_one('.body')
            if not body or not body.get_text(strip=True) or not soup.select_one('.cover'):
                errors.append(f'{route}: incomplete article')
            if soup.select_one('.body a[href="index.html#archivio"],.body script,.body iframe'):
                errors.append(f'{route}: unresolved reference or embedded script')
            if soup.select_one('.body .lost,.body .missing') or '[Contenuto originale non disponibile]' in html:
                errors.append(f'{route}: unavailable content placeholder')
        for tag in soup.select('a, [src], link[href]:not([rel="canonical"])'):
            raw = tag.get('src', tag.get('href','')).strip()
            target = urlsplit(raw)
            if not raw or target.scheme not in ('', 'https', 'http', 'mailto'):
                errors.append(f'{route}: invalid URL {raw}')
            elif target.netloc or target.scheme:
                if tag.name != 'a':
                    errors.append(f'{route}: third-party asset {raw}')
            else:
                name = unquote(target.path)
                dest = (root / name.lstrip('/') if name.startswith('/') else path.parent/name) if name else path
                if dest.is_dir():
                    dest = dest/'index.html'
                key = dest.relative_to(root).as_posix()
                if not dest.is_file() or '..' in dest.parts:
                    errors.append(f'{route}: missing {raw}')
                elif dest.suffix == '.html':
                    links.append((route,key,unquote(target.fragment)))
                else:
                    assets.add(key)
    for route, key, fragment in links:
        if fragment and fragment not in ids.get(key,set()):
            errors.append(f'{route}: missing {key}#{fragment}')
    for key in assets | {'static/moon.jpg'}:
        if key.endswith('.svg'):
            tree = ET.parse(root/key)
            if not tree.getroot().tag.endswith('svg') or any(
                tag.tag.endswith('script') or any(k.lower().startswith('on') for k in tag.attrib)
                for tag in tree.iter()
            ):
                errors.append(f'Invalid or interactive SVG: {key}')
        if Path(key).suffix.lower() in {'.jpg','.jpeg','.png','.gif','.webp'}:
            try:
                with Image.open(root/key) as image:
                    image.verify()
            except (OSError, ValueError, SyntaxError) as error:
                errors.append(f'{key}: {error}')
    for path in (root/'media').rglob('*'):
        if path.is_file() and normalize('NFC',path.relative_to(root).as_posix()) not in assets:
            errors.append(f'Unused media: {path}')
    if articles != files or len(articles) != 173:
        errors.append('Unexpected archive inventory')
    if errors:
        raise SystemExit('\n'.join(errors))
    print(f'Checked {len(articles)} articles, {len(links)} internal links, {len(assets)} assets.')
