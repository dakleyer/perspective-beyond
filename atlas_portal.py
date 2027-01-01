"""Generate site menus, HTML directories and a local graph from published records."""
from pathlib import Path
from html import escape as h
import json,re,shutil

ROOT=Path(__file__).resolve().parent
UI=ROOT/'atlas_ui'
OUT=ROOT/'docs/atlas'
BASE='https://dakleyer.github.io/perspective-beyond/'
A=BASE+'atlas/'
def dump(x):
    return json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')

def render():
    def read(name): return json.loads((ROOT/name).read_text())
    dlg=read('docs/atlas/dialogos/publico.json')
    nodes={}
    sources={x['id']:[x['title'],BASE+'sources/'+x['slug']+'/'] for x in read('data/sources.json')}
    for c in read('data/concepts.json'):
        nodes[c['id']]=[c['label'],c['definition'],c['boundary'],BASE+'concepts/'+c['slug']+'/',c['sources']]
    def dg(key):return 'dg-'+key.lower()
    for c in dlg['concepts']:
        k=dg(c['id'])
        nodes[k]=[c['label'],c['summary'],c['boundary'],A+'lectura/conceptos/'+k+'/',c['cards']]
    sources.update({c['id']:[c['title'],c['url']] for c in dlg['cards']})
    edges=[[e['from'],e['to'],e['predicate'],e['id']] for e in read('data/relations.json')]
    edges.extend([dg(e['from']),dg(e['to']),e['type'],e['id']] for e in dlg['relations'])
    assert all(a in nodes and b in nodes for a,b,*_ in edges)
    assert all(s in sources for n in nodes.values() for s in n[4])
    ids=set()
    for path in (OUT/'lectura/conceptos').glob('**/index.html'):
        if path.parent.name=='conceptos' or path.parent.name.startswith('pagina-'):
            ids.update(re.findall(r'conceptos/([^/"]+)/">[^<]+</a></h2>',path.read_text()))
    assert ids==set(nodes),ids.symmetric_difference(nodes)
    sites={}
    for line in (UI/'routes.txt').read_text().splitlines():
        if line.startswith('@'):
            domain,name,lang,question,key=line[1:].split('|')
            assert domain not in sites and key in nodes
            routes=[]
            sites[domain]=dict(name=name,lang=lang,question=question,key=key,routes=routes)
        elif line:
            label,keys=line.split('|')
            assert all(k in nodes for k in keys.split()),line
            routes.append([label,keys.split()])
    topics=[[topic,keys[0],domain] for domain,site in sites.items() for topic,keys in site['routes']]
    assets=OUT/'portal'
    assets.mkdir(exist_ok=True)
    for f in ['graph.js','portal.css']:shutil.copyfile(UI/f,assets/f)
    (assets/'records.js').write_text('window.PB_RECORDS='+dump([nodes,edges,sources,topics])+';\n')
    menus={}
    def sitepath(d):return A+'sites/'+d+'/'
    def node(k):return f'<a href="{h(nodes[k][3])}">{h(nodes[k][0])}</a>'
    def chrome(es,site=''):
        p=sitepath(site) if site else A
        back=('' if not site else f'<a class="pb-back" href="https://{site}/">← '+('Volver a ' if es else 'Back to ')+h(sites[site]['name'])+'</a>')
        connect=p+'#connect' if site else A+'#pb-entry'
        return ('<nav class="pb-nav" aria-label="Atlas">'+back+
        f'<a href="{A}">◈ Perspective Beyond</a><a href="{p}">'+('Proyecto Atlas' if es else 'Atlas project')+'</a>'+
        f'<a href="{p}concepts/">'+('Conceptos principales' if es else 'Main concepts')+'</a>'+
        f'<a href="{A}concepts/">'+('Índice A–Z (en inglés)' if es else 'A–Z index')+'</a>'+
        f'<a href="{connect}">'+('Conecta tu asistente' if es else 'Connect your assistant')+'</a></nav>')
    def graph(key,es):
        return f'''<div class="pb-stage" data-start="{key}" lang="{'es' if es else 'en'}" id="graph">
        <div class="pb-plot"><div class="pb-bar"><label>{'Buscar' if es else 'Find'} <input type="search" autocomplete="off" placeholder="{'Concepto o ID' if es else 'Concept or ID'}"></label><button type="button" data-home>↺ {'Reiniciar' if es else 'Reset'}</button></div><div class="pb-list"></div><div class="pb-net"><a href="{A}mapa/?centro={key}&amp;red=ideas">{'Abrir mapa' if es else 'Open map'}</a></div><div class="pb-controls"></div></div>
        <article class="pb-card" aria-live="polite"><h2>{node(key)}</h2><p>{h(nodes[key][1])}</p></article></div>'''
    files=[]
    def write(path,title,body,es=False,site=''):
        dest=OUT/path
        dest.mkdir(parents=True,exist_ok=True)
        url=A+path+'/'
        files.append(url)
        prefix='../'*len(path.split('/'))
        (dest/'index.html').write_text(f"""<!doctype html><html lang="{'es' if es else 'en'}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{h(title)} · Perspective Beyond</title><link rel="canonical" href="{url}"><link rel="stylesheet" href="{prefix}portal/portal.css"></head><body class="pb-page"><main>{chrome(es,site)}<h1>{h(title)}</h1>{body}</main></body></html>""")
    def scripts(prefix):
        return ''.join(f'<script defer src="{prefix}portal/{s}.js"></script>' for s in ['records','graph'])
    picker='<div class="pb-grid">'+''.join(f'<a href="{sitepath(d)}">{h(s["name"])} <small>↗</small></a>' for d,s in sites.items())+'</div>'
    az=''.join(f'<li><a href="{A}#node={k}" data-focus="{k}">{k} ↗</a> {node(k)}</li>' for k in sorted(nodes,key=lambda k:nodes[k][0].casefold()))
    write('concepts','Concepts A–Z',f'<p>{len(nodes)} concepts · Select an ID to see its connections, or a title to read the full record.</p>{picker}<ol class="pb-index">{az}</ol>')
    for d,s in sites.items():
        es=s['lang']=='es'
        path='sites/'+d
        p=sitepath(d)
        title='Conceptos principales' if es else 'Main concepts'
        project='Proyecto Atlas' if es else 'Atlas project'
        menus[d]=[dict(label=project,url=p),dict(label=title,url=p+'concepts/'),dict(label='Conecta tu asistente' if es else 'Connect your assistant',url=p+'#connect')]
        tiles=''
        for i,(label,keys) in enumerate(s['routes']):
            tiles+=f'<section id="topic-{keys[0]}-{i}"><h2><a href="{p}#node={keys[0]}">{h(label)} ↗</a></h2><p>'+('Conceptos relacionados' if es else 'Related concepts')+'</p>'+' · '.join(map(node,keys))+'</section>'
        intro='Elige un tema para recorrer el mapa o abre directamente una ficha relacionada.' if es else 'Choose a topic to explore the map or open a related concept record directly.'
        write(path+'/concepts',title+' · '+s['name'],f'<p>{intro}</p><div class="pb-grid">{tiles}</div>',es,d)
        if es:
            how='Elige un nodo para ver su ficha. Las flechas muestran el sentido de cada relación. Abre una fuente para contrastar la idea con el texto o el caso que la documenta. Puedes descargar el gráfico y citar la ficha por su enlace permanente.'
            bot='Comparte esta dirección con tu asistente y formula tu pregunta. Pídele que siga las relaciones y vuelva a las fuentes originales. Puedes leer el mismo contenido sin cuenta ni configuración.'
        else:
            how='Select a node to open its record. Arrows show the direction of each relationship. Follow a source to compare an idea with the case or text behind it. Download the diagram or cite the permanent record.'
            bot='Give your assistant this address and a question. Ask it to follow the links back to the original sources. You can read the same material without an account or setup.'
        lead=f'<p class="pb-q">{s["question"]}</p>'
        def pick(keys):
            return next((k for k in keys if k.startswith('dg-')),keys[0]) if es else keys[0]
        chip=lambda label,keys:f'<a href="#node={pick(keys)}" data-topic="{pick(keys)}">{h(label)}</a>'
        shown=s['routes'][:6]; rest=s['routes'][6:]
        topics_bar=('<nav class="pb-topics" aria-label="'+('Temas' if es else 'Topics')+'"><b>'+('Empieza por un tema' if es else 'Start with a topic')+'</b>'
            +''.join(chip(l,k) for l,k in shown)
            +('<details><summary>'+(f'Ver los {len(s["routes"])} temas' if es else f'All {len(s["routes"])} topics')+'</summary><div>'+''.join(chip(l,k) for l,k in rest)+'</div></details>' if rest else '')
            +'</nav>')
        steps=('<ol class="pb-steps">'+''.join(f'<li><b>{i}</b><span>{t}</span></li>' for i,t in enumerate(
            (['Elige un tema o busca una idea','Pulsa un nodo para leer su ficha','Abre una fuente y compruébalo'] if es else
             ['Pick a topic or search an idea','Select a node to read its record','Open a source and check it']),1))+'</ol>')
        body=lead+steps+topics_bar+graph(s['key'],es)+f'<p>{how}</p><h2><a href="{p}concepts/">{title} →</a></h2><div class="pb-grid">'+''.join(chip(label,keys) for label,keys in s['routes'][:6])+'</div>'
        body+=f'<section id="connect"><h2>{menus[d][2]["label"]}</h2><p>{bot}</p><img width="112" height="112" alt="Atlas QR" src="../../neighbours/entry.svg"><p><a href="https://integralmanagement.ch/atlas-reader/">integralmanagement.ch/atlas-reader/</a></p></section>'+scripts('../../')
        write(path,project+' · '+s['name'],body,es,d)
    (assets/'menus.json').write_text(dump(menus))
    integration=ROOT/'integrations/atlas'
    integration.mkdir(exist_ok=True,parents=True)
    (integration/'menus.json').write_text(dump(menus))
    shutil.copyfile(UI/'perspective-beyond.php',integration/'perspective-beyond.php')
    for domain,items in menus.items():
        markup='<nav aria-label="Atlas"><details><summary>Atlas</summary>'+''.join(f'<p><a href="{h(item["url"])}">{h(item["label"])}</a></p>' for item in items)+'</details></nav>'
        (integration/(domain+'.html')).write_text(markup+'\n')
    (assets/'navigation.json').write_text(dump(dict(sites=sites,records=len(nodes),relationships=len(edges))))
    page=OUT/'index.html'
    html=page.read_text()
    block='<!-- atlas-start --><link rel="stylesheet" href="portal/portal.css">'+chrome(False)+graph('G01',False)+'<p>Follow a connection to see what links two ideas. Open the full record to read the evidence, or save the current map as an SVG for an article or presentation.</p><h2>Explore by site</h2>'+picker+scripts('')+'<!-- atlas-end -->'
    html=re.sub('<!-- atlas-start -->.*?<!-- atlas-end -->',lambda _:block,html,flags=re.S)
    html=re.sub('<body><nav aria-label="Lectura web completa".*?</nav><main>','<body><main>',html,flags=re.S)
    if 'Complete Atlas · web reader' not in html:
        html=html.replace('</main>','<p><a href="https://integralmanagement.ch/atlas-reader/">Complete Atlas · web reader</a> · <a href="https://integralmanagement.ch/atlas-reader/entrada.txt">Self-contained assistant entry</a> · <a href="https://integralmanagement.ch/atlas-reader/clusters/">Clusters and reading paths</a></p></main>')
    if 'id="pb-entry"' not in html:
        html=html.replace('<section id="asistente"', '<aside id="pb-entry"><h2>Connect your assistant</h2><p>Share this link with your assistant and ask a question. Open it yourself to follow the same sources.</p><a href="https://integralmanagement.ch/atlas-reader/"><img src="neighbours/entry.svg" width="100" height="100" alt="QR code for the Atlas"> integralmanagement.ch/atlas-reader/</a></aside><section id="asistente"')
    html=html.replace('href="#asistente">Connect your assistant','href="#pb-entry">Connect your assistant')
    page.write_text(html)
    sm=OUT.parent/'sitemap.xml'
    if sm.exists():
        xml=sm.read_text()
        extra=''.join('<url><loc>'+u+'</loc></url>\n' for u in files if '<loc>'+u+'</loc>' not in xml)
        sm.write_text(xml.replace('</urlset>',extra+'</urlset>'))
    print(len(nodes),len(edges),len(files),sum(len(s['routes']) for s in sites.values()))
if __name__=='__main__':render()
