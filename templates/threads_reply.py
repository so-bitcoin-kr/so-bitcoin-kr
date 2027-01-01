#!/usr/bin/env python3
"""다른 사람의 비트코인 글에 달 스레드 답글용 숫자와 문장. threads_daily.py와 같은 폴더에서 실행한다.
사용: python3 threads_reply.py          오늘 숫자 목록과, 시세 글에 그대로 달 수 있는 문장 두 개
숫자는 모두 업비트 원화 시세로 계산한다. 전망, 매수·매도, 남의 손실을 건드리는 말은 넣지 않는다."""
import datetime as D
from threads_daily import get,days,PEAK,PAST,man
def main():
    k=get('ticker?markets=KRW-BTC')[0]; P=k['trade_price']; t=(D.datetime.now(D.timezone.utc)+D.timedelta(hours=9)); T=t.date()
    C=days(T,400); ds=sorted(C); o=lambda d:C[d]['opening_price']; v=lambda base:int(1000*P/base+.5)
    w=lambda p:f'{p/1e4:,.0f}만 원'; md=lambda d:f'{d.month}월 {d.day}일'
    def ago(y):
        try: d=T.replace(year=T.year-y)
        except ValueError: d=T.replace(year=T.year-y,day=28)
        return d,(C[d] if d in C else days(d,1)[d])['opening_price']
    A={y:ago(y) for y in (1,2,3,5)}; yr=[d for d in ds if A[1][0]<=d<T]              # 최근 1년(오늘 빼고)
    ch=[C[d]['trade_price']/C[d]['opening_price']-1 for d in yr]; up=sum(c>0 for c in ch); dn=sum(c<0 for c in ch); big=sum(abs(c)>=.05 for c in ch)
    m=[d for d in ds if d>=T-D.timedelta(30)]; lo=min(m,key=lambda d:C[d]['low_price']); hi=max(m,key=lambda d:C[d]['high_price'])
    n=(T-PEAK[0]).days; pk=PEAK[1]; off=(1-P/pk)*100; wk=o(T-D.timedelta(7)); ny=D.date(T.year,1,1)
    buy=[d for d in ds if d.day==25 and d<T][-12:]; dca=int(sum(1000/12*P/o(d) for d in buy)+.5); one=v(o(buy[0]))
    F=[f'지금 {w(P)}, 일주일 전 오전 9시보다 {(P/wk-1)*100:+.1f}%',
       f'올해 1월 1일 오전 9시에 산 1천만 원 → {v(o(ny))}만 원' if ny in C and T>ny else None,
       f'최고점({PEAK[0].year}년 {md(PEAK[0])})보다 {off:.1f}% 낮음, 최고점에 산 1천만 원 → {man(P,pk)}만 원, {n}일째, 본전까지 {pk/P:.1f}배',
       '지난 두 번 최고점에 산 사람이 본전까지 걸린 날: '+', '.join(f'{y}년 {a[2]:,}일' for y,a in PAST.items()),
       *[f'{y}년 전 오늘 오전 9시에 산 1천만 원 → {v(p):,}만 원' for y,(d,p) in A.items()],
       f'최근 30일 제일 쌌던 날 {md(lo)} {w(C[lo]["low_price"])}, 제일 비쌌던 날 {md(hi)} {w(C[hi]["high_price"])}',
       f'최근 1년(오늘 빼고 {len(yr)}일) 오른 날 {up}일, 떨어진 날 {dn}일, 하루 5% 넘게 움직인 날 {big}일',
       f'최근 12달 매달 25일에 나눠 산 1천만 원 → {dca}만 원, 첫 달 25일에 한 번에 산 1천만 원 → {one}만 원',
       '매일 3배를 맞추는 상품: 비트코인이 하루 10% 빠지고 다음 날 제자리로 오면 비트코인은 1천만 원 그대로, 3배는 933만 원 (수수료 뺌)']
    print(f'[오늘 숫자] {T} {t:%H:%M} 업비트 기준, 수수료·세금 뺌'); print('\n'.join('- '+x for x in F if x))
    x3=f'1년 전 오늘 1천만 원 샀으면 지금 {v(A[1][1]):,}만 원, 3년 전 오늘이면 {v(A[3][1]):,}만 원임.'
    half=abs(up-dn)/(up+dn)<.1
    S=[f'일주일 전 아침에 1천만 원 샀으면 지금 {v(wk):,}만 원임.',x3,
       f'최근 1년 동안 오른 날이 {up}일, 떨어진 날이 {dn}일임. '+('거의 반반인데 ' if half else '')+f'1천만 원은 {v(A[1][1]):,}만 원 됨.',
       f'하루에 5% 넘게 움직인 날이 최근 1년에 {big}일임. 한 달에 {big/12:.0f}번꼴.',
       f'최고점보다 {off:.0f}% 낮은 자리임. 본전 되려면 지금 값의 {pk/P:.1f}배가 돼야 함.',
       f'최근 30일 제일 쌌던 날은 {md(lo)} {w(C[lo]["low_price"])}, 제일 비쌌던 날은 {md(hi)} {w(C[hi]["high_price"])}임.',
       f'최근 12달 동안 매달 25일에 나눠 샀으면 1천만 원이 {dca}만 원, 첫 달에 한 번에 샀으면 {one}만 원임.']
    d=T.weekday(); print('\n[시세 글에 그대로 달 문장]')
    for i,x in enumerate((S[d],S[(d+3)%7]),1): print(f'({i}) {x} (업비트 기준, 수수료 뺌)')
if __name__=='__main__': main()
