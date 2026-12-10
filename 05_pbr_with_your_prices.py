"""내 주가와 합쳐 PBR 계산하기.

A4A API 는 주가를 주지 않습니다. 주가는 쓰시는 증권사 데이터에서 가져오고, 여기서는 그날 알 수 있던 BPS 를 받아 합칩니다.

  python 05_pbr_with_your_prices.py                # BPS 만 보여 줍니다
  python 05_pbr_with_your_prices.py my_prices.csv  # PBR 까지 계산합니다

주가 파일은 date, stock_code, close 세 칸이면 됩니다. 종목코드는 앞자리 0 을 살려 문자로 두세요.
"""
import sys

import pandas as pd

from a4a import get

DAYS = ["2025-06-02", "2026-06-01"]
CODES = ["005930", "000660", "005380"]


def bps_asof(day):
    df = get("/v1/per-share", asof=day, stock_codes=CODES)
    df = df[df["metric"] == "bps"][["stock_code", "period_end", "value", "valid_from"]]
    return df.rename(columns={"value": "bps", "period_end": "bps_period"}).assign(date=day)


bps = pd.concat(bps_asof(day) for day in DAYS)
bps["bps"] = bps["bps"].round(0)

if len(sys.argv) < 2:
    print(bps[["date", "stock_code", "bps", "bps_period", "valid_from"]].to_string(index=False))
    print("\n주가 파일을 주면 PBR 칸이 붙습니다.")
else:
    prices = pd.read_csv(sys.argv[1], dtype={"stock_code": str})
    df = prices.merge(bps, on=["date", "stock_code"])
    df["pbr"] = (df["close"] / df["bps"]).round(2)
    print(df[["date", "stock_code", "close", "bps", "pbr"]].to_string(index=False))
