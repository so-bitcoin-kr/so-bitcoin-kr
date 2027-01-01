import os, sys, wave, subprocess, numpy as np
from multiprocessing import Process
from playwright.sync_api import sync_playwright
D='/home/claude/w3/sun0103yt'; os.chdir(D); os.makedirs('fr',exist_ok=True)
import json
J=json.load(open(D+'/t.json')); DUR=J['dur']; K=J['K']; T=J['T']; N=int(round(DUR*30))
def work(a,b_):
    with sync_playwright() as p:
        b=p.chromium.launch(); pg=b.new_page(viewport={'width':1080,'height':1920})
        pg.goto('file://'+D+'/reel.html'); pg.wait_for_function('window.coinReady && window.coinReady()',timeout=60000); pg.wait_for_timeout(300)
        for i in range(a,b_):
            pg.evaluate(f'render({i/30})'); pg.screenshot(path=f'fr/{i:04d}.jpg',type='jpeg',quality=90)
        b.close()
if 'audio' not in sys.argv:
    h=N//2; ps=[Process(target=work,args=r) for r in ((0,h),(h,N))]; [q.start() for q in ps]; [q.join() for q in ps]
sr=48000; L=int(DUR*sr); mix=np.zeros(L); vo=np.zeros(L)
def rd(f):
    w=wave.open(f); return np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(float)/32768
def put(x,t,g=1.0,to=None):
    to=mix if to is None else to; i=int(t*sr); n=min(len(x),L-i); to[i:i+n]+=x[:n]*g
put(rd('v/n1.wav'),J['lead'],1.0,vo)
tt=lambda d: np.arange(int(d*sr))/sr
np.random.seed(5)
def thud(a=0.5):
    t=tt(0.6); return a*(np.sin(2*np.pi*58*t)*np.exp(-t*7)+0.5*np.random.randn(len(t))*np.exp(-t*70))
def pop(a=0.15):
    t=tt(0.07); f=900+7000*t; return a*np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-t*45)
def ding(a=0.12,f=1320):
    t=tt(0.55); return a*(np.sin(2*np.pi*f*t)+0.4*np.sin(2*np.pi*f*1.5*t))*np.exp(-t*7)
def bell(a=0.08,f=2350):
    t=tt(0.35); return a*(np.sin(2*np.pi*f*t)+0.6*np.sin(2*np.pi*f*2.41*t)*np.exp(-t*8)+0.35*np.sin(2*np.pi*f*1.34*t))*np.exp(-t*13)
def whoosh(a=0.07,d=0.3):
    t=tt(d); n=np.random.randn(len(t)); n=np.convolve(n,np.ones(30)/30,'same'); return a*n*np.sin(np.pi*t/d)
def crack(a=0.35):
    t=tt(0.22); n=np.random.randn(len(t)); n=n-np.convolve(n,np.ones(10)/10,'same'); g=np.exp(-t*28)+0.6*np.exp(-np.abs(t-0.06)*90)+0.4*np.exp(-np.abs(t-0.11)*90); return a*n*g*0.5
def slide(a=0.05,f0=1150,f1=330,d=0.7):
    t=tt(d); f=f0+(f1-f0)*t/d; return a*np.sin(2*np.pi*np.cumsum(f)/sr)*np.sin(np.pi*t/d)
def tick(a=0.05,f=2600):
    t=tt(0.06); return a*(np.sin(2*np.pi*f*t)+0.5*np.sin(2*np.pi*f*1.7*t))*np.exp(-t*70)
# A 계단에서 떨어지는 코인
def step(a,f):
    t=tt(0.28); return a*(np.sin(2*np.pi*f*t)*np.exp(-t*17)+0.35*np.random.randn(len(t))*np.exp(-t*110)+0.25*np.sin(2*np.pi*f*7.3*t)*np.exp(-t*40))
put(slide(0.02,1300,420,1.0),0.12)
for h,f in zip((0.36,0.60,0.84),(150,128,108)): put(step(0.17,f),h)
put(thud(0.24),1.08); put(whoosh(0.05,0.2),K['last']-0.16); put(thud(0.42),K['last']+0.02); put(crack(0.08),K['last']+0.03)
# B 1등은?
put(whoosh(),T['B']-0.08); put(ding(0.07,1180),K['first']-0.10)
for j in range(5): put(pop(0.07),T['B']+0.06+0.05*j)
# C 순위 경주
a0=K['this']-0.06; HIT=K['peak']+0.34; NOW=K['now']+0.55
put(whoosh(0.08,0.35),a0-0.06)
for j in range(5): put(pop(0.05),a0+0.06*j)
put(ding(0.08,1480),K['go']-0.05); put(ding(0.06,1980),K['go']+0.04); put(whoosh(0.06,0.5),K['go'])
n=26
for j in range(n):
    p=(j+0.5)/n; put(tick(0.025+0.02*p,1500+1500*p),K['go']+(HIT-K['go'])*p)
put(slide(0.035,420,1500,HIT-K['go']-0.2),K['go']+0.2); put(thud(0.30),HIT-0.02); put(ding(0.07,1760),HIT)
put(slide(0.03,1500,300,NOW-K['but']-0.15),K['but']+0.1); put(thud(0.30),NOW-0.02)
put(whoosh(0.08,0.3),K['one']-0.2); put(bell(0.10,2100),K['one']+0.1); put(ding(0.12,1568),K['one']+0.1); put(ding(0.09,2093),K['one']+0.2)
put(step(0.42,120),K['gold']-0.02); put(step(0.42,104),K['nv']-0.02)
for j in range(10): put(pop(0.05),K['btc']+0.05+0.03*j)
put(thud(0.42),K['half']); put(crack(0.12),K['half']+0.02)
for j in range(4): put(step(0.16,170-14*j),K['half']+0.30+0.07*j)
# E 달력이 넘어가고 코인이 구독 단추를 누른다
F1=K['gpt']-0.04; F2=K['tue']-0.12; H=K['sub']+0.42
put(whoosh(),T['E']-0.08)
for F in (F1,F2): put(whoosh(0.13,0.22),F); put(crack(0.10),F+0.12); put(ding(0.08,1568),F+0.18); put(ding(0.06,2093),F+0.27)
put(pop(0.15),K['rank']); put(ding(0.08,1245),K['rank']+0.03)
put(pop(0.16),K['sub']-0.06); put(slide(0.03,1500,500,0.3),K['sub']+0.10); put(thud(0.34),H-0.01); put(bell(0.12,2100),H); put(ding(0.13,1568),H+0.02); put(ding(0.10,2093),H+0.12)
# 말하는 동안 효과음을 해설보다 12dB 이상 작게(공통 도구와 같은 방식)
env=lambda x:np.sqrt(np.convolve(x*x,np.ones(2400)/2400,'same'))
ev,em=env(vo),env(mix); lim=np.where(ev>0.03,np.minimum(1,0.36*ev/np.maximum(em,1e-6)),1.0); lim=np.convolve(lim,np.ones(960)/960,'same')
m2=mix*lim; sp=ev>0.03; db=lambda a,b:20*np.log10(np.sqrt((a**2).mean())/np.sqrt((b**2).mean()))
print('효과음-해설 dB: 말하는 동안 %.1f, 첫 2초 %.1f'%(db(m2[sp],vo[sp]),db(m2[:2*sr],vo[:2*sr])))
out=vo+m2; out=out/max(1e-6,np.max(np.abs(out)))*0.9
w=wave.open('mix.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
subprocess.run(['ffmpeg','-y','-v','error','-framerate','30','-i','fr/%04d.jpg','-i','mix.wav','-frames:v',str(N),'-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-af','loudnorm=I=-15:TP=-1.5:LRA=11','-ar','48000','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','reel.mp4'],check=True)
print('done',N)
