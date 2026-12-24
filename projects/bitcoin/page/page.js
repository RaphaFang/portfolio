{
const $=id=>document.getElementById(id),SIZE=1e4,API='/api/bitcoin/',HOUR=36e5;
const usd=(v,d=2)=>v==null?'–':'$'+v.toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d});
const clock=(t,s=1)=>new Date(t).toLocaleTimeString('en-GB',{hour:'2-digit',minute:'2-digit',...(s?{second:'2-digit'}:{})});
const day=t=>new Date(t).toLocaleDateString('en-GB',{day:'numeric',month:'short'});
const pc=(v,d=2)=>Math.abs(v*100).toFixed(d)+'%',sign=v=>(v<0?'−':'+')+pc(v),many=(n,w)=>`${n.toLocaleString('en-US')} ${w}${n==1?'':'s'}`;
let minutes=15,rows=[],now={};
// one row: [start, average, trades, amount, delay, last trade price]

/* ---- A line over time that can be read with the pointer or the arrow keys ---- */
function ticks(a,b,n){const raw=(b-a)/n,p=10**Math.floor(Math.log10(raw)),s=[1,2,5,10].find(k=>k*p>=raw)*p,out=[];for(let v=Math.ceil(a/s)*s;v<=b;v+=s)out.push(v);return[out,s]}
function Chart(svg,get,read){ // get() gives {rows,t0,t1,step,every,lines,band,dots}. Column 0 is the time, column 1 the value that is read
  let geo=null,picked=null,time=null;
  const draw=()=>{
    const c=get(),W=svg.clientWidth||svg.parentNode.clientWidth-40,H=W<500?240:300,L=60,R=10,T=8,B=26,{rows,t0,t1}=c;
    svg.setAttribute('viewBox',`0 0 ${W} ${H}`);if(!rows.length){svg.replaceChildren();geo=null;return}
    const cols=[...c.lines.map(l=>l[0]),...(c.band||[])],vals=rows.flatMap(r=>cols.map(k=>r[k])).filter(v=>v!=null);
    let lo=Math.min(...vals),hi=Math.max(...vals);const pad=Math.max((hi-lo)*.06,.5);lo-=pad;hi+=pad;
    const x=t=>L+(t-t0)/(t1-t0)*(W-L-R),y=v=>T+(hi-v)/(hi-lo)*(H-T-B),[ys,step]=ticks(lo,hi,4),every=c.every*(c.every>=HOUR&&W<500?2:1),zone=new Date(t1).getTimezoneOffset()*6e4;geo={x,y,T,H,B};
    const dates=every>=24*HOUR;
    let s=ys.map(v=>`<line class="grid" x1="${L}" x2="${W-R}" y1="${y(v)}" y2="${y(v)}"/><text x="${L-8}" y="${y(v)+4}" text-anchor="end">${usd(v,step<1?1:0)}</text>`).join('');
    for(let t=Math.ceil((t0-zone)/every)*every+zone;t<=t1;t+=every){const px=x(t);if(px>L+14&&px<W-R-14)s+=`<text x="${px}" y="${H-6}" text-anchor="middle">${dates?day(t):clock(t,0)}</text>`}
    const xy=(r,k)=>x(r[0]).toFixed(1)+' '+y(r[k]).toFixed(1);
    if(c.band){const [a,b]=c.band;s+=`<path class="band" d="M${rows.map(r=>xy(r,b)).join('L')}L${rows.toReversed().map(r=>xy(r,a)).join('L')}Z"/>`}
    for(const [k,name] of c.lines){let d='',prev=0;for(const r of rows){if(r[k]==null){prev=0;continue}d+=(r[0]-prev<=c.step*1.5?'L':'M')+xy(r,k);prev=r[0]}s+=`<path class="${name}" d="${d}"/>`}
    const w=rows.at(-1);if(w[1]!=null)s+=`<circle class="dot1" r="5" cx="${x(w[0])}" cy="${y(w[1])}"/>`;
    s+=(c.dots||[]).filter(d=>d[0]>=t0).map(d=>`<circle class="hit" r="6" cx="${x(d[0])}" cy="${y(d[1])}"/>`).join('');
    svg.innerHTML=s+'<g class="mark"></g>';
    if(time){picked=rows.findIndex(r=>r[0]==time);if(picked<0)picked=time=null}mark();
  };
  const mark=()=>{
    const g=svg.querySelector('.mark'),w=picked==null?null:get().rows[picked];if(g&&geo)g.innerHTML=w?`<line class="hair" x1="${geo.x(w[0])}" x2="${geo.x(w[0])}" y1="${geo.T}" y2="${geo.H-geo.B}"/>`+(w[1]==null?'':`<circle class="dot1" r="5" cx="${geo.x(w[0])}" cy="${geo.y(w[1])}"/>`):'';
    read(w||null);
  };
  const pick=i=>{const r=get().rows;picked=i==null||!r.length?null:Math.max(0,Math.min(r.length-1,i));time=picked==null?null:r[picked][0];mark()};
  const point=e=>{if(!geo)return;const px=e.clientX-svg.getBoundingClientRect().left;let best=0,d=1e9;get().rows.forEach((r,i)=>{const q=Math.abs(geo.x(r[0])-px);if(q<d){d=q;best=i}});pick(best)};
  svg.addEventListener('pointermove',point);svg.addEventListener('pointerdown',point);
  svg.addEventListener('pointerleave',e=>e.pointerType=='mouse'&&pick(null));svg.addEventListener('blur',()=>pick(null));
  document.addEventListener('pointerdown',e=>svg.contains(e.target)||pick(null));
  svg.addEventListener('keydown',e=>{
    const step={ArrowLeft:-1,ArrowRight:1,PageUp:-30,PageDown:30}[e.key],n=get().rows.length,i=picked??n;
    if(step)pick(i+step);else if(e.key=='Home')pick(0);else if(e.key=='End')pick(n-1);else if(e.key=='Escape')pick(null);else return;
    e.preventDefault();
  });
  new ResizeObserver(draw).observe(svg.parentNode);
  return{draw,pick,idle:()=>picked==null};
}

/* ---- The price every 10 seconds ---- */
function status(text,off){const s=$('status');if(s.textContent!=text)s.textContent=text;s.classList.toggle('off',!!off)}
function words(){
  const w=rows.at(-1),age=w?Date.now()-w[0]-SIZE:0;
  if(now.state=='live')status(age>9e4?'Connected. Filling in missing prices':'Live from Binance',age>9e4);
  else if(now.state=='starting')status('Connecting to Binance');
  else if(now.state)status('Binance cannot be reached. Trying again',1);
}
function numbers(){
  const w=rows.at(-1);if(!w)return;
  $('price').textContent=usd(w[1]);$('when').textContent=`Average price, ${clock(w[0])} to ${clock(w[0]+SIZE)}`;
  $('last').textContent=usd(now.price??w[5]);$('n').textContent=w[2].toLocaleString('en-US');$('qty').textContent=w[3].toFixed(3);
  $('lat').textContent=w[4]==null?'–':(w[4]/1000).toFixed(1)+' s';
  $('rows').replaceChildren(...rows.slice(-10).reverse().map(r=>line([clock(r[0]),usd(r[1]),r[2].toLocaleString('en-US')])));
}
const line=cells=>{const tr=document.createElement('tr');cells.forEach(t=>tr.insertCell().textContent=t);return tr};
const live=Chart($('chart'),()=>{const t1=(rows.at(-1)?.[0]??0)+SIZE;return{rows,t1,t0:t1-minutes*6e4,step:SIZE,every:{15:5,60:15,360:60}[minutes]*6e4,lines:[[1,'l1']]}},w=>{
  const f=now.filling;
  $('read').textContent=w?`${clock(w[0])} to ${clock(w[0]+SIZE)}: average ${usd(w[1])}, ${many(w[2],'trade')}.`:now.state=='live'&&f?`Filling now, from ${clock(f.start)}: ${many(f.n,'trade')}, average so far ${usd(f.vwap)}.`:'Point at the chart, or use the arrow keys, to read a value.';
});
function render(){$('live').classList.toggle('empty',!rows.length);numbers();words();live.draw()}
function fail(text){$('error').textContent=text;$('error').hidden=!text;if(text)$('live').classList.add('empty')}
let asked=0;
async function load(){
  const id=++asked;
  try{
    const r=await fetch(API+'windows?minutes='+minutes);if(!r.ok)throw 0;const d=await r.json();
    if(id!=asked)return;
    now=d;rows=d.rows;
    fail(rows.length?'':d.state=='live'||d.state=='starting'?'Collecting the first prices. This takes a few seconds.':'There are no recent prices, because Binance cannot be reached.');render();
  }catch{if(id==asked){status('The server does not answer. Trying again',1);if(!rows.length)fail('The live prices could not be loaded.')}}
}
function add(d){
  for(const w of d.rows){const i=rows.findLastIndex(r=>r[0]<=w[0]);if(i>=0&&rows[i][0]==w[0])rows[i]=w;else rows.splice(i+1,0,w)}
  if(!rows.length)return;
  const from=rows.at(-1)[0]+SIZE-minutes*6e4;rows=rows.filter(w=>w[0]>=from);fail('');render();
}

/* ---- The alert ---- */
const set={average:60,limit:3,hours:24},long={15:'15-minute',60:'1-hour',240:'4-hour'};let A={ready:false,rows:[],alerts:[]};
const median=v=>{const s=[...v].sort((a,b)=>a-b),m=s.length>>1;return s.length%2?s[m]:(s[m-1]+s[m])/2};
const band=Chart($('band'),()=>{const t1=(A.rows.at(-1)?.[0]??0)+6e4;return{rows:A.rows,t1,t0:t1-set.hours*HOUR,step:(A.every||1)*6e4,every:{6:1,24:4,168:24}[set.hours]*HOUR,lines:[[2,'avg'],[1,'l1']],band:[3,4],dots:A.alerts}},w=>{
  $('band-read').textContent=w?`${day(w[0])}, ${clock(w[0],0)}: ${usd(w[1],0)}. Average ${usd(w[2],0)}, normal from ${usd(w[3],0)} to ${usd(w[4],0)}.`:'Point at the chart, or use the arrow keys, to read a value.';
});
function alerts(){
  $('alert').classList.toggle('empty',!A.ready);$('wait').hidden=A.ready;if(!A.ready)return;
  const n=A.now,last=A.alerts.at(-1),recent=last&&n.start-last[0]<HOUR,over=n.times>set.limit,name=long[set.average];
  $('state').textContent=recent||over?`Alert: unusually far ${(over?n.away:last[2])<0?'below':'above'} the average`:'No alert now';$('state').classList.toggle('on',!!(recent||over));
  $('why').textContent=(recent&&!over?`The alert came at ${clock(last[0],0)}. `:'')+`The price is ${pc(n.away)} ${n.away<0?'below':'above'} its ${name} average. Up to ${pc(n.usual*set.limit)} is normal at this setting.`;
  $('count').textContent=A.alerts.length;$('count-of').textContent=`Alerts in the last ${Math.round(A.days)==1?'day':Math.round(A.days)+' days'}`;
  const moved=A.alerts.map(a=>a[4]).filter(v=>v!=null).map(Math.abs);
  $('moved').textContent=moved.length?pc(median(moved)):'–';$('normal').textContent=A.normal==null?'–':pc(A.normal);
  $('list').replaceChildren(...A.alerts.toReversed().map(a=>line([`${day(a[0])}, ${clock(a[0],0)}`,sign(a[2]),a[4]==null?'Not over yet':sign(a[4])])));
  $('none').hidden=!!A.alerts.length;$('list').closest('.tbl').hidden=!A.alerts.length;
  band.draw();
}
let turn=0;
async function check(){
  const id=++turn;
  try{const r=await fetch(API+'alerts?'+new URLSearchParams(set));if(!r.ok)throw 0;const d=await r.json();if(id==turn){A=d.ready?d:{ready:false,rows:[],alerts:[]};$('wait').textContent='Collecting two weeks of prices. This takes a few seconds.';alerts()}}
  catch{if(id==turn&&!A.ready){$('wait').textContent='The alerts could not be loaded.';alerts()}}
}
const choose=(id,done)=>document.querySelectorAll(`#${id} button`).forEach(b=>b.onclick=()=>{document.querySelectorAll(`#${id} button`).forEach(o=>o.setAttribute('aria-pressed',o==b));done(+b.dataset.v)});
choose('range',v=>{minutes=v;live.pick(null);load()});choose('hours',v=>{set.hours=v;band.pick(null);check()});choose('average',v=>{set.average=v;check()});
const slide=()=>{const e=$('limit');set.limit=+e.value;e.style.setProperty('--p',(e.value-e.min)/(e.max-e.min)*100+'%');$('o-limit').textContent=`${e.value} times the usual distance`};
$('limit').oninput=()=>{slide();check()};slide();

/* ---- The test on older prices ---- */
fetch('study.json').then(r=>r.json()).then(s=>{
  const date=d=>new Date(d+'T12:00').toLocaleDateString('en-GB',{day:'numeric',month:'long',year:'numeric'}),at=a=>s.rows.find(r=>r.average==a&&r.limit==s.chosen[1]),own=at(s.chosen[0]);
  $('tested').replaceChildren(...[15,60,240].map(a=>{const r=at(a),tr=line([{15:'15 minutes',60:'1 hour',240:'4 hours'}[a],r.per_day.toFixed(1),r.move.toFixed(2)+'%']);if(a==s.chosen[0])tr.className='own';return tr}));
  $('test-note').textContent=`${s.days} days, ${date(s.from)} to ${date(s.to)}, alert above 3 times the usual distance. The usual move in one hour was ${s.normal.toFixed(2)}%.`;
  $('test-say').textContent=`In the hour after an alert, the price moved ${(own.move/s.normal).toFixed(1)} times as much as usual. But it went on in the same direction only ${Math.round(own.onward*100)}% of the time, which is no better than a coin. So the alert says that the market is busy. It does not say where the price goes next, and it is no help for trading.`;
});

/* ---- Live updates ---- */
let es,again;
function connect(){
  clearTimeout(again);es?.close();
  if(!window.EventSource)return;
  es=new EventSource(API+'stream');
  es.onopen=()=>{load();check()}; // also after a reconnect, to fill the time that was missed
  es.addEventListener('now',e=>{now=JSON.parse(e.data);if(now.price!=null)$('last').textContent=usd(now.price);words();if(live.idle()&&rows.length)live.pick(null)});
  es.addEventListener('windows',e=>add(JSON.parse(e.data)));
  es.addEventListener('minute',check);
  es.onerror=()=>{status('Connection lost. Trying again',1);if(es.readyState==2){load();again=setTimeout(connect,1e4)}};
}
load();check();connect();
document.addEventListener('visibilitychange',()=>{if(document.hidden){clearTimeout(again);es?.close()}else connect()});
}
