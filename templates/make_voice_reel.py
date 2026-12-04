"""음성 해설형 릴스 생성기 (반토막·블랙 서스데이 방식).
사용: python3 make_voice_reel.py spec.json  (작업 폴더에 v/f1.wav~fN.wav 필요: 무음 제거+atempo 1.4 끝낸 음성)
spec: {"out":"파일.mp4","bgm":"calm_02_d단조_64","scenes":[{"eye":"..","eye_big":true,"kw":"..","h":"..","note":"..","sub":"..","art":"이름"}...]}
"""
import json,subprocess,sys,os,shutil
O='#F7931A';R='#e0483e';G='#3a7d4f'
def art(name):
    A={
    'drop':f"<polyline class='draw' points='520,380 640,420 720,470 780,640 830,700 880,980 930,880 1000,950' fill='none' stroke='{R}' stroke-width='12' opacity='.6'/><circle cx='880' cy='980' r='18' fill='{R}' opacity='.6'/>",
    'etf_out':f"<g opacity='.6' font-weight='900' text-anchor='middle'><rect x='640' y='330' width='300' height='380' rx='20' fill='#141414' stroke='#444' stroke-width='5'/><text x='790' y='420' font-size='64' fill='#fff'>ETF</text>"+''.join(f"<g class='fall' data-d='{i*0.15}'><circle cx='{700+i*45}' cy='640' r='30' fill='{O}'/><text x='{700+i*45}' y='652' font-size='34' fill='#fff'>$</text></g>" for i in range(5))+"</g>",
    'three':f"<g opacity='.5' font-weight='900' text-anchor='middle'>"+''.join(f"<g transform='translate({x},{y})'><circle r='95' fill='none' stroke='{O}' stroke-width='14'/><text y='38' font-size='110' fill='{O}'>{n}</text></g>" for x,y,n in ((660,420,1),(870,600,2),(680,800,3)))+"</g>",
    'jolts':f"<g opacity='.55' font-weight='900'><rect x='600' y='330' width='380' height='440' rx='24' fill='#141414' stroke='#444' stroke-width='5'/><text x='790' y='410' font-size='48' fill='{O}' text-anchor='middle'>구인 HIRING</text>"+''.join(f"<rect class='gb' x='{640+i*75}' y='{740-hh}' width='50' height='{hh}' fill='{O}' opacity='{0.5+i*0.1}'/>" for i,hh in enumerate([220,260,190,240]))+"</g>",
    'jobs':f"<g opacity='.55'>"+''.join(f"<g transform='translate({650+(i%3)*120},{380+(i//3)*170})'><circle r='38' fill='{O}'/><rect x='-48' y='46' width='96' height='90' rx='40' fill='{O}'/></g>" for i in range(6))+"</g>",
    'calendar':f"<g transform='translate(640,170) rotate(5)' opacity='.8'><rect width='330' height='380' rx='26' fill='#1b1b1b' stroke='#444' stroke-width='5'/><rect width='330' height='96' rx='26' fill='{O}'/><text x='165' y='68' font-size='54' font-weight='900' fill='#fff' text-anchor='middle'>DEC</text><text x='165' y='300' font-size='190' font-weight='900' fill='#fff' text-anchor='middle'>10</text><text x='165' y='355' font-size='40' fill='#999' text-anchor='middle' font-weight='700'>04:00 KST</text></g>",
    'seesaw':f"<g opacity='.6'><polygon points='790,760 740,860 840,860' fill='#555'/><g class='tilt'><rect x='540' y='740' width='500' height='22' rx='10' fill='{O}'/><text x='600' y='720' font-size='70' font-weight='900' fill='#fff'>%</text><circle cx='960' cy='700' r='46' fill='{O}'/><text x='960' y='722' font-size='60' font-weight='900' fill='#fff' text-anchor='middle'>₿</text></g></g>",
    'bookmark':f"<g opacity='.7'><path d='M690 330 h220 v460 l-110 -90 l-110 90z' fill='{O}'/></g>",
    'quantum':f"<g opacity='.7' fill='none' stroke='{O}' stroke-width='8'><g class='spin'><ellipse cx='800' cy='540' rx='230' ry='80'/><ellipse cx='800' cy='540' rx='230' ry='80' transform='rotate(60 800 540)'/><ellipse cx='800' cy='540' rx='230' ry='80' transform='rotate(-60 800 540)'/></g><circle cx='800' cy='540' r='46' fill='{O}' stroke='none'/></g>",
    'gov':f"<g opacity='.6'><polygon points='580,450 800,330 1020,450' fill='#333'/>"+''.join(f"<rect x='{610+i*100}' y='470' width='46' height='250' fill='#444'/>" for i in range(4))+f"<rect x='580' y='730' width='440' height='36' fill='#333'/><g class='crack'><rect x='640' y='560' width='320' height='90' rx='12' fill='{R}'/><text x='800' y='622' font-size='50' font-weight='900' fill='#fff' text-anchor='middle'>WARNING</text></g></g>",
    'eight':f"<g opacity='.6'>"+''.join(f"<g class='fall2' data-d='{i*0.08}'><circle cx='{640+(i%4)*110}' cy='{430+(i//4)*130}' r='44' fill='#2a2a2a' stroke='{O}' stroke-width='6'/></g>" for i in range(8))+"</g>",
    'hourglass':f"<g opacity='.65' class='hgl'><path d='M680 330 h240 l-100 210 l100 210 h-240 l100 -210z' fill='none' stroke='{O}' stroke-width='14' stroke-linejoin='round'/><path class='sand' d='M720 360 h160 l-80 170z' fill='{O}'/><path d='M760 720 h80 l-40 -60z' fill='{O}'/></g>",
    'coin':f"<g opacity='.8'><circle class='pulse' cx='800' cy='520' r='170' fill='{O}'/><text x='800' y='585' font-size='200' font-weight='900' fill='#fff' text-anchor='middle'>₿</text></g>",
    'exchange':f"<g opacity='.6'><polygon points='560,470 800,330 1040,470' fill='#333'/>"+''.join(f"<rect x='{600+i*110}' y='490' width='50' height='260' fill='#444'/>" for i in range(4))+f"<rect x='560' y='760' width='480' height='40' fill='#333'/><text x='800' y='440' font-size='60' font-weight='900' fill='{R}' text-anchor='middle'>FTX</text><g class='crack'><path d='M800 330 L780 480 L830 560 L770 680 L820 800' fill='none' stroke='{R}' stroke-width='12'/></g></g>",
    'lock':f"<g opacity='.6' class='lockg'><rect x='660' y='520' width='280' height='240' rx='30' fill='#333' stroke='{R}' stroke-width='8'/><path d='M710 520 v-80 a90 90 0 0 1 180 0 v80' fill='none' stroke='{R}' stroke-width='26'/><circle cx='800' cy='630' r='26' fill='{R}'/></g>",
    'dominoes':f"<g opacity='.6'>"+''.join(f"<rect class='dom' data-i='{i}' x='{580+i*90}' y='460' width='50' height='240' rx='8' fill='{O if i==0 else '#666'}'/>" for i in range(5))+"</g>",
    'warn':f"<g opacity='.5' font-weight='900' text-anchor='middle'><g transform='translate(800,560)'><path d='M0 -200 L190 140 L-190 140Z' fill='none' stroke='{O}' stroke-width='18' stroke-linejoin='round'/><text y='100' font-size='200' fill='{O}'>!</text></g></g>",
    }
    return f"<svg class='bg' viewBox='0 0 1080 1920'>{A[name]}</svg>"
JS="""function render(t){let k=0;for(let i=0;i<S.length;i++)if(t>=S[i])k=i;
document.querySelectorAll('.sc').forEach((e,i)=>e.style.opacity=i==k?1:0);
const lt=t-S[k],p=k==0?1:Math.min(1,lt/0.22),e=1-Math.pow(1-p,3);const c=document.getElementById('c'+k);
c.querySelector('.kw').style.transform=`scale(${0.82+0.18*e})`;c.querySelector('.kw').style.opacity=e;
c.querySelector('.h').style.opacity=k==0?1:Math.min(1,lt/0.3);
const art=c.querySelector('.art');art.style.transform=`scale(${1+0.06*Math.min(1,lt/D[k])})`;art.style.transformOrigin='70% 30%';
c.querySelectorAll('.draw').forEach(x=>x.style.strokeDashoffset=3000*(1-Math.min(1,lt/1.0)));
c.querySelectorAll('.fall').forEach(g=>{const d=+g.dataset.d,q=Math.max(0,Math.min(1,(lt-0.3-d)/0.6));g.setAttribute('transform',`translate(0,${q*q*500})`);g.style.opacity=1-q*0.8;});
c.querySelectorAll('.gb').forEach(g=>{const q=Math.min(1,Math.max(0,lt/0.8));g.style.transform=`scaleY(${q})`;g.style.transformOrigin='center 740px';g.style.transformBox='view-box';});
const tl=c.querySelector('.tilt');if(tl)tl.setAttribute('transform',`rotate(${-10*Math.min(1,lt/1.0)} 790 750)`);
const cr=c.querySelector('.crack');if(cr){cr.style.opacity=Math.min(1,lt/0.6);}
c.querySelectorAll('.dom').forEach(d=>{const i=+d.dataset.i,q=Math.max(0,Math.min(1,(lt-0.2-i*0.18)/0.3));d.setAttribute('transform',`rotate(${70*q} ${605+i*90} 700)`);});
const sp=c.querySelector('.spin');if(sp)sp.setAttribute('transform',`rotate(${lt*40} 800 540)`);c.querySelectorAll('.fall2').forEach(g=>{const d=+g.dataset.d,q=Math.max(0,Math.min(1,(lt-d)/0.3));g.style.opacity=q;});const pu=c.querySelector('.pulse');if(pu)pu.setAttribute('r',170+12*Math.sin(lt*5));
document.getElementById('bar').style.width=(t/T*1080)+'px';}
render(0);"""
def build(spec, workdir):
    os.chdir(workdir)
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
    src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'reel_hook_halfdrop.html')).read()
    css=src[src.index('<style>')+7:src.index('</style>')]+".draw{stroke-dasharray:3000;stroke-dashoffset:3000}"
    sc=spec['scenes'];n=len(sc)
    V=[float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'v/f{i}.wav']).strip()) for i in range(1,n+1)]
    D=[0.12+v+0.25 for v in V]; D[-1]+=1.2; S=[sum(D[:i]) for i in range(n)]; T=sum(D)
    DISC=spec.get('disc',"정보 제공용이며 투자 권유가 아닙니다")
    h=[f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{css}</style></head><body><div id='v'>"]
    for k,s in enumerate(sc):
        eye=f"<div class='eye' style='font-size:92px;color:#fff;font-weight:900;letter-spacing:-3px;margin-bottom:10px'>{s['eye']}</div>" if s.get('eye_big') else f"<div class='eye'>{s['eye']}</div>"
        tag='' if k==0 else f"<div class='tag'>{k+1} / {n}</div>"
        note=f"<div class=note>{s['note']}</div>" if s.get('note') else ''
        h.append(f"<div class='sc' id='c{k}'><div class='art'>{art(s['art'])}</div><div class='shade'></div><div class='brand'>그래서비트</div>{tag}<div class='mid'>{eye}<div class='kw'>{s['kw']}</div><div class='h'>{s['h']}</div>{note}</div><div class='sub'>{s['sub']}</div><div class='disc'>{DISC}</div></div>")
    h.append(f"<div class='bar' id='bar'></div></div><script>const S={json.dumps(S)},D={json.dumps(D)},T={T};{JS}</script></body></html>")
    open('reel.html','w').write(''.join(h))
    from playwright.sync_api import sync_playwright
    from PIL import Image
    shutil.rmtree('fr',ignore_errors=True); os.makedirs('fr')
    with sync_playwright() as p:
        b=p.chromium.launch(); pg=b.new_page(viewport={'width':1080,'height':1920})
        pg.goto('file://'+os.path.abspath('reel.html')); pg.wait_for_timeout(800)
        ims=[]
        for k in range(n):
            pg.evaluate(f'render({0 if k==0 else S[k]+1.3})'); pg.screenshot(path=f'chk{k}.png'); ims.append(Image.open(f'chk{k}.png').resize((270,480)))
        sh=Image.new('RGB',(n*280+10,500),'#444');[sh.paste(im,(10+i*280,10)) for i,im in enumerate(ims)];sh.save('sheet.png')
        if spec.get('preview_only'): b.close(); return T
        for i in range(int(T*30)):
            pg.evaluate(f'render({i/30})'); pg.screenshot(path=f'fr/{i:04d}.jpg',type='jpeg',quality=90)
        b.close()
    import bgm_library as L
    fn=[f for nm,f in L.LIBRARY if nm==spec['bgm']][0]; L.to_wav('bgm.wav',fn())
    inputs=[];filt=[]
    for i,s in enumerate(S):
        inputs+=['-i',f'v/f{i+1}.wav']; d=int((s+0.12)*1000); filt.append(f'[{i}:a]aresample=48000,adelay={d}|{d}[a{i}]')
    filt.append(''.join(f'[a{i}]' for i in range(n))+f"amix=inputs={n}:normalize=0,apad,atrim=0:{T:.3f}[voice]")
    subprocess.run(['ffmpeg','-y','-v','error',*inputs,'-filter_complex',';'.join(filt),'-map','[voice]','-ac','1','voice.wav'],check=True)
    subprocess.run(['ffmpeg','-y','-v','error','-i','voice.wav','-i','bgm.wav','-filter_complex',
     f"[1:a]aresample=48000,atrim=0:{T:.3f},afade=t=out:st={T-2:.2f}:d=2,volume=0.22[b];[0:a]aresample=48000,asplit[v1][v2];[b][v2]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[bd];[v1][bd]amix=inputs=2:normalize=0,loudnorm=I=-16:TP=-1.5[out]",
     '-map','[out]','-ar','48000','-ac','2','mix.wav'],check=True)
    subprocess.run(['ffmpeg','-y','-v','error','-framerate','30','-i','fr/%04d.jpg','-i','mix.wav','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',spec['out']],check=True)
    shutil.copy('fr/0000.jpg','cover.jpg')
    return T
if __name__=='__main__':
    spec=json.load(open(sys.argv[1])); print(build(spec, os.path.dirname(os.path.abspath(sys.argv[1]))))
