/* Fills in the header and bottom bar of a project page from projects.js.
   A page needs: <body data-project="id">, <header id="head">, and one <section class="demo">. */
{
const P=projects.find(p=>p.id==document.body.dataset.project),open=projects.filter(p=>p.status!='soon'),next=open[(open.indexOf(P)+1)%open.length];
document.title=P.name+' · Si-Yu Fang';
const ic={back:'<path d="M4 11l8-7 8 7v8a1 1 0 0 1-1 1h-4v-6H9v6H5a1 1 0 0 1-1-1z"/>',pdf:'<path d="M7 3h7l5 5v12a1 1 0 0 1-1 1H7a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1zM14 3v5h5M9 13h6M9 17h4"/>',code:'<path d="M8 7l-5 5 5 5M16 7l5 5-5 5"/>',next:'<path d="M5 12h14M13 6l6 6-6 6"/>'};
const H=document.getElementById('head');H.className='hero';
H.innerHTML=`${P.status=='new'?'<p class="eyebrow">New</p>':''}<div class="title"><h1>${P.name}</h1><div class="meta"><span class="num">${P.date}</span>${P.report?`<a class="btn pdf" href="report.pdf" target="_blank" rel="noopener" aria-label="Open the report as a PDF"><svg class="i">${ic.pdf}</svg>PDF</a>`:''}</div></div><p class="soft">${P.line}</p><p class="foot">${P.role.replace(/\.$/,'')}. ${P.tech.join(', ')}</p>${P.course?`<p class="foot">From the ${/ and Data/.test(P.course)?'courses':'course'} ${P.course}, University of Southern Denmark</p>`:''}`;
const link=(href,icon,text,out)=>`<a href="${href}"${out?' target="_blank" rel="noopener"':''}><svg class="i">${ic[icon]}</svg>${text}</a>`;
document.body.insertAdjacentHTML('beforeend',`<div class="dock"><nav class="tabs glass" aria-label="Project">${link('/#projects','back','Home')}${P.report?link('report.pdf','pdf','Report',1):''}${P.repo?link('https://github.com/si-yu-fang/'+P.repo,'code','Code',1):''}${link('/projects/'+next.id+'/','next','Next')}</nav></div>`);
const bar=document.querySelector('.tabs'),fit=()=>Glass.bend(bar,10);fit();addEventListener('resize',fit);
/* Keep the filled part of every slider in step with its value */
const fill=e=>e.style.setProperty('--p',100*(e.value-e.min)/(e.max-e.min)+'%');
window.fillSliders=()=>document.querySelectorAll('input[type=range]').forEach(fill);
document.addEventListener('input',e=>e.target.type=='range'&&fill(e.target));fillSliders();
}
