# 업비트 하루 고가·시가와 현재가 → kit/px.js (H: 하루 고가, O: 오전 9시 시가, P: 현재가, PT: 기준 시각). python3 kit/data.py
import csv,json,subprocess,datetime as D,sys
sys.path.insert(0,'/home/claude/so-bitcoin-kr/templates')
def get(u): return json.loads(subprocess.run(['curl','-sS','-m','20',u],capture_output=True).stdout)
R=[(r['date_kst_0900'][:10],float(r['open']),float(r['high'])) for r in csv.DictReader(open('/home/claude/w3/week1228/btc_krw_daily.csv'))]
new=get('https://api.upbit.com/v1/candles/days?market=KRW-BTC&count=60')
have={r[0] for r in R}; R=[r for r in R if r[0]<min(c['candle_date_time_kst'][:10] for c in new)]+sorted((c['candle_date_time_kst'][:10],c['opening_price'],c['high_price']) for c in new)
q=get('https://api.upbit.com/v1/ticker?markets=KRW-BTC')[0]; P=q['trade_price']; n=D.datetime.now(D.timezone.utc)+D.timedelta(hours=9); h=n.hour
PT=f'{n.month}/{n.day} '+('0시' if h==0 else f'오전 {h}시' if h<12 else '낮 12시' if h==12 else f'오후 {h-12}시')
assert R[0][0]=='2017-09-25'; d0=D.date(2017,9,25); assert all((D.date.fromisoformat(r[0])-d0).days==i for i,r in enumerate(R)),'빠진 날짜'
open('/home/claude/w3/week1228/kit/px.js','w').write('const P=%s,PT=%s;\nconst H=%s;\nconst O=%s;\n'%(P,json.dumps(PT,ensure_ascii=False),json.dumps([round(r[2]/1e4,1) for r in R]).replace(' ',''),json.dumps([round(r[1]/1e4,1) for r in R]).replace(' ','')))
print(len(R),R[-1],P,PT)
