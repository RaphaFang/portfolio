{
const $=i=>document.getElementById(i),pct=(n,d=0)=>(n*100).toFixed(d)+'%';
const main={HighBP:['High blood pressure',1],HighChol:['High cholesterol',0],HeartDiseaseorAttack:['Heart disease or heart attack',0],Stroke:['Had a stroke',0],DiffWalk:['Hard to walk or climb stairs',0],Gender:['Male',1]};
const more={CholCheck:['Cholesterol checked in the last 5 years',1],Smoker:['Smoked at least 100 cigarettes in total',0],PhysActivity:['Exercised in the last 30 days',1],Fruits:['Fruit every day',1],Veggies:['Vegetables every day',1],HvyAlcoholConsump:['Heavy drinking',0],AnyHealthcare:['Has health insurance',1],NoDocbcCost:['Skipped a doctor because of cost',0]};
const label={...Object.fromEntries(Object.entries({...main,...more}).map(([k,v])=>[k,v[0]])),BMI:'Body mass index',Age:'Age',GenHlth:'General health',MentHlth:'Mental health days',PhysHlth:'Physical health days',Education:'Education',Income:'Income',Gender:'Sex'};
const sw=o=>Object.entries(o).map(([k,[t,on]])=>`<label class="switch">${t}<input type="checkbox" role="switch" id="${k}"${on?' checked':''}></label>`).join('');
$('main-switches').innerHTML=sw(main);$('more-switches').innerHTML=sw(more);
$('Age').innerHTML=['18 to 24',...Array.from({length:11},(_,i)=>`${25+i*5} to ${29+i*5}`),'80 or older'].map((t,i)=>`<option value="${i+1}"${i==7?' selected':''}>${t}</option>`).join('');
let run=0;
const ask=async()=>{const me=++run,h=+$('height').value,w=+$('weight').value,bmi=w/(h/100)**2;$('o-height').textContent=h+' cm';$('o-weight').textContent=`${w} kg, BMI ${bmi.toFixed(1)}`;for(const k of ['MentHlth','PhysHlth'])$('o-'+k).textContent=$(k).value;
 const b={BMI:Math.max(12,Math.min(98,Math.round(bmi)))};for(const k in {...main,...more})b[k]=+$(k).checked;for(const k of ['Age','GenHlth','MentHlth','PhysHlth','Education','Income'])b[k]=+$(k).value;
 try{const r=await fetch('/api/diabetes/predict',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)});if(!r.ok)throw 0;const d=await r.json();if(me!=run)return;
 $('score').textContent=pct(d.probability);$('fill').style.width=pct(d.probability);
 $('say').textContent=`The model says ${d.answer?'yes':'no'}. In the test group, ${d.band.yes} of ${d.band.people} people with a similar score really had diabetes.`;
 $('moves').innerHTML=d.moves.map(m=>`<li><span>${label[m.name]}</span><span class="num">${m.effect>0?'+':'−'}${Math.abs(m.effect*100).toFixed(0)} points</span></li>`).join('')||'<li class="soft">These answers are all typical for someone without diabetes.</li>'}
 catch{if(me==run){$('score').textContent='–';$('say').textContent='The model is not available right now. Please try again in a moment.'}}};
$('form').addEventListener('input',ask);$('form').onsubmit=e=>e.preventDefault();ask();
fetch('/api/diabetes/about').then(r=>r.json()).then(({facts:f,bands,cv})=>{
 $('stats').innerHTML=[[f.accuracy,'of all answers were right'],[f.found,'of people with diabetes were found'],[f.cleared,'of people without it were cleared']].map(([n,t])=>`<div><b>${pct(n,1)}</b><span>${t}</span></div>`).join('');
 $('cv').innerHTML=cv.map(m=>`<li><span>${m.model}</span><span class="num">${m.accuracy.toFixed(2)}%</span><span class="bar"><i style="width:${(m.accuracy-70)/7*100}%"></i></span></li>`).join('');
 const X=v=>54+v*566,Y=v=>310-v*290;$('calib').innerHTML=[0,.25,.5,.75,1].map(v=>`<line class="grid" x1="54" x2="620" y1="${Y(v)}" y2="${Y(v)}"/><text x="44" y="${Y(v)+4}" text-anchor="end">${v*100}%</text><text x="${X(v)}" y="330" text-anchor="middle">${v*100}%</text>`).join('')+`<line class="grid" style="stroke:var(--soft)" x1="${X(0)}" y1="${Y(0)}" x2="${X(1)}" y2="${Y(1)}"/>`+bands.map(b=>`<circle class="f1" r="${4+Math.sqrt(b.people)/5}" cx="${X(b.mean_p)}" cy="${Y(b.yes/b.people)}" stroke="var(--card)" stroke-width="2"><title>Score about ${pct(b.mean_p)}: ${b.yes} of ${b.people} people (${pct(b.yes/b.people)}) had diabetes</title></circle>`).join('')+`<text x="337" y="354" text-anchor="middle">Score from the model</text><text x="4" y="-8">Really had diabetes</text>`}).catch(()=>{});
}
