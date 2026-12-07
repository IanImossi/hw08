# App spec: Wildcat Capital Insights

The request: *"Give us one app where we can see how the firm, each advisor and each client is doing, and trust the numbers."*

## 1. Users and questions

| Page | Who opens it | The one question it answers |
|---|---|---|
| Growth Overview | Managing director | Did AUM growth come from markets or new money, and in which tiers and regions? |
| Segment Detail | Managing director, segment leads | How big, how profitable and how well-performing is each client tier? |
| Advisor Explorer | Head of advisory, advisors | How is each advisor doing against the firm, and is a fee gap about pricing or client mix? |
| Client Explorer | Advisors | Which clients match my criteria, and is this client beating the benchmark? |
| About | Anyone checking a number | What does this number mean, and can I trust it? |

## 2. Design from Power BI

The same map is in `design/powerbi_to_streamlit_map.md`, next to the screenshots.

**Page 1, Growth Overview** (`powerbi_page1_growth.png`) → app page **Growth Overview**

| Power BI visual | Streamlit element | Keep / change / add |
|---|---|---|
| `year` slicer | `st.selectbox` in the shared sidebar | Keep; now applies to every page |
| `risk_profile` slicer | `st.multiselect` on Client Explorer | **Change:** the monthly table is month × tier × advisor (4,500 rows) and has no risk profile, so this filter moved to the client-level page |
| KPI tables: Ending AUM with YoY, Net Flows, Market Change, Organic Growth Rate | `st.metric` × 4 | **Change:** $B / $M instead of cents |
| Waterfall: Net Flows, Market Change, Total | Plotly floating bars (`go.Bar` with `base`) | **Change:** `go.Waterfall` colors all increases the same, so Net Flows could not keep its blue from the bar charts |
| Dynamic title measure | `growth_title()` | Keep; handles rising, falling and first-year cases |
| Stacked bar by client tier | Plotly stacked bar, sorted, from zero | Keep |
| Stacked bar by region | Plotly stacked bar, sorted, from zero | Keep |
| Click a bar to cross-filter | Sidebar Client tier and Region filters | **Change:** explicit filters, shown in a caption |
| Market Change note | `st.caption` and About page | Keep |
| (none) | AUM trend, 2020 to 2024 | **Add** |

**Page 2, Segment Detail** (`powerbi_page2_segment_detail.png`) → app page **Segment Detail**

| Power BI visual | Streamlit element | Keep / change / add |
|---|---|---|
| Drill-through on client tier, back button | Client tier filter and page menu | **Change:** no hidden page to find |
| Segment Subtitle | Active-filters caption | Keep |
| Ending AUM, Ending Clients, Avg AUM per Client, Fee Yield | `st.metric` | Keep |
| AUM-Weighted Alpha and Alpha Signal | `st.metric` with a caption | Keep |
| Ending AUM vs. last year line | Plotly lines | **Change:** axis starts at zero |
| Top 10 clients table | `st.dataframe` with `st.column_config` | Keep, with client IDs because two clients are named Amy Brooks |
| (none) | Tier comparison table | **Add:** all tiers side by side |

**New pages:** Advisor Explorer (scorecard and drill-down), Client Explorer (filters, CSV download, return vs. benchmark), About. **New behind the pages:** pytest tests of every KPI.

`side_by_side_growth.png` shows Power BI page 1 next to the Growth Overview page, both for 2024 with no other filters.

## 3. Data plan

| Page | Table | Grain |
|---|---|---|
| Growth Overview | `build_monthly()` | month × client tier × advisor (4,500 rows) |
| Segment Detail | `build_monthly()`; `client_snapshots()` for the top 10 | same; client × month |
| Advisor Explorer | `build_monthly()`; `client_snapshots()` for the top 10 | same; client × month |
| Client Explorer | `client_snapshots()` | client × month (129,547 rows) |
| About | static text | none |

| Type | Measures | Rule |
|---|---|---|
| **Balance** | AUM, number of clients | Last month in the selection. **Never summed across months** |
| **Flow** | Net flows (deposits − withdrawals only), fees, billed AUM basis | Summed |
| **Rate** | Fee rate, fee yield, organic growth, YoY, alpha | Rebuilt from sums, never averaged |
| **Residual** | Market Change | (Ending AUM − Ending AUM last year) − Net Flows |

`alpha_num` and `alpha_den` leave out rows with `is_return_suspect = 1`. 2020 has no prior year, so its growth measures are NaN and show as n/a.

Fee yield divides by the sum of monthly AUM. That is the one place AUM is added across months: × 12 in the numerator turns the sum into an average annual base.

## 4. Shared state

| Filter | Where | Scope |
|---|---|---|
| Year (`f_year`), Client tier (`f_tier`), Region (`f_region`) | Sidebar, drawn in `streamlit_app.py` with `key=` | All pages; values persist when the page changes |
| Advisor | Advisor Explorer | Page only |
| Risk profile, AUM range, exclude suspect returns, client | Client Explorer | Page only; resets when you leave the page |

- Clearing a filter means "nothing selected", so the page shows a warning and stops.
- About shows the active filters, but its text is fixed to 2024.
- In the Advisor Explorer, "firm" means the same year and client tiers across **all** regions, so filtering to one region still compares it with the whole firm.
