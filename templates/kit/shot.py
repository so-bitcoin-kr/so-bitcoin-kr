# python3 kit/shot.py mon out.jpg 0 0.5 1.2 ...  → 장면 확인용 한 장  /  python3 kit/shot.py mon cover → cover.jpg + 격자 크기 확인
import sys
from playwright.sync_api import sync_playwright
from PIL import Image
D='/home/claude/w3/week1228/'+sys.argv[1]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--allow-file-access-from-files']); pg=b.new_page(viewport={'width':1080,'height':1920}); pg.on('pageerror',lambda e:print('ERR',e)); pg.on('console',lambda m:print('log',m.text))
    if sys.argv[2]=='cover':
        pg.goto(f'file://{D}/cover.html'); pg.wait_for_load_state('networkidle'); pg.wait_for_timeout(400); pg.screenshot(path=f'{D}/cover.jpg',type='jpeg',quality=93); im=Image.open(f'{D}/cover.jpg'); g=im.crop((0,240,1080,1680)); W=Image.new('RGB',(860,960),'#222'); W.paste(im.resize((540,960),Image.LANCZOS),(0,0)); W.paste(g.resize((270,360),Image.LANCZOS),(565,40)); W.paste(g.resize((135,180),Image.LANCZOS),(565,440)); W.save(f'{D}/cover_check.jpg',quality=92)
    else:
        pg.goto(f'file://{D}/reel.html'); pg.wait_for_function('window.ready && window.ready()',timeout=60000); pg.wait_for_timeout(400); T=[float(x) for x in sys.argv[3:]]; w=400 if len(T)<=5 else 330; h=int(w*16/9); c=min(len(T),6 if w==330 else 5); r=-(-len(T)//c); W=Image.new('RGB',(c*w,r*h),'#333')
        for i,t in enumerate(T):
            pg.evaluate(f'render({t})'); pg.wait_for_timeout(30); pg.screenshot(path='/tmp/_s.jpg',type='jpeg',quality=88); W.paste(Image.open('/tmp/_s.jpg').resize((w,h),Image.LANCZOS),((i%c)*w,(i//c)*h))
        W.save(f'{D}/{sys.argv[2]}',quality=88)
    b.close()
