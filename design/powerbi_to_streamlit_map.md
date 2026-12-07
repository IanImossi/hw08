# Power BI → Streamlit map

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
