"""Offline publication checks for generated links and routes."""
from pathlib import Path
import json,re
import xml.etree.ElementTree as ET
root=Path(__file__).resolve().parents[1]
atlas=root/'docs/atlas'
base='https://dakleyer.github.io/perspective-beyond/'
index={x.text for x in ET.parse(root/'docs/sitemap.xml').iter() if x.tag.endswith('}loc')}
data=json.loads((atlas/'portal/records.js').read_text().split('=',1)[1].strip().rstrip(';'))
nodes,edges,sources,topics=data
nav=json.loads((atlas/'portal/navigation.json').read_text())
menus=json.loads((atlas/'portal/menus.json').read_text())
assert menus==json.loads((root/'integrations/atlas/menus.json').read_text())
assert nav['records']==len(nodes) and nav['relationships']==len(edges)
az=(atlas/'concepts/index.html').read_text()
for k,n in nodes.items():
    assert n[3] in az and n[3] in index,(k,n[3])
    for source in n[4]:
        url=sources[source][1]
        assert url.startswith('https://')
        if '/sources/' in url: assert url in index,url
for domain,s in nav['sites'].items():
    assert len(menus[domain])==3
    for m in menus[domain]:
        assert m['url'].split('#')[0] in index
    html=(atlas/'sites'/domain/'concepts/index.html').read_text()
    for title,keys in s['routes']:
        assert all(nodes[k][3] in html for k in keys)
        assert '#node='+keys[0] in html
print(len(menus),'menus,',len(nodes),'records,',len(edges),'concept relations')
