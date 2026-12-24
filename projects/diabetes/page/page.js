{
const $=i=>document.getElementById(i),pct=(n,d=0)=>(n*100).toFixed(d)+'%';
const main={HighBP:['High blood pressure',1],HighChol:['High cholesterol',0],HeartDiseaseorAttack:['Heart disease or heart attack',0],Stroke:['Had a stroke',0],DiffWalk:['Hard to walk or climb stairs',0],Gender:['Male',1]};
const more={CholCheck:['Cholesterol checked in the last 5 years',1],Smoker:['Smoked at least 100 cigarettes in total',0],PhysActivity:['Exercised in the last 30 days',1],Fruits:['Fruit every day',1],Veggies:['Vegetables every day',1],HvyAlcoholConsump:['Heavy drinking',0],AnyHealthcare:['Has health insurance',1],NoDocbcCost:['Skipped a doctor because of cost',0]};
const label={...Object.fromEntries(Object.entries({...main,...more}).map(([k,v])=>[k,v[0]])),BMI:'Body mass index',Age:'Age',GenHlth:'General health',MentHlth:'Mental health days',PhysHlth:'Physical health days',Education:'Education',Income:'Income',Gender:'Sex'};
const sw=o=>Object.entries(o).map(([k,[t,on]])=>`<label class="switch">${t}<input type="checkbox" role="switch" id="${k}"${on?' checked':''}></label>`).join('');
$('main-switches').innerHTML=sw(main);$('more-switches').innerHTML=sw(more);
$('Age').innerHTML=['18 to 24',...Array.from({length:11},(_,i)=>`${25+i*5} to ${29+i*5}`),'80 or older'].map((t,i)=>`<option value="${i+1}"${i==7?' selected':''}>${t}</option>`).join('');
/* A split in words. Answers are whole numbers, so above 2.5 means 3 or more. */
const money=['','$10,000','$15,000','$20,000','$25,000','$35,000','$50,000','$75,000'];
const asked=({name:n,split,above})=>{const k=Math.floor(split),opt=i=>$(n).options[i-1].text;
 const say=n in main||n in more?(n=='Gender'?(above?'male':'female'):above?'yes':'no'):n=='Age'?(above?`${20+5*k} or older`:`up to ${19+5*k}`):n=='GenHlth'?`${opt(above?k+1:k).toLowerCase()} or ${above?'worse':'better'}`:
  n=='Education'?`${opt(above?k+1:k).toLowerCase()} or ${above?'more':'less'}`:n=='Income'?`${above?'at least':'under'} ${money[k]}`:`${above?k+1:k} or ${above?'more':'less'}`;
 return `<li>${label[n]}: ${say}</li>`};
const signed=(v,d=2)=>(v<0?'−':'+')+Math.abs(v).toFixed(d);
let steps;
const calc=()=>{if(!steps)return;const {start,adds:a,sum,tree}=steps,at=+$('tree').value,p=1/(1+Math.exp(-sum));
 $('sum').innerHTML=`s = ${start.toFixed(2)} ${a.slice(0,3).map(v=>signed(v,4).replace(/^./,'$& ')).join(' ')} + … ${signed(a[199],4).replace(/^./,'$& ')} = <b>${sum.toFixed(3).replace('-','−')}</b><br>score = 1 / (1 + e<sup>${signed(-sum,3).replace('+','')}</sup>) = <b>${pct(p,1)}</b><br>answer = <b>${p>=.5?'Yes':'No'}</b>, because ${pct(p,1)} is ${p>=.5?'50% or more':'less than 50%'}`;
 $('o-tree').textContent=`Tree ${at} of 200`;$('asks').innerHTML=tree.map(asked).join('')+`<li>Adds <b>${signed(a[at-1],4)}</b> to s</li>`;
 let s=start;const run=[s,...a.map(v=>s+=v)].map(v=>1/(1+Math.exp(-v))),svg=$('path'),W=Math.max(260,svg.clientWidth),H=180,X=i=>44+(W-54)*i/200,Y=v=>8+(H-34)*(1-v);
 svg.setAttribute('viewBox',`0 0 ${W} ${H}`);svg.innerHTML=[0,.5,1].map(v=>`<line class="grid" x1="44" x2="${W-10}" y1="${Y(v)}" y2="${Y(v)}"/><text x="36" y="${Y(v)+4}" text-anchor="end">${v*100}%</text>`).join('')+[0,50,100,150,200].filter(i=>i!=150||W>400).map(i=>`<text x="${X(i)}" y="${H-4}" text-anchor="${i==200?'end':'middle'}">${i?i+(i==200?' trees':''):'Start'}</text>`).join('')+`<path class="l1" d="M${run.map((v,i)=>X(i).toFixed(1)+' '+Y(v).toFixed(1)).join('L')}"/><circle class="f2" r="6" stroke="var(--card)" stroke-width="2" cx="${X(at)}" cy="${Y(run[at])}"/>`};
let run=0;
const ask=async()=>{const me=++run,h=+$('height').value,w=+$('weight').value,bmi=w/(h/100)**2;$('o-height').textContent=h+' cm';$('o-weight').textContent=`${w} kg, BMI ${bmi.toFixed(1)}`;for(const k of ['MentHlth','PhysHlth'])$('o-'+k).textContent=$(k).value;
 const b={BMI:Math.max(12,Math.min(98,Math.round(bmi)))};for(const k in {...main,...more})b[k]=+$(k).checked;for(const k of ['Age','GenHlth','MentHlth','PhysHlth','Education','Income'])b[k]=+$(k).value;
 try{const r=await fetch('/api/diabetes/predict?tree='+$('tree').value,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)});if(!r.ok)throw 0;const d=await r.json();if(me!=run)return;steps=d.steps;calc();
 $('answer').textContent=d.answer?'Yes':'No';$('score').textContent=`Score ${pct(d.probability,1)}. Yes starts at 50%.`;$('fill').style.width=pct(d.probability);
 $('say').textContent=`In the test group, ${d.band.yes} of ${d.band.people} people with a similar score really had diabetes.`;
 $('moves').innerHTML=d.moves.map(m=>`<li><span>${label[m.name]}</span><span class="num">${m.effect>0?'+':'−'}${Math.abs(m.effect*100).toFixed(0)} points</span></li>`).join('')||'<li class="soft">These answers are all typical for someone without diabetes.</li>'}
 catch{if(me==run){$('answer').textContent='–';$('score').textContent='';$('say').textContent='The model is not available right now. Please try again in a moment.'}}};
$('form').addEventListener('input',ask);$('tree').oninput=ask;new ResizeObserver(calc).observe($('path').parentNode);$('form').onsubmit=e=>e.preventDefault();ask();
fetch('/api/diabetes/about').then(r=>r.json()).then(({facts:f,bands,cv})=>{
 $('stats').innerHTML=[[f.accuracy,'of all answers were right'],[f.found,'of people with diabetes were found'],[f.cleared,'of people without it were cleared']].map(([n,t])=>`<div><b>${pct(n,1)}</b><span>${t}</span></div>`).join('');
 $('cv').innerHTML=cv.map(m=>`<li><span>${m.model}</span><span class="num">${m.accuracy.toFixed(2)}%</span><span class="bar"><i style="width:${(m.accuracy-70)/7*100}%"></i></span></li>`).join('');
 const X=v=>54+v*566,Y=v=>310-v*290;$('calib').innerHTML=[0,.25,.5,.75,1].map(v=>`<line class="grid" x1="54" x2="620" y1="${Y(v)}" y2="${Y(v)}"/><text x="44" y="${Y(v)+4}" text-anchor="end">${v*100}%</text><text x="${X(v)}" y="330" text-anchor="middle">${v*100}%</text>`).join('')+`<line class="grid" style="stroke:var(--soft)" x1="${X(0)}" y1="${Y(0)}" x2="${X(1)}" y2="${Y(1)}"/>`+bands.map(b=>`<circle class="f1" r="${4+Math.sqrt(b.people)/5}" cx="${X(b.mean_p)}" cy="${Y(b.yes/b.people)}" stroke="var(--card)" stroke-width="2"><title>Score about ${pct(b.mean_p)}: ${b.yes} of ${b.people} people (${pct(b.yes/b.people)}) had diabetes</title></circle>`).join('')+`<text x="337" y="354" text-anchor="middle">Score from the model</text><text x="4" y="-8">Really had diabetes</text>`}).catch(()=>{});
}
