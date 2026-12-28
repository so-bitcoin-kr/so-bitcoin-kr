#!/usr/bin/env python3
"""'그때 1천만 원' 비교: 산 날을 주면 비트코인·금·코스피·주식에 1천만 원을 넣었을 때 지금 값을 순위로 낸다.
사용: python3 templates/compare_1000.py 2022-11-30 035720 NVDA.O
  국내 주식은 종목코드 6자리, 미국 주식은 티커.O(나스닥) 또는 티커(뉴욕거래소)
기준
 - 비트코인: 업비트 원화, 산 날 오전 9시 시가 → 현재가
 - 금: 한국거래소 금 1g(네이버 증권 '국내 금')
 - 국내 주식: 정규장(15:30) 종가. 네이버 일별 종가는 2026-09-14 애프터마켓 개설 뒤로
   저녁 8시 마지막 가격이라, 그 뒤 날짜는 15:30 분봉이나 다음 거래일의 전일 대비로 정규장 종가를 구한다.
 - 미국 주식: 달러 종가 × 그날 원달러 환율. 액면분할 반영, 배당·수수료·세금 제외
 - 산 날이 휴장일이면 그다음 거래일
허용된 웹사이트: api.upbit.com, *.stock.naver.com"""
import json,os,re,subprocess,sys,time,datetime as D
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo
KST=D.timezone(D.timedelta(hours=9)); NOW=D.datetime.now(KST)
CACHE=f'/tmp/cmp1000_{NOW:%Y%m%d_%H}'; os.makedirs(CACHE,exist_ok=True)   # 장중 값이 장 마감 뒤에 남지 않게 시간마다 새로 받는다
AFTER='2026-09-14'
def get(u,tries=3):
    for i in range(tries):
        r=subprocess.run(['curl','-sS','-m','30','-A','Mozilla/5.0',u],capture_output=True)
        t=r.stdout.decode('utf-8','ignore')
        if r.returncode==0 and t.strip(): return t
        time.sleep(1+i)
    raise SystemExit(f'받지 못했습니다: {u} {r.stderr.decode()[:200]}')
def cached(key,fn):
    p=f'{CACHE}/{key}.json'
    if os.path.exists(p): return json.load(open(p))
    d=fn(); json.dump(d,open(p,'w')); return d
num=lambda v: float(str(v).replace(',',''))
iso=lambda s: f'{s[:4]}-{s[4:6]}-{s[6:8]}'
def krx_daily(sym):
    return cached(f'krx_{sym}',lambda:{iso(a):float(c) for a,c in re.findall(r'<item data="(\d{8})\|[^|]*\|[^|]*\|[^|]*\|([\d.]+)\|',get(f'https://fchart.stock.naver.com/sise.nhn?symbol={sym}&timeframe=day&count=3000&requestType=0'))})
def krx_close(sym,day):
    s=krx_daily(sym)
    if sym=='KOSPI' or day<AFTER: return s[day]
    q=day.replace('-','')
    m=json.loads(get(f'https://api.stock.naver.com/chart/domestic/item/{sym}/minute?startDateTime={q}1525&endDateTime={q}1535'))
    v=[num(x['currentPrice']) for x in m if x['localDateTime'][8:12]=='1530'] if isinstance(m,list) else []
    if v: return v[-1]
    p=[]
    for pg in range(1,4): p+=json.loads(get(f'https://m.stock.naver.com/api/stock/{sym}/price?pageSize=60&page={pg}'))
    for a,b in zip(p,p[1:]):
        if b['localTradedAt'][:10]==day: return num(a['closePrice'])-num(a['compareToPreviousClosePrice'])
    raise SystemExit(f'{sym} {day} 정규장 종가를 구하지 못했습니다. 기사 두 곳으로 확인하세요.')
def us_daily(sym):
    return cached(f'us_{sym}',lambda:{iso(x['localDate']):float(x['closePrice']) for x in json.loads(get(f'https://api.stock.naver.com/chart/foreign/item/{sym}/day?startDateTime=201501010000&endDateTime=203012310000'))})
def index(path):
    def f():
        u=lambda p: json.loads(get(f'https://api.stock.naver.com/marketindex/{path}/prices?page={p}&pageSize=60'))
        with ThreadPoolExecutor(6) as ex: pages=list(ex.map(u,range(1,51)))
        return {x['localTradedAt'][:10]:num(x['closePrice']) for d in pages if isinstance(d,list) for x in d}
    return cached(path.replace('/','_'),f)
def first(s,day):
    k=min((k for k in s if k>=day),default=None)
    if k is None or min(s)>day: raise SystemExit(f'{day} 자료가 없습니다(자료 시작 {min(s)}).')
    return k
def last(s,zone=KST,close='15:35'):
    """마지막 확정 종가일. 오늘 장이 아직 안 끝났으면 앞 거래일을 쓴다."""
    n=NOW.astimezone(zone); e=max(s)
    return max(k for k in s if k<e) if e==n.date().isoformat() and f'{n:%H:%M}'<close else e
def pair(s,day,**k):
    a,e=first(s,day),last(s,**k)
    if a>e: raise SystemExit(f'{day}은 아직 확정된 종가가 없습니다.')
    return a,e
def compare(day,syms,base=True):
    R=[]
    t=(D.date.fromisoformat(day)+D.timedelta(1)).isoformat()
    b=json.loads(get(f'https://api.upbit.com/v1/candles/days?market=KRW-BTC&count=1&to={t}T00:00:00Z'))[0]
    assert b['candle_date_time_kst'][:10]==day,b['candle_date_time_kst']
    n=json.loads(get('https://api.upbit.com/v1/ticker?markets=KRW-BTC'))[0]
    R.append(('비트코인',day,b['opening_price'],iso(n['trade_date_kst'])+' '+n['trade_time_kst'][:2]+':'+n['trade_time_kst'][2:4],n['trade_price'],1))
    if not base: return [(1000*R[0][4]/R[0][2],)+R[0]]   # 비트코인만
    s=index('metals/M04020000'); k,e=pair(s,day); R.append(('금 1g',k,s[k],e,s[e],1))
    s=krx_daily('KOSPI'); k,e=pair(s,day); R.append(('코스피',k,s[k],e,s[e],1))
    for c in syms:
        if c.isdigit():
            s=krx_daily(c); k,e=pair(s,day); R.append((c,k,krx_close(c,k),e,krx_close(c,e),1))
        else:
            fx=index('exchange/FX_USDKRW'); s=us_daily(c); k,e=pair(s,day,zone=ZoneInfo('America/New_York'),close='16:05')
            f=lambda d: fx[max(x for x in fx if x<=d)]
            R.append((c,k,s[k],e,s[e],f(e)/f(k)))
    return sorted([(1000*r[4]/r[2]*r[5],)+r for r in R],reverse=True)
if __name__=='__main__':
    for i,(x,n,a,p,b,q,_) in enumerate(compare(sys.argv[1],sys.argv[2:]),1):
        print(f'{i}위 {n:8} {a} {p:,.10g} → {b} {q:,.10g} | 1천만 원 → {x:,.0f}만 원')
