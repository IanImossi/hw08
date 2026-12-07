"""Growth Overview: did AUM growth come from markets or new money? (Assignment 7, page 1)"""
import streamlit as st

from wildcat import ui
from wildcat.metrics import growth_split, money, pct

st.title("Growth Overview")
sel = ui.selection()
year, df = sel["year"], sel["all_years"]
g = growth_split(df, year)
has_prior = g["ending_aum_ly"] == g["ending_aum_ly"]  # False when NaN

c1, c2, c3, c4 = st.columns(4)
c1.metric("Ending AUM", money(g["ending_aum"]), f"{pct(g['aum_yoy'])} vs {year - 1}" if has_prior else None)
c2.metric("Net Flows", money(g["net_flows"]), help="Deposits minus withdrawals")
c3.metric("Market Change", money(g["market_change"]), help="AUM change minus net flows. A residual, not a pure return.")
c4.metric("Organic Growth", pct(g["organic_growth"], 2), help="Net flows ÷ prior-year ending AUM")

if has_prior:
    ui.insight(ui.growth_title(g, year))
    st.plotly_chart(ui.waterfall(g), width="stretch")

    left, right = st.columns(2)
    for box, column in [(left, "client_tier"), (right, "region")]:
        split = ui.split_by(df, year, column)
        with box:
            ui.insight(ui.split_title(split, column))
            st.plotly_chart(ui.split_bars(split, column), width="stretch")
else:
    st.info(f"{ui.growth_title(g, year)}. Pick a later year to see net flows against market change.")

yoy = f", {'up' if g['aum_yoy'] >= 0 else 'down'} {pct(abs(g['aum_yoy']))} from a year earlier" if has_prior else ""
ui.insight(f"AUM ended {year} at {money(g['ending_aum'])}{yoy}")
st.plotly_chart(ui.aum_trend(df, year), width="stretch")

st.caption("Market Change = (Ending AUM − Ending AUM last year) − Net Flows. It is a residual: it also includes fees "
           "debited, dividends and other cash effects, and the balances of clients who left.")
