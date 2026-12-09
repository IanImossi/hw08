# Wildcat Capital Insights (HW8)

**App:** https://appapppy-ajijnoqpsdztiwxv7oe5hh.streamlit.app/

A multi-page Streamlit app that rebuilds the Assignment 7 Power BI report and adds advisor and client drill-downs. MIS3060, Ian Imossi.

## Pages

| Page | Question it answers | Assignment 7 page |
|---|---|---|
| Growth Overview | Did growth come from markets or new money? | Replaces page 1; adds an AUM trend |
| Segment Detail | How big, profitable and well-performing is each tier? | Replaces page 2; adds a tier comparison |
| Advisor Explorer | How is each advisor doing against the firm? | New |
| Client Explorer | Which clients match, and how is one doing against its benchmark? | New |
| About | What do the numbers mean, and can I trust them? | New |

**Main finding beyond Power BI:** 9 of 25 advisors have a 2024 fee rate 2 bps or more away from the firm's 45.5 bps. That is client mix, not pricing: after adjusting for client tier, no advisor is more than 0.5 bps away. The scorecard shows both gaps so the flag is not misread.

## Run and test locally

```bash
cd hw08
pip install -r requirements.txt pytest
streamlit run streamlit_app.py
pytest -q
```

Test output:

```
................                                                         [100%]
16 passed in 1.43s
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

Claude reviewed the whole `hw08/` folder twice, both times in the Claude desktop app: once while building (7 Dec) and once after deployment (9 Dec). **Neither review was run in Claude Code.**

| # | Finding | Decision |
|---|---|---|
| 1 | **Balances vs. flows:** the Advisor scorecard flagged on the exact fee gap but showed it rounded. Amanda Dudley (2024, +1.993 bps) showed "+2.0 bps" with the flag "In line". Same for Maria Montgomery in 2022 | **Fixed** (9 Dec): `fee_flag()` judges the gap as shown, to 0.1 bps; new test `test_fee_flag_matches_the_rounded_gap_on_screen`. 2024 count is now 9 of 25 advisors, not 8 |
| 2 | **Balances vs. flows checked:** AUM and client counts use the last month only; fees and flows are summed; rates are rebuilt from sums; suspect returns are out of both alpha parts | **No change needed:** covered by the trap, first-year, alpha and tier tests |
| 3 | **Deployment:** the app crashed on Streamlit 1.50 because `st.metric(delta_arrow=...)` needs a newer version | **Fixed** (7 Dec): replaced with a caption |
| 4 | **Deployment:** Streamlit 1.50 shows a deprecation notice for `width="stretch"` on Plotly charts | **Fixed** (7 Dec): `requirements.txt` asks for `streamlit>=1.51` |
| 5 | **Caching:** `get_data()` is cached once for the server, but each session keeps its own copy of the client table in `st.session_state` (10.8 MB) | **Won't fix:** about 90 sessions at once would still fit in Community Cloud's memory, and the copy stops a page from changing the cached data |
| 6 | **Empty states:** Segment Detail compares this year and last year month by month by position, which would crash if a segment were missing a month | **Won't fix:** every year × tier × region has all 12 months (checked); clearing a sidebar filter stops the page before this line |
| 7 | **Data:** 2023 Net Flows include $1.6M dated after the client left | **Won't fix:** the Assignment 6 measure includes it, and the numbers must match. Listed as a limitation; 2024 is not affected |
| 8 | **Fee gaps:** the raw gap flags advisors for their client mix | **Fixed** (7 Dec): added a mix-adjusted gap and a test |

### Independent review (9 Dec)

A second Claude agent that had not seen the earlier work reviewed the whole folder against the assignment, on Claude's request. It ran the tests, compared every total with the raw CSVs, and ran every page through Streamlit's AppTest for each year, tier, region, Client Explorer filter and advisor, on Streamlit 1.68 and 1.51. **No exceptions and no wrong numbers.** It also confirmed the balance, flow, rate, alpha, 2020, caching and deployment rules. Like the first review, it ran in the Claude desktop app, not in Claude Code.

| # | Finding | Decision |
|---|---|---|
| 9 | The test output pasted above had 15 dots but said "16 passed" | **Fixed:** re-pasted from a real run |
| 10 | The About page stopped with a warning when a tier or region was cleared, hiding fixed text that does not depend on the filters | **Fixed:** About shows the filter caption without the empty-state stop (other pages still stop) |
| 11 | The assignment wants the theme file at the repository root | **No change needed:** the app is deployed from the `hw08` repository, so `hw08/.streamlit/config.toml` is already at its root |
| 12 | The review was not run in Claude Code, which Part F.2 asks for | **Won't fix:** not run in Claude Code before the deadline; stated here so it is not hidden |
| 13 | The About summary is logged as used without edits, but Part F.3 asks for an edited summary | **Open:** see the AI log |

Also checked on 9 Dec: 400 page and filter combinations (every year × tier × region, plus the defaults) ran with no errors, and clearing a filter shows a warning on every page.

## Known limitations

- Synthetic data for a fictional firm.
- Market Change is a residual: it includes fees debited, dividends and the balances of clients who left.
- Suspect returns (148 of 2,325 clients in December 2024) are excluded from alpha, but their AUM still counts.
- About 6% of 2024 client-months have no fee record.
- There is no risk profile filter on Growth Overview (see `spec.md`).
- Client Explorer filters reset when you leave the page.
