# python3 kit/shot4.py mon out.jpg [sub] [safe] 0 0.5 …  (safe: 앱 버튼 자리 표시) / python3 kit/shot4.py mon cover
import sys
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw
D='/home/claude/w3/week1228/'+sys.argv[1]; A=sys.argv[2:]; sub='sub' in A; safe='safe' in A; A=[a for a in A if a not in('sub','safe')]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--allow-file-access-from-files']); pg=b.new_page(viewport={'width':1080,'height':1920}); pg.on('pageerror',lambda e:print('ERR',e)); pg.on('console',lambda m:print('log',m.text))
    if A[0]=='cover':
        pg.goto(f'file://{D}/cover.html'); pg.wait_for_load_state('networkidle'); pg.wait_for_timeout(500); pg.screenshot(path=f'{D}/cover.jpg',type='jpeg',quality=93); im=Image.open(f'{D}/cover.jpg'); c=im.crop((0,240,1080,1680)); W=Image.new('RGB',(860,960),'#222'); W.paste(im.resize((540,960),Image.LANCZOS),(0,0)); W.paste(c.resize((270,360),Image.LANCZOS),(565,40)); W.paste(c.resize((135,180),Image.LANCZOS),(565,440)); W.save(f'{D}/cover_check.jpg',quality=92)
    else:
        pg.goto(f'file://{D}/reel.html'+('?sub=1' if sub else '')); pg.wait_for_function('window.ready && window.ready()',timeout=60000); pg.wait_for_timeout(400); T=[float(x) for x in A[1:]]; w=400 if len(T)<=5 else 330; h=int(w*16/9); c=min(len(T),6 if w==330 else 5); r=-(-len(T)//c); W=Image.new('RGB',(c*w,r*h),'#333')
        for i,t in enumerate(T):
            pg.evaluate(f'render({t})'); pg.wait_for_timeout(30); pg.screenshot(path='/tmp/_s.jpg',type='jpeg',quality=88); im=Image.open('/tmp/_s.jpg').convert('RGB')
            if safe: d=ImageDraw.Draw(im,'RGBA'); d.rectangle((898,820,1018,1800),fill=(255,0,0,70)); d.rectangle((0,1560,1080,1920),fill=(0,120,255,40))
            W.paste(im.resize((w,h),Image.LANCZOS),((i%c)*w,(i//c)*h))
        W.save(f'{D}/{A[0]}',quality=88)
    b.close()
