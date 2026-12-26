const $=id=>document.getElementById(id);
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const eo=x=>1-Math.pow(1-clamp(x),3), ei=x=>Math.pow(clamp(x),2.4), io=x=>{x=clamp(x);return x*x*(3-2*x)}, lerp=(a,b,p)=>a+(b-a)*p;
const back=x=>{x=clamp(x);const c=1.8;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const pulse=(t,at,d,a)=>t>at&&t<at+d?a*Math.sin((t-at)/d*Math.PI):0;
const seg=(t,a,d)=>clamp((t-a)/d);
const fm=v=>Math.round(v).toLocaleString('en-US');
let sx=0,sy=0,fl=0,fc='#fff';
function shake(t,at,dur,amp){const k=t-at;if(k>=0&&k<dur){const a=amp*(1-k/dur);sx+=Math.sin(k*73)*a;sy+=Math.cos(k*61)*a*0.6;}}
function flash(t,at,d,a,c){if(t>=at&&t<at+d){fl=a*(1-(t-at)/d);fc=c;}}
function show(id){document.querySelectorAll('.sc').forEach(e=>e.style.opacity=e.id===id?1:0);}
function pop(el,p,o){o=o||{};p=clamp(p);el.style.opacity=p>0?1:0;el.style.transform=`${o.pre||''} scale(${(o.from||0.5)+(1-(o.from||0.5))*back(p)+(o.add||0)}) ${o.post||''}`;}
function slam(el,p,rot,from){p=clamp(p);el.style.opacity=p>0?1:0;el.style.transform=`rotate(${rot||0}deg) scale(${(from||2.2)-((from||2.2)-1)*eo(p)})`;}
let lastCap=-1;
function caption(t){const k=CAPS.findIndex(c=>t>=c.s&&t<c.e);const el=$('cap');if(k<0){el.innerHTML='';lastCap=-1;return;}
  const c=CAPS[k];if(k!==lastCap){el.innerHTML=c.words.map((w,i)=>`<span id="cw${i}">${w.t}</span>`).join('');lastCap=k;}
  c.words.forEach((w,i)=>{const e=$('cw'+i),n=c.words[i+1],p=clamp((t-w.at+0.05)/0.13),cur=t>=w.at-0.05&&(!n||t<n.at-0.05),f0=k===0&&i===0;
    e.style.opacity=f0?1:p;e.style.transform=`translateY(${f0?0:(1-eo(p))*34}px) scale(${cur?1.06:1})`;e.style.color=cur?'#FFD23F':'#fff';});}
function setup(o){const w=$('wrap');w.insertAdjacentHTML('afterbegin',`<div id="rays"></div><div class="brand">그래서비트</div><div class="series" style="background:${o.color}">${o.series}</div>`);
  w.insertAdjacentHTML('beforeend',`<div id="cap"></div><div class="src">${o.src}</div><div class="foot">${o.foot}</div><div id="flash"></div>`);}
window.ready=()=>[...document.images].every(i=>i.complete&&i.naturalWidth>0)&&(!window.extraReady||window.extraReady());
window.render=t=>{sx=sy=fl=0;$('rays').style.transform=`rotate(${t*6}deg)`;draw(t);caption(t);$('wrap').style.transform=`translate(${sx}px,${sy}px)`;$('flash').style.background=fc;$('flash').style.opacity=fl;};
