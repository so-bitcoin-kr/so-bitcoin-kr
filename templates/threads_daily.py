#!/usr/bin/env python3
"""스레드 아침 한 줄 시리즈: '비트코인 최고점에 1천만 원 샀다면 오늘로 N일째'.
사용: python3 threads_daily.py                        오늘 글 (업비트 현재가)
      python3 threads_daily.py 2027-01-09 66716000    날짜와 가격을 넣어 미리보기
출력: [확인용] 줄 다음에 === 사이가 올릴 글이다. 시세가 이상하거나 본전이 오면 글을 만들지 않고 멈춘다(종료 코드 1).
기준: 업비트 원화 최고가에 산 1천만 원. 지난 두 번과의 비교는 같은 일째의 오전 9시 시가. 수수료·세금 제외.
전망이나 매수·매도 표현은 넣지 않는다. 문장은 2027-01-01에 승인받은 틀이라 여기서만 고친다."""
import datetime as D,json,subprocess,sys,time
PEAK=(D.date(2025,10,9),179869000)                       # 업비트 원화 최고가
PAST={'2018':(D.date(2018,1,6),28885000,1085),'2021':(D.date(2021,11,9),82700000,841)}  # 산 날, 최고가, 본전까지 걸린 날
API='https://api.upbit.com/v1/'
def get(path):
    for i in range(4):
        r=subprocess.run(['curl','-sS','-f','-m','20',API+path],capture_output=True,text=True)
        if r.returncode==0:
            try: return json.loads(r.stdout)
            except ValueError: pass
        time.sleep(1.5*(i+1))
    raise SystemExit('업비트 시세를 받지 못했습니다: '+(r.stderr.strip() or '응답 이상'))
def days(to,count):                                      # to(그날 포함)까지 count일의 일봉
    t=(to+D.timedelta(1)).isoformat(); out=[]
    while count>0:
        d=get(f'candles/days?market=KRW-BTC&count={min(count,200)}&to={t}T00:00:00Z'); out+=d; count-=200
        if count>0: t=d[-1]['candle_date_time_utc'][:10]; time.sleep(.15)
    return {D.date.fromisoformat(c['candle_date_time_kst'][:10]):c for c in out}
man=lambda price,peak: int(1000*price/peak+.5)           # 1천만 원이 지금 몇만 원인지
def build(today,price,preview=False):
    buy,peak=PEAK; n=(today-buy).days; C=days(today-D.timedelta(1),n-1 if n>1 else 1)   # 산 다음 날부터 어제까지
    C={k:v for k,v in C.items() if buy<k<today}
    if len(C)<n-2 and not preview: raise SystemExit(f'일봉이 모자랍니다: {len(C)}일')
    prev=C[max(C)]['trade_price']
    if abs(price/prev-1)>.2: raise SystemExit(f'현재가 {price:,.0f}원이 어제 종가 {prev:,.0f}원과 20% 넘게 다릅니다. 확인이 필요합니다.')
    if price>=peak or max(c['high_price'] for c in C.values())>=peak: raise SystemExit('본전이 왔습니다. 정해 둔 글을 올리지 말고 알려 주세요.')
    now=man(price,peak); w=today.weekday()
    def past(y):
        d,p,be=PAST[y]; v=man(days(d+D.timedelta(n),1)[d+D.timedelta(n)]['opening_price'],p)
        return f'{y}년 최고점 때는 {n}일째에 {v}만 원이었고, {be:,}일째에 본전 왔음.'
    if w==0:
        k=now-man(C[today-D.timedelta(7)]['opening_price'],peak)
        x='일주일 전이랑 거의 같음.' if k==0 else f'일주일 전보다 {abs(k)}만 원 {"늘었음" if k>0 else "줄었음"}.'
    elif w==1: x=past('2018')
    elif w==2: x=f'본전 되려면 지금 값의 {peak/price:.1f}배가 돼야 함.'
    elif w==3: x=past('2021')
    elif w==4:
        lo=min(C,key=lambda k:C[k]['low_price']); y='' if lo.year==today.year else '작년 ' if lo.year==today.year-1 else f'{lo.year}년 '
        x=f'그동안 제일 적었던 날은 {y}{lo.month}월 {lo.day}일, {man(C[lo]["low_price"],peak)}만 원이었음.'
    elif w==5: x='지난 두 번은 1,085일, 841일 만에 본전 왔음. 이번엔 올까, 안 올까?'
    else: x=f'산 코인은 그대로 {1e7/peak:.4f}개임. 바뀐 건 값뿐임.'
    t=[f'비트코인 최고점에 1천만 원 샀다면 오늘로 {n}일째.\n지금 {now}만 원임.',x]
    if today==D.date(2027,1,2): t.append('오늘부터 매일 아침 얼마인지 적어 봄.')
    t.append('업비트 기준, 수수료·세금 뺌. 과거 가격이 미래 수익을 보장하지 않음. 정보 제공용이고 투자 권유 아님.')
    return n,now,prev,'\n\n'.join(t)
if __name__=='__main__':
    if len(sys.argv)==3: today,price=D.date.fromisoformat(sys.argv[1]),float(sys.argv[2])
    else:
        k=get('ticker?markets=KRW-BTC')[0]; price=k['trade_price']; now=D.datetime.now(D.timezone.utc); today=(now+D.timedelta(hours=9)).date()
        age=now.timestamp()-k['trade_timestamp']/1000
        if age>600: raise SystemExit(f'마지막 체결이 {age/60:.0f}분 전입니다. 거래가 멈췄는지 확인이 필요합니다.')
    n,v,prev,text=build(today,price,len(sys.argv)==3)
    print(f'[확인용] {today} / {n}일째 / 비트코인 {price:,.0f}원 / 어제 종가 {prev:,.0f}원 / 1천만 원 → {v}만 원 / 글 {len(text)}자'); print('==='); print(text); print('===')
