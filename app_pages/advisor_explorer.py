"""Advisor Explorer: how is each advisor doing against the firm?"""
import pandas as pd
import streamlit as st

from wildcat import ui
from wildcat.data import client_year_end
from wildcat.metrics import (alpha_signal, effective_fee_rate_bps, ending_aum, ending_clients, fee_flag,
                             growth_split, mix_adjusted_fee_gap_bps, money, net_flows, pct, weighted_alpha)

st.title("Advisor Explorer")
sel = ui.selection()
year, this_year, firm = sel["year"], sel["this_year"], sel["firm"]
firm_rate = effective_fee_rate_bps(firm)


def tidy(bps: float) -> float:
    """Round for display; adding 0.0 turns -0.0 into 0.0."""
    return round(bps, 1) + 0.0


rows = []
for (name, region), part in this_year.groupby(["advisor", "region"]):
    rate = effective_fee_rate_bps(part)
    rows.append({"Advisor": name, "Region": region, "Ending AUM": ending_aum(part) / 1e6,
                 "Clients": ending_clients(part), "Fee rate": rate, "Gap": tidy(rate - firm_rate),
                 "Flag": fee_flag(rate - firm_rate), "Mix gap": tidy(mix_adjusted_fee_gap_bps(part, firm))})
score = pd.DataFrame(rows).sort_values("Ending AUM", ascending=False)

flagged = int((score["Flag"] != "In line").sum())
ui.insight(f"Advisors 2+ bps away from the firm's {firm_rate:.1f} bps fee rate: {flagged} of {len(score)}. "
           f"Largest gap after adjusting for client mix: {score['Mix gap'].abs().max():.1f} bps")
st.dataframe(score, width="stretch", hide_index=True, column_config={
    "Ending AUM": st.column_config.ProgressColumn(format="$%.0fM", min_value=0, max_value=score["Ending AUM"].max()),
    "Clients": st.column_config.NumberColumn(format="localized"),
    "Fee rate": st.column_config.NumberColumn(format="%.1f bps"),
    "Gap": st.column_config.NumberColumn("Gap vs. firm", format="%+.1f bps", help="Fee rate minus the firm's rate"),
    "Flag": st.column_config.TextColumn(help="Above or Below firm at 2 bps or more"),
    "Mix gap": st.column_config.NumberColumn("Mix-adjusted gap", format="%+.1f bps",
                                             help="Gap left after giving the firm the advisor's own client-tier mix"),
})
st.caption("Fee rate = fees × 12 × 10,000 ÷ billed AUM. Firm = same year and client tiers, all regions. Larger clients "
           "pay lower rates, so an advisor with more UHNW assets shows a lower rate without charging anyone less.")

st.divider()
name = st.selectbox("Look into one advisor", score["Advisor"])
mine = sel["all_years"][sel["all_years"]["advisor"] == name]
mine_year = mine[mine["year"] == year]
g, alpha, rate = growth_split(mine, year), weighted_alpha(mine_year), effective_fee_rate_bps(mine_year)
has_prior = not pd.isna(g["aum_yoy"])

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Ending AUM", money(g["ending_aum"]), f"{pct(g['aum_yoy'])} vs {year - 1}" if has_prior else None)
c2.metric("Clients", f"{ending_clients(mine_year):,}")
c3.metric("Net Flows", money(net_flows(mine_year)))
c4.metric("Fee Rate", f"{rate:.1f} bps", f"{rate - firm_rate:+.1f} bps vs firm", delta_color="off")
c5.metric("AUM-Weighted Alpha", pct(alpha, 2))
c5.caption(alpha_signal(alpha))

left, right = st.columns([2, 3])
with left:
    ui.insight(f"{name} ended {year} with {money(g['ending_aum'])}")
    st.plotly_chart(ui.aum_trend(mine, year, 380), width="stretch")
with right:
    top10 = client_year_end(sel["clients"][sel["clients"]["advisor"] == name], year).head(10)
    ui.insight(f"The {len(top10)} largest clients hold {pct(top10['aum'].sum() / g['ending_aum'], 0)} of this book")
    ui.top_clients_table(top10, ("client_tier",))
