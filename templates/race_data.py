#!/usr/bin/env python3
"""순위 경주 릴스(templates/reel_race_1000.html)용 하루 값 만들기.
사용: python3 templates/race_data.py 2026-01-02 2026-12-24 000660 005930 GOLD NVDA.O BTC > race.json
산 날에 1천만 원을 넣었을 때 날마다 얼마인지(만 원) [날짜, 값1, 값2, ...]로 낸다. 비트코인은 매일 오전 9시 시가, 나머지는 종가(휴장일은 직전 값).
2026-09-14 이후 국내 주식의 중간 값은 저녁 8시 가격이다. 마지막 날은 compare_1000.py의 정규장 종가로 바꿔 쓴다."""
import json,sys
from datetime import date,timedelta
import compare_1000 as c
def btc(a,b):
    out={}; to=(date.fromisoformat(b)+timedelta(2)).isoformat()+'T00:00:00Z'
    while True:
        d=json.loads(c.get(f'https://api.upbit.com/v1/candles/days?market=KRW-BTC&count=200&to={to}'))
        if not d: break
        for x in d: out[x['candle_date_time_kst'][:10]]=x['opening_price']
        to=min(out)+'T00:00:00Z'
        if min(out)<=a: break
    return out
def main(a,b,syms):
    S=[]
    for s in syms:
        if s=='BTC': S.append(btc(a,b))
        elif s=='GOLD': S.append(c.index('metals/M04020000'))
        elif s.isdigit() or s=='KOSPI': S.append(c.krx_daily(s))
        else:
            fx=c.index('exchange/FX_USDKRW'); u=c.us_daily(s); S.append({k:v*fx[max(x for x in fx if x<=k)] for k,v in u.items()})
    at=lambda s,k: s[max(x for x in s if x<=k)]
    base=[s[c.first(s,a)] for s in S]; t=date.fromisoformat(a); rows=[]
    while t<=date.fromisoformat(b):
        k=t.isoformat(); rows.append([k]+[round(1000*at(s,k)/x,1) if min(s)<=k else 1000 for s,x in zip(S,base)]); t+=timedelta(1)
    return rows
if __name__=='__main__': json.dump(main(sys.argv[1],sys.argv[2],sys.argv[3:]),sys.stdout)
