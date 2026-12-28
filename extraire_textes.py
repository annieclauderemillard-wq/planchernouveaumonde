# Extrait le texte de chaque page HTML archivée vers textes/<page>.md
import os, re, html
from html.parser import HTMLParser
SKIP={'script','style','noscript','svg','iframe'}
BLOCK={'p','li','h1','h2','h3','h4','h5','h6','div','section','article','br','tr','td','th','blockquote','figcaption','label','button','a','span','strong','em'}
class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.out=[]; s.skip=0; s.title=''; s.intitle=False; s.meta={}
    def handle_starttag(s,t,a):
        a=dict(a)
        if t in SKIP: s.skip+=1
        if t=='title': s.intitle=True
        if t=='meta' and a.get('name') in ('description',) : s.meta['description']=a.get('content','')
        if t=='meta' and a.get('property') in ('og:title','og:description'): s.meta[a['property']]=a.get('content','')
        if t in ('h1','h2','h3','h4'): s.out.append('\n\n'+'#'*int(t[1])+' ')
        elif t=='li': s.out.append('\n- ')
        elif t in ('p','div','section','br','tr','blockquote'): s.out.append('\n')
        if t=='img' and not s.skip:
            s.out.append(f"\n[image: {a.get('src','')} | alt: {a.get('alt','')}]\n")
        if t=='a' and a.get('href'): s.href=a['href']
    def handle_endtag(s,t):
        if t in SKIP and s.skip: s.skip-=1
        if t=='title': s.intitle=False
    def handle_data(s,d):
        if s.intitle: s.title+=d
        elif not s.skip and d.strip(): s.out.append(d.strip()+' ')
os.makedirs('textes',exist_ok=True)
n=0
for root,_,files in os.walk('pages'):
    for f in files:
        if not f.endswith('.html'): continue
        src=os.path.join(root,f)
        p=P(); p.feed(open(src,encoding='utf-8',errors='replace').read())
        txt=re.sub(r'\n\s*\n\s*\n+','\n\n',''.join(p.out)).strip()
        rel=os.path.relpath(src,'pages').replace('/index.html','').replace('index.html','accueil').replace('.html','')
        name=rel.strip('/').replace('/','__') or 'accueil'
        url='https://www.planchernouveaumonde.ca/'+os.path.relpath(src,'pages').replace('index.html','')
        head=f"# {html.unescape(p.title.strip())}\n\nAdresse : {url}\n\nDescription : {p.meta.get('description','')}\n\n---\n"
        open(f'textes/{name}.md','w',encoding='utf-8').write(head+txt+'\n'); n+=1
print('pages extraites :',n)
