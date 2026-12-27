{
const $=i=>document.getElementById(i),api='/api/lifeexpectancy/',sorry='The data is not available right now. Please try again in a moment.';
const state={country:'dnk',kind:'short',limit:3,late:false,year:null};
let S,Y,observed=2019,run=0,wait;
const esc=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]);
const get=async u=>{const r=await fetch(api+u);if(!r.ok)throw new Error(r.status);return r.json()};
const ask=()=>`kind=${state.kind}&threshold=${state.limit}&until=${state.late?2100:observed}`;
const many=(n,one,more)=>`${n} ${n==1?one:more}`;

/* Runs of years, so 1801, 1802, 1803 reads 1801 to 1803 */
const spans=a=>{const o=[];a.forEach(y=>{const l=o.at(-1);l&&l[1]==y-1?l[1]=y:o.push([y,y])});return o.map(([a,b])=>a==b?a:b==a+1?`${a}, ${b}`:`${a} to ${b}`).join(', ')};

const frame=(svg,h,years,top,ticks)=>{const w=Math.max(260,svg.clientWidth),L=26,R=8,T=8,B=24,a=years[0],b=years.at(-1);
 svg.setAttribute('viewBox',`0 0 ${w} ${h}`);
 const x=y=>L+(y-a)/(b-a)*(w-L-R),v=n=>h-B-n/top*(h-T-B),step=w<480?100:50;
 let g=ticks.map(t=>`<line class="grid" x1="${L}" x2="${w-R}" y1="${v(t)}" y2="${v(t)}"/><text x="${L-7}" y="${v(t)+4}" text-anchor="end">${t}</text>`).join('');
 for(let y=a;y<=b;y+=step)g+=`<text x="${x(y)}" y="${h-4}" text-anchor="${y==a?'start':x(y)>w-R-16?'end':'middle'}">${y}</text>`;
 return{w,h,L,R,T,B,x,v,g,near:px=>Math.max(a,Math.min(b,Math.round(a+(px-L)/(w-L-R)*(b-a))))}};

let F,G;
const drawLine=()=>{const svg=$('plot');
 F=frame(svg,innerWidth<620?260:320,S.years,90,[0,20,40,60,80]);
 const at=i=>`${F.x(S.years[i]).toFixed(1)} ${F.v(S.values[i]).toFixed(1)}`,cut=S.years.indexOf(observed),n=S.years.length;
 const path=(a,b)=>'M'+Array.from({length:b-a+1},(_,i)=>at(a+i)).join('L');
 const r=S.unusual.length>60||F.w<480?3:4;
 svg.innerHTML=F.g+`<path class="l1" d="${path(0,cut)}"/>${n-1>cut?`<path class="late" d="${path(cut,n-1)}"/>`:''}`+S.unusual.map(y=>`<circle class="mark" r="${r}" cx="${F.x(y).toFixed(1)}" cy="${F.v(S.values[y-S.years[0]]).toFixed(1)}"/>`).join('')+`<g id="cursor"></g><rect class="hit" width="${F.w}" height="${F.h}"/>`;
 svg.setAttribute('aria-valuemin',S.years[0]);svg.setAttribute('aria-valuemax',S.years.at(-1));point(state.year)};

const point=y=>{if(!S)return;const a=S.years[0];
 /* Before anyone touches the chart, show the most unusual year */
 if(y==null||y>S.years.at(-1)){let best=S.unusual[0]??observed;S.unusual.forEach(u=>{if(S.scores[u-a]>S.scores[best-a])best=u});y=best}
 const i=y-a,v=S.values[i],z=S.scores[i],odd=S.unusual.includes(y);
 $('cursor').innerHTML=`<line class="cross" x1="${F.x(y)}" x2="${F.x(y)}" y1="${F.T}" y2="${F.h-F.B}"/><circle class="at${odd?' odd':''}" r="6" cx="${F.x(y)}" cy="${F.v(v)}"/>`;
 let how='';
 if(z!=null){const ref=state.kind=='short'?S.values[i-1]:S.values.slice(i-9,i+1).reduce((p,c)=>p+c,0)/10,d=v-ref,size=Math.abs(d).toFixed(1);
  const short=state.kind=='short',word=short?(d<0?'Down':'Up'):(d<0?'Below':'Above');
  how=size=='0.0'?(short?' No real change from the year before.':' On its ten-year average.'):short?` ${word} ${size} years from the year before.`:` ${size} years ${word.toLowerCase()} its ten-year average.`}
 const text=`${v.toFixed(1)} years.${how}${z==null?'':` Score ${z.toFixed(1)}${odd?', unusual':''}.`}${y>observed?' UN estimate or forecast.':''}`;
 $('read').innerHTML=`<b>${y}</b>&ensp;${text}`;
 const svg=$('plot');svg.setAttribute('aria-valuenow',y);svg.setAttribute('aria-valuetext',`${y}: ${text}`);svg.dataset.year=y};

const drawYears=()=>{const top=Math.max(4,...Y.counts),nice=top<=5?5:Math.ceil(top/5)*5;G=frame($('years'),innerWidth<620?200:260,Y.years,nice,nice<=10?[0,5,10].filter(t=>t<=nice):[0,1,2,3,4].map(k=>k*nice/5*1.25).filter(t=>Number.isInteger(t)));
 const bw=Math.max(1,(G.w-G.L-G.R)/Y.years.length*.72);
 $('years').innerHTML=G.g+Y.counts.map((c,i)=>c?`<rect class="f2" x="${(G.x(Y.years[i])-bw/2).toFixed(1)}" width="${bw.toFixed(1)}" y="${G.v(c).toFixed(1)}" height="${(G.v(0)-G.v(c)).toFixed(1)}"/>`:'').join('')+`<g id="ycursor"></g><rect class="hit" width="${G.w}" height="${G.h}"/>`;
 yearAt(null)};
const yearAt=y=>{if(y==null){const m=Math.max(...Y.counts);if(!m){$('yread').textContent='No country is marked at this setting.';return}y=Y.years[Y.counts.indexOf(m)]}
 const i=y-Y.years[0];$('ycursor').innerHTML=`<line class="cross" x1="${G.x(y)}" x2="${G.x(y)}" y1="${G.T}" y2="${G.h-G.B}"/>`;
 $('yread').innerHTML=`<b>${y}</b>&ensp;${many(Y.counts[i],'country','countries')} marked.${i?` ${Y.unchanged[i]} of 184 had the same value as the year before.`:''}`};

const titles=()=>{const n=S.unusual.length;$('title').textContent=`${S.name}: ${many(n,'unusual year','unusual years')}`;$('list').textContent=n?spans(S.unusual):'None at this setting.'};
const current=()=>document.querySelectorAll('#rank button').forEach(b=>b.setAttribute('aria-current',b.dataset.id==state.country));
const fail=()=>{$('read').textContent=sorry};

const loadCountry=async()=>{const me=++run;try{const d=await get(`series/${state.country}?${ask()}`);if(me!=run)return;S=d;titles();drawLine();current()}catch{if(me==run)fail()}};
let runAll=0;
const loadAll=async()=>{const me=++runAll;try{const [rank,years]=await Promise.all([get('ranking?'+ask()),get('by-year?'+ask())]);if(me!=runAll)return;Y=years;
  const max=rank[0]?.count||1;
  $('sum').textContent=rank.length?`At this setting, ${many(rank.length,'country has','countries have')} at least one unusual year. ${rank[0].name} has the most.`:'At this setting, no country has an unusual year.';
  $('rank').innerHTML=rank.map(r=>`<li><button type="button" data-id="${r.id}"><span>${esc(r.name)}</span><span class="num">${r.count}</span><span class="bar" aria-hidden="true"><i style="width:${r.count/max*100}%"></i></span></button></li>`).join('');
  current();drawYears()}catch{if(me==runAll)$('sum').textContent=sorry}};
const load=()=>{loadCountry();loadAll()};

const hint=()=>{$('kind').textContent=state.kind=='short'?'Compares each year with the year before. It finds sudden jumps and drops.':'Compares each year with the moving average of the last ten years. It finds a country that has left its own trend.';$('o-limit').textContent=state.limit;$('limit').setAttribute('aria-valuetext',state.limit);$('hint').textContent=state.limit==3?'3 is the limit used in the report.':state.limit<3?'Below 3, more ordinary years are marked too.':'Above 3, only the most extreme years are left.'};
const pick=id=>{state.country=id;state.year=null;$('country').value=id;loadCountry()};
$('country').onchange=e=>pick(e.target.value);
$('rank').onclick=e=>{const b=e.target.closest('button');if(!b)return;pick(b.dataset.id);$('plot').closest('section').scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})};
document.querySelectorAll('[data-kind]').forEach(b=>b.onclick=()=>{state.kind=b.dataset.kind;state.year=null;document.querySelectorAll('[data-kind]').forEach(x=>x.setAttribute('aria-pressed',x==b));hint();load()});
$('limit').oninput=e=>{state.limit=+e.target.value;hint();clearTimeout(wait);wait=setTimeout(load,90)};
$('late').onchange=e=>{state.late=e.target.checked;load()};
const px=(e,svg,f)=>f.near((e.clientX-svg.getBoundingClientRect().left)*f.w/svg.getBoundingClientRect().width);
for(const t of['pointermove','pointerdown']){$('plot').addEventListener(t,e=>{if(S&&F){state.year=px(e,$('plot'),F);point(state.year)}});$('years').addEventListener(t,e=>{if(Y&&G)yearAt(px(e,$('years'),G))})}
$('plot').onkeydown=e=>{if(!S)return;const s={ArrowLeft:-1,ArrowDown:-1,ArrowRight:1,ArrowUp:1,PageDown:-10,PageUp:10}[e.key],a=S.years[0],b=S.years.at(-1),now=+$('plot').dataset.year;
 const to=e.key=='Home'?a:e.key=='End'?b:s?Math.max(a,Math.min(b,now+s)):null;if(to==null)return;e.preventDefault();state.year=to;point(to)};
let size;addEventListener('resize',()=>{clearTimeout(size);size=setTimeout(()=>{if(S)drawLine();if(Y)drawYears()},120)});

hint();
get('countries').then(d=>{observed=d.observed;$('country').innerHTML=d.countries.map(c=>`<option value="${c.id}">${esc(c.name)}</option>`).join('');$('country').value=state.country;load()}).catch(fail);
}
