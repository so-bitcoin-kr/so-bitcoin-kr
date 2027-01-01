# 스레드용 이미지(표지 가운데 3:4)와 글을 만든다. python3 kit/threads.py
# 숫자는 captions.py와 같은 kit/px.js 값을 쓴다. 영상 대신 이미지를 쓰는 이유: Buffer에 스레드용 AI 표시 기능이 없음
import runpy,json
from PIL import Image
B='/home/claude/w3/week1228/'; g=runpy.run_path(B+'kit/captions.py'); f,dn=g['f'],g['dn']
risk='과거 가격이 미래 수익을 보장하지 않음. 정보 제공용이고 투자 권유 아님.'  # 2027-01-01부터 스레드만 ~임·~음 말투
X=json.load(open(B+'threads_approved.json',encoding='utf-8'))   # 숫자가 없는 편(수·토)은 승인본 그대로
X['tue']=f'''비트코인 최고점에 1천만 원 샀다면, 지금 {f(g['T'])}만 원임. ({dn(g['T'])})

지난 두 번은 본전 왔음. 2018년은 2년 11개월, 2021년은 2년 3개월 걸림.
이번엔 1년 2개월째인데 아직임. 지금 값의 {g['pk']/g['P']:.1f}배가 돼야 본전.

언제 샀어?

업비트 기준, 수수료·세금 뺌. {risk}'''
X['thu']=f'''비트코인 월급날마다 나눠 샀다면, 올해 1천만 원이 {f(g['A'])}만 원 됐음. ({dn(g['A'])})
1월 1일에 한 번에 샀다면 {f(g['one'])}만 원임. ({dn(g['one'])})

나눠 사서 덜 잃었지만 그래도 손해임.

월급날 며칠이야?

매달 25일 오전 9시 업비트 기준, 수수료·세금 뺌. {risk}'''
X['fri']=f'''비트코인 사상 처음으로 2년 연속 떨어졌음.

2025년 ▼{100-g['y26']/g['y25']*100:.1f}%
2026년 ▼{100-g['Y']/g['y26']*100:.1f}%

전에는 떨어진 다음 해마다 올랐음. 이번에 처음 깨짐.
2025년 1월 1일에 산 1천만 원, 지금 {f(g['V'])}만 원임.

내년 1월 1일엔 지금보다 높을까, 낮을까?

매년 1월 1일 오전 9시 업비트 기준(2014·2015년은 달러), 수수료·세금 뺌. {risk}'''
for k,v in X.items(): assert len(v)<500,(k,len(v))
json.dump(X,open(B+'threads.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
for d in ('mon','tue','thu','fri','sat'):
    im=Image.open(B+d+'/cover.jpg').convert('RGB'); W,H=im.size; im.crop((0,H//8,W,H*7//8)).save(B+d+'/threads.jpg',quality=93)
print('스레드 글과 이미지 완료',{k:len(v) for k,v in X.items()})
