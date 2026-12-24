{
const $=id=>document.getElementById(id),LOCAL=['full','full_think','rag','rag_think'];
const NAME={full:'Full text',full_think:'Full text, thinking',rag:'Passages',rag_think:'Passages, thinking',claude:'Claude Opus 5.5'};
const state={sample:'ordinary',method:'rag',thinking:'',browse:'long'};
const pct=x=>(100*x).toFixed(1)+'%',hrs=m=>(m/60).toFixed(1),count=n=>n.toLocaleString('en-GB');
/* One line of a bar chart. `parts` are shares of the full width. */
const row=(run,parts,value,on)=>`<div class="row${on?' on':''}${run=='claude'?' cl':''}"><span>${NAME[run]}</span><span class="bar" aria-hidden="true">${parts.map(p=>`<i style="width:${100*p}%"></i>`).join('')}</span><span>${value}</span></div>`;
/* Keep the bars in place between updates so they can move */
const put=(box,html)=>{const old=[...box.querySelectorAll('i')].map(i=>i.style.width);box.innerHTML=html;const now=[...box.querySelectorAll('i')];
 if(old.length==now.length)now.forEach((i,k)=>{const to=i.style.width;if(to!=old[k]){i.style.width=old[k];i.offsetWidth;i.style.width=to}})};

const start=D=>{
 const score=(sample,run)=>D.scores.find(s=>s.sample==sample&&s.run==run);
 const right=s=>s.number_right+s.text_right,total=s=>s.number_n+s.text_n;

 const demo=()=>{
  const run=state.method+(state.thinking?'_think':''),s=score(state.sample,run),n=state.sample=='long'?10:100;
  $('acc').textContent=pct(right(s)/total(s));$('time').textContent=hrs(s.minutes)+' h';
  $('timeName').textContent=`Reading time for ${n} reports`;
  put($('accRows'),[...LOCAL,'claude'].map(r=>{const x=score(state.sample,r),v=right(x)/total(x);return row(r,[v],pct(v),r==run)}).join(''));
  const max=Math.max(...LOCAL.map(r=>{const x=score(state.sample,r);return x.minutes+(x.search_minutes||0)}));
  put($('timeRows'),LOCAL.map(r=>{const x=score(state.sample,r);return row(r,[x.minutes/max,(x.search_minutes||0)/max],hrs(x.minutes)+(x.search_minutes?` + ${hrs(x.search_minutes)}`:'')+' h',r==run)}).join(''));
  $('say').textContent=`${count(right(s))} of ${count(total(s))} answers correct. `+(s.search_minutes?`Finding the passages took ${Math.round(s.search_minutes)} more minutes (lighter bar).`:'The model read the full text.');
 };

 for(const sample of ['ordinary','long'])$('fair-'+sample).innerHTML=[...LOCAL,'claude'].map(r=>{const s=score(sample,r),v=s.number_right/s.number_n;return row(r,[v],pct(v),r!='claude')}).join('');

 const browse=()=>{
  for(const kind of ['number','text']){
   $('q-'+kind).innerHTML=D.questions.filter(q=>q.kind==kind).map(q=>{
    const R=q.results[state.browse],v=LOCAL.map(r=>R[r].right/R[r].n),lo=Math.min(...v),hi=Math.max(...v),a=Math.round(100*lo),b=Math.round(100*hi);
    const c=R.claude,n=R.full.n,x=R.full.xbrl;
    const key=kind=='number'?`${n} reports have a filed figure to compare with.`:x==n?'Every reference comes from the filed text.':x?`${x} references come from the filed text, ${n-x} from Claude.`:'Every reference comes from Claude, so Claude has no score.';
    return {lo,hi,html:`<details><summary><span>${q.name}</span><span class="span" aria-hidden="true"><i style="left:min(${100*lo}%,100% - 8px);width:${100*(hi-lo)}%"></i></span><span>${a==b?a:a+' to '+b}%</span></summary><div class="more"><p class="foot">${q.about} ${key}</p><div class="rows">${LOCAL.map((r,i)=>row(r,[v[i]],`${R[r].right} of ${R[r].n}`,1)).join('')}${c.n?row('claude',[c.right/c.n],`${c.right} of ${c.n}`):''}</div></div></details>`}
   }).sort((p,q)=>p.lo-q.lo||p.hi-q.hi).map(q=>q.html).join('');
  }
 };

 document.querySelectorAll('[data-set]').forEach(seg=>seg.addEventListener('click',e=>{
  const b=e.target.closest('button');if(!b)return;state[seg.dataset.set]=b.value;
  seg.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',x==b));
  seg.dataset.set=='browse'?browse():demo();
 }));
 demo();browse();
};

fetch('/api/reports/results').then(r=>{if(!r.ok)throw r.status;return r.json()}).then(start).catch(()=>{
 $('demo').hidden=true;$('say').textContent='The stored results could not be loaded. Please try again later. The figures are also in the report.';
 for(const id of ['fair-ordinary','fair-long','q-number','q-text'])$(id).innerHTML='<p class="foot">The results could not be loaded.</p>';
});
}
