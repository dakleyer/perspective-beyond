/* Each click opens a local view. The citation always uses the existing record. */
(() => {
  const box=document.querySelector('.pb-stage');
  if(!box || !window.PB_RECORDS)return;
  const [nodes,edges,sources,topics]=window.PB_RECORDS;
  const $=s=>box.querySelector(s), es=box.lang==='es', tr=(a,b)=>es?a:b;
  const base='https://dakleyer.github.io/perspective-beyond/atlas/';
  const esc=s=>String(s??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
  const link=(url,title)=>'<a href="'+esc(url)+'">'+esc(title)+'</a>';
  const hash=k=>'#node='+k;
  const normal=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
  const input=$('input'), list=$('.pb-list'), card=$('.pb-card');
  let page=0, focus=box.dataset.start, previous='', file;
  const trail=[];
  const plain=p=>/^relaci[oó]n (transversal|de ampliaci[oó]n)/i.test(p)?tr('se relaciona con','relates to'):p;
  const view=()=> {
    const [name,desc,limit,url,refs]=nodes[focus];
    const incident=edges.filter(([a,b])=>a===focus || b===focus);
    const neighbours=[...new Set(incident.map(([a,b])=>a===focus?b:a))];
    const pages=Math.max(1,Math.ceil(neighbours.length/4));
    const visible=neighbours.slice(page*4,page*4+4);
    const title=tr('Concepto','Concept')+' · '+focus;
    const narrow=box.clientWidth<630;
    const W=narrow?340:540, H=narrow?298:360, w=narrow?156:232, ht=narrow?56:64;
    let strokes='', shapes='';
    function draw(key,x,y,width,active) {
      const label=nodes[key][0],font=narrow?11.8:15;
      const lines=[''];
      const canvas=document.createElement('canvas').getContext('2d');
      canvas.font='600 '+font+'px Arial';
      for(const word of label.split(' ')){
        if(lines.at(-1)&&canvas.measureText(lines.at(-1)+' '+word).width>width-14)lines.push('');
        lines[lines.length-1]=(lines.at(-1)+' '+word).trim();
      }
      const size=Math.min(font,(ht-9)/lines.length/1.12);
      const text=lines.map((s,i)=>'<text x="'+x+'" y="'+(y+(i-(lines.length-1)/2)*size*1.12+size*.33)+'" font-size="'+size+'">'+esc(s)+'</text>').join('');
      shapes+='<a href="'+esc(active?url:hash(key))+'" aria-label="'+esc(label)+'"><title>'+esc(label)+'</title><rect x="'+(x-width/2)+'" y="'+(y-ht/2)+'" width="'+width+'" height="'+ht+'" rx="9" fill="'+(active?'#f3c681':'#e4f2ee')+'"/>'+text+'</a>';
    }
    const cx=W/2,cy=H/2;
    visible.forEach((key,i)=>{
      const x=i%2?W-w/2-5:w/2+5;
      const yy=i<2?ht/2+6:H-ht/2-6;
      const end=yy+(yy<cy?1:-1)*ht/2;
      const dir=incident.find(e=>e[0]===key||e[1]===key)[0]===focus;
      const a=cx+','+cy,b=x+','+end;
      strokes+='<path d="M'+(dir?a:b)+' L'+(dir?b:a)+'" stroke="#92cfc4" stroke-width="1.7" marker-end="url(#arr)"/>';
      draw(key,x,yy,w,false);
    });
    draw(focus,cx,cy,Math.min(W-24,w+56),true);
    const svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 '+W+' '+H+'" role="group" aria-label="'+esc(name)+'" font-family="Arial,sans-serif" text-anchor="middle" font-weight="600" fill="#112e36"><defs><marker id="arr" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto"><path d="M0 0L6 3L0 6Z" fill="#92cfc4"/></marker></defs><rect width="100%" height="100%" fill="#102e36"/>'+strokes+shapes+'</svg>';
    $('.pb-net').innerHTML=svg;
    if(file)URL.revokeObjectURL(file);
    const exported=svg.replace(/href="#node=([^"]+)"/g,(_,k)=>'href="'+esc(nodes[k][3])+'"');
    file=URL.createObjectURL(new Blob([exported],{type:'image/svg+xml'}));
    $('.pb-controls').innerHTML='<span>'+neighbours.length+' '+tr('vecinos','neighbours')+'</span>'+(pages>1?'<button type="button">'+tr('Más','More')+' '+(page+1)+'/'+pages+' →</button>':'')+'<a href="'+file+'" download="Atlas-'+focus+'-'+(page+1)+'.svg">↓ SVG</a>';
    const more=$('.pb-controls button');
    if(more)more.onclick=()=>{page=(page+1)%pages;view()};
    const relation=e=>link(hash(e[0]),nodes[e[0]][0])+' → '+esc(plain(e[2]))+' → '+link(hash(e[1]),nodes[e[1]][0])+' <span class="pb-id">'+esc(e[3])+'</span>';
    const incoming=incident.find(([a,b])=>a===previous||b===previous);
    const cite='Perspective Beyond · '+name+' ('+focus+'). '+url;
    const english=es&&!focus.startsWith('dg-')?'<p class="pb-lang">Ficha en inglés. Tu asistente puede explicártela en español.</p>':'';
    document.querySelectorAll('[data-topic]').forEach(a=>a.toggleAttribute('aria-current',a.dataset.topic===focus));
    const topicBar=document.querySelector('.pb-topics'),active=topicBar?.querySelector('[data-topic][aria-current]');
    if(active && topicBar.scrollWidth>topicBar.clientWidth){
      const a=active.getBoundingClientRect(),b=topicBar.getBoundingClientRect();
      if(a.left<b.left)topicBar.scrollLeft-=b.left-a.left+8;
      else if(a.right>b.right)topicBar.scrollLeft+=a.right-b.right+8;
    }
    card.innerHTML=(trail.length?'<button type="button" class="pb-prev">← '+esc(nodes[trail.at(-1)][0])+'</button>':'')+'<small>'+esc(title)+'</small><h2>'+esc(name)+'</h2>'+english+(incoming?'<p class="pb-focus">'+relation(incoming)+'</p>':'')+'<p>'+esc(desc)+'</p><p>'+esc(limit)+'</p><p>'+link(url,tr('Ficha completa','Full record'))+' · '+link(base+'mapa/?centro='+focus+'&red=ideas&radio=1',tr('Ampliar grafo','Expand graph'))+'</p><details><summary>'+tr('Citar y compartir','Cite and share')+'</summary><p>'+esc(cite)+'</p>'+link(hash(focus),tr('Enlace al mapa','Map link'))+'</details>'+
      '<details open><summary>'+tr('Fuentes','Sources')+' · '+refs.length+'</summary><ul>'+refs.map(id=>'<li>'+link(sources[id][1],sources[id][0])+'</li>').join('')+'</ul></details><details><summary>'+tr('Relaciones','Relationships')+' · '+incident.length+'</summary><ul>'+incident.map(e=>'<li>'+relation(e)+'</li>').join('')+'</ul></details>';
    if(!refs.length)card.querySelector('details[open]').remove();
    if(!incident.length){
      card.querySelector('details:last-child').remove();
      $('.pb-controls').textContent=tr('Explora las fuentes en el mapa ampliado','Explore sources in the expanded map');
    }
    const back=card.querySelector('.pb-prev');
    if(back)back.onclick=()=>{const k=trail.pop();history.replaceState(null,'','#node='+k);previous='';focus=k;page=0;view()};
    card.scrollTop=0;
  };
  function choose(key){
    if(!Object.hasOwn(nodes,key))return;
    if(key!==focus)trail.push(focus);
    previous=focus===key?'':focus;focus=key;page=0;list.replaceChildren();input.value='';view();
  }
  function navigate(){
    if(location.hash.startsWith('#node=')){
      choose(location.hash.slice(6));
      box.scrollIntoView({block:'start'});
    }else if(!location.hash)choose(box.dataset.start);
  }
  input.oninput=()=>{
    list.replaceChildren();
    const q=normal(input.value.trim());
    if(!q)return;
    const exact=Object.keys(nodes).filter(k=>normal(k+' '+nodes[k][0]).includes(q)).map(k=>[k,k+' · '+nodes[k][0]]);
    const related=topics.filter(([title])=>normal(title).includes(q)).map(([title,k,site])=>[k,title+' · '+site+' → '+nodes[k][0]]);
    const hits=[...exact,...related].slice(0,30);
    if(!hits.length)list.textContent=tr('Sin coincidencias','No matches');
    for(const [k,label] of hits){
      const b=document.createElement('button');b.type='button';b.textContent=label;
      b.onclick=()=>{if(location.hash===hash(k))choose(k);else location.hash=hash(k)};
      list.append(b);
    }
  };
  input.onkeydown=e=>{if(e.key==='Escape')list.replaceChildren();if(e.key==='Enter')list.querySelector('button')?.click()};
  $('[data-home]').onclick=()=>{trail.length=0;history.replaceState(null,'',hash(box.dataset.start));focus=box.dataset.start;previous='';page=0;list.replaceChildren();input.value='';view()};
  window.addEventListener('hashchange',navigate);
  let small=box.clientWidth<630;
  window.addEventListener('resize',()=>{if(small!==(box.clientWidth<630)){small=!small;view()}});
  view();if(location.hash.startsWith('#node='))navigate();
})();
