# 비교 편(화·토)에 쓰는 금·주식 값 → kit/mkt.js. 비트코인은 px.js의 현재가로 계산한다. python3 kit/mkt.py
import sys,json; sys.path.insert(0,'/home/claude/so-bitcoin-kr/templates'); from compare_1000 import compare
def g(day,syms): return {r[1]:{'v':round(r[0],1),'a':r[2],'p':r[3],'b':r[4],'q':r[5]} for r in compare(day,syms)}
T=g('2022-11-30',['035720','NVDA.O']); S=g('2021-02-09',['TSLA.O'])
M={'tue':{'nv':T['NVDA.O'],'gold':T['금 1g'],'kakao':T['035720'],'btc':T['비트코인']},'sat':{'gold':S['금 1g'],'tsla':S['TSLA.O'],'btc':S['비트코인']}}
open('/home/claude/w3/week1228/kit/mkt.js','w').write('const M=%s;\n'%json.dumps(M,ensure_ascii=False)); print(json.dumps(M,ensure_ascii=False,indent=0))
