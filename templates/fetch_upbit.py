# 업비트 KRW-BTC 일봉 전체(2017-09~)를 받아 CSV로 저장. 일봉 기준은 한국시간 오전 9시
import json,subprocess,time,csv,sys
rows={};to=''
while True:
    u='https://api.upbit.com/v1/candles/days?market=KRW-BTC&count=200'+(f'&to={to}' if to else '')
    r=subprocess.run(['curl','-sS','-m','25',u],capture_output=True,text=True)
    d=json.loads(r.stdout)
    if not isinstance(d,list) or not d: break
    n0=len(rows)
    for c in d: rows[c['candle_date_time_kst'][:10]]=c
    to=d[-1]['candle_date_time_utc']+'Z'
    if len(rows)==n0 or len(d)<200: break
    time.sleep(0.15)
ks=sorted(rows)
w=csv.writer(open('btc_krw_daily.csv','w',newline=''))
w.writerow(['date_kst_0900','open','high','low','close'])
for k in ks:
    c=rows[k]; w.writerow([k,int(c['opening_price']),int(c['high_price']),int(c['low_price']),int(c['trade_price'])])
print(len(ks),'일',ks[0],'~',ks[-1])
