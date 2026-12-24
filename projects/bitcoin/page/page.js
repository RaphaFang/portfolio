{
const $=id=>document.getElementById(id),SIZE=1e4,API='/api/bitcoin/',thumb=document.documentElement.classList.contains('thumb');
const usd=(v,d=2)=>v==null?'–':'$'+v.toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d});
const clock=(t,s=1)=>new Date(t).toLocaleTimeString('en-GB',{hour:'2-digit',minute:'2-digit',...(s?{second:'2-digit'}:{})});
let minutes=15,rows=[],score=null,now={},picked=null,geo=null;
// one row: [start, average, guess, trades, quantity, delay, last trade price]

/* Numbers and words */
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
  $('last').textContent=usd(now.price??w[6]);$('n').textContent=w[3].toLocaleString('en-US');$('qty').textContent=w[4].toFixed(3);
  $('lat').textContent=w[5]==null?'–':(w[5]/1000).toFixed(1)+' s';
  $('rows').replaceChildren(...rows.slice(-10).reverse().map(r=>{const tr=document.createElement('tr');[clock(r[0]),usd(r[1]),r[3].toLocaleString('en-US')].forEach(t=>tr.insertCell().textContent=t);return tr}));
}
function verdict(){
  if(!score)return;
  const {n,model,same,last,right}=score,p=(same-model)/same*100,by=Math.abs(p).toFixed(Math.abs(p)<9.5?1:0)+'%';
  $('e-model').textContent=usd(model);$('e-same').textContent=usd(same);$('e-last').textContent=usd(last);
  $('e-n').textContent=`over the same ${n.toLocaleString('en-US')} windows`;
  let t=n>2000?'Over the last 6 hours, ':`Over the last ${n.toLocaleString('en-US')} windows, `;
  t+=p>=1?`the model was ${by} closer than guessing that nothing changes.`:p<=-1?`the model did not beat the simplest guess, that nothing changes. It was ${by} further off.`:`the model was no better than guessing that nothing changes.`;
  if(last<model)t+=` ${p>=1?'But simply':'Simply'} keeping the last trade price was closer than the model.`;
  if(right!=null)t+=` It got the direction right ${Math.round(right*100)}% of the time. A coin would get 50%.`;
  $('verdict').textContent=t;
}
function read(){
  const r=$('read');
  if(picked!=null){const w=rows[picked];r.textContent=`${clock(w[0])} to ${clock(w[0]+SIZE)}: average ${usd(w[1])}`+`, ${w[3].toLocaleString('en-US')} trades.`;return}
  const f=now.filling;
  r.textContent=now.state=='live'&&f?`Filling now, from ${clock(f.start)}: ${f.n.toLocaleString('en-US')} trade${f.n==1?'':'s'}, average so far ${usd(f.vwap)}.`:'Point at the chart, or use the arrow keys, to read a value.';
}

/* Chart */
function ticks(a,b,n){const raw=(b-a)/n,p=10**Math.floor(Math.log10(raw)),s=[1,2,5,10].find(k=>k*p>=raw)*p,out=[];for(let v=Math.ceil(a/s)*s;v<=b;v+=s)out.push(v);return[out,s]}
function draw(){
  const svg=$('chart'),W=svg.clientWidth||svg.parentNode.clientWidth-40,H=thumb?250:W<500?240:300,L=60,R=10,T=8,B=26;
  svg.setAttribute('viewBox',`0 0 ${W} ${H}`);
  if(!rows.length){svg.replaceChildren();geo=null;return}
  const t1=rows.at(-1)[0]+SIZE,t0=t1-minutes*6e4,vals=rows.map(r=>r[1]).filter(v=>v!=null);
  let lo=Math.min(...vals),hi=Math.max(...vals);const pad=Math.max((hi-lo)*.06,.5);lo-=pad;hi+=pad;
  const x=t=>L+(t-t0)/(t1-t0)*(W-L-R),y=v=>T+(hi-v)/(hi-lo)*(H-T-B);geo={x,y,T,H,B};
  const [ys,step]=ticks(lo,hi,4),every=({15:5,60:15,360:60})[minutes]*(minutes==360&&W<500?2:1)*6e4,zone=new Date(t1).getTimezoneOffset()*6e4;
  let s=ys.map(v=>`<line class="grid" x1="${L}" x2="${W-R}" y1="${y(v)}" y2="${y(v)}"/><text x="${L-8}" y="${y(v)+4}" text-anchor="end">${usd(v,step<1?1:0)}</text>`).join('');
  for(let t=Math.ceil((t0-zone)/every)*every+zone;t<=t1;t+=every){const px=x(t);if(px>L+14&&px<W-R-14)s+=`<text x="${px}" y="${H-6}" text-anchor="middle">${clock(t,0)}</text>`}
  const path=k=>{let d='',prev=0;for(const r of rows){if(r[k]==null){prev=0;continue}d+=(r[0]==prev+SIZE?'L':'M')+x(r[0]).toFixed(1)+' '+y(r[k]).toFixed(1);prev=r[0]}return d};
  const w=rows.at(-1);s+=`<path class="l1" d="${path(1)}"/>`;
  if(w[1]!=null)s+=`<circle class="dot1" r="5" cx="${x(w[0])}" cy="${y(w[1])}"/>`;
  svg.innerHTML=s+'<g id="mark"></g>';mark();
}
/* How much the average really changed, next to the change the model guessed */
function moves(){
  const svg=$('moves'),W=svg.clientWidth,H=W<500?180:200,L=60,R=10,T=8,B=26;if(!W||thumb)return;
  svg.setAttribute('viewBox',`0 0 ${W} ${H}`);
  const r=rows.slice(-91),pts=[];
  for(let i=1;i<r.length;i++)if(r[i][0]==r[i-1][0]+SIZE&&r[i][1]!=null&&r[i-1][1]!=null&&r[i][2]!=null)pts.push([r[i][0],r[i][1]-r[i-1][1],r[i][2]-r[i-1][1]]);
  if(!pts.length){svg.replaceChildren();return}
  const m=Math.max(1,...pts.flatMap(p=>[Math.abs(p[1]),Math.abs(p[2])]))*1.05,t1=r.at(-1)[0],t0=t1-9e5,x=t=>L+(t-t0)/(t1-t0)*(W-L-R),y=v=>T+(m-v)/(2*m)*(H-T-B),[ys]=ticks(-m,m,4);
  let s=ys.map(v=>`<line class="grid" x1="${L}" x2="${W-R}" y1="${y(v)}" y2="${y(v)}"/><text x="${L-8}" y="${y(v)+4}" text-anchor="end">${v<0?'−':v>0?'+':''}$${+Math.abs(v).toFixed(1)}</text>`).join('');
  for(let t=Math.ceil(t0/3e5)*3e5;t<=t1;t+=3e5){const px=x(t);if(px>L+14&&px<W-R-14)s+=`<text x="${px}" y="${H-6}" text-anchor="middle">${clock(t,0)}</text>`}
  const line=k=>{let d='',prev=0;for(const p of pts){d+=(p[0]==prev+SIZE?'L':'M')+x(p[0]).toFixed(1)+' '+y(p[k]).toFixed(1);prev=p[0]}return d};
  svg.innerHTML=s+`<path class="l1" d="${line(1)}"/><path class="l2" d="${line(2)}"/>`;
}
function mark(){
  const g=$('mark');if(!g||!geo)return;
  if(picked==null){g.replaceChildren();return}
  const w=rows[picked],px=geo.x(w[0]);
  g.innerHTML=`<line class="hair" x1="${px}" x2="${px}" y1="${geo.T}" y2="${geo.H-geo.B}"/>`+(w[1]==null?'':`<circle class="dot1" r="5" cx="${px}" cy="${geo.y(w[1])}"/>`);
}
function pick(i){picked=i==null||!rows.length?null:Math.max(0,Math.min(rows.length-1,i));mark();read()}
function point(e){
  if(!geo)return;const box=$('chart').getBoundingClientRect(),px=e.clientX-box.left;let best=0,d=1e9;
  rows.forEach((r,i)=>{const q=Math.abs(geo.x(r[0])-px);if(q<d){d=q;best=i}});pick(best);
}
$('chart').addEventListener('pointermove',point);$('chart').addEventListener('pointerdown',point);
$('chart').addEventListener('pointerleave',e=>e.pointerType=='mouse'&&pick(null));$('chart').addEventListener('blur',()=>pick(null));
document.addEventListener('pointerdown',e=>$('chart').contains(e.target)||pick(null));
$('chart').addEventListener('keydown',e=>{
  const step={ArrowLeft:-1,ArrowRight:1,PageUp:-30,PageDown:30}[e.key],i=picked??rows.length;
  if(step)pick(i+step);else if(e.key=='Home')pick(0);else if(e.key=='End')pick(rows.length-1);else if(e.key=='Escape')pick(null);else return;
  e.preventDefault();
});
function render(){document.querySelector('.demo').classList.toggle('empty',!rows.length);numbers();verdict();words();draw();moves();read()}

/* Data */
function fail(text){$('error').textContent=text;$('error').hidden=!text;if(text)document.querySelector('.demo').classList.add('empty')}
let asked=0;
async function load(){
  const id=++asked;
  try{
    const r=await fetch(API+'windows?minutes='+minutes);if(!r.ok)throw 0;const d=await r.json();
    if(id!=asked)return;
    const start=picked!=null&&rows[picked][0];
    now=d;rows=d.rows;score=d.score;
    picked=start?rows.findIndex(w=>w[0]==start):null;if(picked<0)picked=null;
    fail(rows.length?'':d.state=='live'||d.state=='starting'?'Collecting the first prices. This takes a few seconds.':'There are no recent prices, because Binance cannot be reached.');render();
  }catch{if(id==asked){status('The server does not answer. Trying again',1);if(!rows.length)fail('The live prices could not be loaded.')}}
}
function add(d){
  const start=picked!=null&&rows[picked][0];
  for(const w of d.rows){const i=rows.findLastIndex(r=>r[0]<=w[0]);if(i>=0&&rows[i][0]==w[0])rows[i]=w;else rows.splice(i+1,0,w)}
  const from=rows.at(-1)[0]+SIZE-minutes*6e4;rows=rows.filter(w=>w[0]>=from);
  if(start){picked=rows.findIndex(w=>w[0]==start);if(picked<0)picked=null}
  score=d.score||score;fail('');render();
}
let es,again;
function connect(){
  clearTimeout(again);es?.close();
  if(!window.EventSource)return;
  es=new EventSource(API+'stream');
  es.onopen=load; // also after a reconnect, to fill the time that was missed
  es.addEventListener('now',e=>{now=JSON.parse(e.data);if(now.price!=null)$('last').textContent=usd(now.price);words();if(picked==null)read()});
  es.addEventListener('windows',e=>add(JSON.parse(e.data)));
  es.onerror=()=>{status('Connection lost. Trying again',1);if(es.readyState==2){load();again=setTimeout(connect,1e4)}};
}
document.querySelectorAll('#range button').forEach(b=>b.onclick=()=>{
  minutes=+b.dataset.m;document.querySelectorAll('#range button').forEach(o=>o.setAttribute('aria-pressed',o==b));picked=null;load();
});
new ResizeObserver(()=>{draw();moves()}).observe($('chart').parentNode);
load();
if(!thumb){
  connect();
  document.addEventListener('visibilitychange',()=>{if(document.hidden){clearTimeout(again);es?.close()}else connect()});
}
}
