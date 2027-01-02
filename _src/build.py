import re,json,sys,os
SITE='https://briceatembina-official.github.io/'
M=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'master.html')).read()
def find_el(s,marker):
    i=s.find(marker)
    if i<0: return None
    tag=re.match(r'<(\w+)',s[i:]).group(1)
    depth=0; pos=i
    pat=re.compile(r'<(/?)'+tag+r'\b[^>]*?(/?)>')
    for m in pat.finditer(s,i):
        if m.group(1)=='/': depth-=1
        elif m.group(2)!='/': depth+=1
        if depth==0: return i,m.end()
    raise Exception('unbalanced '+marker)
EL={ # chiave: marcatore di apertura
'hero':'<section class="hero" id="top">','recap':'<section id="recap"','natale':'<section id="natale"','home':'<section class="home" id="home"','mondo':'<section class="wau" id="mondo">','stats':'<section class="stats">',
'appb':'<section class="appb" id="appb">','clocks':'<section class="clocks"','ban':'<section class="ban"','sapevi':'<section id="sapevi"','lavori':'<section id="lavori">','quiz':'<section id="quiz"',
'libri':'<section id="libri">','gruppo':'<section id="gruppo">','kit':'<section id="kit"','quote':'<section class="quote">','chi':'<section id="chi">','consulenza':'<section id="consulenza">',
'collabora':'<section id="collabora">','stampa':'<section id="stampa">'}
PAGES=[
 ('index.html',None,['recap','natale','hero','guida','home','mondo','stats','appb','clocks','ban','sapevi','quiz','lavori','quote'],None,None),
 ('libri.html','nLibri',['libri'],"Libri di Brice Atembina — Pellegrini a Roma, Il Centauro, L'Ambasciatore dimenticato","Tutti i libri di Brice Atembina, scrittore a Roma: la guida «Pellegrini a Roma» in 8 lingue, 12 entro gennaio, il romanzo e le nuove uscite 2027, con anteprima gratuita."),
 ('pellegrini.html','nGruppo',['guida','gruppo','kit','sapevi','quiz'],"Pellegrini a Roma: guida, consigli e accompagnatore per pellegrini in Vaticano · Brice Atembina","Per i pellegrini a Roma: il Gruppo di Preghiera Con Il Santo Padre (iniziativa non ufficiale), la mappa del pellegrino e i tour culturali VIP."),
 ('servizi.html','nCs',['consulenza'],"Consulenze per scrittori e B&B — prezzi · Brice Atembina","Consulenze online di Brice Atembina: scrivere e pubblicare un libro su Amazon, avviare un B&B e annunci professionali. Prezzi chiari, prenotazione online."),
 ('chi-sono.html','nChi',['chi','quote','collabora','stampa'],"Chi sono — biografia di Brice Atembina, scrittore a Roma","Brice Atembina, nato a Bruxelles nel 1983 e a Roma dal 1986: biografia, collaborazioni, area stampa e interviste."),
]
# dove vive ogni ancora
HOME={'top','home','mondo','appb','sapevi','lavori','hgrid','lav'}
OWN={}
for f,_,keep,_,_ in PAGES:
    for k in keep:
        OWN.setdefault(k,f)
IDMAP={'top':'index.html','home':'index.html','mondo':'index.html','appb':'index.html','sapevi':'index.html','lavori':'index.html',
 'libri':'libri.html','books':'libri.html','anteprima':'libri.html','gruppo':'pellegrini.html','vipbox':'pellegrini.html','kit':'pellegrini.html',
 'consulenza':'servizi.html','prezzi':'servizi.html','strutture':'servizi.html','chi':'chi-sono.html','bday':'chi-sono.html',
 'collabora':'chi-sono.html','pform':'chi-sono.html','stampa':'chi-sono.html'}
NAV=[('index.html','nHome','Home'),('libri.html','nLibri','Libri'),('libreria.html','nLib','📚 Libreria'),('pellegrini.html','nGruppo','Gruppo di Preghiera'),('mappa.html','nMap','🗺️ Mappa'),('servizi.html','nCs','Consulenza'),('chi-sono.html','nChi','Chi sono'),('#contatti','nContatti','Contatti'),('#condividi','nSh','Condividi'),('#privacy','nPv','Privacy')]
LIBT={'en':'📚 Bookshop','fr':'📚 Librairie','es':'📚 Librería','de':'📚 Buchladen','pt':'📚 Livraria'}
MAPT={'en':'🗺️ Map','fr':'🗺️ Carte','es':'🗺️ Mapa','de':'🗺️ Karte','pt':'🗺️ Mapa'}
def build(fname,hkey,keep,title,desc):
    s=M
    for k,mk in EL.items():
        if k in keep: continue
        a,b=find_el(s,mk); s=s[:a]+s[b:]
    # segnaposto nascosti per gli elementi che il codice cerca ma che ora stanno su un'altra pagina
    ids=set(re.findall(r"getElementById\(['\"]([\w-]+)['\"]\)",s))|set(re.findall(r"\$\(['\"]([\w-]+)['\"]\)",s))
    have=set(re.findall(r'\sid="([^"]+)"',s))
    miss=sorted(i for i in ids-have if i not in ('_stash',))
    if miss:
        stub='<div id="_stash" hidden aria-hidden="true">'+''.join(f'<div id="{i}"></div>' for i in miss)+'</div>\n'
        s=s.replace('<header>',stub+'<header>',1)
    # menu
    i=s.index('<nav class="menu">'); j=s.index('</nav>',i)
    items=''.join(f'\n      <a href="{"./" if h=="index.html" else h}" data-t="{k}"{" aria-current=page" if h==fname else ""}>{t}</a>' for h,k,t in NAV)
    s=s[:i]+'<nav class="menu">'+items+'\n    '+s[j:]
    s=s.replace('<a class="logo" href="#top">','<a class="logo" href="./">')
    # ancore verso altre pagine
    present=set(re.findall(r'\sid="([^"]+)"',s.split('<div id="_stash"')[0]+(s.split('</div>\n<header>',1)[1] if '<div id="_stash"' in s else '')))
    def rew(m):
        x=m.group(1)
        if x in present: return m.group(0)
        p=IDMAP.get(x)
        if not p: return m.group(0)
        return f'href="{"./" if p=="index.html" else p}#{x}"' if p!='index.html' or x not in ('top',) else 'href="./"'
    s=re.sub(r'href="#([A-Za-z0-9_-]+)"',rew,s)
    if hkey:
        ph=f'<section class="phero"><div class="wrap"><h1 data-t="{hkey}">{dict((k,t) for _,k,t in NAV)[hkey]}</h1></div></section>\n'
        a=s.index('<section',s.index('<div id="season"'))
        s=s[:a]+ph+s[a:]
        s=re.sub(r'<title>[^<]*</title>',f'<title>{title}</title>',s,1)
        s=re.sub(r'(<meta name="description" content=")[^"]*"',lambda m:m.group(1)+desc.replace('"','&quot;')+'"',s,1)
        s=re.sub(r'(<meta property="og:title" content=")[^"]*"',lambda m:m.group(1)+title.replace('"','&quot;')+'"',s,1)
        s=re.sub(r'(<meta property="og:description" content=")[^"]*"',lambda m:m.group(1)+desc.replace('"','&quot;')+'"',s,1)
        s=re.sub(r'(<link rel="canonical" href=")[^"]*"',lambda m:m.group(1)+SITE+fname+'"',s,1)
        s=re.sub(r'(<meta property="og:url" content=")[^"]*"',lambda m:m.group(1)+SITE+fname+'"',s,1)
    # CSS + traduzioni voce Mappa + rimando ancore dinamiche
    extra='''<style>.phero{padding:46px 0 6px;text-align:center}.phero h1{font-family:var(--serif,Georgia,serif);font-size:clamp(34px,6vw,58px);margin:0;color:var(--b,#5e1824)}.menu a[aria-current=page]{color:var(--oc,#d8a24a);font-weight:700}</style>
<script>window.IDMAP_=%s;document.addEventListener('click',e=>{const a=e.target.closest&&e.target.closest('a[href^="#"]');if(!a)return;const id=a.getAttribute('href').slice(1);const t=id&&document.getElementById(id);if(!id||(t&&!t.closest('#_stash')))return;const p=window.IDMAP_[id];if(p){e.preventDefault();location.href=(p==='index.html'?'./':p)+'#'+id}},true);</script>
''' % json.dumps(IDMAP)
    s=s.replace('</head>',extra+'</head>',1)
    for l,t in MAPT.items():
        m=re.search(r'\n'+l+r':\{(?=[^\n]*nLibri)',s); assert m,l
        s=s[:m.end()]+'nMap:'+json.dumps(t,ensure_ascii=False)+',nLib:'+json.dumps(LIBT[l],ensure_ascii=False)+','+s[m.end():]
    LD={'libri.html': {'@context': 'https://schema.org', '@type': 'ItemList', 'name': 'Libri di Brice Atembina', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'item': {'@type': 'Book', 'name': 'Pellegrini a Roma', 'author': {'@type': 'Person', 'name': 'Brice Atembina'}, 'inLanguage': 'it', 'bookFormat': 'https://schema.org/Paperback', 'url': 'https://amzn.eu/d/01eGlbS5', 'description': 'Guida per pellegrini alla Roma della fede, in 8 lingue, 12 entro gennaio.'}}, {'@type': 'ListItem', 'position': 2, 'item': {'@type': 'Book', 'name': 'Angel in Life, Devil in Bed', 'author': {'@type': 'Person', 'name': 'Brice Atembina'}, 'bookFormat': 'https://schema.org/EBook', 'url': 'https://books.apple.com/it/book/angel-in-life-devil-in-bed/id6837835478'}}, {'@type': 'ListItem', 'position': 3, 'item': {'@type': 'Book', 'name': 'Il Centauro', 'author': {'@type': 'Person', 'name': 'Brice Atembina'}, 'datePublished': '2027-01-18'}}, {'@type': 'ListItem', 'position': 4, 'item': {'@type': 'Book', 'name': 'Fidati di te stesso', 'author': {'@type': 'Person', 'name': 'Brice Atembina'}, 'datePublished': '2027-03-01'}}, {'@type': 'ListItem', 'position': 5, 'item': {'@type': 'Book', 'name': "L'Ambasciatore dimenticato", 'author': {'@type': 'Person', 'name': 'Brice Atembina'}, 'datePublished': '2027-04-02'}}, {'@type': 'ListItem', 'position': 6, 'item': {'@type': 'Book', 'name': 'Da dove vieni davvero?', 'author': {'@type': 'Person', 'name': 'Brice Atembina'}, 'datePublished': '2027-06-20'}}]}, 'servizi.html': {'@context': 'https://schema.org', '@type': 'ItemList', 'name': 'Consulenze di Brice Atembina', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'item': {'@type': 'Service', 'name': 'Consulenza scrittura o pubblicazione (1 ora, online)', 'provider': {'@type': 'Person', 'name': 'Brice Atembina'}, 'areaServed': 'Worldwide', 'availableChannel': {'@type': 'ServiceChannel', 'serviceUrl': 'https://payhip.com/b/jtVSx'}, 'offers': {'@type': 'Offer', 'price': '49', 'priceCurrency': 'EUR', 'url': 'https://payhip.com/b/jtVSx'}}}, {'@type': 'ListItem', 'position': 2, 'item': {'@type': 'Service', 'name': 'Dal manoscritto ad Amazon', 'provider': {'@type': 'Person', 'name': 'Brice Atembina'}, 'areaServed': 'Worldwide', 'availableChannel': {'@type': 'ServiceChannel', 'serviceUrl': 'https://payhip.com/b/toAw0'}, 'offers': {'@type': 'Offer', 'price': '290', 'priceCurrency': 'EUR', 'url': 'https://payhip.com/b/toAw0'}}}, {'@type': 'ListItem', 'position': 3, 'item': {'@type': 'Service', 'name': 'Accompagnamento completo (3 mesi)', 'provider': {'@type': 'Person', 'name': 'Brice Atembina'}, 'areaServed': 'Worldwide', 'availableChannel': {'@type': 'ServiceChannel', 'serviceUrl': 'https://payhip.com/b/VLKea'}, 'offers': {'@type': 'Offer', 'price': '690', 'priceCurrency': 'EUR', 'url': 'https://payhip.com/b/VLKea'}}}, {'@type': 'ListItem', 'position': 4, 'item': {'@type': 'Service', 'name': 'Avviare un B&B (1 ora, online)', 'provider': {'@type': 'Person', 'name': 'Brice Atembina'}, 'areaServed': 'Worldwide', 'availableChannel': {'@type': 'ServiceChannel', 'serviceUrl': 'https://payhip.com/b/fzno7'}, 'offers': {'@type': 'Offer', 'price': '59', 'priceCurrency': 'EUR', 'url': 'https://payhip.com/b/fzno7'}}}, {'@type': 'ListItem', 'position': 5, 'item': {'@type': 'Service', 'name': 'Annuncio professionale B&B', 'provider': {'@type': 'Person', 'name': 'Brice Atembina'}, 'areaServed': 'Worldwide', 'availableChannel': {'@type': 'ServiceChannel', 'serviceUrl': 'https://payhip.com/b/N8cZU'}, 'offers': {'@type': 'Offer', 'price': '190', 'priceCurrency': 'EUR', 'url': 'https://payhip.com/b/N8cZU'}}}]}}
    if fname in LD: s=s.replace('</head>','<script type="application/ld+json">'+json.dumps(LD[fname],ensure_ascii=False)+'</script>\n</head>',1)
    return s
out=sys.argv[1:]
for f,h,k,t,d in PAGES:
    html=build(f,h,k,t,d)
    for o in out: open(os.path.join(o,f),'w').write(html)
    print(f,len(html))
