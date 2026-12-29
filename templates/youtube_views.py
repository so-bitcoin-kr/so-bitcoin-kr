"""그래서비트 유튜브 쇼츠의 조회수와 좋아요를 공개 피드에서 읽습니다(로그인 불필요, 최근 15편까지).

2026-12-29 21:21에 Wonki 님이 허용된 웹사이트에 www.youtube.com을 추가해 셸에서 바로 받아집니다.
사용: python3 templates/youtube_views.py
"""
import re
import urllib.request
from datetime import datetime, timedelta, timezone

URL = "https://www.youtube.com/feeds/videos.xml?channel_id=UCc8j_Me7sB-dBMa6mdjBivA"
KST = timezone(timedelta(hours=9))


def views():
    xml = urllib.request.urlopen(URL, timeout=20).read().decode("utf-8")
    out = []
    for e in re.findall(r"<entry>.*?</entry>", xml, re.S):
        def pick(p, d="0"):
            m = re.search(p, e)
            return m[1] if m else d
        out.append({
            "id": pick(r"<yt:videoId>([^<]+)"),
            "게시": datetime.fromisoformat(pick(r"<published>([^<]+)")).astimezone(KST),
            "제목": pick(r"<title>([^<]+)"),
            "조회": int(pick(r'<media:statistics views="(\d+)"')),
            "좋아요": int(pick(r'<media:starRating count="(\d+)"')),
        })
    return out


if __name__ == "__main__":
    now = datetime.now(KST)
    print(f"{now:%m/%d %H:%M} 확인")
    for v in views():
        h = (now - v["게시"]).total_seconds() / 3600
        print(f'{v["게시"]:%m/%d %H:%M} ({h:.1f}시간 전) 조회 {v["조회"]} 좋아요 {v["좋아요"]} | {v["제목"]} | https://www.youtube.com/shorts/{v["id"]}')
