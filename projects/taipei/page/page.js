/* Taipei Day Trip. The part after # in the address picks the view, so the back button works. */
{
const API='/api/taipei/',$=id=>document.getElementById(id),view=$('view'),thumb=document.documentElement.classList.contains('thumb');
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const ntd=n=>'NT$'+Number(n).toLocaleString('en');
const day=s=>new Date(s+'T00:00:00Z').toLocaleDateString('en-GB',{weekday:'short',day:'numeric',month:'long',year:'numeric',timeZone:'UTC'});
const slot=s=>s=='morning'?'Morning':'Afternoon';
const find={keyword:'',station:'',category:''};
let turn=0,first=true,stations,categories;

const api=async(path,method='GET',body)=>{
  let r;
  try{r=await fetch(API+path,{method,...(body&&{headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})})}
  catch{throw Error('No connection to the server. Try again in a moment.')}
  const data=await r.json().catch(()=>({}));
  if(!r.ok)throw Error(typeof data.detail=='string'?data.detail:r.status==422?'Check the date and the time.':'Something went wrong. Try again in a moment.');
  return data;
};
const say=t=>{$('say').textContent=t};
const count=cart=>{const n=cart.items.length;$('count').textContent=n?` (${n})`:''};

/* Photos are linked from Wikimedia Commons, so each one carries its credit and may fail to load */
const photo=(src,alt,lazy=true)=>`<img class="photo" src="${esc(src)}" alt="${esc(alt)}" width="960" height="720" decoding="async"${lazy?' loading="lazy"':''}>`;
const credit=a=>`<p class="credit">${a.photo_note?esc(a.photo_note)+' ':''}Photo: <a href="${esc(a.photo_page)}" target="_blank" rel="noopener"${/[\u3400-\u9fff]/.test(a.photo_author)?' lang="zh-Hant"':''}>${esc(a.photo_author)}</a>, ${a.photo_licence_url?`<a href="${esc(a.photo_licence_url)}" target="_blank" rel="noopener">${esc(a.photo_licence)}</a>`:esc(a.photo_licence)}</p>`;
document.addEventListener('error',e=>{
  if(!e.target.matches?.('img.photo'))return;
  const s=document.createElement('span');s.className='photo';s.textContent='Photo not available';e.target.replaceWith(s);
},true);

const card=a=>`<li class="sight"><a href="#/sight/${a.id}">${photo(a.photo_small,a.photo_alt)}<span><b>${esc(a.name)}</b><span class="foot">${esc(a.station?a.station+' Station':'No metro station')}</span></span></a>${credit(a)}</li>`;

/* Sights */
let listTurn=0;
async function results(page=0){
  const my=++listTurn,grid=$('grid'),more=$('more');
  try{
    const r=await api('attractions?'+new URLSearchParams({...find,page}));
    if(my!=listTurn||!grid.isConnected)return;
    const n=page?grid.children.length:0;
    if(!page)grid.innerHTML='';
    grid.insertAdjacentHTML('beforeend',r.data.map(card).join(''));
    if(page)grid.children[n]?.querySelector('a').focus({preventScroll:true});
    $('found').textContent=r.total?`${r.total} ${r.total==1?'sight':'sights'}`:'No sight matches. Try another word, or choose All stations.';
    more.hidden=r.nextPage==null;more.onclick=()=>results(r.nextPage);
  }catch(e){if(my==listTurn&&grid.isConnected)$('found').textContent=e.message}
}
async function list(my){
  [stations,categories]=[stations,categories].every(Boolean)?[stations,categories]:(await Promise.all([api('stations'),api('categories')])).map(x=>x.data);
  if(my!=turn)return;
  view.innerHTML=`<div class="find"><input type="search" id="q" maxlength="60" placeholder="Search sights or stations" aria-label="Search sights or stations" value="${esc(find.keyword)}"><select id="cat" aria-label="Category"><option value="">All categories</option>${categories.map(c=>`<option${c.name==find.category?' selected':''}>${esc(c.name)}</option>`).join('')}</select></div>
<div class="chips" role="group" aria-label="Metro station">${[{name:''},...stations].map(s=>`<button type="button" class="chip" data-s="${esc(s.name)}" aria-pressed="${s.name==find.station}">${esc(s.name||'All stations')}${s.sights?` <small>${s.sights}</small>`:''}</button>`).join('')}</div>
<p class="foot no-thumb" id="found" role="status" style="padding-inline:4px"></p><ul class="sights" id="grid"></ul><button type="button" class="btn quiet no-thumb" id="more" style="justify-self:center;background:var(--card)" hidden>Show more</button>`;
  let wait;
  $('q').oninput=e=>{find.keyword=e.target.value;clearTimeout(wait);wait=setTimeout(results,200)};
  $('cat').onchange=e=>{find.category=e.target.value;results()};
  const chips=view.querySelector('.chips');
  chips.onclick=e=>{const b=e.target.closest('.chip');if(!b)return;find.station=b.dataset.s;chips.querySelectorAll('.chip').forEach(c=>c.setAttribute('aria-pressed',c==b));results()};
  if(find.station)chips.scrollLeft=chips.querySelector('[aria-pressed=true]').offsetLeft-chips.offsetLeft-16;
  await results();
}

/* One sight */
async function sight(my,id){
  const {data:a,booking:b}=await api('attractions/'+id);
  if(my!=turn)return;
  let time='morning';
  view.innerHTML=`<a class="back" href="#/"><span aria-hidden="true">‹</span> All sights</a>
<h3 class="title" tabindex="-1" style="padding-inline:4px">${esc(a.name)}</h3>
<div class="cols wide one"><div class="stack">${photo(a.photo,a.photo_alt,false)}${credit(a)}</div>
<form class="panel" id="book"><label class="field"><span>Date</span><input type="date" id="date" required min="${b.firstDate}" max="${b.lastDate}" value="${b.firstDate}"></label>
<div class="seg" role="group" aria-label="Time of day"><button type="button" data-t="morning" aria-pressed="true">Morning</button><button type="button" data-t="afternoon" aria-pressed="false">Afternoon</button></div>
<div class="sum"><span class="soft">Guided tour</span><b id="price">${ntd(b.prices.morning)}</b></div><button class="btn">Add to cart</button><p class="foot" id="added" role="status">Demo only. Nothing is charged or booked.</p></form>
<div class="stack text">${a.description.split('\n\n').map(p=>`<p>${esc(p)}</p>`).join('')}</div>
<dl class="facts"><div><dt>Type</dt><dd>${esc(a.category)}</dd></div><div><dt>Metro</dt><dd>${esc(a.station?a.station+' Station':'No station in the data')}</dd></div><div><dt>Address</dt><dd>${esc(a.address)}</dd></div><div><dt>Directions</dt><dd>${esc(a.directions)}</dd></div></dl></div>`;
  const form=$('book');
  form.querySelector('.seg').onclick=e=>{const t=e.target.closest('button');if(!t)return;time=t.dataset.t;form.querySelectorAll('.seg button').forEach(x=>x.setAttribute('aria-pressed',x==t));$('price').textContent=ntd(b.prices[time])};
  form.onsubmit=async e=>{
    e.preventDefault();const go=form.querySelector('.btn'),out=$('added');go.disabled=true;
    try{count(await api('cart','POST',{attraction_id:a.id,date:$('date').value,time}));out.innerHTML=`Added for ${esc(day($('date').value))}. <a href="#/cart">Go to cart</a>`}
    catch(x){out.textContent=x.message}
    go.disabled=false;
  };
}

/* Cart */
const none=(title,text)=>`<div class="panel"><h3 class="title" tabindex="-1">${title}</h3><p class="soft">${text}</p><a class="btn" href="#/" style="justify-self:start">Browse sights</a></div>`;
async function cart(my,data){
  data??=await api('cart');
  if(my!=turn)return;
  count(data);
  if(!data.items.length){view.innerHTML=none('Your cart is empty','Pick a sight, a date and a time of day.');return}
  view.innerHTML=`<h3 class="title" tabindex="-1" style="padding-inline:4px">Your cart</h3><div class="cols wide"><ul class="group">${data.items.map(x=>`<li class="trip">${photo(x.attraction.photo_small,'')}<div><h4 style="margin:0"><a href="#/sight/${x.attraction.id}">${esc(x.attraction.name)}</a></h4><p class="foot">${esc(day(x.date))}, ${slot(x.time).toLowerCase()}</p></div><div class="row"><span class="num">${ntd(x.price)}</span><button type="button" class="remove" data-id="${x.id}" aria-label="Remove ${esc(x.attraction.name)}">Remove</button></div>${credit(x.attraction)}</li>`).join('')}</ul>
<div class="panel"><div class="sum"><span class="soft">Total for ${data.items.length} ${data.items.length==1?'trip':'trips'}</span><b>${ntd(data.total)}</b></div><button type="button" class="btn" id="order">Place demo order</button><p class="foot">Nothing is charged and nothing is booked. You do not enter a name, an email or a card.</p></div></div>`;
  view.querySelector('.group').onclick=async e=>{
    const b=e.target.closest('.remove');if(!b)return;b.disabled=true;say('');
    try{const left=await api('cart/'+b.dataset.id,'DELETE');await cart(my,left);if(my==turn){view.querySelector('.title').focus({preventScroll:true});say('Trip removed.')}}catch(x){b.disabled=false;say(x.message)}
  };
  $('order').onclick=async e=>{
    e.target.disabled=true;say('');
    try{const o=await api('orders','POST');count({items:[]});location.hash='#/order/'+o.number}catch(x){e.target.disabled=false;say(x.message)}
  };
}

/* Orders */
const lines=o=>o.items.map(x=>`<li class="sum"><span><a href="#/sight/${x.attractionId}">${esc(x.name)}</a><br><span class="foot">${esc(day(x.date))}, ${slot(x.time).toLowerCase()}</span></span><span class="num">${ntd(x.price)}</span></li>`).join('')+`<li class="sum"><span class="soft">Total</span><b>${ntd(o.total)}</b></li>`;
const placed=o=>new Date(o.placed).toLocaleString('en-GB',{day:'numeric',month:'long',year:'numeric',hour:'2-digit',minute:'2-digit'});
async function order(my,number){
  const o=await api('orders/'+encodeURIComponent(number));
  if(my!=turn)return;
  view.innerHTML=`<div class="stack" style="padding-inline:4px"><h3 class="title" tabindex="-1">Demo order placed</h3><p class="soft">Order ${esc(o.number)}, ${esc(placed(o))}. Nothing was charged and nothing was booked.</p></div><ul class="group">${lines(o)}</ul><div class="links" style="padding-inline:4px"><a href="#/orders">All orders</a><a href="#/">Browse more sights</a></div>`;
}
async function orders(my){
  const {data}=await api('orders');
  if(my!=turn)return;
  view.innerHTML=data.length?`<h3 class="title" tabindex="-1" style="padding-inline:4px">Your demo orders</h3>${data.map(o=>`<div class="stack"><p class="foot" style="padding-inline:4px">Order ${esc(o.number)}, ${esc(placed(o))}</p><ul class="group">${lines(o)}</ul></div>`).join('')}<p class="foot" style="padding-inline:4px">Orders are kept for up to 24 hours.</p>`:none('No orders yet','Demo orders from the last 24 hours show up here.');
}

async function go(){
  const my=++turn,[,name='',arg]=location.hash.split('/'),tab=name=='cart'?1:name.startsWith('order')?2:0;
  [...$('nav').children].forEach((a,i)=>i==tab?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current'));
  say('');
  try{
    if(name=='sight'&&/^\d+$/.test(arg))await sight(my,arg);
    else if(name=='cart')await cart(my);
    else if(name=='order'&&/^DEMO-[0-9A-F]{8}$/.test(arg))await order(my,arg);
    else if(name=='orders')await orders(my);
    else await list(my);
  }catch(e){if(my==turn)view.innerHTML=`<div class="panel"><h3 class="title" tabindex="-1">This did not load</h3><p class="soft">${esc(e.message)}</p><button type="button" class="btn" style="justify-self:start" id="again">Try again</button></div>`,$('again').onclick=go}
  if(my!=turn)return;
  if(!first){const top=$('app').getBoundingClientRect().top;if(top<0)scrollTo(0,scrollY+top-16);view.querySelector('.title')?.focus({preventScroll:true})}
  first=false;
}
addEventListener('hashchange',go);go();
if(!thumb)api('cart').then(count,()=>{});
}
