import assert from 'node:assert/strict';
import {publicReader} from '../docs/atlas/catalogues.mjs';
const a={id:'a',visibility:'public',version:'1',viewer:'https://example.org/a/',ids:['x','y']};
const b={...a,id:'b',viewer:'https://example.org/b/',ids:['x']};
const link={from:'a',source:'x',to:'b',target:'x',sourceVersion:'1',targetVersion:'1',
  status:'approved',reason:'Background only',kind:'context',authority:'A1'};
const view={nodes:[{id:'x',weight:2}]};
const read=(edges=[],local='a')=>publicReader(local,[a,b],edges);
assert.deepEqual(read().decorate(view).related,[]);
assert.deepEqual(read([link],'b').decorate(view).related,[]);
assert.deepEqual(read([{...link,status:'draft'}]).decorate(view).related,[]);
const out=read([link]).decorate(view);
assert.equal(out.related[0].url,'https://example.org/b/?posicionamiento=x');
assert.equal(out.related[0].authority,undefined);
assert.equal(out.view,view);
assert.equal(out.view.nodes[0].weight,2);
assert.throws(()=>read([link]).decorate({nodes:[{id:'unknown'}]}));
for(const bad of [{to:'unknown'},{target:'y'},{targetVersion:'2'},{kind:'regulates'},{reason:''}])
  assert.throws(()=>read([{...link,...bad}]));
assert.throws(()=>publicReader('a',[a,{...b,visibility:'private'}]));
assert.throws(()=>read().position({nodes:view.nodes,edges:[]},{}),/Invalid public/);
