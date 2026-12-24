{
const $=i=>document.getElementById(i),pc=(v,d=0)=>(v*100).toFixed(d)+'%',hh=h=>String(h).padStart(2,'0')+':00',thumb=document.documentElement.classList.contains('thumb');
const kinds={weekday_regular:'Regular weekday',weekday_special:'Special weekday',weekend_regular:'Regular weekend',weekend_special:'Special weekend'},levels=['quieter half of all hours','busier than 50% of all hours','busier than 75% of all hours','busier than 90% of all hours'];
const long=d=>new Date(d+'T12:00').toLocaleDateString('en-GB',{weekday:'long',day:'numeric',month:'long',year:'numeric'}),down='The data is not available right now. Please try again in a moment.';
const get=async u=>{const r=await fetch('/api/kolding/'+u);if(!r.ok)throw r.status;return r.json()};
let all,day,at=0,run=0,geo;

/* Chart, drawn at its real width so the text keeps its size */
const frame=(el,H,top,max,step,fmt)=>{const W=Math.max(260,el.clientWidth),L=36,R=6,B=H.b,x=h=>L+(W-L-R)*(h+.5)/24,y=v=>B-(B-top)*v/max;let s='';
 for(let v=0;v<=max+1e-9;v+=step)s+=`<line class="grid" x1="${L}" x2="${W-R}" y1="${y(v)}" y2="${y(v)}"/><text x="${L-8}" y="${y(v)+4}" text-anchor="end">${fmt(v)}</text>`;
 for(let h=0;h<24;h+=W<520?6:3)s+=`<text x="${x(h)}" y="${H.h-2}" text-anchor="middle">${hh(h)}</text>`;return {W,L,R,x,y,s}};
const path=(p,g)=>{let d='',on=false;p.forEach((v,h)=>{if(v==null){on=false;return}d+=(on?'L':'M')+g.x(h).toFixed(1)+' '+g.y(v).toFixed(1);on=true});return d};
const draw=()=>{if(!day)return;const h=day.hours,el=$('plot'),tall=thumb?186:260,g=geo=frame(el,{h:tall,b:tall-42},8,.6,.2,v=>pc(v)),w=(g.W-g.L-g.R)/24;
 const band='M'+h.map(o=>g.x(o.hour)+' '+g.y(o.upper)).join('L')+'L'+[...h].reverse().map(o=>g.x(o.hour)+' '+g.y(o.lower)).join('L')+'Z';
 el.innerHTML=`<svg class="chart" viewBox="0 0 ${g.W} ${tall}" height="${tall}" aria-hidden="true">${g.s}<path class="band" d="${band}"/><path class="dash" d="${path(h.map(o=>o.mean),g)}"/><path class="l1" d="${path(h.map(o=>o.occupancy),g)}"/>${h.map(o=>o.stress==null?'':`<rect class="f1 s${o.stress}" x="${g.x(o.hour)-w/2+1}" y="${tall-34}" width="${w-2}" height="10" rx="3"/>`).join('')}<line class="now" y1="8" y2="${tall-42}"/>${h.filter(o=>o.unusual).map(o=>`<circle class="f2 ring" cx="${g.x(o.hour)}" cy="${g.y(o.occupancy)}" r="5.500"/>`).join('')}<circle class="f1 ring" id="dot" r="5.500"/></svg>`;
 mark(at);
 const c=$('cars'),top=Math.max(20,...h.map(o=>o.cars||0)),st=top>100?50:top>40?20:10,k=frame(c,{h:170,b:146},8,Math.ceil(top/st)*st,st,v=>v),b=(k.W-k.L-k.R)/24;
 c.innerHTML=`<svg class="chart" viewBox="0 0 ${k.W} 170" height="170" role="img" aria-label="Cars and vans per hour">${k.s}${h.map(o=>o.cars?`<path class="f1" d="M${k.x(o.hour)-b/2+1} ${k.y(0)}V${k.y(o.cars)+3}q0-3 3-3h${b-8}q3 0 3 3V${k.y(0)}z"><title>${hh(o.hour)}, ${o.cars}</title></path>`:'').join('')}</svg>`};
const mark=h=>{at=Math.max(0,Math.min(23,h));const o=day.hours[at],none=o.occupancy==null,x=geo.x(at),line=$('plot').querySelector('.now'),dot=$('dot');line.setAttribute('x1',x);line.setAttribute('x2',x);
 dot.style.display=none?'none':'';if(!none){dot.setAttribute('cx',x);dot.setAttribute('cy',geo.y(o.occupancy));dot.setAttribute('class',(o.unusual?'f2':'f1')+' ring')}
 const range=`${pc(o.lower)} to ${pc(o.upper)}`,say=none?`${hh(at)}, no sensor data. Normal is ${range}.`:`${hh(at)}, ${pc(o.occupancy)} full. Normal is ${range}. ${o.unusual>0?'Unusually busy':o.unusual<0?'Unusually quiet':'Within the normal range'}, ${levels[o.stress]}.`;
 $('read').innerHTML=say.replace(/^[^.]*\./,m=>`<b>${m}</b>`);$('plot').setAttribute('aria-valuenow',at);$('plot').setAttribute('aria-valuetext',say)};

const show=async d=>{const me=++run;$('date').value=d;try{const r=await get('day?date='+d);if(me!=run)return;day=r;
 const seen=r.hours.filter(o=>o.occupancy!=null),top=seen.reduce((a,b)=>b.occupancy>a.occupancy?b:a),odd=seen.filter(o=>o.unusual).length,i=all.days.findIndex(x=>x.date==d);
 $('kind').textContent=`${long(d)}. ${kinds[r.group]}${r.event?` (${r.event})`:''}, one of ${r.similar_days} such days.`;
 $('stats').innerHTML=[[pc(top.occupancy),'at the fullest hour, '+hh(top.hour)],[odd,odd==1?'unusual hour':'unusual hours'],[seen.filter(o=>o.stress==3).length,'hours among the busiest 10%']].map(([a,b])=>`<div><b>${a}</b><span>${b}</span></div>`).join('');
 $('table').innerHTML=`<table><thead><tr><th>Hour</th><th>Simulated</th><th>Usual</th><th>Normal range</th><th>Cars and vans</th></tr></thead><tbody>${r.hours.map(o=>`<tr><td>${hh(o.hour)}</td><td>${o.occupancy==null?'no data':pc(o.occupancy,1)+(o.unusual?', unusual':'')}</td><td>${pc(o.mean,1)}</td><td>${pc(o.lower,1)} to ${pc(o.upper,1)}</td><td>${o.cars??'no data'}</td></tr>`).join('')}</tbody></table>`;
 $('carsay').textContent=`${long(d)}, ${seen.reduce((a,o)=>a+o.cars,0).toLocaleString('en-GB')} in total${seen.length<24?`, only ${seen.length} hours of data`:''}`;
 $('prev').disabled=i==0;$('next').disabled=i==all.days.length-1;at=top.hour;draw()}
 catch(e){if(me!=run)return;if(day)$('date').value=day.date;$('kind').textContent=e==404?`The data runs from 9 February to 8 May 2026.${day?` Still showing ${long(day.date)}.`:''}`:down}};
const move=n=>{const i=all.days.findIndex(x=>x.date==day?.date)+n;if(all.days[i])show(all.days[i].date)};

$('prev').onclick=()=>move(-1);$('next').onclick=()=>move(1);$('date').onchange=e=>e.target.value&&all&&show(e.target.value);
$('odd').onclick=()=>{const i=all.days.findIndex(x=>x.date==day?.date);show([...all.days.slice(i+1),...all.days.slice(0,i+1)].find(x=>x.unusual).date)};
const point=e=>{if(day)mark(Math.floor((e.clientX-$('plot').getBoundingClientRect().left-geo.L)/(geo.W-geo.L-geo.R)*24))};$('plot').onpointermove=point;$('plot').onpointerdown=point;
$('plot').onkeydown=e=>{const n={ArrowLeft:at-1,ArrowDown:at-1,ArrowRight:at+1,ArrowUp:at+1,Home:0,End:23}[e.key];if(n!=null&&day){e.preventDefault();mark(n)}};
let wide=0;new ResizeObserver(()=>{const w=$('plot').clientWidth;if(w!=wide){wide=w;draw()}}).observe($('plot'));

/* Car parks: one stored reading */
let parks,sort='near',open=false;
const list=()=>{const by={near:(a,b)=>a.metres-b.metres,full:(a,b)=>b.occupancy-a.occupancy||b.spaces-a.spaces,big:(a,b)=>b.spaces-a.spaces}[sort],s=[...parks].sort(by);
 $('parks').innerHTML=(open?s:s.slice(0,8)).map(p=>`<li><div class="park"><h3>${p.name}</h3><b class="num">${pc(p.occupancy)}</b><span class="foot num">${p.free} of ${p.spaces} spaces free</span><span class="foot num">${p.metres} m</span><div class="bar" aria-hidden="true"><i style="width:${p.occupancy*100}%"></i></div></div></li>`).join('');
 $('more').hidden=false;$('more').textContent=open?'Show fewer':`Show all ${parks.length}`;$('more').setAttribute('aria-expanded',open)};
document.querySelectorAll('[data-sort]').forEach(b=>b.onclick=()=>{if(!parks)return;sort=b.dataset.sort;document.querySelectorAll('[data-sort]').forEach(x=>x.setAttribute('aria-pressed',x==b));list()});
$('more').onclick=()=>{open=!open;list()};

get('days').then(d=>{all=d;$('date').min=d.days[0].date;$('date').max=d.days.at(-1).date;
 $('groups').innerHTML=`<table><thead><tr><th>Kind of day</th><th>Days</th><th>Assumed stay</th><th>Usual peak</th></tr></thead><tbody>${d.groups.map(g=>`<tr><td>${kinds[g.group]}</td><td>${g.days}</td><td>${g.stay} hours</td><td>${pc(g.peak)} at ${hh(g.peak_hour)}</td></tr>`).join('')}</tbody></table><p class="foot" style="margin-top:10px">Special means a school or public holiday, an election, or a local event.</p>`;
 return show('2026-04-10')}).catch(()=>{$('kind').textContent=$('carsay').textContent=$('groups').textContent=down});
get('carparks').then(d=>{parks=d.carparks;const zero=parks.filter(p=>!p.occupancy).length,near=parks.filter(p=>p.metres<=700),sum=k=>near.reduce((a,p)=>a+p[k],0);
 $('snap').textContent=`One reading from Monday 25 May 2026 at ${d.read_at.slice(11,16)}, so it does not change with the day above. ${zero} of the ${parks.length} car parks read exactly 0%. The data does not say if they were empty or just not reporting.`;
 $('check').textContent=`The simulation is probably too low. In the one stored reading of the car parks, late on a Monday evening, ${pc(1-sum('free')/sum('spaces'))} of the ${sum('spaces').toLocaleString('en-GB')} spaces within 700 m were taken. The simulation has a regular weekday at 18% at that hour.`;list()}).catch(()=>{$('snap').textContent=down;$('check').remove()});
}
