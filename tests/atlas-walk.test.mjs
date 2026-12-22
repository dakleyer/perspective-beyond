import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {publicAtlas,reviewAffected,readPosition,positionMap,positionParams} from '../docs/atlas/positioning.mjs';

const graph=JSON.parse(readFileSync(new URL('../docs/atlas/mapa/grafo.json',import.meta.url)));
const home={visibility:'public',id:'atlas',revision:'release-1',edition:graph.edition};
const target={visibility:'public',id:'example',revision:'release-2',viewer:'https://example.org/atlas/',ids:['GH044']};
const link={from:'atlas',to:'example',source:'GH044',target:'GH044',status:'approved',
 sourceRevision:home.revision,targetRevision:target.revision,kind:'context',condition:'Compare methods',
 evidence:'https://example.org/source',review:'r1'};
const atlas=publicAtlas(graph,home,[target],[link]);
const query=s=>new URLSearchParams('posicionamiento=GH044&'+s);
const frame={walk:'w',step:'s',producer:'reader',process:'lookup',question:'Which source?',scope:'title',
 capability:'catalogue',observedAt:'2026-12-22T11:00Z',consumer:'reviewer'};
const claim={space:'atlas',revision:home.revision,id:'c',node:'GH044',role:'A',basis:'title',
 evidence:'source record',locator:'title',nativeResult:false};
test('legacy reading and URL are unchanged across scopes and budgets',()=>{
 const before=JSON.stringify(graph);
 for(const q of ['','max=1','modo=porous&site=research&puente=documento:G044','tokens=120','tokens=12000','peso=empresa:1','red=documentos','modo=closed&site=research']){
  const request=readPosition(query(q),graph);
  assert.deepEqual(atlas.read(query(q)).view,positionMap(graph,request));
  assert.deepEqual(atlas.read(positionParams(request)).view,positionMap(graph,request));
 }
 assert.equal(JSON.stringify(graph),before);
});
test('reviewed links follow the reading, not the diagram or visitor data',()=>{
 const {view,related}=atlas.read(query('max=1&instruccion=secret'));
 assert.equal(view.nodes.length,1);
 assert.equal(related.length,1);
 assert.equal(related[0].url,'https://example.org/atlas/?posicionamiento=GH044');
 assert.deepEqual(related,atlas.read(query('')).related);
 assert.deepEqual(atlas.read(query('modo=closed&site=research')).related,[]);
 assert.deepEqual(atlas.read(query('tokens=120')).related,[]);
 assert.deepEqual(publicAtlas(graph,home,[target],[{...link,status:'draft'}]).read(query('')).related,[]);
});
test('reject private, stale, dangling or duplicate data',()=>{
 assert.throws(()=>publicAtlas(graph,home,[{...target,visibility:'private'}]));
 assert.throws(()=>publicAtlas(graph,home,[target],[{...link,targetRevision:'old'}]));
 assert.throws(()=>publicAtlas(graph,home,[target],[{...link,target:'absent'}]));
 assert.throws(()=>publicAtlas({...graph,nodes:[...graph.nodes,graph.nodes[0]]},home));
 assert.throws(()=>publicAtlas({...graph,edges:[['x','GH044','missing']]},home));
});
test('same evidence can serve different roles without changing public data',()=>{
 const {step,view}=atlas.read(query('max=1'));
 const a=step(frame,[claim]);
 assert.equal(a.positions[0].core.nativeResult,false);
 assert.ok(a.positions[0].core.unknown.includes('issuer'));
 assert.equal(a.boundary.coverage,'UNKNOWN');
 for(const role of ['B','C','D','UNRESOLVED']){
  const b=step({...frame,parent:'s',step:'next',process:'review'},[{...claim,role}]);
  assert.equal(b.positions[0].role,role);
 }
 assert.equal(a.positions[0].role,'A');
 assert.ok(!JSON.stringify(view).includes(frame.question));
 assert.equal(step(frame).positions.length,0);
});
test('reject out-of-window evidence, unqualified claims and invalid frames',()=>{
 const {step,view}=atlas.read(query(''));
 for(const patch of [{space:'example'},{revision:'old'},{role:'E'},{basis:''},{edge:'absent'},{node:view.center}]){
  assert.throws(()=>step(frame,[{...claim,...patch}]));
 }
 assert.throws(()=>step({...frame,scope:'UNKNOWN'},[claim]));
 assert.throws(()=>step(frame,[claim,claim]));
 assert.throws(()=>atlas.read(query('tokens=120')).step(frame,[claim]));
 const n=view.selection.find(n=>n.routeEdge);
 assert.equal(step(frame,[{...claim,node:n.id,edge:n.routeEdge}]).positions[0].edge,n.routeEdge);
});
test('changed bindings reopen only known dependents, including cycles',()=>{
 const deps={binding:['action','grant'],payment:['binding','review'],review:['payment'],custody:['finding']};
 const before={action:'G',grant:'G',finding:'F'};
 assert.deepEqual(reviewAffected(before,before,deps),[]);
 assert.deepEqual(reviewAffected(before,{...before,action:'U'},deps),['action','binding','payment','review']);
 assert.deepEqual(reviewAffected(before,{...before,language:'fr'},deps),['language']);
 assert.deepEqual(reviewAffected(before,{action:'G',grant:'G'},deps),['custody','finding']);
 assert.deepEqual(reviewAffected(before,{...before,action:'U'},{}),['action']);
});
