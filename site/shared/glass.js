/* Springs and glass edges, shared by every page. */
const Glass=(()=>{
const $=i=>document.getElementById(i),R=document.documentElement,calm=matchMedia('(prefers-reduced-motion:reduce)');
document.body.insertAdjacentHTML('beforeend','<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs id="defs"></defs></svg>');
/* Springs, described the way iOS does: response in seconds, damping 0 to 1 */
const S={snap:[.28,.86],smooth:[.46,.96],bounce:[.5,.68]};
const curve=([r,z])=>{const w=2*Math.PI/r,d=w*Math.sqrt(1-z*z),T=Math.min(1.2,6.5/(z*w)),p=[];for(let i=0;i<=40;i++){const t=T*i/40;p.push((1-Math.exp(-z*w*t)*(Math.cos(d*t)+z*w/d*Math.sin(d*t))).toFixed(4))}p[40]=1;return {easing:`linear(${p})`,duration:T*1000}};
const E={};for(const k in S){E[k]=curve(S[k]);R.style.setProperty('--'+k,E[k].easing);R.style.setProperty('--'+k+'-t',E[k].duration+'ms')}

/* A live spring that can be interrupted mid-flight and keeps its velocity */
const spring=([r,z],draw)=>{const k=(2*Math.PI/r)**2,c=4*Math.PI*z/r,s={x:0,v:0,to:0,on:false};let last;
 const tick=t=>{let n=Math.min(.05,(t-last)/1000||.016);last=t;for(;n>0;n-=.004){s.v+=(k*(s.to-s.x)-c*s.v)*.004;s.x+=s.v*.004}
  if(Math.abs(s.v)<4&&Math.abs(s.to-s.x)<.2){s.x=s.to;s.v=0;s.on=false}draw(s);if(s.on)requestAnimationFrame(tick)};
 s.go=to=>{s.to=to;if(calm.matches)return s.set(to);if(!s.on){s.on=true;last=performance.now();requestAnimationFrame(tick)}};s.set=x=>{s.x=s.to=x;s.v=0;s.on=false;draw(s)};return s};

/* Edge refraction. Only Chromium can bend a live backdrop; elsewhere the CSS blur, rim light and shadow carry it. */
const canBend=/Chrome\//.test(navigator.userAgent)&&!matchMedia('(prefers-reduced-transparency:reduce)').matches;let fid=0;
const bend=(el,blur,bez=18,amt=46)=>{if(!canBend)return;const w=el.offsetWidth,h=el.offsetHeight;if(!w||el.dataset.wh==w+'x'+h)return;el.dataset.wh=w+'x'+h;
 const r=Math.min(parseFloat(getComputedStyle(el).borderTopLeftRadius)||0,w/2,h/2),c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d'),m=g.createImageData(w,h);
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){const px=x+.5-w/2,py=y+.5-h/2,qx=Math.abs(px)-w/2+r,qy=Math.abs(py)-h/2+r,ox=Math.max(qx,0),oy=Math.max(qy,0),l=Math.hypot(ox,oy),d=r-l-Math.min(Math.max(qx,qy),0);
  let nx=0,ny=0;if(l>0){nx=ox/l*Math.sign(px);ny=oy/l*Math.sign(py)}else if(qx>qy)nx=Math.sign(px);else ny=Math.sign(py);
  const t=Math.max(0,1-Math.max(d,0)/bez),a=t*t*127,i=(y*w+x)*4;m.data[i]=128-nx*a;m.data[i+1]=128-ny*a;m.data[i+2]=128;m.data[i+3]=255}
 g.putImageData(m,0,0);const id=el.dataset.f||(el.dataset.f='g'+fid++);$(id)?.remove();
 $('defs').insertAdjacentHTML('beforeend',`<filter id="${id}" filterUnits="userSpaceOnUse" x="0" y="0" width="${w}" height="${h}" color-interpolation-filters="sRGB"><feImage href="${c.toDataURL()}" x="0" y="0" width="${w}" height="${h}" preserveAspectRatio="none" result="m"/><feDisplacementMap in="SourceGraphic" in2="m" scale="${amt}" xChannelSelector="R" yChannelSelector="G"/></filter>`);
 el.style.backdropFilter=`url(#${id}) blur(${blur}px) saturate(1.8)`};
return {S,E,spring,bend,calm};
})();
