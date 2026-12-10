"""같은 질문, 다른 날짜, 다른 답.

"삼성전자의 가장 최근 매출은?" 이라는 질문의 답은 묻는 날짜에 따라 다릅니다.
asof 에 날짜를 넣으면 그날까지 공시된 값만 돌아옵니다.
"""
from a4a import get, won

for day in ["2026-03-02", "2026-05-01", "2026-08-01", "2026-12-01"]:
    df = get("/v1/fundamentals", asof=day, stock_codes="005930", items="revenue")
    row = df.iloc[0]
    print(f"{day} 에 물으면 → {row['period_end']} 결산 {row['period_type']:>2} 누적 매출 {won(row['value'])}"
          f" · 쓸 수 있게 된 날 {row['valid_from']}")
