{
const $=i=>document.getElementById(i),R=document.documentElement,{S,spring,bend,calm}=Glass;
/* Project list, sorted two ways */
const badge=p=>p.status=='new'?'<p class="eyebrow">New</p>':p.status=='soon'?'<p class="eyebrow soon">Coming soon</p>':'';
const shot=p=>`<span class="shot"><img src="media/${p.id}-${R.dataset.theme}.webp" data-shot="${p.id}" alt="" width="1600" height="1000" loading="lazy"></span>`;
document.addEventListener('theme',()=>document.querySelectorAll('[data-shot]').forEach(i=>i.src=`media/${i.dataset.shot}-${R.dataset.theme}.webp`));
const text=p=>`<div>${badge(p)}<h4>${p.name}</h4><p>${p.line}</p><p class="foot">${p.year}. ${p.tech.join(', ')}</p></div>`;
const card=p=>p.status=='soon'?`<div class="card soon-card">${text(p)}</div>`:`<a class="card" href="/projects/${p.id}/">${shot(p)}${text(p)}</a>`;
const cards=()=>topics.map(t=>`<h3 class="sub">${t}</h3><div class="cards">${projects.filter(p=>p.topic==t).map(card).join('')}</div>`).join('');
const row=p=>p.status=='soon'?`<div class="row off"><span></span>${text(p)}</div>`:`<a class="row" href="/projects/${p.id}/">${shot(p)}${text(p)}</a>`;
const techs=[['Python',['Python','pandas','scikit-learn','LightGBM']],['Backend and web',['FastAPI','JavaScript']],['Databases',['DuckDB','SQL','ClickHouse','Vector search']],['Streaming',['Kafka','Flink']],['Language models',['Language models']],['R and statistics',['R','Regression','Multivariate statistics']]];
const show=by=>{document.querySelectorAll('[data-by]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.by==by));
 $('list').innerHTML=by=='topic'?cards():techs.map(([t,has])=>`<h3 class="sub">${t}</h3><div class="rows">${projects.filter(p=>p.tech.some(x=>has.includes(x))).map(row).join('')}</div>`).join('');
 try{sessionStorage.by=by}catch{}};
document.querySelectorAll('[data-by]').forEach(b=>b.onclick=()=>show(b.dataset.by));
let first='topic';try{first=sessionStorage.by=='tech'?'tech':'topic'}catch{}show(first);

/* Tab bar: tap, or press and slide the lens */
const tabs=$('tabs'),btn=[...tabs.querySelectorAll('button')],lens=$('lens');let cur=0,lock=0,held=false,dragged=false;
const at=i=>btn[i].offsetLeft,size=()=>lens.style.width=btn[0].offsetWidth+'px';
const L=spring(S.bounce,s=>{const q=Math.min(.22,Math.abs(s.v)/5200);lens.style.transform=`translateX(${s.x}px) scale(${1+q},${1-q*.55})`});
const b=i=>btn[i].dataset.t,mark=i=>{cur=i;btn.forEach((b,j)=>j==i?b.setAttribute('aria-current','true'):b.removeAttribute('aria-current'));if(!held)L.go(at(i));document.querySelectorAll('[data-side]').forEach(a=>a.dataset.side==b(i)?a.setAttribute('aria-current','true'):a.removeAttribute('aria-current'))};
const go=i=>{lock=Date.now()+900;mark(i);const y=i?$(btn[i].dataset.t).getBoundingClientRect().top+scrollY-(innerWidth>=820?40:24):0;scrollTo({top:y,behavior:calm.matches?'auto':'smooth'})};
const lx=e=>{const r=tabs.getBoundingClientRect();return (e.clientX-r.left)*tabs.offsetWidth/r.width-btn[0].offsetWidth/2},near=x=>btn.reduce((b,_,i)=>Math.abs(at(i)-x)<Math.abs(at(b)-x)?i:b,0);
let sx=0;tabs.onpointerdown=e=>{if(e.button)return;tabs.setPointerCapture(e.pointerId);held=true;dragged=false;sx=e.clientX;tabs.classList.add('lift');L.go(at(near(lx(e))))};
tabs.onpointermove=e=>{if(!held)return;if(Math.abs(e.clientX-sx)>5)dragged=true;if(dragged)L.go(Math.max(at(0)-5,Math.min(at(btn.length-1)+5,lx(e))))};
tabs.onpointerup=e=>{if(!held)return;held=false;tabs.classList.remove('lift');go(near(lx(e)))};tabs.onpointercancel=()=>{held=false;tabs.classList.remove('lift');mark(cur)};
btn.forEach((b,i)=>b.onclick=e=>{if(e.detail===0)go(i)});

/* Mark the section in view */
addEventListener('scroll',()=>{if(Date.now()>lock&&!held){let i=0;btn.forEach((b,j)=>{if(j&&$(b.dataset.t).getBoundingClientRect().top<innerHeight*.45)i=j});if(scrollY>10&&innerHeight+scrollY>=R.scrollHeight-4)i=btn.length-1;if(i!=cur)mark(i)}},{passive:true});
const fit=()=>{size();L.set(at(cur));bend(tabs,10)};fit();addEventListener('resize',fit);
const from=btn.findIndex(x=>'#'+x.dataset.t==location.hash);if(from>0)go(from);
addEventListener('DOMContentLoaded',()=>mark(cur)); // the list on the left is added just before this
}
