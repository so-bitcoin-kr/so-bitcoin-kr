# python3 kit/timing.py mon  → mon/v/n1.wav, mon/t.js(DUR,K,CAPS)
import sys,os,json; sys.path.insert(0,os.path.dirname(__file__)); from words import W; import voice
def run(d,hold=0.55,lead=0.04):
    os.chdir(f'/home/claude/w3/week1228/{d}'); n,m,c=voice.process(1,keep=0.09,keep_long=0.17)
    caps=[];cur=[];K={}
    for w in W[d]+['/']:
        if w=='/':
            if cur: caps.append({'words':cur}); cur=[]
            continue
        t=round(float(lead+m(w[1]/1000+0.02)),3); cur.append({'t':w[0],'at':t})
        if len(w)>2: K[w[2]]=t
    DUR=round(lead+n+hold,2)
    for k,x in enumerate(caps): x['s']=round(x['words'][0]['at']-0.02,3) if k else 0
    for k,x in enumerate(caps): x['e']=caps[k+1]['s'] if k+1<len(caps) else DUR
    open('t.js','w').write('const DUR=%s,K=%s;\nconst CAPS=%s;\n'%(DUR,json.dumps(K),json.dumps(caps,ensure_ascii=False)))
    json.dump({'dur':DUR,'K':K,'lead':lead},open('t.json','w')); print(d,DUR,K)
for d in sys.argv[1:]: run(d)
