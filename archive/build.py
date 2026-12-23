"""Run from repository root. Treat Publii's exported HTML as read-only input."""
from pathlib import Path
from html import escape
from urllib.parse import unquote, urlsplit, urlencode
from unicodedata import normalize
from bs4 import BeautifulSoup
import shutil
import json
import re

out = Path('dist')
out.mkdir(exist_ok=True)
shutil.copytree('archive/static', out/'static', dirs_exist_ok=True)
shutil.copyfile('CNAME', out/'CNAME')
(out/'.nojekyll').touch()
domain = Path('CNAME').read_text().strip()
skip = {'about','search','collabora','404','privacy-policy','informativa-sulluso-dei-cookie','index'}
files = {p.name for p in Path('.').glob('*.html') if p.stem not in skip}
images = {}
for p in Path('media/posts').glob('*/*'):
    if p.is_file():
        images.setdefault(p.name, []).append(p)

def link(url):
    u = urlsplit(url)
    if u.hostname in (domain, 'www.'+domain):
        name = normalize('NFC',unquote(u.path.strip('/')))
        source = Path(name)
        if not source.exists():
            source = Path(normalize('NFD',name))
        if name.startswith('media/') and '..' not in name and source.is_file():
            dest = out/name
            if not dest.exists():
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source,dest)
            return name
        if name in files or name == 'about.html':
            return name
        return 'index.html#archivio'
    if u.scheme in ('https','http','mailto','') and not u.netloc.startswith('C:'):
        return url
    return ''

def clean(entry):
    for node in entry.select('script,style,ins,form,object,embed'):
        node.decompose()
    for node in entry.find_all(True):
        attrs = node.attrs
        node.attrs = {k:v for k,v in attrs.items() if k in ('alt','id','colspan','rowspan')}
        if node.name == 'a':
            node['href'] = link(attrs.get('href',''))
            if node['href']=='visionetica.chez.com/':
                node['href']='https://visionetica.chez.com/'
            if node['href'].startswith('L’edificio'):
                del node['href']
        if node.name == 'iframe':
            node.name = 'a'
            node['href'] = link(attrs.get('src',''))
            node.string = 'Apri il contenuto originale ↗'
        if node.name == 'img':
            src = attrs.get('src','')
            path = link(src)
            if not path.startswith('media/'):
                for candidate in reversed(attrs.get('srcset','').split(',')):
                    if candidate.strip():
                        path = link(candidate.strip().split()[0])
                        if path.startswith('media/'):
                            break
            if not path.startswith('media/'):
                filename = unquote(src.split('/')[-1])
                matches = [p for p in images.get(filename,[]) if p.parent.name == post_id]
                if not matches and post_id and filename:
                    matches = [p for p in (Path('media/posts')/post_id).glob('*')
                               if re.sub(r'-\d+x\d+(?=\.)','',p.name)==filename]
                if len(matches)==1:
                    path = link('https://'+domain+'/'+str(matches[0]))
                elif path.startswith(('http://','https://')):
                    node.name='a'
                    node['href']=path
                    node.string='Apri l’immagine originale ↗'
                    continue
                else:
                    node.replace_with('['+(attrs.get('alt') or 'Immagine non disponibile nell’archivio')+']')
                    continue
            node['src'],node['loading'] = path,'lazy'
    return entry.decode_contents()

logo = link('https://'+domain+'/media/website/bitmap.png')
atom = link('https://'+domain+'/media/website/login.png')
icons = f'<link rel="icon" type="image/png" sizes="300x300" href="/{atom}"><link rel="apple-touch-icon" href="/{atom}">'
def page(name,title,main):
    (out/name).write_text(f'''<!doctype html><html lang="it"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
{icons}
<title>{title} · Fisici Senza Palestra</title><link rel="stylesheet" href="static/site.css">
<body><header><a class="brand" href="index.html"><img src="{logo}" alt="Fisici Senza Palestra" width="300" height="86"></a>
<nav><a href="index.html#archivio">Archivio</a><a href="about.html">Il progetto</a>
<a class="random" aria-label="Articolo a caso" title="Articolo a caso" href="index.html#archivio"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 6h2c6 0 7 12 13 12h3m-3-3 3 3-3 3M3 18h2q3 0 5-4m4-5q2-3 4-3h3m-3-3 3 3-3 3"/></svg><span>A caso</span></a></nav></header>
<main>{main}</main><footer>Fisici Senza Palestra · Archivio gratuito<a href="index.html#archivio">Tutti gli articoli ↑</a></footer>
<script src="static/random.js"></script></body></html>''')

posts = {}
filters = {}
for name in sorted(files):
    soup = BeautifulSoup(Path(name).read_text(),'html.parser')
    article = soup.select_one('article.post')
    title = escape(article.h1.get_text(strip=True))
    category = escape(article.select_one('header a').get_text(strip=True))
    author = escape(article.select_one('a[href*="authors/"]').get_text(strip=True))
    for anchor,key in [(article.select_one('header a'),'topic'),(article.select_one('a[href*="authors/"]'),'q')]:
        filters[urlsplit(anchor['href']).path.strip('/')] = urlencode({key:anchor.get_text(strip=True)})
    image = article.select_one('.hero img')
    cover = link(image['src']) if image else ''
    post_id = cover.split('/')[2] if cover.startswith('media/posts/') else ''
    entry = article.select_one('.post__entry')
    minutes = max(1,round(len(entry.get_text(' ',strip=True).split())/220))
    meta = f'<small>{category}</small> <span>· &nbsp;{minutes} min</span>'
    posts[name] = title,author,category,cover,meta
    picture = f'<img class="cover" alt="" src="{escape(cover)}">' if cover else ''
    page(name,title,f'''<article><a class="back" href="index.html#archivio">← Archivio gratuito</a>
    <h1>{title}</h1><div>{meta} &nbsp; · &nbsp; {author}</div>{picture}
    <div class="body">{clean(entry)}</div></article>''')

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
<img class="orbit" alt="" src="static/orbit.svg"></section>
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
assert len(posts)==173
for old in [*Path('.').glob('*/**/index.html'), Path('search.html'), Path('collabora.html'),
            Path('privacy-policy.html'),Path('informativa-sulluso-dei-cookie.html')]:
    if old.parts[0] in {'dist','archive'} or old.parts[0].startswith('.'):
        continue
    section = re.sub(r'(^|/)page/\d+$','',str(old.parent))
    query = '?'+filters[section] if section in filters else ''
    url = '/index.html'+query+'#archivio'
    dest = out/old
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(f'<!doctype html><html lang="it"><meta charset="utf-8">{icons}<title>Archivio</title><meta http-equiv="refresh" content="0;url={url}"><a href="{url}">Archivio gratuito</a></html>')
(out/'404.html').write_text(f'<!doctype html><html lang="it"><meta charset="utf-8">{icons}<meta name="viewport" content="width=device-width,initial-scale=1"><title>Pagina non trovata</title><link rel="stylesheet" href="/static/site.css"><article><h1>Pagina non trovata</h1><a href="/#archivio">Cerca nell’archivio →</a></article></html>')
(out/'sitemap.xml').write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+
    ''.join(f'<url><loc>https://{domain}/{name}</loc></url>' for name in ['', 'about.html',*sorted(files)])+'</urlset>')
for path in out.glob('*.html'):
    html = path.read_text()
    assert not re.search(r'adsbygoogle|googlesyndication|google-analytics|googletagmanager|file://',html),path
    for tag in BeautifulSoup(html,'html.parser').select('[src]'):
        assert (out/unquote(tag['src'])).is_file(),(path,tag['src'])
print(len(posts),'articles')
