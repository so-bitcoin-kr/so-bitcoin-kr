# python3 kit/render.py mon [audio]  → mon/reel.mp4 (효과음은 해설보다 작게 자동 조절)
import os,sys,wave,json,subprocess,numpy as np
from multiprocessing import Process
from playwright.sync_api import sync_playwright
D='/home/claude/w3/week1228/'+sys.argv[1]; os.chdir(D); SUB='sub' in sys.argv; FR='frs' if SUB else 'fr'; os.makedirs(FR,exist_ok=True)
TS=SUB and os.path.exists('t_sub.json'); J=json.load(open('t_sub.json' if TS else 't.json')); DUR=J['dur']; N=int(round(DUR*30))
def page(p):
    b=p.chromium.launch(args=['--allow-file-access-from-files']); pg=b.new_page(viewport={'width':1080,'height':1920}); pg.on('pageerror',lambda e:print('ERR',e))
    pg.goto('file://'+D+'/reel.html'+('?sub=1' if SUB else '')); pg.wait_for_function('window.ready && window.ready()',timeout=60000); pg.wait_for_timeout(400); return b,pg
def work(a,b_):
    with sync_playwright() as p:
        b,pg=page(p)
        for i in range(a,b_): pg.evaluate(f'render({i/30})'); pg.screenshot(path=f'{FR}/{i:04d}.jpg',type='jpeg',quality=90)
        b.close()
if 'audio' not in sys.argv:
    for f in os.listdir(FR): os.remove(FR+'/'+f)
    h=N//2; ps=[Process(target=work,args=r) for r in ((0,h),(h,N))]; [q.start() for q in ps]; [q.join() for q in ps]
with sync_playwright() as p: b,pg=page(p); SFX=pg.evaluate('SFX'); b.close()
MX='mix_sub.wav' if SUB else 'mix.wav'; sr=48000; L=int(DUR*sr); mix=np.zeros(L); vo=np.zeros(L); np.random.seed(5)
def rd(f): w=wave.open(f); return np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(float)/32768
def put(x,t,g=1.0,to=None):
    to=mix if to is None else to; i=int(t*sr)
    if i<0: x=x[-i:]; i=0
    n=min(len(x),L-i)
    if n>0: to[i:i+n]+=x[:n]*g
tt=lambda d: np.arange(int(d*sr))/sr; S=np.sin; E=np.exp; P=2*np.pi; R=np.random.randn
def thud(f=58): t=tt(0.6); return 0.8*S(P*f*t)*E(-t*7)+0.35*R(len(t))*E(-t*70)
def pop(f=900): t=tt(0.07); return S(P*np.cumsum(f+7000*t)/sr)*E(-t*45)
def ding(f=1320): t=tt(0.55); return (S(P*f*t)+0.4*S(P*f*1.5*t))*E(-t*7)
def coin(f=2350): t=tt(0.35); return (S(P*f*t)+0.6*S(P*f*2.41*t)*E(-t*8)+0.35*S(P*f*1.34*t))*E(-t*13)
def whoosh(d=0.3): t=tt(d); return np.convolve(R(len(t)),np.ones(30)/30,'same')*4*S(np.pi*t/d)
def crack(): t=tt(0.22); n=R(len(t)); n=n-np.convolve(n,np.ones(10)/10,'same'); return n*(E(-t*28)+0.6*E(-np.abs(t-0.06)*90)+0.4*E(-np.abs(t-0.11)*90))*0.5
def slide(f0=1150,f1=330,d=0.7): t=tt(d); return S(P*np.cumsum(f0+(f1-f0)*t/d)/sr)*S(np.pi*t/d)
def tick(f=2600): t=tt(0.06); return (S(P*f*t)+0.5*S(P*f*1.7*t))*E(-t*70)
def knock(f=140): t=tt(0.28); return S(P*f*t)*E(-t*17)+0.35*R(len(t))*E(-t*110)+0.25*S(P*f*7.3*t)*E(-t*40)
def metal(f=520): t=tt(0.9); return sum(a*S(P*f*k*t+k)*E(-t*q) for a,k,q in ((.5,1,5),(.4,2.76,7),(.3,5.4,10),(.2,8.9,14)))+0.5*R(len(t))*E(-t*60)
def rattle(d=0.5): t=tt(d); g=(S(P*26*t)>0.2).astype(float); return np.convolve(R(len(t)),np.ones(8)/8,'same')*1.6*np.convolve(g,np.ones(200)/200,'same')*np.minimum(1,(d-t)*20)
def scan(d=0.6): t=tt(d); return S(P*(1600+300*S(P*9*t))*t)*0.6*S(np.pi*t/d)
F=dict(thud=thud,pop=pop,ding=ding,coin=coin,whoosh=whoosh,crack=crack,slide=slide,tick=tick,knock=knock,metal=metal,rattle=rattle,scan=scan)
put(rd('v/n1s.wav' if TS else 'v/n1.wav'),J['lead'],1.0,vo)
for s in SFX: put(F[s[0]](*s[3:]),s[1],s[2])
def env(x,n=2400): return np.sqrt(np.convolve(x*x,np.ones(n)/n,'same')+1e-12)
ev,em=env(vo),env(mix); lim=np.where(ev>0.03,np.minimum(1,0.36*ev/np.maximum(em,1e-6)),1.0) # 말하는 동안 -12dB 이하
import cv2; lim=cv2.erode(lim.astype(np.float32).reshape(1,-1),np.ones((1,2401),np.uint8)).ravel(); lim=np.convolve(lim,np.ones(2400)/2400,'same')
m2=mix*lim; sp=ev>0.03; d=20*np.log10(np.sqrt((m2[sp]**2).mean())/np.sqrt((vo[sp]**2).mean())); d0=20*np.log10(np.sqrt((m2[:2*sr]**2).mean())/np.sqrt((vo[:2*sr]**2).mean())); print('효과음-해설 dB: 말하는 동안 %.1f, 첫 2초 %.1f'%(d,d0))
out=vo+m2; out=out/np.max(np.abs(out))*0.9
w=wave.open('mix_sub.wav' if SUB else 'mix.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
subprocess.run(['ffmpeg','-y','-v','error','-framerate','30','-i',FR+'/%04d.jpg','-i',MX,'-frames:v',str(N),'-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-af','loudnorm=I=-16:TP=-1.5:LRA=11','-ar','48000','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','reel_sub.mp4' if SUB else 'reel.mp4'],check=True)
print('done',sys.argv[1],'구독' if SUB else '',N)
