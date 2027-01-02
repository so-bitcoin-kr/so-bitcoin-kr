# python3 kit/timing4.py tue [sub] → 기본: v/n1.wav,t.js,t.json / sub: '팔로우해 두세요'를 '구독해 두세요'로 바꾼 v/n1s.wav,t_sub.js,t_sub.json
import sys,os,json,wave,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from words import W; import voice
B='/home/claude/w3/week1228/'; SR=voice.SR
def subraw(d,w):
    f=[x for x in w if x!='/' and len(x)>2 and x[2]=='follow'][0]; x=voice.load('raw/r1.wav'); s=voice.load(B+'sub/raw.wav')[int(1.64*SR):int(2.72*SR)]
    cut=int((f[1]/1000-0.10)*SR); rms=lambda v:np.sqrt((v[np.abs(v)>0.02]**2).mean()); tail=x[int(f[1]/1000*SR):]; s=s*min(1.6,rms(tail)/rms(s))
    o=np.concatenate([x[:cut],np.zeros(int(0.06*SR),np.float32),s]); o=np.clip(o,-1,1)
    q=wave.open('raw/r1s.wav','wb'); q.setnchannels(1); q.setsampwidth(2); q.setframerate(SR); q.writeframes((o*32767).astype(np.int16).tobytes()); q.close()
    base=(cut/SR+0.06-1.64)*1000; i=w.index(f); w2=list(w); w2[i]=('구독해',int(base+1700),'follow'); w2[i+1]=('두세요',int(base+2200)); return w2
def run(d,sub=False,hold=0.55,lead=0.04):
    os.chdir(B+d); w0=W[d]; i='1'
    if sub: w0=subraw(d,w0); i='1s'
    n,m,c=voice.process(i,keep=0.09,keep_long=0.17); caps=[];cur=[];K={}
    for w in w0+['/']:
        if w=='/':
            if cur: caps.append({'words':cur}); cur=[]
            continue
        t=round(float(lead+m(w[1]/1000+0.02)),3); cur.append({'t':w[0],'at':t})
        if len(w)>2: K[w[2]]=t
    DUR=round(lead+n+hold,2)
    for k,x in enumerate(caps): x['s']=round(x['words'][0]['at']-0.02,3) if k else 0
    for k,x in enumerate(caps): x['e']=caps[k+1]['s'] if k+1<len(caps) else DUR
    f='t_sub' if sub else 't'; open(f+'.js','w').write('const DUR=%s,K=%s;\nconst CAPS=%s;\n'%(DUR,json.dumps(K),json.dumps(caps,ensure_ascii=False)))
    json.dump({'dur':DUR,'K':K,'lead':lead},open(f+'.json','w')); print(d,'구독' if sub else '기본',DUR,K)
run(sys.argv[1],'sub' in sys.argv)
