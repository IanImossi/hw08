# Wildcat Capital Insights (HW8)

**App:** (https://appapppy-zb39vfjr4q9wmvkpxd4ams.streamlit.app/)

A multi-page Streamlit app that rebuilds the Assignment 7 Power BI report and adds advisor and client drill-downs. MIS3060, Ian Imossi.

## Pages

| Page | Question it answers | Assignment 7 page |
|---|---|---|
| Growth Overview | Did growth come from markets or new money? | Replaces page 1; adds an AUM trend |
| Segment Detail | How big, profitable and well-performing is each tier? | Replaces page 2; adds a tier comparison |
| Advisor Explorer | How is each advisor doing against the firm? | New |
| Client Explorer | Which clients match, and how is one doing against its benchmark? | New |
| About | What do the numbers mean, and can I trust them? | New |

**Main finding beyond Power BI:** 8 of 25 advisors have a 2024 fee rate 2 bps or more away from the firm's 45.5 bps. That is client mix, not pricing: after adjusting for client tier, no advisor is more than 0.5 bps away. The scorecard shows both gaps so the flag is not misread.

## Run and test locally

```bash
cd hw08
pip install -r requirements.txt pytest
streamlit run streamlit_app.py
pytest -q
```

Test output:

```
...............                                                          [100%]
15 passed in 1.45s
```

## App check: 2024, all tiers, all regions

| On screen | Page | App | Assignment 6 value | Assignment 7 Power BI | Match |
|---|---|---|---:|---:|---|
| Ending AUM | Growth Overview | $12.73B | 12,729,572,078.86 | $12,729,572,078.86 | ✓ |
| AUM YoY % | Growth Overview | 19.6% | 19.58% | 19.6% | ✓ |
| Organic Growth | Growth Overview | 0.73% | 0.73% | 0.73% | ✓ |
| UHNW Fee Yield | Segment Detail | 36.14 bps | 36.14 | 36.14 | ✓ |

Assignment 6 values are from `hw06/reports/measure_reconciliation.csv`. Power BI values are from the report screenshots in `design/`. The Power BI fee yield is on page 2, drilled through to UHNW.

## Review findings

Claude reviewed the folder in the Claude desktop app session that wrote the code. **This was not Claude Code.** TODO: run Claude Code on `hw08/` (prompt 2 in `claude/ai_use_log.md`) and add its findings here.

| # | Finding | Decision |
|---|---|---|
| 1 | The app crashed on Streamlit 1.50: `st.metric(delta_arrow=...)` needs a newer version | **Fixed:** replaced with a caption |
| 2 | Streamlit 1.50 shows a yellow deprecation notice for `width="stretch"` on Plotly charts. 1.51 does not | **Fixed:** `requirements.txt` asks for `streamlit>=1.51` |
| 3 | The raw fee gap flags advisors for their client mix | **Fixed:** added a mix-adjusted gap and a test |
| 4 | Blue meant "total" in the waterfall but "net flows" in the bars beside it | **Fixed:** blue is net flows in both |
| 5 | 2023 Net Flows include $1.6M dated after the client left | **Won't fix:** the Assignment 6 measure includes it, and the numbers must match. Listed as a limitation; 2024 is not affected |
| 6 | `st.cache_data` hands each rerun a copy of the 129,547-row client table | **Won't fix:** about 11 MB, and the copy protects the cache from being changed by a page |

Also checked: 400 page and filter combinations (every year × tier × region, plus the defaults) ran with no errors, and clearing a filter shows a warning on every page.

## Known limitations

- Synthetic data for a fictional firm.
- Market Change is a residual: it includes fees debited, dividends and the balances of clients who left.
- Suspect returns (148 of 2,325 clients in December 2024) are excluded from alpha, but their AUM still counts.
- About 6% of 2024 client-months have no fee record.
- There is no risk profile filter on Growth Overview (see `spec.md`).
- Client Explorer filters reset when you leave the page.
