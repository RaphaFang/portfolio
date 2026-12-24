/* Loaded in <head> on every page: sets light or dark before the first paint,
   then adds the theme button and, on wide screens, the list on the left. */
{
const R=document.documentElement,dark=matchMedia('(prefers-color-scheme:dark)'),thumb=new URLSearchParams(location.search).has('thumb');
if(thumb)R.classList.add('thumb');
const saved=()=>{try{return thumb?null:localStorage.theme}catch{}};
const sun='<circle cx="12" cy="12" r="4"/><path d="M12 2.500v2M12 19.500v2M2.500 12h2M19.500 12h2M5.300 5.300l1.400 1.400M17.300 17.300l1.400 1.400M5.300 18.700l1.400-1.400M17.300 6.700l1.400-1.400"/>',moon='<path d="M20 14.500A8.500 8.500 0 0 1 9.500 4a8.500 8.500 0 1 0 10.500 10.500z"/>';
const paint=()=>{const t=saved()||(dark.matches?'dark':'light'),b=document.querySelector('.theme');R.dataset.theme=t;
 if(b){b.innerHTML=`<svg class="i">${t=='dark'?sun:moon}</svg>`;b.setAttribute('aria-label',t=='dark'?'Switch to light mode':'Switch to dark mode')}
 document.dispatchEvent(new Event('theme'))};
paint();dark.addEventListener('change',paint);addEventListener('storage',e=>e.key=='theme'&&paint());
document.addEventListener('DOMContentLoaded',()=>{if(thumb)return;
 const here=document.body.dataset.project;
 const item=p=>p.status=='soon'?`<li><span class="off">${p.name}<small>Soon</small></span></li>`:`<li><a href="/projects/${p.id}/"${p.id==here?' aria-current="page"':''}>${p.name}</a></li>`;
 document.body.insertAdjacentHTML('afterbegin',`<nav class="side" aria-label="All pages"><a class="me" href="/#home">Si-Yu Fang</a>
  <ul><li><a href="/#projects" data-side="projects">Projects</a></li><li><a href="/#experience" data-side="experience">Experience</a></li><li><a href="/#education" data-side="education">Education</a></li></ul>
  ${topics.map(t=>`<p>${t}</p><ul>${projects.filter(p=>p.topic==t).map(item).join('')}</ul>`).join('')}</nav><button type="button" class="theme glass"></button>`);
 document.querySelector('.theme').onclick=()=>{const t=R.dataset.theme=='dark'?'light':'dark';try{localStorage.theme=t}catch{}R.dataset.theme=t;paint()};
 document.querySelector('.side [aria-current]')?.scrollIntoView({block:'nearest'});paint()});
}
