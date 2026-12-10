"""미래 정보가 섞이면 고르는 종목이 달라진다.

2020년 첫 거래일에 ROA 상위 20개를 고르는 전략을 두 가지 방법으로 만듭니다.

  흔한 방법   지금 상장된 회사 목록 + 2019년 결산 값.  2019년 결산은 2020년 3월에야 공시됩니다.
  시점 정합   그날 상장돼 있던 회사 목록 + 그날까지 공시된 값.

주가는 쓰지 않습니다. 두 방법이 고른 종목이 얼마나 다른지만 셉니다.
"""
from datetime import date

from a4a import get, get_many

DAY = "2020-01-02"
FISCAL_END = "2019-12-31"
TOP = 20
MIN_ASSETS = 100_000_000_000  # 자산 1,000억 원 이상만


def top_by_roa(df):
    """항목이 세로로 온 표를 회사별 가로 표로 바꿔 ROA 상위를 고릅니다."""
    roa = df[df["item"] == "roa_ttm"].set_index("corp_code")["ratio"]
    assets = df[df["item"] == "total_assets"].set_index("corp_code")["value"]
    info = df.drop_duplicates("corp_code").set_index("corp_code")[["stock_code", "corp_name"]]
    table = info.assign(roa=roa, assets=assets).dropna()
    table = table[table["assets"] >= MIN_ASSETS]
    return table.sort_values("roa", ascending=False).head(TOP)


today = date.today().isoformat()
listed_now = get("/v1/universe", asof=today)
listed_now = listed_now[~listed_now["is_financial"]]

# 흔한 방법: 지금 상장사, 지금 데이터에서 2019년 결산 값을 꺼냄
naive_raw = get_many("/v1/fundamentals", listed_now["stock_code"], asof=today,
                     items="roa_ttm,total_assets", latest_only="false")
naive_raw = naive_raw[naive_raw["period_end"] == FISCAL_END]
naive = top_by_roa(naive_raw)
known_after = naive_raw[naive_raw["corp_code"].isin(naive.index) & (naive_raw["item"] == "roa_ttm")]
known_after = (known_after["valid_from"] > DAY).sum()

# 시점 정합: 그날 상장사, 그날까지 공시된 값
listed_then = get("/v1/universe", asof=DAY)
listed_then = listed_then[~listed_then["is_financial"]]
pit_raw = get("/v1/fundamentals", asof=DAY, items="roa_ttm,total_assets")
pit_raw = pit_raw[pit_raw["corp_code"].isin(listed_then["corp_code"])]
pit = top_by_roa(pit_raw)

same = naive.index.intersection(pit.index)
gone = pit.index.difference(listed_now["corp_code"])

print(f"{DAY} ROA 상위 {TOP}개")
print(f"두 방법이 똑같이 고른 종목 {len(same)}개 · 서로 다른 종목 {TOP - len(same)}개")
print(f"흔한 방법이 고른 {TOP}개 중 그날에는 아직 공시되지 않은 값을 쓴 종목 {known_after}개")
print(f"시점 정합이 고른 {TOP}개 중 지금은 상장 목록에 없는 종목 {len(gone)}개")
print()
both = naive.reset_index(drop=True)[["corp_name", "roa"]].rename(columns={"corp_name": "흔한 방법", "roa": "ROA"})
both["시점 정합"] = pit.reset_index(drop=True)["corp_name"]
both["ROA "] = pit.reset_index(drop=True)["roa"]
print(both.to_string(index=False, float_format=lambda v: f"{v:.1%}"))
