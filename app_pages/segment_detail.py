"""Segment Detail: how big, how profitable and how well-performing is each tier? (Assignment 7, page 2)"""
import streamlit as st
import pandas as pd

from wildcat import ui
from wildcat.data import client_year_end
from wildcat.metrics import (alpha_signal, ending_aum, ending_clients, fee_yield_bps, growth_split, money, pct,
                             weighted_alpha)

st.title("Segment Detail")
sel = ui.selection()
year, df, this_year = sel["year"], sel["all_years"], sel["this_year"]
aum, n_clients, alpha = ending_aum(this_year), ending_clients(this_year), weighted_alpha(this_year)

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Ending AUM", money(aum))
c2.metric("Clients", f"{n_clients:,}")
c3.metric("Avg AUM per Client", money(aum / n_clients))
c4.metric("Fee Yield", f"{fee_yield_bps(this_year):.1f} bps", help="Fees × 12 × 10,000 ÷ sum of monthly AUM")
c5.metric("AUM-Weighted Alpha", pct(alpha, 2),
          help="Last month of the year, suspect returns excluded. Outperforming at +2% or more, Lagging at -2% or less.")
c5.caption(alpha_signal(alpha))

# One row per tier
rows = []
for tier, part in this_year.groupby("client_tier"):
    g, a = growth_split(df[df["client_tier"] == tier], year), weighted_alpha(part)
    rows.append({"Tier": tier, "Ending AUM": g["ending_aum"] / 1e9, "Share": g["ending_aum"] / aum * 100,
                 "Clients": ending_clients(part), "Organic growth": g["organic_growth"] * 100,
                 "Fee yield": fee_yield_bps(part), "Alpha": a * 100, "Signal": alpha_signal(a)})
tiers = pd.DataFrame(rows).sort_values("Ending AUM", ascending=False)
top = tiers.iloc[0]
ui.insight(f"{top['Tier']} holds {top['Share']:.0f}% of the selected AUM and yields {top['Fee yield']:.1f} bps in fees")
st.dataframe(tiers, width="stretch", hide_index=True, column_config={
    "Ending AUM": st.column_config.NumberColumn(format="$%.2fB"),
    "Share": st.column_config.NumberColumn("Share of AUM", format="%.1f%%"),
    "Clients": st.column_config.NumberColumn(format="localized"),
    "Organic growth": st.column_config.NumberColumn(format="%.2f%%"),
    "Fee yield": st.column_config.NumberColumn(format="%.2f bps"),
    "Alpha": st.column_config.NumberColumn("AUM-weighted alpha", format="%.2f%%"),
})

left, right = st.columns([2, 3])
with left:
    by_month = df.groupby("month")["aum"].sum()
    now, prior = by_month[by_month.index.year == year], by_month[by_month.index.year == year - 1]
    if prior.empty:
        ui.insight(f"Selected AUM ended {year} at {money(aum)} (no prior year in the data)")
        st.plotly_chart(ui.aum_trend(this_year, year, 320), width="stretch")
    else:
        ahead = int((now.to_numpy() > prior.to_numpy()).sum())
        ui.insight(f"AUM was above {year - 1} in {ahead} of {len(now)} months")
        st.plotly_chart(ui.two_lines(now.index.strftime("%b"), now, prior, str(year), str(year - 1), "", "$",
                                     zero=True), width="stretch")
with right:
    top10 = client_year_end(sel["clients"], year).head(10)
    ui.insight(f"The 10 largest clients hold {pct(top10['aum'].sum() / aum)} of the selected AUM")
    ui.top_clients_table(top10, ("client_tier", "region"))
