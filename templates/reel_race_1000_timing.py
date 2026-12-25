# 음성 → data.js (단어 시각, 실제 하루 값, 비트코인 현재가). 비트코인 값만 바꾸려면: python3 timing.py
import json,subprocess,sys,datetime as D
from voice import process
GAP=0.13
W={1:[('비트코인,',100),('올해',1200),('다섯',1400),('중',1860),('꼴찌입니다',2670)],
2:[('그럼',100),('1등은?',450),('올해',1690),('첫',2000),('거래일에',2200),('1천만',3350),('원씩',3900),('출발합니다',4110)],
3:[('6월엔',100),('SK하이닉스가',500),('4,300만',1930),('원까지',3000),('갔습니다',3600)],
4:[('그런데',100),('지금은',500),('1,740만',1200),('원',2560),('그래도',3350),('1등입니다',4550)],
5:[('금도,',100),('엔비디아도',790),('마이너스',1400),('비트코인은',2650),('거의',3300),('반토막입니다',3600)],
6:[('언제',100),('샀느냐에',500),('따라',1110),('순위도',1500),('바뀝니다',2260),('궁금한',3260),('날짜,',3700),('댓글로',4290),('남겨',4700),('주세요',5100)]}
CH={1:[1,4],2:[2,5],3:[2],4:[2,4],5:[2,3,4],6:[3,5,7]}
t=0.04;START={};out=[];wt={}
for i in range(1,7):
    d,m,c=process(i); START[i]=round(t,3)
    ws=[(w,round(float(t+m(x/1000)),3)) for w,x in W[i]]; wt[i]=ws; p=0
    for q in CH[i]+[len(ws)]:
        out.append({'words':[{'t':a,'at':b} for a,b in ws[p:q]]}); p=q
    t+=d+GAP
END=t-GAP; DUR=round(END+0.5,2)
for k,c in enumerate(out):
    c['s']=round(c['words'][0]['at']-0.02,3) if k else 0
    c['e']=round(out[k+1]['words'][0]['at']-0.02,3) if k+1<len(out) else DUR
g=lambda i,j: wt[i][j][1]
K=dict(last=g(1,4),first=g(2,1),this=g(2,2),k1000=g(2,5),go=g(2,7),sk=g(3,1),peak=g(3,2),but=g(4,0),now=g(4,2),still=g(4,4),one=g(4,5),gold=g(5,0),nv=g(5,1),minus=g(5,2),btc=g(5,3),half=g(5,5),when=g(6,0),rank=g(6,3),chg=g(6,4),ask=g(6,5),cmt=g(6,7))
T=dict(B=round(START[2]-0.05,3),E=round(START[6]-0.05,3))
q=json.loads(subprocess.run(['curl','-sS','-m','20','https://api.upbit.com/v1/ticker?markets=KRW-BTC'],capture_output=True).stdout)[0]
P=q['trade_price']; now=D.datetime.now(D.timezone.utc)+D.timedelta(hours=9); h=now.hour
PT=f'{now.month}/{now.day} '+('0시' if h==0 else f'오전 {h}시' if h<12 else '낮 12시' if h==12 else f'오후 {h-12}시')
R=json.load(open('race.json')); raw=[r[1:] for r in R]; n=len(raw)
raw[-1]=[1000*1178000/677000,1000*183700/128500,raw[-1][2],raw[-1][3],1000*P/128830000]
pk=[r[0] for r in R].index('2026-06-22')
race=[[round(v,1) for v in r] for r in raw]  # 그날 실제 값 그대로
open('data.js','w').write('const DUR=%s,T=%s,K=%s;\nconst BTC=%s,PT=%s,PK=%d;\nconst CAPS=%s;\nconst DATES=%s;\nconst RACE=%s;\n'%(DUR,json.dumps(T),json.dumps(K),P,json.dumps(PT,ensure_ascii=False),pk,json.dumps(out,ensure_ascii=False),json.dumps([r[0] for r in R]),json.dumps(race)))
json.dump(dict(start=START,dur=DUR,K=K,T=T),open('t.json','w'))
print('DUR',DUR,START); print(K); print('BTC',P,PT,[round(x) for x in race[-1]],'고점',[round(x) for x in race[pk]])
