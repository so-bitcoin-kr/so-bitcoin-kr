# 음성 하나 → data.js(단어 시각, 2026년 하루 값). 숫자는 2026년 마지막 거래일로 고정이라 다시 바꿀 일이 없다.
import json, voice
LEAD=0.04; HOLD=0.75
W=[('비트코인,',0),'/',('작년',1200),('다섯',1600),('중',1800),('꼴찌였습니다',2000,'last'),'/',
('그럼',3400,'so'),('1등은?',3800,'first'),'/',('작년',5400,'this'),('첫',5900),('거래일에',6000),'/',('1천만',6700,'k1000'),('원씩',7300),('출발합니다',7500,'go'),'/',
('6월엔',8700,'sk'),('SK하이닉스가',9200),'/',('4,300만',10300,'peak'),('원까지',11100),('갔습니다',11400),'/',
('그런데',12500,'but'),('연말엔',12800),'/',('1,660만',13800,'now'),('원',14800),'/',('그래도',15500,'still'),('1등입니다',15900,'one'),'/',
('금도,',17600,'gold'),('엔비디아도',18600,'nv'),'/',('마이너스',19400,'minus'),'/',('비트코인은',21000,'btc'),'/',('거의',21700),('반토막입니다',22000,'half'),'/',
('그럼',23900,'when'),('챗GPT가',24200,'gpt'),'/',('나온',25000,'day'),('날',25400),('샀다면,',25600),'/',('비트코인은',26800,'q'),('몇',27500,'rank'),('등일까요?',27700),'/',
('답은',29200,'ans'),('화요일',29900,'tue'),('저녁에',30200),'/',('올립니다',30500),'/',('구독해',31900,'sub'),('두세요',32300)]
n,m,c=voice.process(1,keep=0.09,keep_long=0.17)
caps=[];cur=[];K={}
for w in W+['/']:
    if w=='/':
        if cur: caps.append({'words':cur}); cur=[]
        continue
    t=round(float(LEAD+m(w[1]/1000+0.02)),3); cur.append({'t':w[0],'at':t})
    if len(w)>2: K[w[2]]=t
DUR=round(LEAD+n+HOLD,2)
for k,x in enumerate(caps): x['s']=round(x['words'][0]['at']-0.02,3) if k else 0
for k,x in enumerate(caps): x['e']=caps[k+1]['s'] if k+1<len(caps) else DUR
T=dict(B=round(K['so']-0.05,3),E=round(K['when']-0.05,3))
R=json.load(open('race.json')); raw=[r[1:] for r in R]
# 마지막 값: 국내 2026-12-30 정규장 종가, 금 12/30, 엔비디아 12/31 종가(환율 반영), 비트코인 2027-01-01 오전 9시
raw[-1]=[1000*1124000/677000,1000*176100/128500,1000*153790/208800,raw[-1][3],1000*66716000/128830000]
raw[-2][0],raw[-2][1]=raw[-1][0],raw[-1][1]
pk=[r[0] for r in R].index('2026-06-22'); race=[[round(v,1) for v in r] for r in raw]
open('data.js','w').write('const DUR=%s,T=%s,K=%s,PK=%d;\nconst CAPS=%s;\nconst DATES=%s;\nconst RACE=%s;\n'%(DUR,json.dumps(T),json.dumps(K),pk,json.dumps(caps,ensure_ascii=False),json.dumps([r[0] for r in R]),json.dumps(race)))
json.dump(dict(lead=LEAD,dur=DUR,K=K,T=T),open('t.json','w'))
print('길이',DUR,'끝 말',round(LEAD+n,2)); print(K); print(T); print([round(x) for x in race[-1]],'고점',[round(x) for x in race[pk]])
