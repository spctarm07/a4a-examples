"""A4A API를 부르는 작은 도우미.

키는 환경변수 KRPIT_API_KEY 에서만 읽습니다. 코드나 파일에 키를 적지 마세요.
"""
import os
import sys
import time

import pandas as pd
import requests

BASE = "https://api.a4a.kr"


def get(path, **params):
    """주소 하나를 불러 표(DataFrame)로 돌려줍니다. 여러 값은 리스트로 주면 쉼표로 이어 보냅니다."""
    key = os.environ.get("KRPIT_API_KEY")
    if not key:
        sys.exit("환경변수 KRPIT_API_KEY 에 API 키를 넣어 주세요. 키 안내: https://a4a.kr")
    query = {}
    for name, value in params.items():
        if value is None:
            continue
        query[name] = ",".join(value) if isinstance(value, (list, tuple, set)) else value
    for _ in range(6):
        r = requests.get(BASE + path, headers={"X-API-Key": key}, params=query, timeout=120)
        if r.status_code in (429, 503):  # 잠깐 기다렸다 다시
            time.sleep(int(r.headers.get("Retry-After", 2)) + 1)
            continue
        break
    body = r.json()
    if "error" in body:
        sys.exit(f"오류 {r.status_code} {body['error'].get('code')}: {body['error'].get('message')}")
    for note in body.get("hidden", []):  # 요금제 때문에 빠진 것이 있으면 알려 줍니다
        print(f"[알림] {note.get('rows')}줄이 빠졌습니다 — {note.get('reason')}", file=sys.stderr)
    return pd.DataFrame(body["data"])


def get_many(path, codes, size=300, **params):
    """종목이 많을 때 나눠서 부르고 하나로 합칩니다."""
    codes = list(codes)
    parts = [get(path, stock_codes=codes[i:i + size], **params) for i in range(0, len(codes), size)]
    parts = [p for p in parts if not p.empty]
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()


def won(value):
    """원 단위 숫자를 조·억 원으로 읽기 쉽게."""
    if value is None or pd.isna(value):
        return "-"
    sign = "-" if value < 0 else ""
    v = abs(float(value))
    if v >= 1e12:
        return f"{sign}{v / 1e12:,.2f}조 원"
    return f"{sign}{v / 1e8:,.0f}억 원"
