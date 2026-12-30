"""Render existing Atlas relationships as crawlable links. No changes to the records."""
from html import escape
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
BASE = 'https://dakleyer.github.io/perspective-beyond/'
FEATURED = 'G01 G05 G06 G07 G21 G22 G23 C32 C41 C81 C88 C123 C83 G04 G09 G11 G54 C112'.split()

def render():
    nodes = {n['id']:n for n in json.loads((ROOT/'data/concepts.json').read_text())}
    edges = json.loads((ROOT/'data/relations.json').read_text())
    out = ROOT/'docs'
    diagrams = out/'atlas/neighbours'
    diagrams.mkdir(exist_ok=True, parents=True)
    def diagram(key, prefix):
        n = nodes[key]
        links = {}
        for edge in edges:
            if key not in (edge['from'], edge['to']):
                continue
            other = edge['to'] if edge['from'] == key else edge['from']
            if other in nodes:
                links.setdefault(other,edge)
        order = sorted(links,key=lambda i:(i not in FEATURED,i))[:5]
        if key == 'G05':
            order = ['G04','G09','G06','G07']
        h = 63+len(order)*47
        start = f'<svg xmlns="http://www.w3.org/2000/svg" width="600" height="{h*2}" viewBox="0 0 300 {h}" style="width:100%;height:auto;max-width:570px" role="group" aria-label="Concept map for {escape(n["label"])}" font-family="system-ui,sans-serif"><rect width="300" height="{h}" rx="9" fill="#112f39"/>'
        parts = [start]
        def link(i,y,caption,colour):
            title = escape(nodes[i]['label'])
            size = min(11,410/max(1,len(nodes[i]['label'])))
            return (f'<a href="{prefix}concepts/{nodes[i]["slug"]}/" aria-label="{title}"><title>{title}</title>'
                    f'<rect x="22" y="{y}" width="268" height="41" rx="5" fill="{colour}"/>'
                    f'<text x="32" y="{y+14}" font-size="8" fill="#36525a">{escape(caption)}</text>'
                    f'<text x="32" y="{y+30}" font-weight="600" font-size="{size}" fill="#112f39">{title}</text></a>')
        for j,i in enumerate(order):
            edge=links[i]
            y=56+j*47
            parts.append(f'<path d="M22 30H11V{y+20}H22" stroke="#90cbbb" fill="none"/>')
            caption = (key+' → '+i if edge['from']==key else i+' → '+key)+'  ·  '+edge['predicate']
            parts.append(link(i,y,caption,'#e1f1ea'))
        parts.append(link(key,9,'FOCUS  /  '+key,'#f3cb8b'))
        return ''.join(parts)+'</svg>'
    for key in FEATURED:
        n = nodes[key]
        (diagrams/(key+'.svg')).write_text(diagram(key,BASE),encoding='utf-8')
        page = out/'concepts'/n['slug']/'index.html'
        html = page.read_text()
        if '<!-- node-map -->' in html:
            html = html.split('<!-- node-map -->')[0]+html.split('<!-- /node-map -->')[1]
        url = BASE+'concepts/'+n['slug']+'/'
        tag = f'<meta property="og:image" content="{BASE}atlas/neighbours/{key}.svg">'
        block = ('<!-- node-map --><section class="section"><h2>Explore nearby concepts</h2>'+diagram(key,'../../')+
                 f'<p><a href="../../atlas/mapa/?centro={key}&amp;radio=1&amp;red=ideas">Expand the graph</a> · <a href="../../atlas/neighbours/{key}.svg">Map image</a> · <a href="https://integralmanagement.ch/atlas-reader/conceptos/{key}/">Complete record</a></p>'
                 f'<details><summary>Cite this concept</summary><p style="overflow-wrap:anywhere">Perspective Beyond. “{escape(n["label"])}”. Mind Atlas, {key}. <a href="{url}">{url}</a></p></details></section><!-- /node-map -->')
        if tag not in html:
            html=html.replace('</head>',tag+'</head>')
        assert '</header><p class="back">' in html
        page.write_text(html.replace('</header><p class="back">','</header>'+block+'<p class="back">',1),encoding='utf-8')
    page = out/'atlas/index.html'
    html = page.read_text()
    if '<!-- atlas-start -->' in html:
        html = html.split('<!-- atlas-start -->')[0]+html.split('<!-- atlas-end -->')[1]
    panel = ('<!-- atlas-start --><section id="graph" style="display:flex;flex-wrap:wrap;align-items:center;gap:1.5rem;margin:1.5rem 0">'
             '<div style="flex:1 1 320px">'+diagram('G05','../')+'</div><div style="flex:1 1 260px"><p class="label">Explore the graph</p>'
             '<h2>What makes a decision valid?</h2><p>Choose a node to open its definition, sources and connections. Follow the arrows to see how a change in conditions affects a decision.</p>'
             '<p><a href="mapa/?centro=G05&amp;radio=1&amp;red=ideas">Expand the map →</a> · <a href="../#atlas">Browse the network</a></p>'
             '<p><a href="../concepts/structural-awareness/">Structural Awareness</a> · <a href="../concepts/cost-of-clarity/">Cost of Clarity</a> · <a href="../concepts/attribution-gap/">Attribution Gap</a></p>'
             '<div style="display:flex;align-items:center;gap:.8rem"><img src="neighbours/entry.svg" width="88" height="88" alt="QR code for the public reader"><a href="https://integralmanagement.ch/atlas-reader/">integralmanagement.ch/atlas-reader/</a></div></div></section><!-- atlas-end -->')
    html = html.replace('<nav class="nav" aria-label="Entradas del Atlas"><a class="button" href="#asistente">','<nav class="nav" aria-label="Entradas del Atlas"><a class="button" href="#graph">Explore the graph</a><a href="#asistente">')
    page.write_text(html.replace('<header>','<header>'+panel,1),encoding='utf-8')

if __name__ == '__main__':
    render()
