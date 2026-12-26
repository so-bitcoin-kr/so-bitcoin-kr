# 원본 음성 → 앞뒤 무음 제거 → 1.4배(음높이 유지) → 긴 쉼을 짧게 → 단어 시각도 같은 변환으로 옮김
import wave, subprocess, json, numpy as np, sys
SR=48000
def load(f):
    p=subprocess.run(['ffmpeg','-v','error','-i',f,'-ar',str(SR),'-ac','1','-f','s16le','-'],capture_output=True,check=True).stdout
    return np.frombuffer(p,dtype=np.int16).astype(np.float32)/32768
def env(x,win=0.012):
    n=int(SR*win); k=np.ones(n)/n
    return np.sqrt(np.convolve(x*x,k,'same')+1e-12)
def runs(mask):
    d=np.diff(np.concatenate([[0],mask.astype(int),[0]])); return list(zip(np.where(d==1)[0],np.where(d==-1)[0]))
def process(i,tempo=1.4,keep=0.09,keep_long=None,thr_db=-40):
    x=load(f'raw/r{i}.wav'); e=env(x); thr=10**(thr_db/20)
    v=np.where(e>thr)[0]; a,b=max(0,v[0]-int(.01*SR)),min(len(x),v[-1]+int(.03*SR))
    y=x[a:b]
    raw=(y*32767).astype(np.int16).tobytes()
    out=subprocess.run(['ffmpeg','-v','error','-f','s16le','-ar',str(SR),'-ac','1','-i','-','-af',f'atempo={tempo}','-f','s16le','-'],input=raw,capture_output=True,check=True).stdout
    z=np.frombuffer(out,dtype=np.int16).astype(np.float32)/32768
    e=env(z); sil=[(s,t) for s,t in runs(e<thr) if (t-s)/SR>keep+0.03]
    segs=[];cuts=[];pos=0
    for s,t in sil:
        k=keep_long if (keep_long and (t-s)/SR>0.3) else keep
        cs=s+int(k*SR/2); ce=t-int(k*SR/2)
        if ce<=cs: continue
        segs.append(z[pos:cs]); cuts.append((cs/SR,ce/SR)); pos=ce
    segs.append(z[pos:])
    f=int(.004*SR); o=segs[0].copy()
    for s in segs[1:]:
        s=s.copy(); o[-f:]*=np.linspace(1,0,f); s[:f]*=np.linspace(0,1,f); o=np.concatenate([o,s])
    pk=np.max(np.abs(o)); o=o/pk*0.92
    w=wave.open(f'v/n{i}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((o*32767).astype(np.int16).tobytes()); w.close()
    def m(t):  # 원본 초 → 결과 초
        u=(t-a/SR)/tempo
        r=u
        for cs,ce in cuts:
            if u>=ce: r-=ce-cs
            elif u>cs: r-=u-cs
        return max(0,r)
    return len(o)/SR,m,cuts
if __name__=='__main__':
    for i in range(1,6):
        d,m,c=process(i,keep_long=0.16 if i in (2,3) else None); print(i,round(d,3),[(round(s,2),round(e-s,2)) for s,e in c])
