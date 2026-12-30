"""Build a static archive from standalone HTML article fragments."""
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
from unicodedata import normalize
import json
import shutil
from bs4 import BeautifulSoup
from check import validate

out = Path('dist')
out.mkdir(exist_ok=True)
shutil.copytree('archive/static',out/'static',dirs_exist_ok=True)
for source in Path('media').rglob('*'):
    if source.is_file():
        dest = out/normalize('NFC',str(source))
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source,dest)
shutil.copyfile('CNAME',out/'CNAME')
(out/'.nojekyll').touch()
domain = Path('CNAME').read_text().strip()
catalog = json.loads(Path('archive/catalog.json').read_text())
files = {p.name for p in Path('articles').glob('*.html')}
if files != set(catalog):
    raise ValueError('Article files and archive/catalog.json disagree')
atom = 'media/website/login.png'
icons = f'<link rel="icon" type="image/png" sizes="300x300" href="/{atom}"><link rel="apple-touch-icon" href="/{atom}">'
def canonical(name):
    path = urlsplit(name).path.lstrip('/')
    return f'https://{domain}/' + ('' if path == 'index.html' else path)

def page(name,title,main):
    (out/name).write_text(f'''<!doctype html><html lang="it"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="canonical" href="{escape(canonical(name))}">
{icons}
<title>{title} · Fisici Senza Palestra</title><link rel="stylesheet" href="static/site.css">
<body><header>
<nav><a href="index.html#archivio">Archivio</a><a href="about.html">Il progetto</a>
<a class="random" aria-label="Articolo a caso" title="Articolo a caso" href="index.html#archivio"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 6h2c6 0 7 12 13 12h3m-3-3 3 3-3 3M3 18h2q3 0 5-4m4-5q2-3 4-3h3m-3-3 3 3-3 3"/></svg><span>A caso</span></a></nav>
<a class="brand" href="index.html" aria-label="FSP – Fisici Senza Palestra"><img src="{atom}" alt="" width="300" height="300">FSP</a></header>
<main>{main}</main><footer>Fisici Senza Palestra · Archivio gratuito<a href="index.html#archivio">Tutti gli articoli ↑</a></footer>
<script src="static/random.js"></script></body></html>''')

posts = {}
for name, info in catalog.items():
    title, category, author = (escape(info[k]) for k in ('title','category','author'))
    cover = info['cover']
    body = (Path('articles')/name).read_text()
    entry = BeautifulSoup(body,'html.parser')
    minutes = max(1,round(len(entry.get_text(' ',strip=True).split())/220))
    meta = f'<small>{category}</small> <span>· &nbsp;{minutes} min</span>'
    posts[name] = title,author,category,cover,meta
    picture = f'<img class="cover" alt="" src="{escape(cover)}">' if cover else ''
    page(name,title,f'''<article><a class="back" href="index.html#archivio">← Archivio gratuito</a>
    <h1>{title}</h1><div>{meta} &nbsp; · &nbsp; {author}</div>{picture}
    <div class="body">{body}</div></article>''')

def feature(prefix):
    name = next(n for n in files if n.startswith(prefix))
    title,author,category,cover,meta = posts[name]
    return f'<a href="{name}"><img alt="" src="{cover}">{meta}<h3>{title}</h3>{author}</a>'

rows = ''.join(f'<a href="{n}" data-topic="{c}"><small>{c}</small><b>{t}</b><span>{a}</span></a>'
               for n,(t,a,c,_,_) in sorted(posts.items(),key=lambda item:item[1][0].lower()))
options = ''.join(f'<option>{c}</option>' for c in sorted({p[2] for p in posts.values()}))
page('index.html','Archivio gratuito',f'''
<section class="intro"><div><h1>Fisici Senza<br>Palestra<em>.</em></h1>
<p>Dal 2013 abbiamo raccontato la scienza con parole semplici. Il progetto si è concluso, ma i suoi <strong>{len(posts)} articoli</strong> restano qui, gratuiti e senza pubblicità.</p>
<a class="cta" href="#archivio">Esplora l’archivio &nbsp; ↓</a></div>
<div class="orbit"><img alt="" src="static/orbit.svg">
<button type="button" class="moon" hidden aria-label="Ruota la Luna. Trascina, tocca o usa le frecce. Home per ripristinare."><canvas></canvas></button>
<img class="foreground" alt="" src="static/front.svg">
<button type="button" class="electron" disabled aria-label="Fai girare l’atomo. Tocca, trascina o usa le frecce. Home per ripristinare."></button></div></section>
<script src="static/moon.js" defer></script>
<script src="static/atom.js" defer></script>
<section><div class="heading"><h2>Da dove iniziare</h2><a href="#archivio">Tutti gli articoli &nbsp;↘</a></div>
<div class="picks">{feature('a-spasso-con')}{feature('chi-ricerca')}{feature('la-materia-cav')}</div></section>
<section id="archivio"><h2>Archivio <span id="count">{len(posts)}</span></h2>
<div class="filters"><input type="search" aria-label="Cerca per titolo o autore" placeholder="Cerca per titolo o autore">
<select aria-label="Argomento"><option value="">Tutti gli argomenti</option>{options}</select></div>
<div class="rows">{rows}</div><p hidden id="empty">Nessun articolo trovato. Prova un altro titolo o argomento.</p></section>
<script src="static/search.js"></script>''')
page('about.html','Il progetto','''<article><h1>Il progetto</h1><div class="body">
<p>Fisici Senza Palestra è nato nel gennaio 2013 da un’idea di Raffaele Farinaro. Volevamo raccontare la scienza anche a chi, davanti a un’equazione, avrebbe girato pagina.</p>
<p>Come funziona una moka? Che cosa c’entra Van Gogh con la fisica? Sono le domande da cui siamo partiti, insieme agli autori che trovate nelle firme degli articoli.</p>
<p>Il progetto si è concluso. L’archivio è gratuito e senza pubblicità. I testi rispecchiano le conoscenze dell’epoca e alcuni materiali esterni potrebbero non essere più disponibili.</p>
<a href="index.html#archivio">Esplora l’archivio →</a></div></article>''')
(out/'static/random.js').write_text('const pages='+json.dumps(sorted(files))+''';
document.querySelector('.random').onclick=e=>{
 e.preventDefault();
 const other=pages.filter(n=>!location.pathname.endsWith('/'+n));
 location.href=other[Math.floor(Math.random()*other.length)];
};''')
for route,url in json.loads(Path('archive/redirects.json').read_text()).items():
    dest = out/route
    if dest.is_absolute() or '..' in dest.parts or route in files:
        raise ValueError(route)
    target = escape(canonical(url))
    url = escape(url)
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(f'<!doctype html><html lang="it"><meta charset="utf-8">{icons}<link rel="canonical" href="{target}"><title>Archivio</title><meta http-equiv="refresh" content="0;url={url}"><a href="{url}">Archivio gratuito</a></html>')
(out/'404.html').write_text(f'<!doctype html><html lang="it"><meta charset="utf-8">{icons}<meta name="viewport" content="width=device-width,initial-scale=1"><title>Pagina non trovata</title><link rel="stylesheet" href="/static/site.css"><article><h1>Pagina non trovata</h1><a href="/#archivio">Cerca nell’archivio →</a></article></html>')
(out/'sitemap.xml').write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+
    ''.join(f'<url><loc>{canonical(name)}</loc></url>' for name in ['index.html', 'about.html',*sorted(files)])+'</urlset>')
validate(out, files)
