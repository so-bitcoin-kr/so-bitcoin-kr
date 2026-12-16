"""모션 강화 음성 해설 릴스 생성기 (2026-12-04 Wonki 님 요청: 포인트마다 움직임, 숫자 카운트, 그래프 하락 모션).
사용: python3 make_motion_reel.py spec.json   (작업 폴더에 v/f1~fN.wav)
장면 키: eye, eye_big, kw, h, note, sub, art(make_voice_reel의 그림 이름), fx(["shake","flash"]),
        count({"from":59000,"to":50730,"pre":"$","suf":"","dur":0.9,"dec":0}),
        layout:"chart" + chart({"points":[[x,price],...],"labels":[[x,"글자"],...],"peak":126000,"low":50730})
        layout:"hero" (첫 장면 강조형: kw 300px + 빨간 '폭락' 박스 h, h2 보조 문구)
"""
import json,subprocess,sys,os,shutil
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from make_voice_reel import art, O, R
CSS_ADD = """
.kw{will-change:transform}
.fxflash{position:absolute;inset:0;background:#e0483e;opacity:0;z-index:5;pointer-events:none}
.wipe{position:absolute;top:0;bottom:0;width:240px;background:linear-gradient(90deg,transparent,rgba(247,147,26,.55),transparent);z-index:6;opacity:0}
.hero .kw{font-size:300px;letter-spacing:-12px}
.bang{display:inline-block;background:#e0483e;color:#fff;padding:4px 26px 10px;border-radius:16px;transform-origin:left center}
.h2{font-size:72px;font-weight:900;color:#F7931A;margin-top:26px;letter-spacing:-2px}
.chartwrap{position:absolute;left:40px;right:40px;top:740px;height:520px;z-index:2}
.chartmid{position:absolute;top:330px;left:90px;right:90px;z-index:2}
.chartmid .kw{font-size:230px}
.logos{position:absolute;top:300px;left:0;right:0;display:flex;justify-content:center;align-items:center;gap:28px;z-index:3}
.lt{width:190px;height:190px;border-radius:34px;overflow:hidden;display:flex;align-items:center;justify-content:center;border:5px solid #333;box-sizing:border-box;opacity:0}
.lt img{width:84%;height:84%;object-fit:contain}
.lt.apple img{width:100%;height:100%;object-fit:cover}
.plus{width:130px;height:130px;border-radius:50%;background:#F7931A;color:#0b0b0b;font:900 64px 'Noto Sans CJK KR';display:flex;align-items:center;justify-content:center;opacity:0}
.gauge{position:absolute;top:280px;right:60px;width:460px;height:290px;z-index:3}
.chips{position:absolute;top:290px;left:60px;right:60px;display:flex;flex-wrap:wrap;justify-content:center;gap:14px 14px;z-index:3}
.chip{font:900 40px 'Noto Sans CJK KR';color:#0b0b0b;background:#F7931A;border-radius:40px;padding:8px 28px;opacity:0}
.plabel{font:900 44px 'Noto Sans CJK KR';fill:#fff}
"""
def chart_svg(c):
    W,H=1000,540; pad_l,pad_r,pad_t,pad_b=20,50,60,70
    vals=[q for _,q in c['points']]; pmax=max(vals)*1.04; pmin=min(vals)*0.85; col=c.get('color','#e0483e')
    X=lambda x:pad_l+x*(W-pad_l-pad_r); Y=lambda p:pad_t+(pmax-p)/(pmax-pmin)*(H-pad_t-pad_b)
    pts=' '.join(f"{X(x):.1f},{Y(p):.1f}" for x,p in c['points'])
    grid=''.join(f"<line x1='{pad_l}' x2='{W-pad_r}' y1='{Y(v):.1f}' y2='{Y(v):.1f}' stroke='#262626' stroke-width='2'/><text x='{W-pad_r}' y='{Y(v)-8:.1f}' font-size='26' fill='#666' text-anchor='end'>${v//1000}K</text>" for v in c.get('grid',[]))
    lab=''.join(f"<text x='{X(x):.1f}' y='{H-20}' font-size='28' fill='#888' text-anchor='{a}' font-weight='700'>{t}</text>" for x,t,a in c['labels'])
    peak=c['points'][0]
    return f"""<svg viewBox='0 0 {W} {H}' width='100%' height='100%'>
<defs><linearGradient id='rf' x1='0' x2='0' y1='0' y2='1'><stop offset='0' stop-color='{col}' stop-opacity='.45'/><stop offset='1' stop-color='{col}' stop-opacity='0'/></linearGradient>
<clipPath id='cp'><rect id='cprect' x='0' y='0' width='0' height='{H}'/></clipPath></defs>
{grid}
<polygon points='{X(c['points'][0][0]):.1f},{H-pad_b} {pts} {X(c['points'][-1][0]):.1f},{H-pad_b}' fill='url(#rf)' clip-path='url(#cp)'/>
<polyline id='cline' points='{pts}' fill='none' stroke='{col}' stroke-width='9' stroke-linejoin='round' stroke-linecap='round'/>
<circle cx='{X(peak[0]):.1f}' cy='{Y(peak[1]):.1f}' r='12' fill='#fff'/><text x='{X(peak[0])+22:.1f}' y='{Y(peak[1])+12:.1f}' class='plabel' style='font-size:34px;fill:#bbb'>{c.get('start_label','고점')}{'' if c.get('pct') else f' ${peak[1]:,}'}</text>
<g id='cdot'><circle r='18' fill='{col}'/><circle id='cring' r='18' fill='none' stroke='{col}' stroke-width='5'/><text id='cprice' y='-34' class='plabel' text-anchor='middle'></text></g>
{lab}</svg>"""
def candles_svg(n_red=9,green_d=1.8,x0=560,x1=1050,ytop=330,d0=-0.32,dstep=0.075,crash=None):
    import random
    rng=random.Random(7);step=(x1-x0)/(n_red+(2 if crash else 1));w=step*0.7;lvl=ytop;parts=[]
    for i in range(n_red):
        o=lvl;c=lvl+rng.uniform(48,70);hi=o-rng.uniform(10,26);lo=c+rng.uniform(10,28);x=x0+i*step
        parts.append(f"<g class='fall2' data-d='{d0+i*dstep:.3f}'><line x1='{x+w/2:.1f}' x2='{x+w/2:.1f}' y1='{hi:.1f}' y2='{lo:.1f}' stroke='#e0483e' stroke-width='6'/><rect x='{x:.1f}' y='{o:.1f}' width='{w:.1f}' height='{c-o:.1f}' rx='4' fill='#e0483e'/></g>")
        lvl=c-rng.uniform(0,8)
    x=x0+n_red*step;o=lvl+6;c=o-96
    parts.append(f"<g class='fall2' data-d='{green_d:.2f}' style='filter:drop-shadow(0 0 22px rgba(46,204,113,.9))'><line x1='{x+w/2:.1f}' x2='{x+w/2:.1f}' y1='{c-20:.1f}' y2='{o+14:.1f}' stroke='#2ecc71' stroke-width='5'/><rect x='{x:.1f}' y='{c:.1f}' width='{w:.1f}' height='{o-c:.1f}' rx='4' fill='#2ecc71'/></g>")
    if crash:
        x=x0+(n_red+1)*step;top=c-6;ln=crash.get('len',330)
        parts.append(f"<g class='growd' data-d='{crash.get('d',0.05):.2f}' data-dur='{crash.get('dur',0.45):.2f}' style='filter:drop-shadow(0 0 24px rgba(224,72,62,.9))'><line x1='{x+w/2:.1f}' x2='{x+w/2:.1f}' y1='{top-18:.1f}' y2='{top+ln+22:.1f}' stroke='#ff3b30' stroke-width='6'/><rect x='{x:.1f}' y='{top:.1f}' width='{w:.1f}' height='{ln:.1f}' rx='4' fill='#ff3b30'/></g>")
    return "<svg class='bg' viewBox='0 0 1080 1920'><g opacity='.95'>"+''.join(parts)+"</g></svg>"
import math
def gauge_svg():
    cx,cy,r=230,240,190;segs=[(0,25,'#e0483e'),(25,45,'#F7931A'),(45,55,'#666'),(55,75,'#7cb342'),(75,100,'#2e7d32')]
    P=lambda v,rr:(cx+rr*math.cos(math.pi*(1-v/100)),cy-rr*math.sin(math.pi*(1-v/100)))
    arcs=''
    for a,b,c in segs:
        x1,y1=P(a+0.6,r);x2,y2=P(b-0.6,r);arcs+=f"<path d='M{x1:.1f},{y1:.1f} A{r},{r} 0 0 1 {x2:.1f},{y2:.1f}' stroke='{c}' stroke-width='34' fill='none'/>"
    return f"""<svg viewBox='0 0 460 290' width='100%' height='100%'>{arcs}
<text x='40' y='285' font-size='26' fill='#e0483e' font-weight='800'>극단적 공포</text><text x='420' y='285' font-size='26' fill='#7cb342' font-weight='800' text-anchor='end'>극단적 탐욕</text>
<g class='needle'><polygon points='224,240 236,240 230,70' fill='#fff'/></g><circle cx='230' cy='240' r='18' fill='#fff'/></svg>"""
JS = r"""
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));const eo=x=>1-Math.pow(1-clamp(x),3);
const back=x=>{x=clamp(x);const c=2.2;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
function fmt(v,c){let s=c.dec?v.toFixed(c.dec):Math.round(v).toString();if(c.sep!==false&&!c.dec)s=Math.round(v).toLocaleString('en-US');return (c.pre||'')+s+(c.suf||'');}
let LEN=null;
function render(t){let k=0;for(let i=0;i<S.length;i++)if(t>=S[i])k=i;
 document.querySelectorAll('.sc').forEach((e,i)=>e.style.opacity=i==k?1:0);
 const lt=t-S[k],c=document.getElementById('c'+k),cfg=CFG[k],fx=cfg.fx||[];
 const kw=c.querySelector('.kw');
 if(k==0){kw.style.transform='scale(1)';kw.style.opacity=1;}
 else{const p=clamp(lt/0.38);kw.style.opacity=clamp(lt/0.1);kw.style.transform=`scale(${1.7-0.7*back(p)})`;}
 if(cfg.count){const cd=cfg.count.dur||0.9;const c0=(cfg.count.t0!=null?cfg.count.t0:(k==0?0:0.05));const q=eo(clamp((lt-c0)/cd));kw.textContent=fmt(cfg.count.from+(cfg.count.to-cfg.count.from)*q,cfg.count);if(k==0&&lt>cd)kw.style.transform=`scale(${1+0.14*(1-eo((lt-cd)/0.25))})`;}
 if(cfg.steps){let ts=-9,v=cfg.steps[0][1];for(const st of cfg.steps)if(lt>=st[0]){v=st[1];ts=st[0];}kw.textContent=v;if(ts>0){kw.style.transform=`scale(${1+0.18*(1-eo((lt-ts)/0.22))})`;}}
 if(cfg.logos){const tiles=c.querySelectorAll('.lt');let act=-1;cfg.logos.forEach((L,i)=>{const q=clamp((lt-L.t)/0.32);const e=tiles[i];e.style.opacity=q>0?1:0;e.style.transform=`scale(${0.2+0.8*back(q)}) rotate(${-14*(1-eo(q))}deg) translateY(${-40*(1-eo(q))}px)`;if(lt>=L.t)act=i;});cfg.logos.forEach((L,i)=>{const e=tiles[i];const on=i==act&&!(cfg.plus&&lt>=cfg.plus.t);e.style.borderColor=on?'#F7931A':'#333';e.style.boxShadow=on?'0 0 60px rgba(247,147,26,.7)':'none';});
  if(cfg.plus){const q=clamp((lt-cfg.plus.t)/0.3);const e=c.querySelector('.plus');e.style.opacity=q>0?1:0;e.style.transform=`scale(${back(q)})`;if(lt>=cfg.plus.t)tiles.forEach(e=>{e.style.borderColor='#F7931A';e.style.boxShadow='0 0 40px rgba(247,147,26,.45)';});}}
 {const ws=c.querySelectorAll('.sub .w'),wt=cfg.wt;let cur=-1;ws.forEach((w,i)=>{if(lt>=wt[i])cur=i;});const done=lt>wt[wt.length-1]+0.45;
  ws.forEach((w,i)=>{const q=clamp((lt-wt[i])/0.12);w.style.opacity=q;w.style.display='inline-block';w.style.transform=`translateY(${14*(1-eo(q))}px)`;w.style.color=(i==cur&&!done)?'#F7931A':'#fff';});
  c.querySelector('.sub').style.opacity=lt>=wt[0]-0.05?1:0;}
 if(cfg.chips){c.querySelectorAll('.chip').forEach((e,i)=>{const q=clamp((lt-cfg.chips[i].t)/0.25);e.style.opacity=q;e.style.transform=`scale(${0.3+0.7*back(q)})`;e.style.display='inline-block';});}
 if(cfg.gauge){const g=cfg.gauge,q=clamp((lt-0.05)/g.dur);let v=g.from+(g.to-g.from)*eo(q);if(q>=1){const z=lt-0.05-g.dur;v=g.to+Math.sin(z*22)*2.2*Math.max(0,1-z/0.9);}c.querySelector('.needle').setAttribute('transform',`rotate(${-90+v*1.8} 230 240)`);}
 const h=c.querySelector('.h');if(h){h.style.opacity=k==0?1:clamp((lt-0.15)/0.25);h.style.transform=k==0?'none':`translateY(${30*(1-eo((lt-0.15)/0.3))}px)`;}
 const bang=c.querySelector('.bang');if(bang){const pp=lt%1.1;bang.style.transform=`scale(${1+0.07*Math.max(0,Math.sin(Math.min(1,pp/0.25)*Math.PI))}) rotate(${lt<0.6&&k==0?Math.sin(lt*40)*2*(1-lt/0.6):0}deg)`;}
 if(cfg.swap&&h){if(h.dataset.a===undefined)h.dataset.a=h.innerHTML;const on=lt>=cfg.swap.t;const st=on?'b':'a';if(h.dataset.cur!==st){h.innerHTML=on?cfg.swap.h:h.dataset.a;h.dataset.cur=st;}if(on){const q=clamp((lt-cfg.swap.t)/0.3);h.style.transformOrigin='left center';h.style.transform=`scale(${1.3-0.3*back(q)})`;}}
 const mid=c.querySelector('.mid,.chartmid');
 const lf=lt-(cfg.fx_at||0);let sx=0,sy=0;if(fx.includes('shake')&&lf>=0){const a=(k==0?22:14)*Math.max(0,1-lf/0.7);sx=Math.sin(lf*73)*a;sy=Math.cos(lf*61)*a*0.6;}
 const slide=k==0?0:60*(1-eo(lt/0.28));mid.style.transform=`translate(${sx+slide}px,${sy}px)`;
 const fl=c.querySelector('.fxflash');if(fl){const fg=fx.includes('flashg');fl.style.background=fg?'#2ecc71':'#e0483e';fl.style.opacity=(fx.includes('flash')||fg)&&lf>0.06?0.45*Math.max(0,1-(lf-0.06)/0.3):0;}
 const wp=c.querySelector('.wipe');if(wp){const q=clamp(lt/0.35);wp.style.opacity=k==0?0:(q<1?0.9:0);wp.style.left=(-260+1400*q)+'px';}
 const art=c.querySelector('.art');if(art){art.style.transform=`translate(${-20*Math.min(1,lt/D[k])}px,0) scale(${1.02+0.08*Math.min(1,lt/D[k])})`;art.style.transformOrigin='70% 30%';}
 c.querySelectorAll('.draw').forEach(x=>x.style.strokeDashoffset=3000*(1-eo(lt/0.9)));
 c.querySelectorAll('.drawd').forEach(x=>{const d=+x.dataset.d||0;x.style.strokeDashoffset=3000*(1-eo(clamp((lt-d)/0.35)));});
 c.querySelectorAll('.fall').forEach(g=>{const d=+g.dataset.d,q=Math.max(0,Math.min(1,(lt-0.3-d)/0.6));g.setAttribute('transform',`translate(0,${q*q*500})`);g.style.opacity=1-q*0.8;});
 c.querySelectorAll('.growd').forEach(g=>{const d=+g.dataset.d,du=+(g.dataset.dur||0.45),q=clamp((lt-d)/du);g.style.opacity=q>0?1:0;g.style.transformBox='fill-box';g.style.transformOrigin='top';g.style.transform=`scaleY(${1-Math.pow(1-q,3)})`;});
 c.querySelectorAll('.fall2').forEach(g=>{const d=+g.dataset.d,q=clamp((lt-0.1-d)/0.22);g.style.opacity=q;g.style.transformBox='fill-box';g.style.transformOrigin='center';g.style.transform=`scale(${back(q)})`;});
 const tl=c.querySelector('.tilt');if(tl)tl.setAttribute('transform',`rotate(${-10*eo(lt/0.8)} 790 750)`);
 const cr=c.querySelector('.crack');if(cr){cr.style.opacity=clamp(lt/0.2);cr.setAttribute('transform',`translate(${Math.sin(lt*50)*6*Math.max(0,1-lt/0.6)},0)`);}
 c.querySelectorAll('.dom').forEach(d=>{const i=+d.dataset.i,q=clamp((lt-0.2-i*0.14)/0.25);d.setAttribute('transform',`rotate(${75*eo(q)} ${605+i*90} 700)`);});
 const sp=c.querySelector('.spin');if(sp)sp.setAttribute('transform',`rotate(${lt*60} 800 540)`);
 const sand=c.querySelector('.sand');if(sand){sand.style.transformBox='fill-box';sand.style.transformOrigin='center top';sand.style.transform=`scaleY(${1-0.7*clamp(lt/D[k])})`;}
 const hg=c.querySelector('.hgl');if(hg)hg.setAttribute('transform',`rotate(${lt<0.5?180*(1-eo(lt/0.5)):0} 800 540)`);
 const lk=c.querySelector('.lockg');if(lk)lk.setAttribute('transform',`rotate(${Math.sin(lt*18)*6*Math.max(0,1-lt/1.2)} 800 640)`);
 const pu=c.querySelector('.pulse');if(pu)pu.setAttribute('r',170+14*Math.sin(lt*5));
 if(cfg.layout=='chart'){const line=c.querySelector('#cline');if(LEN===null)LEN=line.getTotalLength();
   const ct0=(cfg.chart_t0!=null?cfg.chart_t0:0.2),cdu=(cfg.chart_dur!=null?cfg.chart_dur:2.2),cend=ct0+cdu;const q=clamp((lt-ct0)/cdu),qe=q*q*(3-2*q);line.style.strokeDasharray=LEN;line.style.strokeDashoffset=LEN*(1-qe);
   const pt=line.getPointAtLength(LEN*qe);const dot=c.querySelector('#cdot');dot.setAttribute('transform',`translate(${pt.x},${pt.y})`);
   c.querySelector('#cprect').setAttribute('width',pt.x);if(cfg.count)kw.textContent=fmt(cfg.count.from+(cfg.count.to-cfg.count.from)*qe,cfg.count);
   const ch=cfg.chart;const cp=c.querySelector('#cprice');cp.style.opacity=clamp((q-0.06)/0.06);cp.setAttribute('text-anchor',pt.x>780?'end':'middle');cp.setAttribute('x',pt.x>780?-24:0);cp.textContent=ch.pct?(Math.round((ch.low-ch.peak)/ch.peak*100*qe)+'%'):('$'+Math.round(ch.peak+(ch.low-ch.peak)*qe).toLocaleString('en-US'));
   const ring=c.querySelector('#cring');const rq=q>=1?((lt-cend)%0.9)/0.9:0;ring.setAttribute('r',18+40*rq);ring.style.opacity=q>=1?1-rq:0;
   if(q>=1&&lt<cend+0.5){const a=10*(1-(lt-cend)/0.5);mid.style.transform=`translate(${Math.sin(lt*70)*a}px,0)`;}
 }
 document.getElementById('bar').style.width=(t/T*1080)+'px';}
window.render=render;
"""
import re
def voiced_segments(path,dur):
    out=subprocess.run(['ffmpeg','-v','info','-i',path,'-af','silencedetect=n=-32dB:d=0.04','-f','null','-'],capture_output=True,text=True).stderr
    st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',out)];en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',out)]
    segs=[];cur=0.0
    for a,b in zip(st,en+[dur]*(len(st)-len(en))):
        if a>cur:segs.append((cur,a))
        cur=b
    if cur<dur:segs.append((cur,dur))
    return [x for x in segs if x[1]-x[0]>0.02] or [(0,dur)]
def tok_weight(t):
    t=re.sub('<[^>]+>','',t);w=0.0
    for run in re.findall(r'\d[\d,]*|[가-힣]|[A-Za-z]|%|.',t):
        if run[0].isdigit():w+=1.3*len(run.replace(',',''))
        elif re.match('[가-힣]',run):w+=1
        elif re.match('[A-Za-z]',run):w+=1.4
        elif run=='%':w+=2.5
    return max(w,0.5)
def silences(path):
    out=subprocess.run(['ffmpeg','-v','info','-i',path,'-af','silencedetect=n=-32dB:d=0.04','-f','null','-'],capture_output=True,text=True).stderr
    st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',out)];en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',out)]
    return list(zip(st,en))
def word_times(sub,wav,dur,lead=0.12):
    """음성 무음 구간에 맞춰 단어 시작 시각을 추정(쉼표·마침표 뒤는 무음 끝에 맞춤)."""
    lines=[l.split() for l in sub.split('<br>')];toks=[t for l in lines for t in l]
    ws=[tok_weight(t) for t in toks];sil=silences(wav)
    segs=voiced_segments(wav,dur)
    def vt_between(t0):  # t0 이후 남은 발화 시간
        return sum(max(0,b-max(a,t0)) for a,b in segs)
    def adv(t0,v):
        for a,b in segs:
            if b<=t0:continue
            a=max(a,t0)
            if v<=b-a:return a+v
            v-=b-a
        return dur
    starts=[];t=segs[0][0]
    for i,w in enumerate(ws):
        starts.append(t)
        if i==len(ws)-1:break
        rem=sum(ws[i:]);est=adv(t,w/rem*vt_between(t))
        punct=toks[i][-1] in ',.?!'
        for s_,e in sil:
            if s_<est<e and e-s_>=0.1:est=e
        cands=[e for s_,e in sil if e-s_>=(0.15 if punct else 0.16) and e>t+0.12 and est-(0.45 if punct else 0.3)<=e<=est+(0.85 if punct else 0.35)]
        t=min(cands,key=lambda e:abs(e-est)) if cands else est
    out=[round(lead+x-0.04,3) for x in starts]
    html='<br>'.join(' '.join(f"<span class='w'>{t}</span>" for t in l) for l in lines)
    return html,out
def build(spec,workdir):
    os.chdir(workdir)
    T_DIR=os.path.dirname(os.path.abspath(__file__))
    src=open(os.path.join(T_DIR,'reel_hook_halfdrop.html')).read()
    css=src[src.index('<style>')+7:src.index('</style>')]+".draw{stroke-dasharray:3000;stroke-dashoffset:3000}.drawd{stroke-dasharray:3000;stroke-dashoffset:3000}"+CSS_ADD
    sc=spec['scenes'];n=len(sc)
    V=[float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'v/f{i}.wav']).strip()) for i in range(1,n+1)]
    LEAD=[spec.get('lead0',0.12)]+[0.12]*(n-1);GAP=spec.get('gap',0.25)
    D=[LEAD[i]+v+GAP for i,v in enumerate(V)]
    for i,s in enumerate(sc):
        if s.get('min_dur'):D[i]=max(D[i],s['min_dur'])
    D[-1]+=spec.get('end_hold',1.2);S=[sum(D[:i]) for i in range(n)];T=sum(D)
    WT=[];SUBH=[]
    for i,s_ in enumerate(sc):
        hh,tt=word_times(s_['sub'],f'v/f{i+1}.wav',V[i],lead=LEAD[i]);SUBH.append(hh);WT.append(tt)
    for i,s_ in enumerate(sc):
        wt=WT[i]
        if 'fx_word' in s_:s_['fx_at']=max(0,wt[s_['fx_word']]-0.02)
        if 'swap' in s_ and 'word' in s_['swap']:s_['swap']['t']=wt[s_['swap']['word']]
        if 'step_words' in s_:s_['steps']=[[0 if w_ is None else (wt[w_] if isinstance(w_,int) else float(w_)),txt] for w_,txt in s_['step_words']]
        if 'count' in s_ and 'end_word' in s_['count']:s_['count']['t0']=max(0,wt[s_['count']['end_word']]+0.1-s_['count'].get('dur',0.9))
        if 'chip_words' in s_:s_['chips']=[{'t':(wt[w_] if isinstance(w_,int) else float(w_)),'text':txt} for w_,txt in s_['chip_words']]
        if s_.get('art_svg') and '{w' in s_['art_svg']:
            import re as _re
            s_['art_svg']=_re.sub(r'\{w(\d+)\}',lambda m:f"{wt[int(m.group(1))]:.2f}",s_['art_svg'])
        if 'candles' in s_ and 'green_word' in s_['candles']:s_['candles']['green_d']=wt[s_['candles']['green_word']]-0.1
        if s_.get('layout')=='chart':
            ch=s_['chart'];s_['chart_t0']=ch.get('t0',0.2)
            s_['chart_dur']=max(0.6,wt[ch['end_word']]+0.15-s_['chart_t0']) if 'end_word' in ch else ch.get('dur',2.2)
    DISC=spec.get('disc',"정보 제공용이며 투자 권유가 아닙니다")
    h=[f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{css}</style></head><body><div id='v'>"]
    for k,s in enumerate(sc):
        eye=f"<div class='eye' style='font-size:92px;color:#fff;font-weight:900;letter-spacing:-3px;margin-bottom:10px'>{s['eye']}</div>" if s.get('eye_big') else f"<div class='eye'>{s['eye']}</div>"
        tag='' if k==0 else f"<div class='tag'>{k+1} / {n}</div>"
        note=f"<div class=note>{s['note']}</div>" if s.get('note') else ''
        h2=f"<div class='h2'>{s['h2']}</div>" if s.get('h2') else ''
        kwtxt=s['kw']
        kwst=f" style='font-size:{s['kw_size']}px'" if s.get('kw_size') else ''
        if s.get('layout')=='chart':
            body=f"<div class='chartmid'>{eye}<div class='kw'{kwst}>{kwtxt}</div>{note}</div><div class='chartwrap'>{chart_svg(s['chart'])}</div>"
            artd=''
        else:
            cls='mid hero' if s.get('layout')=='hero' else 'mid'
            body=f"<div class='{cls}'>{eye}<div class='kw'{kwst}>{kwtxt}</div><div class='h'>{s['h']}</div>{h2}{note}</div>"
            artd=f"<div class='art'>{art(s['art'])}</div><div class='shade'></div>" if s.get('art') else ''
            if s.get('art_svg'):artd=f"<div class='art'><svg class='bg' viewBox='0 0 1080 1920'>{s['art_svg']}</svg></div><div class='shade'></div>"
            if s.get('candles'):artd=f"<div class='art'>{candles_svg(s['candles'].get('n',9),s['candles'].get('green_d',-1),d0=s['candles'].get('d0',-0.32),crash=s['candles'].get('crash'))}</div><div class='shade' style='background:linear-gradient(90deg,rgba(11,11,11,.85) 0%,rgba(11,11,11,.35) 50%,rgba(11,11,11,0) 70%)'></div>"
            if s.get('chips'):artd+="<div class='chips'>"+''.join(f"<span class='chip'>{c_['text']}</span>" for c_ in s['chips'])+"</div>"
            if s.get('gauge'):artd+=f"<div class='gauge'>{gauge_svg()}</div>"
            if s.get('logos'):
                artd+="<div class='logos'>"+''.join(f"<div class='lt {L['name']}' style='background:{L['bg']}'><img src='{L['src']}'></div>" for L in s['logos'])+(f"<div class='plus'>{s['plus']['text']}</div>" if s.get('plus') else '')+"</div>"
        h.append(f"<div class='sc' id='c{k}'>{artd}<div class='brand'>그래서비트</div>{tag}{body}<div class='sub'>{SUBH[k]}</div><div class='disc'>{DISC}</div><div class='fxflash'></div><div class='wipe'></div></div>")
    cfg=[{k:v for k,v in s.items() if k in('fx','fx_at','count','layout','chart','logos','plus','steps','gauge','chips','swap','chart_t0','chart_dur')} for s in sc]
    for i in range(n):cfg[i]['wt']=WT[i]
    h.append(f"<div class='bar' id='bar'></div></div><script>const S={json.dumps(S)},D={json.dumps(D)},T={T},CFG={json.dumps(cfg,ensure_ascii=False)};{JS};render(0);</script></body></html>")
    open('reel.html','w').write(''.join(h))
    from playwright.sync_api import sync_playwright
    from PIL import Image
    shutil.rmtree('fr',ignore_errors=True);os.makedirs('fr')
    with sync_playwright() as p:
        b=p.chromium.launch();pg=b.new_page(viewport={'width':1080,'height':1920})
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.goto('file://'+os.path.abspath('reel.html'));pg.wait_for_timeout(800)
        ims=[]
        for k in range(n):
            pg.evaluate(f'render({0 if k==0 else S[k]+ (2.6 if sc[k].get("layout")=="chart" else 1.3)})');pg.screenshot(path=f'chk{k}.png');ims.append(Image.open(f'chk{k}.png').resize((270,480)))
        sh=Image.new('RGB',(n*280+10,500),'#444');[sh.paste(im,(10+i*280,10)) for i,im in enumerate(ims)];sh.save('sheet.png')
        if errs:print('JS ERR',errs)
        if spec.get('preview_only'):b.close();return T
        pg.evaluate(f'render({S[1]-0.06 if n>1 else 0})');pg.screenshot(path='cover.jpg',type='jpeg',quality=92)
        for i in range(int(T*30)):
            pg.evaluate(f'render({i/30})');pg.screenshot(path=f'fr/{i:04d}.jpg',type='jpeg',quality=90)
        b.close()
    import bgm_library as L
    if spec.get('bgm'):
        fn=[f for nm,f in L.LIBRARY if nm==spec['bgm']][0];L.to_wav('bgm.wav',fn())
    else:
        subprocess.run(['ffmpeg','-y','-v','error','-f','lavfi','-i',f'anullsrc=r=44100:cl=stereo','-t',f'{T+1:.2f}','bgm.wav'],check=True)
    inputs=[];filt=[]
    for i,s in enumerate(S):
        inputs+=['-i',f'v/f{i+1}.wav'];d=int((s+LEAD[i])*1000);filt.append(f'[{i}:a]aresample=48000,adelay={d}|{d}[a{i}]')
    hits=spec.get('hits',[])
    filt.append(''.join(f'[a{i}]' for i in range(n))+f"amix=inputs={n}:normalize=0,apad,atrim=0:{T:.3f}[voice]")
    subprocess.run(['ffmpeg','-y','-v','error',*inputs,'-filter_complex',';'.join(filt),'-map','[voice]','-ac','1','voice.wav'],check=True)
    # 효과음(쿵): 장면 시작 강조 지점
    import numpy as np
    from scipy.io import wavfile
    sr=48000;fxs=np.zeros(int(T*sr)+sr)
    for k,s in enumerate(sc):
        if 'shake' in (s.get('fx') or []) or s.get('layout')=='chart':
            t0=S[k]+(s.get('chart_t0',0.2)+s.get('chart_dur',2.2) if s.get('layout')=='chart' else 0.02+s.get('fx_at',0));i0=int(t0*sr);L2=int(0.6*sr);tt=np.arange(L2)/sr
            boom=np.sin(2*np.pi*(55*np.exp(-tt*3))*tt)*np.exp(-tt*6)*0.9+np.random.default_rng(k).normal(0,1,L2)*np.exp(-tt*30)*0.25
            fxs[i0:i0+L2]+=boom[:len(fxs[i0:i0+L2])]
    for k,s in enumerate(sc):
        for tp in [L['t'] for L in s.get('logos',[])]+([s['plus']['t']] if s.get('plus') else []):
            i0=int((S[k]+tp)*sr);L2=int(0.18*sr);tt=np.arange(L2)/sr
            pop=np.sin(2*np.pi*(900*np.exp(-tt*25)+180)*tt)*np.exp(-tt*28)*0.5
            fxs[i0:i0+L2]+=pop[:len(fxs[i0:i0+L2])]
    wavfile.write('fx.wav',sr,(np.clip(fxs[:int(T*sr)],-1,1)*20000).astype(np.int16))
    subprocess.run(['ffmpeg','-y','-v','error','-i','voice.wav','-i','bgm.wav','-i','fx.wav','-filter_complex',
     f"[1:a]aresample=48000,atrim=0:{T:.3f},afade=t=out:st={T-2:.2f}:d=2,volume=0.22[b];[0:a]aresample=48000,asplit[v1][v2];[b][v2]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[bd];[2:a]volume=0.55[fx];[v1][bd][fx]amix=inputs=3:normalize=0,loudnorm=I=-16:TP=-1.5[out]",
     '-map','[out]','-ar','48000','-ac','2','mix.wav'],check=True)
    subprocess.run(['ffmpeg','-y','-v','error','-framerate','30','-i','fr/%04d.jpg','-i','mix.wav','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',spec['out']],check=True)
    return T
if __name__=='__main__':
    spec=json.load(open(sys.argv[1]));print(build(spec,os.path.dirname(os.path.abspath(sys.argv[1]))))
