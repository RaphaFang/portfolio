{
const $=i=>document.getElementById(i),names={height:'Height',abdomen:'Waist',age:'Age',wrist:'Wrist',hip:'Hip',knee:'Knee'},unit=c=>c=='age'?'years':'cm';
const lim={height:[145,205,1],abdomen:[55,150,.5],age:[18,85,1],wrist:[13,23,.1],hip:[75,140,.5],knee:[28,55,.5]};
let model,sex='M',mine={},run=0;
const draw=()=>{const f=model[sex];$('fields').innerHTML=f.cols.map((c,i)=>{const [a,b,s]=lim[c],v=mine[c]??Math.round(f.median[i]/s)*s;return `<div class="field"><label for="${c}">${names[c]}<output id="o-${c}"></output></label><input type="range" id="${c}" min="${a}" max="${b}" step="${s}" value="${v}"></div>`}).join('');fillSliders();ask()};
const values=()=>Object.fromEntries(model[sex].cols.map(c=>[c,+$(c).value]));
const ask=async()=>{const v=values(),me=++run;for(const c in v){$('o-'+c).textContent=`${v[c]} ${unit(c)}`;$(c).setAttribute('aria-valuetext',`${v[c]} ${unit(c)}`)}
 try{const r=await fetch('/api/bodyfat/predict',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({sex,...v})});if(!r.ok)throw 0;const d=await r.json();if(me!=run)return;
 const lo=Math.max(0,d.estimate-d.margin),hi=d.estimate+d.margin,x=n=>Math.max(0,Math.min(100,n/60*100));
 $('est').textContent=d.estimate.toFixed(1)+'%';$('dot').style.left=x(d.estimate)+'%';$('span').style.left=x(lo)+'%';$('span').style.width=x(hi)-x(lo)+'%';
 $('say').textContent=`For 95 in 100 people with these measurements, the true value should be between ${lo.toFixed(0)}% and ${hi.toFixed(0)}%.`;
 $('warn').hidden=!d.outside.length&&d.estimate>=2;$('warn').textContent=d.outside.length?`${d.outside.map(c=>names[c]).join(' and ')} ${d.outside.length>1?'are':'is'} outside the data I had, so do not trust this result.`:'This result is too low to be realistic. The formula breaks down for very slim people.';
 $('sum').innerHTML=`<table><thead><tr><th></th><th>Your number</th><th>Weight</th><th>Adds</th></tr></thead><tbody><tr><td>Starting value</td><td></td><td></td><td>${d.constant.toFixed(1)}</td></tr>${d.parts.map(p=>`<tr><td>${names[p.name]}</td><td>${p.value} ${unit(p.name)}</td><td>${p.coef.toFixed(3)}</td><td>${(p.coef*p.value).toFixed(1)}</td></tr>`).join('')}<tr><td><b>Body fat</b></td><td></td><td></td><td><b>${d.estimate.toFixed(1)}%</b></td></tr></tbody></table>`}
 catch{if(me==run){$('est').textContent='–';$('say').textContent='The calculation is not available right now. Please try again in a moment.'}}};
$('form').addEventListener('input',e=>{mine[e.target.id]=+e.target.value;ask()});$('form').onsubmit=e=>e.preventDefault();
document.querySelectorAll('[data-sex]').forEach(b=>b.onclick=()=>{sex=b.dataset.sex;mine={};document.querySelectorAll('[data-sex]').forEach(x=>x.setAttribute('aria-pressed',x==b));draw()});
fetch('/api/bodyfat/model').then(r=>r.json()).then(m=>{model=m;for(const s of 'MF'){const [c,...w]=m[s].coef;$('f-'+s).innerHTML=`<b>Body fat</b> = ${c.toFixed(2).replace('-','−')} ${w.map((b,i)=>`${b<0?'−':'+'} ${Math.abs(b).toFixed(3)} × ${names[m[s].cols[i]].toLowerCase()}`).join(' ')}`}$('stats').innerHTML=[['M','men'],['F','women']].map(([s,n])=>`<div><b>${Math.round(m[s].r2*100)}%</b><span>of the variation explained for ${n}</span></div><div><b>±${m[s].rse.toFixed(1)}</b><span>points, typical error for ${n}</span></div>`).join('');draw()}).catch(()=>$('say').textContent='The calculation is not available right now. Please try again in a moment.');
}
