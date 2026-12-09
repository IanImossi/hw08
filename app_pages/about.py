"""About: what the numbers mean, what they cannot tell you, and the audited summary."""
from pathlib import Path

import pandas as pd
import streamlit as st

from wildcat import ui


def full_table(df: pd.DataFrame) -> None:
    """Show every row without an inner scrollbar (35 px per row)."""
    st.dataframe(df, width="stretch", hide_index=True, height=35 * (len(df) + 1) + 3,
                 column_config={"Definition": st.column_config.TextColumn(width="large")})


st.title("About this app")
ui.show_filters()  # no empty-state stop: this page is static text
st.caption("The summary and definitions on this page are fixed text about 2024 (all tiers, all regions). "
           "They do not change with the filters.")

st.subheader("2024 summary for the managing director")
with st.container(border=True):
    st.caption("AI-assisted and audited: drafted with Claude from verified numbers, then checked against the table below.")
    st.markdown(ui.md((Path(__file__).parent / "about_summary.md").read_text(encoding="utf-8")))

with st.expander("Audit table: where each number comes from", expanded=True):
    full_table(pd.DataFrame([
        ("$12.73 billion", "ending_aum", "test_2024_firm_kpis"),
        ("19.6%", "growth_split: aum_yoy", "test_2024_growth_split"),
        ("$2.01 billion", "growth_split: market_change", "test_2024_growth_split"),
        ("$77.5 million", "net_flows", "test_2024_firm_kpis"),
        ("0.73%", "growth_split: organic_growth", "test_2024_growth_split"),
        ("$44.2 million (Retail)", "net_flows", "test_2024_client_tiers"),
        ("more than half (57%)", "Retail net_flows ÷ firm net_flows", "test_2024_client_tiers"),
        ("9.9% (Retail)", "growth_split: organic_growth", "test_2024_client_tiers"),
        ("$9.65 billion (UHNW)", "ending_aum", "test_2024_client_tiers"),
        ("$8.1 million (UHNW)", "net_flows", "test_2024_client_tiers"),
        ("$48.7 million", "total_fees", "test_2024_firm_kpis"),
        ("45.5 basis points", "effective_fee_rate_bps", "test_2024_firm_kpis"),
        ("$0.78 billion (2022)", "growth_split: market_change", "test_2022_market_change_is_negative"),
        ("$75.6 million (2022)", "growth_split: net_flows", "test_2022_market_change_is_negative"),
    ], columns=["Number in the summary", "Metric function", "Test"]))

st.subheader("KPI definitions")
full_table(pd.DataFrame([
    ("Ending AUM", "Balance", "AUM in the last month of the selection. Never summed across months."),
    ("Clients", "Balance", "Number of clients in the last month of the selection."),
    ("Net Flows", "Flow", "Deposits minus withdrawals, summed over the year."),
    ("Total Fees", "Flow", "Fees charged, summed over the year."),
    ("Market Change", "Residual", "(Ending AUM − Ending AUM last year) − Net Flows."),
    ("Organic Growth", "Rate", "Net Flows ÷ Ending AUM last year."),
    ("Fee Rate (effective)", "Rate", "Fees × 12 × 10,000 ÷ billed AUM (the fee table's aum_basis)."),
    ("Fee Yield", "Rate", "Fees × 12 × 10,000 ÷ the sum of monthly AUM, billed or not."),
    ("Gap vs. firm", "Rate", "Advisor fee rate − firm fee rate (same year and tiers, all regions). Flagged at 2 bps or more."),
    ("Mix-adjusted gap", "Rate", "Advisor fee rate − the firm's tier rates weighted by the advisor's own billed AUM."),
    ("AUM-Weighted Alpha", "Rate", "YTD alpha weighted by AUM in the last month, suspect returns excluded."),
    ("Alpha Signal", "Label", "Outperforming at +2% or more, Lagging at −2% or less, otherwise In line."),
], columns=["KPI", "Type", "Definition"]))

st.subheader("Data limitations")
st.markdown(ui.md("""
- **Synthetic data.** Wildcat Capital is a fictional firm. Do not use these numbers for real decisions.
- **Market Change is a residual.** It also contains fees debited, dividends and other cash effects, and the balances of clients who left.
- **Suspect returns.** 148 of 2,325 clients have a flagged return in December 2024, some above 7,000%. They are excluded from every alpha figure, but their AUM still counts in Ending AUM.
- **Missing fee rows.** About 6% of 2024 client-months have no fee record, so Fee Yield (43.2 bps) is lower than the effective Fee Rate (45.5 bps).
- **Flows after departure.** 2023 Net Flows include $1.6 million dated after the client had left (516 transactions), as in the Assignment 6 measure. 2024 has none.
- **2020 has no prior year**, so growth measures show n/a rather than zero.
- **Client tier is the current tier.** Clients who moved tiers are not tracked.
"""))
