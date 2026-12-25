{
const $=i=>document.getElementById(i),pct=v=>v>0&&v<.005?'<1%':v<1&&v>.995?'>99%':Math.round(v*100)+'%',esc=s=>s.replace(/[&<>"]/g,c=>`&#${c.charCodeAt()};`);
const taskName={polish:'Polished',rewrite:'Rewritten',generate:'Generated',scratch:'Scratch'},modelName={gpt_4o:'GPT-4o',claude:'Claude',gemini:'Gemini',qwen:'Qwen',llama:'Llama',deepseek:'DeepSeek'};
const did={polish:'a person wrote it and AI polished it',rewrite:'AI rewrote a text by a person',generate:'AI wrote it',scratch:'AI wrote it from scratch'};
const picks={
alice:{truth:'The opening of Alice in Wonderland. Written by a person, Lewis Carroll, in 1865.',text:`Alice was beginning to get very tired of sitting by her sister on the bank, and of having nothing to do: once or twice she had peeped into the book her sister was reading, but it had no pictures or conversations in it, "and what is the use of a book," thought Alice "without pictures or conversations?"\n\nSo she was considering in her own mind (as well as she could, for the hot day made her feel very sleepy and stupid), whether the pleasure of making a daisy-chain would be worth the trouble of getting up and picking the daisies, when suddenly a White Rabbit with pink eyes ran close by her.\n\nThere was nothing so very remarkable in that; nor did Alice think it so very much out of the way to hear the Rabbit say to itself, "Oh dear! Oh dear! I shall be late!"`},
ai:{truth:'Written for this page by an AI model, Claude. The detector finds the AI, but names the wrong model.',text:`Public libraries play a vital role in modern communities. They provide free access to books, digital resources and quiet places to study, which helps to reduce the gap between those who can afford these things and those who cannot. Beyond lending, many libraries now offer language classes, job support and activities for children, fostering a sense of belonging among people of different ages and backgrounds.\n\nHowever, they also face significant challenges, including limited funding and changing reading habits. To remain relevant, libraries must continue to adapt by investing in technology, training their staff and listening to the needs of local residents. Ultimately, a strong library is not just a building filled with books, but a place where people can learn, connect and grow together.`},
mixed:{truth:'The same opening of Alice, rewritten by an AI model, Claude. The detector gets this one wrong.',text:`Alice had grown weary of sitting idly beside her sister on the riverbank. She had glanced once or twice at the book her sister was reading, but it contained neither pictures nor dialogue, and Alice wondered what purpose such a book could possibly serve. The heat of the day had left her drowsy and slow to think, yet she was considering whether the pleasure of making a daisy chain would justify the effort of standing up to gather the flowers. At that moment, a White Rabbit with pink eyes suddenly ran past her. This did not strike Alice as particularly remarkable, nor did she find it unusual when she heard the Rabbit exclaim to itself that it was going to be late.`}};
let D,spans=[],shownAt=0,keep=0,run=0,playing=0,marked='',trail,hexTrail;
const clean=w=>w.toLowerCase().replace(/^[^\p{L}\p{N}]+|[^\p{L}\p{N}]+$/gu,'');

/* Corners of the hexagon, first model on top, then clockwise */
let HX=240,HR=112;const HY=166,corner=[0,1,2,3,4,5].map(i=>[Math.sin(i*Math.PI/3),-Math.cos(i*Math.PI/3)]);
let W=900,V=480; // width of the line chart and of the two smaller charts, in real pixels so that the letters keep their size
const LINE={x:i=>44+(i/Math.max(1,D.ai.length-1))*(W-54),y:p=>10+(1-p)*200};

const go=n=>{ // show everything as it was after n words
 n=Math.max(1,Math.min(D.words.length,n));
 for(let i=Math.min(shownAt,n);i<Math.max(shownAt,n);i++)spans[i].classList.toggle('wait',i>=n);
 shownAt=n;const i=n-1,p=D.ai[i];
 $('pai').textContent=pct(p);$('fill').style.width=p*100+'%';$('at').value=n;$('at').style.setProperty('--p',100*(n-1)/Math.max(1,D.words.length-1)+'%');$('o-at').textContent=`${n} of ${D.words.length}`;$('at').setAttribute('aria-valuetext',`${n} words read, ${pct(p)} AI`);
 const x=LINE.x(i),y=LINE.y(p);$('now').setAttribute('x1',x);$('now').setAttribute('x2',x);$('spot').setAttribute('cx',x);$('spot').setAttribute('cy',y);$('seen').setAttribute('width',Math.max(0,x-44));
 $('spot-text').textContent=`${pct(p)} after “${clean(D.words[i])||D.words[i]}”`;$('spot-text').setAttribute('x',Math.max(110,Math.min(W-90,x)));
 if($('more').hidden)return;
 $('r-trail').setAttribute('points',trail.slice(0,n).join(' '));const [a,b]=trail[i].split(',');$('r-end').setAttribute('cx',a);$('r-end').setAttribute('cy',b);[1-p,...D.tasks[i]].forEach((v,j)=>$('r'+j).textContent=pct(v));
 $('h-trail').setAttribute('points',hexTrail.slice(0,n).join(' '));const [c,d]=hexTrail[i].split(',');$('h-end').setAttribute('cx',c);$('h-end').setAttribute('cy',d);D.models[i].forEach((v,j)=>$('h'+j).textContent=pct(v))};

const mark=w=>{marked=w;spans.forEach((s,i)=>s.classList.toggle('same',!!w&&clean(D.words[i])==w));document.querySelectorAll('.sides button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.w==w))};
const draw=()=>{
 const n=D.words.length,sizes=D.push.map(Math.abs).sort((a,b)=>a-b),top=sizes[Math.floor(n*.95)]||1;
 $('words').innerHTML=D.words.map((w,i)=>`${D.breaks[i]>1?'<br><br>':D.breaks[i]?'<br>':i?' ':''}<span class="wait" data-i="${i}" style="background:color-mix(in srgb,var(${D.push[i]>0?'--c2':'--c1'}) ${Math.round(Math.min(1,Math.abs(D.push[i])/top)*(D.push[i]>0?46:34))}%,transparent)">${esc(w)}</span>`).join('')+(D.total>n?` <span class="soft">… The first ${n} of ${D.total} words were read.</span>`:'');
 spans=[...$('words').querySelectorAll('[data-i]')];shownAt=0;
 const sum={};D.words.forEach((w,i)=>{const c=clean(w);if(c)sum[c]=(sum[c]||0)+D.push[i]});
 const all=Object.entries(sum).sort((a,b)=>a[1]-b[1]),big=Math.max(...all.map(x=>Math.abs(x[1])),1e-9),list=a=>a.map(([w,v])=>`<button data-w="${esc(w)}" aria-pressed="false"><span>${esc(w)}</span><i style="width:${Math.max(3,Math.abs(v)/big*100)}%"></i></button>`).join('')||'<p class="soft">None</p>';
 $('tohuman').innerHTML=list(all.filter(x=>x[1]<0).slice(0,5));$('toai').innerHTML=list(all.filter(x=>x[1]>0).reverse().slice(0,5));marked='';
 $('words').classList.toggle('long',n>220);chart();$('at').max=n;keep=n};
const chart=()=>{
 const n=D.words.length;W=Math.max(280,$('line').clientWidth||900);$('line').setAttribute('viewBox',`0 0 ${W} 250`);
 const pts=D.ai.map((p,i)=>`${LINE.x(i).toFixed(1)} ${LINE.y(p).toFixed(1)}`).join('L'),end=LINE.x(n-1);
 $('line').innerHTML=`<defs><clipPath id="cut"><rect id="seen" x="44" y="0" width="0" height="220"/></clipPath></defs>${[0,.5,1].map(v=>`<text x="34" y="${LINE.y(v)+5}" text-anchor="end">${v*100}%</text>`).join('')}
 <g opacity=".3"><path class="path" d="M${pts}"/></g><g clip-path="url(#cut)"><path class="human" d="M44 10H${end}L${pts.split('L').reverse().join('L')}Z"/><path class="robot" d="M44 210L${pts}L${end} 210Z"/><path class="path" d="M${pts}"/></g>
 <path class="half" d="M44 110H${W-10}"/><line class="now" id="now" y1="10" y2="210"/><circle class="f2" id="spot" r="6" style="stroke:var(--card);stroke-width:2"/><text class="ink" id="spot-text" y="236" text-anchor="middle"></text>`;
 const ai=D.ai[n-1]>=.5;$('more').hidden=!ai;$('nomore').hidden=ai;
 if(ai){
  V=Math.max(270,Math.min(480,$('ruler').clientWidth||480));HX=V/2;HR=Math.min(112,(V/2-86)/.87);for(const k of ['ruler','hexa'])$(k).setAttribute('viewBox',`0 0 ${V} 330`);
  const RX=i=>32+i*(V-64)/4,ys=i=>86+(n>1?i/(n-1):1)*214;
  trail=D.tasks.map((t,i)=>`${RX(t.reduce((s,v,j)=>s+v*(j+1),0)).toFixed(1)},${ys(i).toFixed(1)}`);
  $('ruler').innerHTML=['Human',...D.order.tasks.map(t=>taskName[t])].map((t,j)=>`<path class="grid" d="M${RX(j)} 62V306"/><text class="name" style="font-size:${V<400?12:14}px" x="${RX(j)}" y="20" text-anchor="middle">${t}</text><text class="share" id="r${j}" x="${RX(j)}" y="44" text-anchor="middle"></text>`).join('')+`<polyline class="trail" id="r-trail"/><circle class="end" id="r-end" r="9"/><text x="32" y="326" text-anchor="middle">No AI</text><text x="${V-32}" y="326" text-anchor="middle">All AI</text>`;
  hexTrail=D.models.map(m=>`${(HX+HR*m.reduce((s,v,j)=>s+v*corner[j][0],0)).toFixed(1)},${(HY+HR*m.reduce((s,v,j)=>s+v*corner[j][1],0)).toFixed(1)}`);
  const at=(k,r=HR)=>[HX+corner[k][0]*r,HY+corner[k][1]*r];
  $('hexa').innerHTML=`<path class="grid" fill="none" d="M${corner.map((_,k)=>at(k).join(' ')).join('L')}Z"/>`+D.order.models.map((m,k)=>{const [x,y]=at(k),side=Math.abs(corner[k][0])>.1,a=side?(corner[k][0]>0?'start':'end'):'middle',tx=x+(side?Math.sign(corner[k][0])*12:0),ty=side?y-2:corner[k][1]<0?y-28:y+22;return `<path class="grid" d="M${HX} ${HY}L${x} ${y}"/><text class="name" x="${tx}" y="${ty}" text-anchor="${a}">${modelName[m]}</text><text class="share" id="h${k}" x="${tx}" y="${ty+18}" text-anchor="${a}"></text>`}).join('')+`<polyline class="trail" id="h-trail"/><circle class="end" id="h-end" r="9"/>`;
  const best=(row,names)=>names[row.indexOf(Math.max(...row))],task=best(D.tasks[n-1],D.order.tasks),order=D.models[n-1].map((v,j)=>[v,D.order.models[j]]).sort((a,b)=>b[0]-a[0]);
  $('say-task').textContent=`Its best guess: ${did[task]}.`;
  $('say-model').textContent=order[0][0]-order[1][0]<.1?`It cannot decide between ${modelName[order[0][1]]} and ${modelName[order[1][1]]}.`:`Closest to ${modelName[order[0][1]]}, ${pct(order[0][0])}.`}};
let wide=0;new ResizeObserver(()=>{const w=$('line').clientWidth;if(D&&w!=wide){wide=w;chart();const n=shownAt;shownAt=0;spans.forEach(s=>s.classList.add('wait'));go(n)}}).observe($('line'));
const verdict=()=>{const n=D.words.length;$('say').textContent=(D.ai[n-1]>=.5?'After the whole text, the detector thinks AI wrote it, or part of it.':'After the whole text, the detector thinks a person wrote it.')+(n<50?' The text is short, so do not trust this answer.':'')};
const stop=()=>{cancelAnimationFrame(playing);playing=0;$('play').textContent='Read it word by word'};
const play=()=>{if(!D)return;if(playing){stop();return go(keep=D.words.length)}
 const n=D.words.length;if(Glass.calm.matches)return go(keep=n);const t0=performance.now(),ms=Math.min(9000,Math.max(2500,n*42));$('play').textContent='Skip to the end';
 const step=t=>{const q=Math.min(1,(t-t0)/ms);go(keep=Math.max(1,Math.round(q*n)));if(n>220)$('words').scrollTop=spans[keep-1].offsetTop-$('words').offsetTop-160;q<1?playing=requestAnimationFrame(step):stop()};playing=requestAnimationFrame(step)};
/* Forget the last text and its answer. A higher run also drops an answer that is still on its way. */
const clear=()=>{run++;stop();D=null;spans=[];shownAt=0;marked='';$('words').replaceChildren();$('truth').textContent='';$('more').hidden=$('nomore').hidden=true;$('try').classList.add('fresh');$('pai').textContent='–';$('say').textContent='The answer appears here after you press “Read it”.'};
const read=async(text,then)=>{const me=++run;stop();try{const r=await fetch('/api/texttrace/read',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text})});if(!r.ok)throw 0;const d=await r.json();if(me!=run)return;$('try').classList.remove('fresh');D=d;draw();verdict();$('form').hidden=true;$('form').style.display='none';$('shown').style.display='grid';then?play():go(D.words.length)}
 catch(e){if(me==run){clear();$('say').textContent='The detector is not available right now. Please try again in a moment.'}}};
const pick=(id,then=true)=>{document.querySelectorAll('[data-pick]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.pick==id));
 if(id=='own'){clear();$('text').value='';$('form').hidden=false;$('form').style.display='grid';$('shown').style.display='none';$('text').focus();return}
 $('truth').textContent=picks[id].truth;read(picks[id].text,then)};
document.querySelectorAll('[data-pick]').forEach(b=>b.onclick=()=>pick(b.dataset.pick));
$('form').onsubmit=e=>{e.preventDefault();const t=$('text').value.trim();if(!t)return $('text').focus();$('truth').textContent='Your text.';read(t,true)};
$('play').onclick=play;$('at').oninput=e=>{stop();go(keep=+e.target.value)};

/* Pointing at a word or at a chart shows the answer at that moment. Leaving goes back. */
const look=n=>{if(D&&!playing)go(n)},back=()=>{if(D&&!playing)go(keep)};
$('words').addEventListener('pointerover',e=>{const s=e.target.closest('[data-i]');if(s&&e.pointerType=='mouse'){look(+s.dataset.i+1);mark(clean(s.textContent))}});
$('words').addEventListener('click',e=>{const s=e.target.closest('[data-i]');if(s&&D&&!playing){go(keep=+s.dataset.i+1);mark(clean(s.textContent))}});
$('words').addEventListener('pointerleave',()=>{back();D&&mark('')});
const place=(svg,e)=>new DOMPoint(e.clientX,e.clientY).matrixTransform(svg.getScreenCTM().inverse());
const near=(pts,p)=>{let b=0,m=1e9;pts.forEach((q,i)=>{const [x,y]=q.split(','),d=(x-p.x)**2+(y-p.y)**2;if(d<m){m=d;b=i}});return b+1};
for(const [id,find] of [['line',p=>Math.round((p.x-44)/(W-54)*(D.words.length-1))+1],['ruler',p=>Math.round((p.y-86)/214*(D.words.length-1))+1],['hexa',p=>near(hexTrail,p)]]){
 $(id).addEventListener('pointermove',e=>D&&look(find(place($(id),e))));$(id).addEventListener('pointerleave',back)}
document.querySelector('.sides').addEventListener('click',e=>{const b=e.target.closest('button');if(b)mark(marked==b.dataset.w?'':b.dataset.w)});
document.querySelector('.sides').addEventListener('pointerover',e=>{const b=e.target.closest('button');if(b&&e.pointerType=='mouse')mark(b.dataset.w)});
pick('alice',false);

/* How often it is right on the test texts */
const rowName={human:'Person',ai_modified:'AI edited',ai_generated:'AI written',ai:'AI',...taskName,...modelName};
fetch('/api/texttrace/checked').then(r=>r.json()).then(c=>{
 $('stats').innerHTML=[['written','right about person or AI'],['task','right about how much AI'],['model','right about which of six models']].map(([k,t])=>`<div><b>${Math.round(c[k].right*100)}%</b><span>${t}</span></div>`).join('');
 const ask=k=>{document.querySelectorAll('[data-ask]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.ask==k));const q=c[k];
  $('matrix').innerHTML=`<table><thead><tr><th></th>${q.cols.map(x=>`<th scope="col">${rowName[x]}</th>`).join('')}</tr></thead><tbody>${q.rows.map((r,i)=>{const n=q.texts[i].reduce((a,b)=>a+b);return `<tr><th scope="row">${rowName[r]}</th>${q.texts[i].map((v,j)=>{const ok=k=='written'?(r=='human')==(q.cols[j]=='human'):r==q.cols[j];return `<td class="${ok?'ok':''}" title="${v.toLocaleString('en')} texts" style="background:color-mix(in srgb,var(--ink) ${Math.round(v/n*34)}%,transparent)">${pct(v/n)}</td>`}).join('')}</tr>`}).join('')}</tbody></table>`};
 document.querySelectorAll('[data-ask]').forEach(b=>b.onclick=()=>ask(b.dataset.ask));ask('written');
 $('sources').innerHTML=c.sources.map(s=>`<li><span>${s.name}</span><span class="num">${(s.wrong*100).toFixed(1)}%</span><div class="bar" aria-hidden="true"><i style="width:${s.wrong*1000}%"></i></div></li>`).join('')}).catch(()=>$('stats').innerHTML='<p class="soft">The test results are not available right now.</p>');
}
