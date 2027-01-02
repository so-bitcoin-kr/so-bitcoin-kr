# 1/2 승인: 첫 1초에 숫자가 크게 움직이도록 월·금·토 첫 장면 교체
import re
D='/home/claude/w3/week0104/'
def load(d): return open(D+d+'/reel_v1.html',encoding='utf-8').read()
def save(d,s): open(D+d+'/reel.html','w',encoding='utf-8').write(s)
def rep(s,a,b):
    assert s.count(a)==1,(s.count(a),a[:70]); return s.replace(a,b)
def block(s,new):  # 첫 if(t<S1){…} 한 덩어리를 바꾼다
    i=s.index('  if(t<S1){'); j=s.index('\n  }else if(t<S2',i); return s[:i]+new+s[j:]

# ── 월: 1,000만 → 2,000만 → 0원
s=load('mon')
s=rep(s,"foot:'정보 제공용이며 투자 권유가 아닙니다'","foot:'첫 장면 금액은 예시 · 정보 제공용이며 투자 권유가 아닙니다'")
s=rep(s,"function hook(t,z){const e=$('hk');e.style.transform=`rotate(","function hook(t,z,dx=0,dy=0){const e=$('hk');e.style.opacity=1;e.style.transform=`translate(${dx}px,${dy}px) rotate(")
s=block(s,"""  if(t<S1){show('sA');draw1('x1',0);draw1('x2',0);const cr=0.84,bk=K.fifty-0.07,a=io((t-0.02)/0.52),dn=ei(seg(t,cr,0.17)),f=t>=K.fifty-0.06,n=f?50*eo((t-K.fifty+0.06)/0.75):0;
    if(t<bk){hook(t,1.1,-150*a,-1300*dn);const y=875-1300*ei(seg(t,cr+0.01,0.17)),R=154*(1+pulse(t,0.5,0.24,0.1));g.save();g.translate(475+150*a,y);g.rotate(-t*1.2);g.shadowColor='rgba(0,0,0,.7)';g.shadowBlur=24;g.shadowOffsetY=16;g.drawImage($('hc'),-R,-R,R*2,R*2);g.restore();
      if(dn>=1){const q=seg(t,cr+0.2,0.25);[325,625].forEach((x,i)=>{g.save();g.globalAlpha=0.55*q;g.setLineDash([22,18]);g.lineWidth=9;g.strokeStyle='#FF453A';g.beginPath();g.arc(x,905+6*Math.sin(t*5+i),140,0,7);g.stroke();g.restore();});}}
    else hook(t,0.96*(0.55+0.45*back(seg(t,bk,0.24))));$('hk').style.opacity=t<bk?1:seg(t,bk,0.1);
    for(let i=0;i<50;i++){const a=f?clamp((n-i)/1.2):0;const e=$('p'+i);e.style.opacity=a;e.style.transform=`translateY(${(1-eo(a))*50-(a>0?6*Math.abs(Math.sin(t*5+i)):0)}px)`;}
    if(!f){const dwn=t>=cr,v=dwn?2000*(1-eo((t-cr)/0.15)):1000+1000*a;
      if(!dwn)head('<span class="o">코인</span>을 보내면 <span class="y">2배</span>?',won(v),{c:v>1010?'#2ECC71':'#fff',size:236,sc:pulse(t,0.5,0.24,0.08)});
      else head("<span class=\\"y\\">'머스크'</span> 방송에 보냈더니",v<1?'0<small>원</small>':won(v),{c:'#FF453A',size:v<1?330:236,sc:v<1?0.5*(1-eo((t-cr-0.14)/0.16)):0,dy:v<1?14:0});}
    else head('이 방송을 본 사람',`${Math.round(n)}<small>만 명</small>`,{c:'#fff',size:290,sc:pulse(t,K.seen,0.3,0.08),dy:6});
    shake(t,cr+0.14,0.4,28);flash(t,cr+0.14,0.28,0.45,'#FF453A');shake(t,K.fifty,0.3,10);""")
s=rep(s,"['whoosh',0.0,0.05,0.3],['ding',K.two,0.05,1240],","['slide',0.02,0.045,500,1500,0.52],['coin',0.3,0.06,2000],['coin',0.5,0.07,2500],['whoosh',0.84,0.14,0.3],['thud',0.98,0.5],['crack',0.98,0.14],")
save('mon',s)

# ── 금: 보내는 중 12→99% → 막힘
s=load('fri')
s=rep(s,"foot:'정보 제공용이며 투자 권유가 아닙니다'","foot:'첫 장면 금액은 예시 · 정보 제공용이며 투자 권유가 아닙니다'")
s=rep(s,"</style></head>",".tg{position:absolute;left:0;top:1030px;width:250px;height:76px;border-radius:38px;background:#fff;color:#111;font-size:50px;font-weight:900;letter-spacing:-3px;line-height:66px;text-align:center;z-index:6;box-shadow:0 10px 20px rgba(0,0,0,.6)}\n</style></head>")
s=rep(s,"""filter:drop-shadow(0 16px 14px rgba(0,0,0,.6))"></div>""","""filter:drop-shadow(0 16px 14px rgba(0,0,0,.6))"><div class="tg" id="tg">1,000만 원</div></div>""")
s=block(s,"""  if(t<S1){show('sA');const h1=0.62,h2=K.no,r2=h2-0.46,q=ei(seg(t,h1-0.13,0.13));const jg=(a)=>t>a?Math.sin((t-a)*60)*12*Math.exp(-(t-a)*9):0;$('gate').style.transformOrigin='50% 100%';$('gate').style.transform=`translate(${jg(h1)+jg(h2)}px,0) scaleY(${q})`;$('gate').style.opacity=q>0?1:0;
    const bo=b=>[246-196*(1-Math.exp(-b*5)),-110*Math.abs(Math.sin(b*9))*Math.exp(-b*4.5)];let x,y=0;
    if(t<h1){const p=seg(t,0,h1);x=lerp(46,246,Math.pow(p,1.5));y=-16*Math.abs(Math.sin(p*9.4));}else if(t<r2)[x,y]=bo(t-h1);else if(t<h2){x=lerp(bo(r2-h1)[0],246,ei(seg(t,r2,h2-r2)));}else[x,y]=bo(t-h2);
    $('co').style.transform=`translate(${x}px,${y}px) rotate(${x*0.9}deg)`;$('tg').style.transform=`translate(${clamp(x-25,64,186)}px,0)`;$('tg').style.background=t>h1?'#FF453A':'#fff';$('tg').style.color=t>h1?'#fff':'#111';
    $('b0').textContent=NM[Math.floor(t/0.27)%12];
    if(t<h1)head('<span class="o">업비트</span>로 보내는 <span class="y">내 코인</span>',`${Math.round(lerp(12,99,Math.pow(seg(t,0,h1-0.03),0.85)))}<small style="font-size:190px">%</small>`,{c:'#2ECC71',size:320});
    else head('<span class="o">업비트</span>로 보내는 <span class="y">내 코인</span>','막힘',{c:'#FF453A',size:330,sc:0.8*(1-eo((t-h1)/0.14))+pulse(t,h2,0.35,0.12),dy:4});
    shake(t,h1,0.45,30);flash(t,h1,0.28,0.48,'#FF453A');shake(t,h2,0.35,18);flash(t,h2,0.2,0.28,'#FF453A');""")
s=rep(s,"['slide',0.0,0.04,420,760,K.no],['metal',K.no,0.4],['thud',K.no,0.5],","['slide',0.0,0.045,500,1500,0.6],['metal',0.62,0.4],['thud',0.62,0.5],['slide',K.no-0.46,0.03,420,800,0.44],['metal',K.no,0.25],['thud',K.no,0.4],")
save('fri',s)

# ── 토: 1,000만 → 622만 (2022년 실제 하루 시세)
s=load('sat')
s=rep(s,"$('cs').innerHTML=","let D0=S0;while(O[D0]<BUY)D0--;D0+=(O[D0]-BUY)/(O[D0]-O[D0+1]);const CO=cam(D0-46,S0+13,2080,6900);['road','cliff','ca','cb','st'].forEach(k=>$(k).style.display='none');Object.assign($('ts').style,{left:'0px',top:'0px',width:'250px',height:'226px'});$('ts').firstChild.style.height='186px';\n$('cs').innerHTML=")
s=block(s,"""  if(t<S1){const at=K.sold,hit=t>=at-0.04,b=t-at,E1=1.34;Ch.V=O;Ch.c=CO;const x=lerp(D0,S0,seg(t,0.02,E1-0.02)),v=V(x),yb=Ch.Y(BUY);
    Ch.fill(Ch.c[0],Ch.c[1],'rgba(247,147,26,.12)','rgba(247,147,26,.02)');Ch.line(Ch.c[0],Ch.c[1],'#5b401b',8);
    g.beginPath();g.moveTo(Ch.X(D0),yb);for(let d=Math.ceil(D0);d<=x;d++)g.lineTo(Ch.X(d),Math.max(yb,Ch.Y(Ch.v(d))));g.lineTo(Ch.X(x),Math.max(yb,Ch.Y(Ch.v(x))));g.lineTo(Ch.X(x),yb);g.closePath();g.fillStyle='rgba(255,69,58,.30)';g.fill();
    Ch.base(Ch.c[0],BUY,'',1);txt('산 가격',76,yb+56,FT(900,42),'#fff','left',10);Ch.line(D0,x,'#FF453A',14);Ch.roll(x,94,v>=995?$('ci'):$('cr'));
    const u=seg(t,at-0.02,0.42),tx=lerp(462,648,eo(t/0.55)),hop=-26*Math.abs(Math.sin(t*9)),fl=io(seg(t,K.ts2+0.1,0.2));$('ts').style.transform=u>0?`translate(${tx+ei(u)*760}px,${yb-232-Math.sin(u*Math.PI*0.5)*50}px) rotate(${u*40}deg) scaleX(-1)`:`translate(${tx}px,${yb-232+hop}px) rotate(${Math.sin(t*9)*3}deg) scaleX(${1-2*fl})`;
    if(!hit)head('<span class="y">테슬라</span> 따라 산 <span class="o">1천만 원</span>',won(v),{c:v>=995?'#fff':'#FF453A',size:236,sc:pulse(t,E1,0.3,0.1)});else head('그런데 <span class="y">테슬라</span>는','먼저 팔았다',{c:'#FF453A',size:204,sc:0.28*(1-eo((t-at+0.04)/0.16))});
    shake(t,0.8,0.25,14);shake(t,E1,0.3,18);flash(t,E1,0.25,0.4,'#FF453A');shake(t,at,0.45,24);flash(t,at,0.25,0.35,'#FF453A');""")
s=rep(s,"['slide',0.0,0.03,300,420,2.2],...[...Array(7)].map((_,i)=>['knock',0.17+i*0.3,0.05,260]),","['slide',0.02,0.05,1300,320,1.3],['crack',0.8,0.12],['thud',1.34,0.4],['knock',K.ts2+0.1,0.06,260],")
save('sat',s)
print('ok')
