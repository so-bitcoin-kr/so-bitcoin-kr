// 이번 주(1/4~1/9) 공통 장면 도구. 큰 글자 1개 + 짧은 한 줄, 오른쪽 버튼 자리(x 898~)를 피한다.
const SUB=location.search.includes('sub'),FWT=SUB?'구독':'팔로우';
document.head.insertAdjacentHTML('beforeend',`<style>
#cv{position:absolute;left:0;top:0;z-index:1}
#cap{right:130px!important;font-size:60px!important}.src,.foot{right:130px!important;font-size:25px!important}
.fg{font-family:'Noto Color Emoji';line-height:1}
#fw{position:absolute;left:115px;top:1010px;width:720px;height:236px;border-radius:118px;background:linear-gradient(180deg,#ffb04a,#F7931A 45%,#d87606);color:#111;text-align:center;font-size:158px;font-weight:900;letter-spacing:-8px;line-height:212px;box-shadow:0 26px 0 #8a4a03,0 46px 50px rgba(0,0,0,.6);opacity:0;z-index:5}
#fc{position:absolute;left:345px;top:640px;width:260px;z-index:6;opacity:0;filter:drop-shadow(0 24px 20px rgba(0,0,0,.6))}
#bk{position:absolute;left:0;top:0;opacity:0;z-index:5}
.flw{position:absolute;left:475px;display:flex;align-items:center;gap:20px;background:#17110a;border:4px solid #F7931A;border-radius:56px;padding:7px 32px 7px 8px;font-size:42px;font-weight:800;color:#fff;white-space:nowrap;letter-spacing:-1.5px;box-shadow:0 0 34px #F7931A44;opacity:0;z-index:6}.flw b{background:#F7931A;color:#111;border-radius:46px;padding:3px 28px 9px;font-weight:900}
.stp{position:absolute;z-index:7;font-weight:900;letter-spacing:-6px;line-height:1.15;color:#fff;background:#E5281E;border:10px solid #fff;border-radius:28px;padding:0 38px 14px 28px;opacity:0;white-space:nowrap;box-shadow:0 24px 46px rgba(0,0,0,.7)}
</style>`);
$('wrap').insertAdjacentHTML('beforeend','<div class="c l1" id="l1"></div><div class="c huge" id="hu"></div><div class="c sub" id="sb"></div><img id="fc" src="../kit/coin_gold.png"><div id="fw"></div>');
const g=$('cv')?$('cv').getContext('2d'):null;
const day=(y,m,d)=>Math.round((Date.UTC(y,m-1,d)-Date.UTC(2017,8,25))/864e5);
const won=v=>`${fm(v)}<small>만 원</small>`;
function head(a,h,o={}){const z=o.size||234,e=$('hu');$('l1').innerHTML=a;e.innerHTML=h;e.style.color=o.c||'#fff';e.style.fontSize=z+'px';e.style.top=(z>234?364:372+(234-z)*0.5)+(o.dy||0)+'px';e.style.transform=`scale(${1+(o.sc||0)})`;$('sb').innerHTML=o.s||'';$('sb').style.top=(z>260?676:640)+'px';$('sb').style.color=o.sc2||'#cfcfcf';$('sb').style.opacity=o.so==null?1:o.so;}
// 끝 장면: 코인이 떨어져 버튼을 누른다
function follow(t,at){const p=seg(t,at-0.32,0.3),b=$('fw'),c=$('fc');b.textContent=FWT;const on=eo((t-at+0.55)/0.25);b.style.opacity=on;const hit=t>at?Math.exp(-(t-at)*9)*Math.cos((t-at)*26):0,pr=t>at?22*Math.max(0,hit):0;
  b.style.transform=`translateY(${(1-on)*120+pr}px) scale(${1+(t>at+0.35?0.025*Math.sin((t-at)*9):0)})`;b.style.boxShadow=`0 ${26-pr}px 0 #8a4a03,0 46px 50px rgba(0,0,0,.6),0 0 ${t>at?70*Math.exp(-(t-at)*3):0}px #ffd27a`;
  c.style.opacity=p>0?1:0;const y=p<1?-760*(1-ei(p)):-150*Math.abs(Math.sin((t-at)*6.2))*Math.exp(-(t-at)*3.2);c.style.transform=`translateY(${y+140}px) rotate(${(t-at)*50}deg)`;shake(t,at,0.3,14);flash(t,at,0.2,0.22,'#FFD23F');}
const followSfx=at=>[['slide',at-0.32,0.05,1400,500,0.3],['thud',at,0.42],['ding',at+0.02,0.11,1568],['ding',at+0.12,0.09,2093]];
// 책갈피(저장)
function mark(t,at,x,y,w){const p=seg(t,at-0.05,0.22);return `<svg width="${w}" height="${w*1.3}" viewBox="0 0 150 196" style="position:relative;display:inline-block;top:${y}px;margin-right:${x}px;transform:translateY(${(1-back(p))*-80}px);opacity:${p>0?1:0}"><path d="M10 6 H140 V188 L75 138 L10 188 Z" fill="#FFD23F"/></svg>`;}
function txt(s,x,y,f,c,al,lw){g.font=f;g.fillStyle=c;g.textAlign=al||'center';if(lw!==0){g.lineWidth=lw||12;g.strokeStyle='rgba(0,0,0,.85)';g.lineJoin='round';g.strokeText(s,x,y);}g.fillText(s,x,y);}
function rr(x,y,w,h,r){g.beginPath();g.moveTo(x+r,y);g.arcTo(x+w,y,x+w,y+h,r);g.arcTo(x+w,y+h,x,y+h,r);g.arcTo(x,y+h,x,y,r);g.arcTo(x,y,x+w,y,r);g.closePath();}
const FT=(w,s)=>`${w} ${s}px "Noto Sans CJK KR"`;
// 시세 그래프(로그 눈금). V: 하루 값(만 원)
const Ch={X0:60,X1:880,Y0:1396,Y1:780,c:[0,1,0,1],V:null,
 X:d=>Ch.X0+(d-Ch.c[0])/(Ch.c[1]-Ch.c[0])*(Ch.X1-Ch.X0),Y:p=>Ch.Y0-(Math.log10(p)-Ch.c[2])/(Ch.c[3]-Ch.c[2])*(Ch.Y0-Ch.Y1),
 v:x=>{const n=Ch.V.length-1,a=clamp(Math.floor(x),0,n),b=Math.min(n,a+1),f=clamp(x-a);return Ch.V[a]*(1-f)+Ch.V[b]*f;},
 path(a,b){g.beginPath();const s=Math.max(1,Math.floor((Ch.c[1]-Ch.c[0])/1400));g.moveTo(Ch.X(a),Ch.Y(Ch.v(a)));for(let d=Math.ceil(a+1e-6);d<b;d+=s)g.lineTo(Ch.X(d),Ch.Y(Ch.v(d)));g.lineTo(Ch.X(b),Ch.Y(Ch.v(b)));},
 fill(a,b,c0,c1){if(b<=a)return;Ch.path(a,b);g.lineTo(Ch.X(b),Ch.Y0+10);g.lineTo(Ch.X(a),Ch.Y0+10);g.closePath();const q=g.createLinearGradient(0,Ch.Y1,0,Ch.Y0);q.addColorStop(0,c0);q.addColorStop(1,c1);g.fillStyle=q;g.fill();},
 line(a,b,col,w){if(b<=a)return;Ch.path(a,b);g.strokeStyle=col;g.lineWidth=w;g.lineJoin='round';g.lineCap='round';g.stroke();},
 base(a,p,lab,al,x1){g.save();g.globalAlpha=al;g.setLineDash([20,16]);g.lineWidth=6;g.strokeStyle='#fff';g.beginPath();g.moveTo(Ch.X(a),Ch.Y(p));g.lineTo(x1||Ch.X1,Ch.Y(p));g.stroke();g.setLineDash([]);if(lab)txt(lab,x1||Ch.X1,Ch.Y(p)+(lab[0]==='↑'?-20:52),FT(900,40),'#fff','right',10);g.restore();},
 roll(x,R,img){const w=Math.max(1,(Ch.c[1]-Ch.c[0])/200);let m=0;for(let k=-2;k<=2;k++)m=Math.max(m,Ch.v(clamp(x+k*w,0,Ch.V.length-1)));const cx=Ch.X(x),cy=Ch.Y(m)-R+6;g.save();g.translate(cx,cy);g.rotate((cx-60)/R*1.2);g.shadowColor='rgba(0,0,0,.7)';g.shadowBlur=26;g.shadowOffsetY=14;g.drawImage(img,-R,-R,R*2,R*2);g.restore();return [cx,cy];}};
const lg=Math.log10,cam=(a,b,p,q)=>[a,b,lg(p),lg(q)],camMix=(A,B,p)=>A.map((v,i)=>lerp(v,B[i],io(p)));
// 하루 한 칸 달력. f(i)→색, 튀어오르는 크기 s(i)
function tiles(n,cols,x,y,w,gap,f,s){for(let i=0;i<n;i++){const k=s?s(i):1;if(k<=0)continue;const cx=x+(i%cols)*(w+gap)+w/2,cy=y+Math.floor(i/cols)*(w+gap)+w/2,z=w*k;g.fillStyle=f(i);g.fillRect(cx-z/2,cy-z/2,z,z);}}
