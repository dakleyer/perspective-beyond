// Optional public catalogue boundary for the existing Mind Atlas positioner.
import {positionMap, VERSION as engine} from './positioning.mjs';
export const VERSION='catalogues/1.0.0-rc.1';
const key = s => typeof s==='string' && /^[a-z0-9][a-z0-9._-]{0,95}$/i.test(s);
function requireValid(ok){ if(!ok) throw Error('Invalid public catalogue or bridge'); }

export function publicReader(local, registry, bridges=[]){
  // Inputs are reviewed publication artefacts, never query parameters.
  const entries=new Map();
  for(const c of registry){
    requireValid(c.visibility==='public' && key(c.id) && key(c.version) && !entries.has(c.id));
    const base=new URL(c.viewer);
    requireValid(base.protocol==='https:' && !base.username && !base.password && !base.search && !base.hash);
    const ids=new Set(c.ids);
    requireValid(ids.size===c.ids.length && [...ids].every(id=>typeof id==='string' && id.length));
    entries.set(c.id,{base,ids,version:c.version});
  }
  const home=entries.get(local);
  requireValid(home);
  const links=new Map();
  for(const b of bridges){
    if(b.status!=='approved' || b.from!==local) continue;
    const dest=entries.get(b.to);
    requireValid(dest && dest!==home && b.sourceVersion===home.version &&
      b.targetVersion===dest.version && home.ids.has(b.source) && dest.ids.has(b.target) &&
      ['context','method','case','reference'].includes(b.kind) &&
      typeof b.reason==='string' && b.reason.trim());
    const href=new URL(dest.base);
    href.searchParams.set('posicionamiento',b.target);
    const row=Object.freeze({catalogue:b.to,version:dest.version,id:b.target,
      kind:b.kind,reason:b.reason,url:href.href});
    if(!links.has(b.source)) links.set(b.source,[]);
    links.get(b.source).push(row);
  }
  function decorate(view){
    const related=[];
    for(const n of view.nodes){
      requireValid(home.ids.has(n.id));
      for(const link of links.get(n.id)??[]) related.push({source:n.id,...link});
    }
    return {catalogue:local,version:home.version,engine,view,related};
  }
  return {decorate,position(graph,request){
    requireValid(graph.nodes.length===home.ids.size &&
      new Set(graph.nodes.map(n=>n.id)).size===home.ids.size &&
      graph.nodes.every(n=>home.ids.has(n.id)) &&
      graph.edges.every(e=>home.ids.has(e[1]) && home.ids.has(e[2])));
    return decorate(positionMap(graph,request));
  }};
}
