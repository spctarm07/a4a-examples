"""정정공시 전과 후.

대우조선해양은 2015년 순손실을 2016년 3월에 공시했고, 2017년 5월에 정정했습니다.
2016년에 백테스트를 돌린다면 그때 시장이 보던 숫자는 정정 전 값입니다.
"""
from a4a import get, won

for day in ["2016-04-15", "2017-06-01"]:
    df = get("/v1/fundamentals", asof=day, stock_codes="042660", items="net_income", latest_only="false")
    row = df[df["period_end"] == "2015-12-31"].iloc[0]
    print(f"{day} 기준 {row['corp_name']} 2015년 순이익 {won(row['value'])}"
          f" · 공시 접수번호 {row['rcept_nos']} · 쓸 수 있게 된 날 {row['valid_from']}")
