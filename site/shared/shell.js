/* Loaded in <head> on every page: sets light or dark before the first paint,
   then adds the theme button and, on wide screens, the list on the left. */
{
/* Ask for the letters early, so that the text does not change its look after the first paint */
document.head.insertAdjacentHTML('beforeend','<link rel="preload" href="/shared/fonts/inter-latin.woff2" as="font" type="font/woff2" crossorigin>');
const R=document.documentElement,dark=matchMedia('(prefers-color-scheme:dark)'),calm=matchMedia('(prefers-reduced-motion:reduce)');
const saved=()=>{try{return localStorage.theme}catch{}};
const set=t=>{R.dataset.theme=t;document.querySelector('.theme')?.setAttribute('aria-label',t=='dark'?'Switch to light mode':'Switch to dark mode')};
const paint=()=>set(saved()||(dark.matches?'dark':'light'));
paint();dark.addEventListener('change',paint);addEventListener('storage',e=>e.key=='theme'&&paint());
/* The new theme opens as a circle from the middle of the button */
let turn=0;
const change=b=>{const t=R.dataset.theme=='dark'?'light':'dark';try{localStorage.theme=t}catch{}
 if(!document.startViewTransition||calm.matches)return set(t);
 const r=b.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/2,far=Math.hypot(Math.max(x,innerWidth-x),Math.max(y,innerHeight-y)),me=++turn;
 R.classList.add('swap');const v=document.startViewTransition(()=>set(t));
 v.ready.then(()=>R.animate({clipPath:[`circle(0 at ${x}px ${y}px)`,`circle(${far}px at ${x}px ${y}px)`]},{duration:650,easing:'cubic-bezier(.4,0,.2,1)',pseudoElement:'::view-transition-new(root)'})).catch(()=>{});
 v.finished.catch(()=>{}).then(()=>me==turn&&R.classList.remove('swap'))};
/* One drawing for both: a disc with a bite is the moon, a small disc with rays is the sun */
const rays=[...Array(8)].map((_,i)=>`<path d="M12 1.500v2.500" transform="rotate(${i*45} 12 12)"/>`).join('');
const icon=`<svg viewBox="0 0 24 24" aria-hidden="true"><mask id="bite"><rect width="24" height="24" fill="#fff"/><circle class="bite" cx="17" cy="7" r="7.500"/></mask><g class="orb"><circle cx="12" cy="12" r="9" mask="url(#bite)"/></g><g class="rays">${rays}</g></svg>`;
document.addEventListener('DOMContentLoaded',()=>{
 const here=document.body.dataset.project;
 const item=p=>p.status=='soon'?`<li><span class="off">${p.name}<small>Soon</small></span></li>`:`<li><a href="/projects/${p.id}/"${p.id==here?' aria-current="page"':''}>${p.name}</a></li>`;
 document.body.insertAdjacentHTML('afterbegin',`<nav class="side" aria-label="All pages"><a class="me" href="/#home">Si-Yu Fang</a>
  <ul><li><a href="/#projects" data-side="projects">Projects</a></li><li><a href="/#experience" data-side="experience">Experience</a></li><li><a href="/#education" data-side="education">Education</a></li></ul>
  <div class="seg" role="group" aria-label="Sort projects by"><button type="button" data-by="topic">Topic</button><button type="button" data-by="tech">Tech</button><button type="button" data-by="year">Year</button></div><div id="side-list"></div></nav><button type="button" class="theme glass">${icon}</button>`);
 const buttons=document.querySelectorAll('.side [data-by]'),fill=by=>{buttons.forEach(b=>b.setAttribute('aria-pressed',b.dataset.by==by));document.getElementById('side-list').innerHTML=groups(by).map(([t,has])=>`<p>${t}</p><ul>${has.map(item).join('')}</ul>`).join('')};
 buttons.forEach(b=>b.onclick=()=>setOrder(b.dataset.by));document.addEventListener('order',e=>fill(e.detail));fill(order());
 document.querySelector('.theme').onclick=e=>change(e.currentTarget);
 document.querySelector('.side [aria-current]')?.scrollIntoView({block:'nearest'});paint()});
}
