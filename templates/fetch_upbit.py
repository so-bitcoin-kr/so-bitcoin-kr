#!/usr/bin/env python3
"""업비트 일봉 전체를 받아 CSV로 저장(한국시간 오전 9시 기준).
사용: python3 fetch_upbit.py [마켓=KRW-BTC] [저장파일]
예: KRW-BTC 비트코인(2017-09-25~), KRW-XAUT 테더골드=금 1온스 연동 코인(2026-01-01~)"""
import json,subprocess,time,csv,sys
mk=sys.argv[1] if len(sys.argv)>1 else 'KRW-BTC'
out=sys.argv[2] if len(sys.argv)>2 else mk.split('-')[1].lower()+'_krw_daily.csv'
rows={};to=''
while True:
    u=f'https://api.upbit.com/v1/candles/days?market={mk}&count=200'+(f'&to={to}' if to else '')
    d=json.loads(subprocess.run(['curl','-sS','-m','25',u],capture_output=True,text=True).stdout)
    if not isinstance(d,list) or not d: break
    for c in d: rows[c['candle_date_time_kst'][:10]]=c
    to=d[-1]['candle_date_time_utc']+'Z'
    if len(d)<200: break
    time.sleep(0.15)
ks=sorted(rows)
with open(out,'w',newline='') as f:
    w=csv.writer(f); w.writerow(['date_kst_0900','open','high','low','close'])
    for k in ks:
        c=rows[k]; w.writerow([k]+[c[x] for x in ('opening_price','high_price','low_price','trade_price')])
print(mk,len(ks),'일',ks[0],'~',ks[-1],'→',out)
