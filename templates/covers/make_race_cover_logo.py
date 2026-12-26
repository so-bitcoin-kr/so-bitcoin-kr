# 기둥형 표지(로고 간판) 두 가지 배치를 만든다. python3 mkcov.py
HEAD='''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1080px;height:1920px;overflow:hidden;background:#070605;font-family:'Noto Sans CJK KR',sans-serif;color:#fff}
#bg{position:absolute;inset:0;background:radial-gradient(circle at 84% 72%,#86190f 0%,#2f0a06 34%,#0a0807 68%)}
#rays{position:absolute;left:-90px;top:320px;width:2000px;height:2000px;opacity:.24;background:repeating-conic-gradient(from 0deg,rgba(247,160,40,.6) 0deg 5deg,transparent 5deg 15deg);-webkit-mask:radial-gradient(circle,#000 0%,transparent 60%)}
.brand{position:absolute;top:180px;left:0;right:0;text-align:center;font-size:38px;font-weight:700;color:#F7931A}
.c{position:absolute;left:0;right:0;text-align:center;white-space:nowrap;font-weight:900}
.col{position:absolute;border-radius:16px 16px 0 0;box-shadow:inset 0 5px 0 rgba(255,255,255,.45),inset -14px 0 24px rgba(0,0,0,.22)}
.g{background:linear-gradient(180deg,#3be384,#13934a 60%,#0b5f30)}.r{background:linear-gradient(180deg,#ff5f52,#b81a10 60%,#7a0f08)}
.col div{position:absolute;left:-12px;right:-12px;text-align:center;font-weight:900;white-space:nowrap;color:#fff;text-shadow:0 4px 8px rgba(0,0,0,.6)}
.v{font-size:59px;letter-spacing:-5px;line-height:70px}.p{font-size:47px;letter-spacing:-3px;line-height:54px}.n{letter-spacing:-5px;line-height:1.05}.k{font-size:96px;letter-spacing:-5px;line-height:1.1;bottom:12px}
.ic{position:absolute;filter:drop-shadow(0 14px 12px rgba(0,0,0,.65))}
.pl{position:absolute;filter:drop-shadow(0 9px 0 #b9b4ae) drop-shadow(0 18px 18px rgba(0,0,0,.7))}
#glow{position:absolute;left:640px;top:1010px;width:600px;height:600px;background:radial-gradient(circle,rgba(255,170,50,.75) 0%,rgba(247,147,26,.32) 38%,transparent 66%)}
.btc{box-shadow:0 0 0 7px #FFB02E,0 0 46px 10px rgba(247,147,26,.75)}
.btc .n{left:0;right:0;top:auto!important;bottom:0;background:#F7931A;color:#111;text-shadow:none;height:78px;line-height:70px}
.po{position:absolute;width:16px;background:linear-gradient(90deg,#8d8d8d,#f4f4f4 45%,#8d8d8d);box-shadow:0 0 12px rgba(0,0,0,.6)}
#st{position:absolute;background:#FFD23F;color:#111;border:8px solid #fff;border-radius:22px;padding:0 24px 12px;font-size:88px;font-weight:900;letter-spacing:-5px;line-height:1.2;box-shadow:0 16px 30px rgba(0,0,0,.6);white-space:nowrap}
</style></head><body><div id="bg"></div><div id="rays"></div><div class="brand">그래서비트</div>
<div class="c" style="top:240px;font-size:108px;letter-spacing:-6px">올해 초 <span style="color:#FFD23F">1천만 원</span>씩</div>
<div class="c" style="top:362px;font-size:180px;letter-spacing:-11px;line-height:1.2;color:#FFD23F">내 건 몇 등?</div>
<div id="glow"></div><div id="cols"></div><div id="st">꼴찌</div>
<div class="c" id="dt" style="top:1704px;font-size:33px;font-weight:700;color:#b4b4b4"></div>
<script src="data.js"></script><script>{
const F=RACE[RACE.length-1],B=1680,CW=206,X=i=>9+i*214,pc=v=>(v>=1000?'▲':'▼')+Math.abs(v/10-100).toFixed(1)+'%';
const top=i=>B-F[i]*S;let s='';
'''
TAIL='''
document.getElementById('cols').innerHTML=s;document.getElementById('dt').textContent=`1월 2일 → 주식·금 12/24 종가, 비트코인 ${PT} 시세 · 배당 제외`;
}</script></body></html>'''
COL='''F.forEach((v,i)=>{const h=v*S,nm={2:'금',4:'비트코인'}[i],a=i===4?AT:14;
 s+=`<div class="col ${v>=1000?'g':'r'} ${i===4?'btc':''}" style="left:${X(i)}px;top:${top(i)}px;width:${CW}px;height:${h}px"><div class="v" style="top:${a}px">${Math.round(v).toLocaleString()}만</div><div class="p" style="top:${a+68}px">${pc(v)}</div>${nm?`<div class="n" style="top:${a+(i===4?124:122)}px;font-size:${i===4?58:84}px">${nm}</div>`:''}${i<4?`<div class="k" style="${i===2?'font-size:84px;bottom:6px':''}">${i+1}등</div>`:''}</div>`;});
'''
# C: 엔비디아 간판을 기둥(막대)으로 높이 세움, 코인 크게
C='''const S=0.47,AT=30;'''.join(['',''])
def make(name,S,AT,body): open(name,'w').write(HEAD.replace('const F=RACE',f'const S={S},AT={AT},F=RACE')+COL+body+TAIL)
make('coverC.html',0.47,30,'''
const pl=(src,x,y,w,r)=>`<img class="pl" src="logo/${src}" style="left:${x}px;top:${y}px;width:${w}px;transform:rotate(${r}deg)">`;
s+=`<div class="po" style="left:${X(3)+CW/2-24}px;top:1040px;height:${top(3)-1038}px"></div>`;
s+=pl('p_sk.png',12,top(0)-216,392,-2)+pl('p_ss.png',236,top(1)-150,372,-1)+pl('p_nv.png',612,846,292,2);
s+=`<img class="ic" src="gold_c.png" style="left:${X(2)-6}px;top:${top(2)-162}px;width:224px"><img class="ic" src="coin_red_3d.png" style="left:776px;top:${top(4)-306}px;width:330px">`;
const st=document.getElementById('st');st.style.left='842px';st.style.top=top(4)-350+'px';st.style.transform='rotate(7deg)';''')
make('coverD.html',0.47,30,'''
const pl=(src,x,y,w,r)=>`<img class="pl" src="logo/${src}" style="left:${x}px;top:${y}px;width:${w}px;transform:rotate(${r}deg)">`;
s+=pl('p_sk.png',12,top(0)-216,392,-2)+pl('p_ss.png',236,top(1)-150,372,-1);
s+=`<img class="ic" src="gold_c.png" style="left:${X(2)-20}px;top:${top(2)-150}px;width:206px">`+pl('p_nv.png',618,top(3)-184,246,-1);
s+=`<img class="ic" src="coin_red_3d.png" style="left:832px;top:${top(4)-236}px;width:262px">`;
const st=document.getElementById('st');st.style.left='836px';st.style.top=top(4)-336+'px';st.style.transform='rotate(6deg)';''')
