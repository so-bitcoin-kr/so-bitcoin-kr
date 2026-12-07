"""그래서비트 배경음악 확장 생성기 (2026-12-07 Wonki 님 요청으로 전 곡 템포 약 +15%) — 장르를 넓혀 곡 목록을 늘립니다 (직접 만든 곡, 저작권 문제 없음).
장르: lofi(로파이 힙합) · trap(트랩) · synth(신스웨이브) · house(하우스) · tension(긴장감 시네마틱) · ballad(피아노)
사용: python3 bgm_styles.py --out /home/claude/bgmlib  → 곡 전부 생성 + 미리듣기 묶음
곡 사용 기록은 assets/bgm/usage.json (한 번 쓴 곡은 다시 쓰지 않음).
"""
import numpy as np, argparse, os
from scipy.signal import sawtooth
from bgm_library import SR, hz, lp, hp, env, Track, to_wav

def R(seed): return np.random.default_rng(seed)
# ── 소리 재료 ──
def kick(amp=0.9, punch=55):
    n=int(0.45*SR);t=np.arange(n)/SR;f=punch+120*np.exp(-t*35)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*7)*amp
def snare(r,amp=0.45,tone=190):
    n=int(0.25*SR);t=np.arange(n)/SR
    return (hp(r.normal(0,1,n),1500)*np.exp(-t*18)*0.8+np.sin(2*np.pi*tone*t)*np.exp(-t*25)*0.5)*amp
def clap(r,amp=0.4):
    n=int(0.3*SR);t=np.arange(n)/SR;e=np.zeros(n)
    for d in (0,0.012,0.024):e[int(d*SR):]+=np.exp(-(t[:n-int(d*SR)])*30)
    return hp(r.normal(0,1,n),1200)*e*amp*0.6
def hat(r,amp=0.12,length=0.05):
    n=int(length*SR);t=np.arange(n)/SR
    return hp(r.normal(0,1,n),7000)*np.exp(-t*(3/length))*amp
def bass808(m,dur,amp=0.6,glide_to=None,drive=2.0):
    n=int(dur*SR);t=np.arange(n)/SR;f=np.full(n,hz(m))
    if glide_to is not None:g=int(min(0.12,dur*0.5)*SR);f[-g:]=np.linspace(hz(m),hz(glide_to),g)
    s=np.tanh(np.sin(2*np.pi*np.cumsum(f)/SR)*drive)
    return s*env(n,0.005,min(0.15,dur*0.3))*amp
def rhodes(chord,dur,amp=0.22):
    n=int(dur*SR);t=np.arange(n)/SR;s=np.zeros(n)
    for m in chord:
        f=hz(m);s+=(np.sin(2*np.pi*f*t)+0.35*np.sin(2*np.pi*2*f*t)*np.exp(-t*6))*np.exp(-t*0.9)
    trem=1+0.15*np.sin(2*np.pi*4.5*t)
    return lp(s*trem,2600)*env(n,0.01,min(0.4,dur*0.4))*amp/len(chord)
def saw_note(m,dur,amp=0.15,cut=2200,detune=0.25):
    n=int(dur*SR);t=np.arange(n)/SR;s=np.zeros(n)
    for d in (-detune,0,detune):s+=sawtooth(2*np.pi*hz(m)*(1+d/100)*t)
    return lp(s/3,cut)*env(n,0.005,min(0.08,dur*0.4))*amp
def bell(m,dur=1.2,amp=0.18):
    n=int(dur*SR);t=np.arange(n)/SR;f=hz(m)
    return (np.sin(2*np.pi*f*t+1.8*np.sin(2*np.pi*f*3.5*t)*np.exp(-t*4)))*np.exp(-t*3)*amp
def piano(m,dur=2.0,amp=0.2):
    n=int(dur*SR);t=np.arange(n)/SR;f=hz(m)
    s=sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*(1.5+k*1.2)) for k,a in ((1,1),(2,0.45),(3,0.2),(4,0.1)))
    return s*env(n,0.003,0.3)*amp
def string_pad(chord,dur,amp=0.3,cut=1800):
    n=int(dur*SR);t=np.arange(n)/SR;s=np.zeros(n)
    for m in chord:
        for d in (-0.15,0.15):s+=sawtooth(2*np.pi*np.cumsum(hz(m)*(1+d/100)*(1+0.003*np.sin(2*np.pi*5*t)))/SR)
    return lp(s,cut)*env(n,dur*0.35,dur*0.35)*amp/(2*len(chord))
def crackle(r,n,amp=0.02):
    x=np.zeros(n);idx=r.integers(0,n,int(n/SR*25));x[idx]=r.uniform(-1,1,len(idx))
    return lp(x,4000)*amp*8+lp(r.normal(0,1,n),1200)*amp*0.15
# 코드: (루트 반음, 종류) — 7화음 포함
Q={'m':(0,3,7),'M':(0,4,7),'m7':(0,3,7,10),'M7':(0,4,7,11),'7':(0,4,7,10),'sus':(0,5,7)}
PROG={
 'lofi1':[(0,'M7'),(9,'m7'),(2,'m7'),(7,'7')],'lofi2':[(0,'m7'),(5,'m7'),(10,'7'),(3,'M7')],
 'lofi3':[(5,'M7'),(4,'m7'),(2,'m7'),(0,'M7')],'dark1':[(0,'m'),(8,'M'),(10,'M'),(7,'M')],
 'dark2':[(0,'m'),(3,'M'),(8,'M'),(7,'M')],'dark3':[(0,'m'),(5,'m'),(3,'M'),(10,'M')],
 'bright':[(0,'M'),(7,'M'),(9,'m'),(5,'M')],'epicm':[(0,'m'),(10,'M'),(8,'M'),(10,'M')],
}
def ch(key,r,q,octave=0):return [key+r+i+12*octave for i in Q[q]]
def fade(x,a=1.0,b=2.0):
    x=x.copy();fa=int(a*SR);fb=int(b*SR);x[:fa]*=np.linspace(0,1,fa);x[-fb:]*=np.linspace(1,0,fb);return x

# ── 장르 ──
def lofi(key,bpm,prog,seed,seconds=30,swing=0.6):
    r=R(seed);T=Track(seconds);b=60/bpm;bar=4*b;t0=0;i=0;P=PROG[prog]
    while t0<seconds:
        rt,q=P[i%4];c=ch(key,rt,q)
        T.add(rhodes(c,bar*0.98,0.5),t0)
        T.add(bass808(key+rt-24,b*1.6,0.35,drive=1.1),t0);T.add(bass808(key+rt-24,b*0.9,0.28,drive=1.1),t0+2.5*b)
        for k in range(8):
            tt=t0+k*b/2+(b/2*(swing-0.5) if k%2 else 0)
            T.add(hat(r,0.07+0.03*(k%2==0)),tt)
        T.add(kick(0.7),t0);T.add(kick(0.55),t0+1.75*b);T.add(kick(0.6),t0+2.5*b)
        T.add(snare(r,0.32,170),t0+b);T.add(snare(r,0.32,170),t0+3*b)
        if r.random()<0.6:
            for k in range(3):T.add(bell(c[r.integers(0,len(c))]+12,0.6,0.07),t0+(0.5+k*1.25)*b)
        t0+=bar;i+=1
    x=lp(T.x,3800)+crackle(r,T.n)
    return fade(x)
def trap(key,bpm,prog,seed,seconds=30):
    r=R(seed);T=Track(seconds);b=60/bpm;bar=4*b;t0=0;i=0;P=PROG[prog]
    mel=[r.integers(0,3) for _ in range(8)]
    while t0<seconds:
        rt,q=P[i%4];c=ch(key,rt,q,1)
        for k in range(8):
            if k in (0,3,5,6):T.add(bell(c[mel[k]],0.5,0.13),t0+k*b/2)
        T.add(bass808(key+rt-24,b*1.4,0.6,glide_to=key+P[(i+1)%4][0]-24 if i%2 else None),t0)
        T.add(bass808(key+rt-24,b*1.2,0.5),t0+2.5*b)
        T.add(kick(0.8),t0);T.add(kick(0.6),t0+2.5*b)
        T.add(clap(r,0.5),t0+b);T.add(clap(r,0.5),t0+3*b)
        k=0
        while k<16:
            if i%2==1 and k in (12,13,14,15) and r.random()<0.7:
                for j in range(3):T.add(hat(r,0.08,0.03),t0+(k+j/3)*b/4)
            else:T.add(hat(r,0.09 if k%2==0 else 0.06,0.04),t0+k*b/4)
            k+=1
        t0+=bar;i+=1
    return fade(lp(T.x,9000))
def synth(key,bpm,prog,seed,seconds=30):
    r=R(seed);T=Track(seconds);b=60/bpm;bar=4*b;t0=0;i=0;P=PROG[prog]
    arp=[0,1,2,1,0,2,1,2] if seed%2 else [0,2,1,2,0,1,2,1]
    while t0<seconds:
        rt,q=P[i%4];c=ch(key,rt,q,1)
        T.add(string_pad(c,bar,0.35,2200),t0)
        for k in range(16):T.add(saw_note(c[arp[k%8]]+12,b/4*0.9,0.06,3000),t0+k*b/4)
        for k in range(8):T.add(saw_note(key+rt-12,b/2*0.85,0.13,700),t0+k*b/2)
        for k in range(4):T.add(kick(0.75),t0+k*b)
        T.add(snare(r,0.5,200),t0+b);T.add(snare(r,0.5,200),t0+3*b)
        t0+=bar;i+=1
    return fade(lp(T.x,8000))
def house(key,bpm,prog,seed,seconds=30):
    r=R(seed);T=Track(seconds);b=60/bpm;bar=4*b;t0=0;i=0;P=PROG[prog]
    while t0<seconds:
        rt,q=P[i%4];c=ch(key,rt,q,1)
        for k in range(4):
            T.add(kick(0.85,50),t0+k*b);T.add(hat(r,0.1,0.07),t0+k*b+b/2)
            T.add(saw_note(key+rt-12,b/2*0.8,0.16,600),t0+k*b+b/2)
        for k in (0.75,2.25,3.5):T.add(rhodes(c,b*0.4,0.35),t0+k*b)
        T.add(clap(r,0.35),t0+b);T.add(clap(r,0.35),t0+3*b)
        t0+=bar;i+=1
    return fade(lp(T.x,9000))
def tension(key,bpm,prog,seed,seconds=30):
    r=R(seed);T=Track(seconds);b=60/bpm;bar=4*b;t0=0;i=0;P=PROG[prog]
    while t0<seconds:
        rt,q=P[i%4];c=ch(key,rt,q)
        T.add(string_pad([m-12 for m in c],bar+0.3,0.45,1200),t0)
        for k in range(16):T.add(saw_note(key+rt-12,b/4*0.6,0.1+0.04*(k%4==0),500+i*120),t0+k*b/4)
        T.add(kick(0.7,45),t0);T.add(kick(0.5,45),t0+2*b)
        if i%2==1:
            n=int(bar*SR);T.add(hp(r.normal(0,1,n),3000)*np.linspace(0,1,n)**3*0.12,t0)
        t0+=bar;i+=1
    return fade(lp(T.x,7000))
def ballad(key,bpm,prog,seed,seconds=30):
    r=R(seed);T=Track(seconds);b=60/bpm;bar=4*b;t0=0;i=0;P=PROG[prog]
    while t0<seconds:
        rt,q=P[i%4];c=ch(key,rt,q)
        T.add(piano(key+rt-12,bar,0.25),t0)
        for k,idx in enumerate([0,1,2,1,2,1,0,1][:8]):T.add(piano(c[idx%len(c)]+12,b*1.5,0.12),t0+k*b/2)
        if i>=2:T.add(string_pad(c,bar+0.3,0.22,1500),t0)
        t0+=bar;i+=1
    return fade(lp(T.x,6000)+hp(r.normal(0,1,T.n),3000)*0.002)

STYLES={'lofi':lofi,'trap':trap,'synth':synth,'house':house,'tension':tension,'ballad':ballad}
NOTE=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
def nm(style,key,bpm,i):return f'{style}_{i:02d}_{NOTE[key%12]}_{bpm}'
# (장르, 키(MIDI), BPM, 진행, 시드) — 장르별 4곡씩 24곡
SPEC=[('lofi',57,90,'lofi1',1),('lofi',60,96,'lofi2',2),('lofi',53,84,'lofi3',3),('lofi',62,100,'lofi1',4),
 ('trap',49,155,'dark1',5),('trap',52,165,'dark2',6),('trap',55,150,'dark3',7),('trap',47,160,'dark1',8),
 ('synth',57,126,'dark2',9),('synth',52,135,'epicm',10),('synth',60,120,'bright',11),('synth',55,140,'dark3',12),
 ('house',57,128,'lofi2',13),('house',50,130,'dark1',14),('house',60,126,'bright',15),('house',53,132,'lofi3',16),
 ('tension',45,112,'dark1',17),('tension',48,116,'dark3',18),('tension',43,106,'epicm',19),('tension',50,120,'dark2',20),
 ('ballad',60,82,'bright',21),('ballad',57,76,'dark2',22),('ballad',64,86,'lofi3',23),('ballad',55,78,'dark3',24)]
LIBRARY=[(nm(s,k,bp,i+1),(lambda s=s,k=k,bp=bp,p=p,sd=sd:STYLES[s](k,bp,p,sd))) for i,(s,k,bp,p,sd) in enumerate(SPEC)]
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--out',default='/home/claude/bgmlib');a=ap.parse_args()
    os.makedirs(a.out,exist_ok=True)
    for name,fn in LIBRARY:to_wav(f'{a.out}/{name}.wav',fn());print(name)
