{
const $=i=>document.getElementById(i),api='/api/genes/',sorry='The data is not available right now. Please try again in a moment.';
const get=async u=>{const r=await fetch(api+u);if(!r.ok)throw new Error(r.status);return r.json()};
const about={ESTROGEN_RESPONSE_EARLY:'Genes that react first to the hormone estrogen.',ALLOGRAFT_REJECTION:'Genes that are active when the immune system rejects a transplant.',DNA_REPAIR:'Genes that repair damaged DNA.',PI3K_AKT_MTOR_SIGNALING:'Genes that are switched on by a signal that tells cells to grow.',HEME_METABOLISM:'Genes for making and handling heme, the part of red blood cells that carries oxygen.'};
const keep='DNA E2F G2M IL2 STAT5 IL6 JAK STAT3 KRAS MTORC1 MYC V1 V2 P53 PI3K AKT TGF NFKB UV WNT'.split(' '),swap={MTOR:'mTOR',TNFA:'TNF alpha',DN:'down',SIGNALING:'signalling'};
const short=id=>id.replace('HALLMARK_','');
const name=id=>{const s=short(id).split('_').map(w=>swap[w]||(keep.includes(w)?w:w.toLowerCase())).join(' ');return s[0].toUpperCase()+s.slice(1)};
const p4=p=>p<.0001?'p below 0.0001':'p = '+p.toFixed(4),yes=p=>p<.05,comma=n=>n.toLocaleString('en-US');
let D,C,F,Z,G,id='HALLMARK_ESTROGEN_RESPONSE_EARLY',run=0,at=null;
const thumb=document.documentElement.classList.contains('thumb');

const draw=()=>{const svg=$('plot'),w=Math.max(260,svg.clientWidth),h=thumb?176:innerWidth<620?270:320,L=34,R=8,T=8,B=58,n=C.ranked_genes;
 svg.setAttribute('viewBox',`0 0 ${w} ${h}`);
 const x=r=>L+r/n*(w-L-R),v=e=>T+(.7-e)/1.4*(h-T-B);F={w,h,L,R,T,B,x,v,near:q=>Math.max(1,Math.min(n,Math.round((q-L)/(w-L-R)*n)))};
 const small=w<480;
 svg.innerHTML=[-.6,-.3,0,.3,.6].map(e=>`<line class="${e?'grid':'zero'}" x1="${L}" x2="${w-R}" y1="${v(e)}" y2="${v(e)}"/><text x="${L-7}" y="${v(e)+4}" text-anchor="end">${e?String(e).replace('-','−'):0}</text>`).join('')
 +C.ranks.map(r=>`<line class="tick" x1="${x(r).toFixed(1)}" x2="${x(r).toFixed(1)}" y1="${h-B+6}" y2="${h-B+24}"/>`).join('')
 +`<path class="l1" d="M${C.points.map(([r,e])=>x(r).toFixed(1)+' '+v(e).toFixed(1)).join('L')}"/>`
 +`<text x="${L}" y="${h-10}">${small?'Relapse group':'More active in the relapse group'}</text><text x="${w-R}" y="${h-10}" text-anchor="end">${small?'No relapse':'More active without relapse'}</text><g id="cursor"></g><rect width="${w}" height="${h}" fill="transparent"/>`;
 svg.setAttribute('aria-valuemin',1);svg.setAttribute('aria-valuemax',n);point(at)};

const height=r=>{const P=C.points;let i=P.findIndex(q=>q[0]>=r);if(P[i][0]==r)return P[i][1];const [a,b]=[P[i-1],P[i]];return a[1]+(b[1]-a[1])*(r-a[0])/(b[0]-a[0])};
const point=r=>{const top=r==null;if(top)r=C.peak.rank;const e=height(r);
 $('cursor').innerHTML=`<line class="cross" x1="${F.x(r)}" x2="${F.x(r)}" y1="${F.T}" y2="${F.h-F.B}"/><circle class="at" r="6" cx="${F.x(r)}" cy="${F.v(e)}"/>`;
 const num=e.toFixed(3).replace('-','−'),text=top?`Enrichment score ${num}, reached at gene ${comma(r)} of ${comma(C.ranked_genes)}.`:`Gene ${comma(r)} of ${comma(C.ranked_genes)}. The curve is at ${num}.`;
 $('read').textContent=text;$('plot').setAttribute('aria-valuenow',r);$('plot').setAttribute('aria-valuetext',text);$('plot').dataset.r=r};

const verdict=()=>{const s=D.sets.find(s=>s.id==id),r=D.report.find(s=>s.id==id),q=r||s,a=yes(q.gsea_p),b=yes(q.t2_p),w=v=>v?'Significant':'Not significant';
 $('what').textContent=(about[short(id)]?about[short(id)]+' ':'')+`${s.genes} genes.`;
 $('g').textContent=w(a);$('t').textContent=w(b);$('gp').textContent=p4(q.gsea_p);$('tp').textContent=p4(q.t2_p);
 const end=s.es<0?'the group without relapse':'the relapse group';
 $('say').textContent=a&&b?`Both tests see a difference. The genes gather on the side of ${end}.`:a?`The tests disagree. The genes gather on the side of ${end}, but T² does not find a clear difference.`:b?'The tests disagree. T² finds a difference, but the genes do not gather clearly at one end.':'Neither test finds a clear difference.';
 $('src').textContent=!r?'P-values from the project\'s saved run with 10,000 shuffles.':'P-values from the report. GSEA shuffles at random, so its p-value changes a little from run to run.'};

const load=async()=>{const me=++run;$('set').value=id;verdict();try{const c=await get('curve/'+id);if(me!=run)return;C=c;at=null;draw()}catch{if(me==run){$('read').textContent=sorry}}};

const size=()=>{const svg=$('size'),w=Math.max(240,svg.clientWidth),h=230,L=44,R=8,T=8,B=24,x=p=>L+p/250*(w-L-R),v=t=>h-B-t/3400*(h-T-B),line=k=>'M'+Z.genes.map((p,i)=>x(p).toFixed(1)+' '+v(Z[k][i]).toFixed(1)).join('L');
 svg.setAttribute('viewBox',`0 0 ${w} ${h}`);G={x,v,h,T,B};
 svg.innerHTML=[0,1000,2000,3000].map(t=>`<line class="grid" x1="${L}" x2="${w-R}" y1="${v(t)}" y2="${v(t)}"/><text x="${L-7}" y="${v(t)+4}" text-anchor="end">${comma(t)}</text>`).join('')+[0,50,100,150,200,250].map(p=>`<text x="${x(p)}" y="${h-4}" text-anchor="${p==250?'end':'middle'}">${p}</text>`).join('')
 +`<path class="avg" d="${line('average')}"/><path class="l1" d="${line('needed')}"/><g id="scursor"></g>`+D.report.map(r=>{const s=D.sets.find(s=>s.id==r.id);return `<circle class="real" r="5" cx="${x(s.genes)}" cy="${v(s.t2)}"><title>${name(s.id)}: ${Math.round(s.t2)}</title></circle>`}).join('');grow()};
const grow=()=>{const p=+$('genes').value,i=Z.genes.indexOf(p);$('o-genes').textContent=p;
 $('scursor').innerHTML=`<line class="cross" x1="${G.x(p)}" x2="${G.x(p)}" y1="${G.T}" y2="${G.h-G.B}"/>`;
 $('grow').textContent=`With ${p} genes, T² is about ${comma(Math.round(Z.average[i]))} on average even if the two groups are the same. It must pass ${comma(Math.round(Z.needed[i]))} to be significant.`};

const go=i=>{id=i;load();$('plot').closest('section').scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})};
$('set').onchange=e=>{id=e.target.value;load()};
for(const t of['pointermove','pointerdown'])$('plot').addEventListener(t,e=>{if(!C||!F)return;const b=$('plot').getBoundingClientRect();at=F.near((e.clientX-b.left)*F.w/b.width);point(at)});
$('plot').addEventListener('pointerleave',()=>{if(C&&F){at=null;point(null)}});
$('plot').onkeydown=e=>{if(!C)return;const n=C.ranked_genes,s={ArrowLeft:-100,ArrowDown:-100,ArrowRight:100,ArrowUp:100,PageDown:-1000,PageUp:1000}[e.key],to=e.key=='Home'?1:e.key=='End'?n:s?Math.max(1,Math.min(n,+$('plot').dataset.r+s)):null;if(to==null)return;e.preventDefault();at=to;point(to)};
$('genes').oninput=()=>{if(Z)grow()};
let wait;addEventListener('resize',()=>{clearTimeout(wait);wait=setTimeout(()=>{if(C)draw();if(Z)size()},120)});

get('sets').then(d=>{D=d;const five=d.report.map(r=>r.id),opt=i=>`<option value="${i}">${name(i)}</option>`;
 $('set').innerHTML=`<optgroup label="In the report">${five.map(opt).join('')}</optgroup><optgroup label="Other sets">${d.sets.filter(s=>!five.includes(s.id)).map(s=>opt(s.id)).join('')}</optgroup>`;
 $('table').innerHTML=`<table><thead><tr><th>Gene set</th><th>Genes</th><th>Score</th><th>GSEA p</th><th>T² p</th></tr></thead><tbody>${d.report.map(r=>`<tr><td>${name(r.id)}</td><td>${r.genes}</td><td>${r.es.toFixed(4).replace('-','−')}</td><td>${yes(r.gsea_p)?`<b>${r.gsea_p.toFixed(4)}</b>`:r.gsea_p.toFixed(4)}</td><td><b>${r.t2_p.toFixed(4)}</b></td></tr>`).join('')}</tbody></table><p class="foot" style="padding-top:10px">From table 2 of the report. Bold means significant.</p>`;
 const share=k=>Math.round(d.checks.find(c=>c.check==k).significant*100)+'%';$('rand').textContent=share('random_sets');
 const groups=[['Significant in both',1,1],['Only in GSEA',1,0],['Only in T²',0,1],['In neither',0,0]];
 $('all').innerHTML=groups.map(([t,a,b])=>{const m=d.sets.filter(s=>yes(s.gsea_p)==!!a&&yes(s.t2_p)==!!b);return `<details><summary>${t}<span>${m.length}</span></summary><div class="names">${m.map(s=>`<button type="button" data-id="${s.id}">${name(s.id)}</button>`).join('')}</div></details>`}).join('');
 $('all').onclick=e=>{const b=e.target.closest('[data-id]');if(b)go(b.dataset.id)};load();
}).catch(()=>{$('say').textContent=sorry});
get('size').then(async z=>{while(!D)await new Promise(r=>setTimeout(r,50));Z=z;size()}).catch(()=>{$('grow').textContent=sorry});
}
