"""사라진 회사 세기.

"지금 상장된 회사"로 과거를 돌리면 그 사이 상장폐지된 회사가 빠져 수익률이 실제보다 좋게 나옵니다.
/v1/universe 는 그날 상장돼 있던 회사를 그대로 돌려줍니다.
"""
from datetime import date

from a4a import get

THEN = "2016-01-04"
then = get("/v1/universe", asof=THEN)
now = get("/v1/universe", asof=date.today().isoformat())

gone = then[~then["corp_code"].isin(now["corp_code"])]
print(f"{THEN} 에 상장돼 있던 회사 {len(then):,}곳")
print(f"그중 지금 상장 목록에 없는 회사 {len(gone):,}곳 · {len(gone) / len(then):.1%}")
print()
print("몇 곳만 보면:")
print(gone[["stock_code", "corp_name", "market"]].head(10).to_string(index=False))
