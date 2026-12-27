#!/usr/bin/env python3
"""댓글로 받은 날짜에 달 답글을 만든다. 계산 결과만 쓰고 전망이나 추천은 넣지 않는다.
사용:
  python3 templates/reply_date.py rank 2021-03-02    다섯 자산 순위 (12/27 비교 편처럼 '다섯 중 몇 등')
  python3 templates/reply_date.py btc 2021-11-09     그날 산 비트코인 1천만 원
  python3 templates/reply_date.py payday 10 2026     매달 10일마다 나눠 샀을 때 (연도는 선택, 기본 2026)
기준: 비트코인은 업비트 오전 9시 시가 → 현재가, 주식과 금은 종가. 환율 반영, 배당·수수료·세금 제외"""
import calendar,json,os,sys,datetime as D
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from compare_1000 import compare,get
RISK='과거 가격이 미래 수익을 보장하지 않습니다.'
NAME={'비트코인':'비트코인','금 1g':'금','000660':'SK하이닉스','005930':'삼성전자','NVDA.O':'엔비디아'}
FIRST=D.date(2017,9,25)
def won(v):
    v=int(v+0.5); a,b=divmod(v,10000)
    return f'{v:,}만 원' if not a else f'{a}억 원' if not b else f'{a}억 {b:,}만 원'
kor=lambda d: f'{d.year}년 {d.month}월 {d.day}일'
def day(s):
    d=D.date.fromisoformat(s); today=(D.datetime.now(D.timezone.utc)+D.timedelta(hours=9)).date()
    if d>today: raise SystemExit(f'{s}은 아직 오지 않은 날입니다.')
    if d<FIRST: raise SystemExit(f'비트코인은 업비트 시세가 있는 {kor(FIRST)}부터 계산할 수 있습니다. 이 날짜로는 답글을 만들지 않습니다.')
    return d
def rank(s):
    d=day(s); R=[r for r in compare(s,['000660','005930','NVDA.O']) if r[1] in NAME]; assert len(R)==5
    i=next(k for k,r in enumerate(R) if r[1]=='비트코인'); late={r[2] for r in R if r[2]!=s}
    note=f' 쉬는 날이라 주식과 금은 {D.date.fromisoformat(max(late)).month}월 {D.date.fromisoformat(max(late)).day}일 종가로 계산했습니다.' if late else ''
    if i==0: t=f'1등은 비트코인 {won(R[0][0])}, 2등은 {NAME[R[1][1]]} {won(R[1][0])}입니다.'
    else: t=f'1등은 {NAME[R[0][1]]} {won(R[0][0])}, 비트코인은 {i+1}등 {won(R[i][0])}입니다.'
    print('[확인용]',' / '.join(f'{k}등 {NAME[r[1]]} {won(r[0])}({r[2]})' for k,r in enumerate(R,1)))
    return f'{kor(d)}에 1천만 원씩 샀다면 {t}{note} {RISK}'
def btc(s):
    d=day(s); v=next(r for r in compare(s,[]) if r[1]=='비트코인')
    return f'{kor(d)}에 산 비트코인 1천만 원은 지금 약 {won(v[0])}입니다. {RISK}'
def payday(k,y=2026):
    u=0; now=json.loads(get('https://api.upbit.com/v1/ticker?markets=KRW-BTC'))[0]['trade_price']
    for m in range(1,13):
        s=day(f'{y}-{m:02d}-{min(k,calendar.monthrange(y,m)[1]):02d}').isoformat(); t=(D.date.fromisoformat(s)+D.timedelta(1)).isoformat()
        b=json.loads(get(f'https://api.upbit.com/v1/candles/days?market=KRW-BTC&count=1&to={t}T00:00:00Z'))[0]
        assert b['candle_date_time_kst'][:10]==s; u+=1000/12/(b['opening_price']/1e4)
    return f'{y}년 매달 {k}일마다 나눠 산 비트코인 1천만 원은 지금 약 {won(u*now/1e4)}입니다. {RISK}'
if __name__=='__main__':
    a=sys.argv
    if len(a)<3: raise SystemExit(__doc__)
    print(rank(a[2]) if a[1]=='rank' else btc(a[2]) if a[1]=='btc' else payday(int(a[2]),int(a[3]) if len(a)>3 else 2026))
