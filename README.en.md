[한국어](README.md) · English

# A4A API examples

Python examples for the A4A API, which returns financial statements and filings of Korean listed companies **as they were known on a given date**.

It covers KOSPI and KOSDAQ companies and keeps those that were later delisted. It is built for quant backtesting, factor research on financial statements and analysis of DART filings.

Backtests usually drift from live results for two reasons.

- **Look-ahead bias**: using financial figures that had not been filed yet on that date
- **Survivorship bias**: running the past on today's list of companies, so delisted companies silently disappear

The examples below show how large these two effects are, with real numbers.

- Service site, in Korean: https://a4a.kr
- Guide for AI agents, in Korean: https://api.a4a.kr/llms.txt
- MCP server to connect your AI directly: https://github.com/spctarm07/a4a-mcp

The service and its documentation are written in Korean. The scripts print Korean text, so this page restates their results in English.

## Setup

```bash
pip install -r requirements.txt
export KRPIT_API_KEY=your_key
```

Keep the key in an environment variable. Do not write it into code or commit it.

## Examples

### 1. Same question, different date, different answer — `01_asof.py`

Pass a date as `asof` and you get only what had been filed by that date. The script asks for Samsung Electronics revenue on four dates.

| Asked on | Latest period available | Cumulative revenue | Usable from |
|---|---|---|---|
| 2026-03-02 | Q3 ending 2025-09-30 | KRW 239.77 trillion | 2025-11-17 |
| 2026-05-01 | Full year ending 2025-12-31 | KRW 333.61 trillion | 2026-03-11 |
| 2026-08-01 | Q1 ending 2026-03-31 | KRW 133.87 trillion | 2026-05-18 |
| 2026-12-01 | Q3 ending 2026-09-30 | KRW 500.63 trillion | 2026-11-17 |

On March 2 the full-year report was not out yet. A fiscal period being over does not mean its numbers were available.

### 2. Before and after a restatement — `02_restatement.py`

The same fiscal period returns different values depending on the date you ask. Values from before a restatement are kept, not overwritten.

| Asked on | Daewoo Shipbuilding & Marine Engineering, 2015 net income | Filing number | Usable from |
|---|---|---|---|
| 2016-04-15 | KRW −3.31 trillion | 20160330004251 | 2016-03-31 |
| 2017-06-01 | KRW −2.21 trillion | 20170511004419 | 2017-05-12 |

### 3. Counting the companies that disappeared — `03_survivorship.py`

- Companies listed on 2016-01-04: 1,827
- Of those, no longer on today's listed roster: 256, which is 14.0%

If you run 2016 on today's list of companies, all of these drop out.

### 4. Look-ahead changes which stocks you pick — `04_lookahead_picks.py`

The script picks the top 20 companies by ROA on the first trading day of 2020, in two ways.

- Common approach: today's list of companies with fiscal 2019 figures
- Point-in-time: the companies listed on that day with the figures filed by that day

Results for 2020-01-02:

- Picked by both: 12 stocks. Different: 8 stocks.
- Of the 20 picked by the common approach, 20 used figures that had not been filed yet on that day.
- Of the 20 picked point-in-time, 2 are no longer listed today.

The gap shows up even without prices. To compare returns, join your own price data.

### 5. PBR with your own prices — `05_pbr_with_your_prices.py`

The A4A API does not provide prices. Take prices from your broker's data and join them with the book value per share that was known on each date.

| Date | Ticker | BPS in KRW | BPS period | Usable from |
|---|---|---|---|---|
| 2025-06-02 | 005930 | 57,951 | 2024-12-31 | 2025-03-12 |
| 2025-06-02 | 005380 | 413,568 | 2024-12-31 | 2025-03-13 |
| 2025-06-02 | 000660 | 107,256 | 2024-12-31 | 2025-03-20 |
| 2026-06-01 | 005930 | 63,997 | 2025-12-31 | 2026-03-11 |
| 2026-06-01 | 000660 | 171,751 | 2025-12-31 | 2026-03-18 |
| 2026-06-01 | 005380 | 439,541 | 2025-12-31 | 2026-03-19 |

Give it a price file with three columns, `date, stock_code, close`, and it adds a PBR column.

```bash
python 05_pbr_with_your_prices.py my_prices.csv
```

## Plans and the examples

Each plan covers a different set of companies and dates. To get the results shown above you need the plan listed here.

| Example | Plan needed | With a free key |
|---|---|---|
| 1 | Plus or higher | Values filed in the last 12 weeks are hidden, so the last row shows the previous quarter |
| 2, 3, 5 | Free | Same results |
| 4 | Research billed yearly, or All-in-one | Picks within the 50 sample companies and the companies you chose |

- All-in-one runs every example as shown.
- On the free plan and Plus, past-date queries on financials cover the 50 sample companies and 20 companies of your choice. Research covers every company. The list of companies listed on a past date is complete even with a free key.
- Example 4 downloads several years of values for every company. On the research plan billed monthly it stops partway because it exceeds the daily row limit.

When a plan leaves some rows out, the examples print one line starting with `[알림]`, which means notice.

## Good to know

- The source is OpenDART, the disclosure system of Korea's Financial Supervisory Service.
- No prices, volume, market capitalization or analyst estimates.
- No financial statements for banks, insurers or securities firms.
- Amounts are in Korean won. Income statement and cash flow items are cumulative for the fiscal year. Use the `_q` items for a single quarter and the `_ttm` items for the trailing four quarters.
- Handle tickers as text so the leading zeros are kept.
- This is not investment advice. The data is for reference, and investment decisions and their results are the user's responsibility.

## Using it with an AI agent

Have your AI agent read `https://api.a4a.kr/llms.txt`, then ask something like this.

> Using the A4A API, build a backtest stock list: on the first trading day of each year from 2016, pick the top 20 non-financial companies by ROA among those listed on that day. Include companies that were later delisted, and use only values known on that day. I will add prices from my broker's data.
