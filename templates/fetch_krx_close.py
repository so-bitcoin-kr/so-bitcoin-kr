#!/usr/bin/env python3
"""국내 주식의 특정 날짜 종가(공개 저장소 FinanceData/fdr_krx_data_cache, 2026-03-08~).
사용: python3 fetch_krx_close.py 2026-12-24 005930 000660
저장소에 없는 날(그 이전 날짜 등)은 기사 두 곳 이상으로 확인한다."""
import csv,io,subprocess,sys
B='https://raw.githubusercontent.com/FinanceData/fdr_krx_data_cache/refs/heads/master/data/listing/krx/'
day,codes=sys.argv[1],sys.argv[2:]
t=subprocess.run(['curl','-sS','-m','40',f'{B}{day}.csv'],capture_output=True).stdout.decode('utf-8-sig')
if t.startswith('404'): sys.exit(f'{day}: 저장소에 없음')
R={r['Code']:r for r in csv.DictReader(io.StringIO(t))}
for c in codes: print(day,c,R[c]['Name'],int(R[c]['Close']) if c in R else '없음')
