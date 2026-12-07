"""Client Explorer: which clients match, and how is one client doing against the benchmark?"""
import streamlit as st

from wildcat import ui
from wildcat.data import client_year_end
from wildcat.metrics import alpha_signal, money, pct

st.title("Client Explorer")
sel = ui.selection()
year = sel["year"]
everyone = client_year_end(sel["clients"], year)

# Page-specific filters
NO_LIMIT = 10**12
STEPS = [0, 100_000, 250_000, 500_000, 1_000_000, 5_000_000, 10_000_000, 25_000_000, 50_000_000, NO_LIMIT]
PROFILES = ["Conservative", "Moderately Conservative", "Balanced", "Moderately Aggressive", "Aggressive", "Unknown"]
c1, c2, c3 = st.columns([5, 4, 3], vertical_alignment="bottom")
profiles = c1.multiselect("Risk profile", PROFILES, default=PROFILES)
low, high = c2.select_slider("Ending AUM range", STEPS, value=(0, NO_LIMIT),
                             format_func=lambda v: "No limit" if v == NO_LIMIT else ("$0" if v == 0 else money(v)))
hide_suspect = c3.toggle("Exclude suspect returns", value=True)

rows = everyone[everyone["risk_profile"].isin(profiles) & everyone["aum"].ge(low) & everyone["aum"].lt(high)]
n_suspect = int(rows["is_return_suspect"].sum())
if hide_suspect:
    rows = rows[rows["is_return_suspect"] == 0]
high_text = "no limit" if high == NO_LIMIT else money(high)
st.caption(ui.md(f"Page filters: Risk profile **{'all' if len(profiles) == len(PROFILES) else ', '.join(profiles) or 'none'}**"
                 f" · Ending AUM **{money(low) if low else '$0'} to {high_text}** · Suspect returns "
                 f"**{'excluded' if hide_suspect else 'included'}** ({n_suspect} flagged)"))
ui.stop_if_empty(rows, "Widen the AUM range or pick more risk profiles.")

clean = rows[rows["is_return_suspect"] == 0]
beat = f"{pct((clean['active_alpha_ytd'] > 0).mean(), 0)} of them beat their benchmark in {year}" if len(clean) else \
    "all have suspect returns"
ui.insight(f"{len(rows):,} clients hold {money(rows['aum'].sum())}; {beat}")

table = rows[["client", "client_tier", "risk_profile", "advisor", "region", "benchmark", "aum", "aum_yoy",
              "return_ytd", "benchmark_return_ytd", "active_alpha_ytd", "is_return_suspect"]]
show = table.copy()
show["aum"] = show["aum"] / 1e6
for col in ["aum_yoy", "return_ytd", "benchmark_return_ytd", "active_alpha_ytd"]:
    show[col] = show[col] * 100
show["is_return_suspect"] = show["is_return_suspect"] == 1
st.dataframe(show, width="stretch", height=320, hide_index=True, column_config={
    "client": "Client (ID)", "client_tier": "Tier", "risk_profile": "Risk profile", "advisor": "Advisor",
    "region": "Region", "benchmark": "Benchmark",
    "aum": st.column_config.NumberColumn("Ending AUM", format="$%.2fM"),
    "aum_yoy": st.column_config.NumberColumn("AUM YoY", format="%.1f%%"),
    "return_ytd": st.column_config.NumberColumn("YTD return", format="%.1f%%"),
    "benchmark_return_ytd": st.column_config.NumberColumn("Benchmark return", format="%.1f%%"),
    "active_alpha_ytd": st.column_config.NumberColumn("YTD alpha", format="%.1f%%"),
    "is_return_suspect": st.column_config.CheckboxColumn("Suspect"),
})
st.download_button("Download this list (CSV)", table.to_csv(index=False).encode("utf-8"),
                   file_name=f"wildcat_clients_{year}.csv", mime="text/csv", icon=":material/download:")

st.divider()
name = st.selectbox("Look into one client (type to search)", rows["client"].tolist())
one = rows[rows["client"] == name].iloc[0]
suspect = one["is_return_suspect"] == 1
alpha = float("nan") if suspect else one["active_alpha_ytd"]

st.caption(f"{one['client_tier']} · {one['risk_profile']} · Advisor {one['advisor']} ({one['region']}) · "
           f"Benchmark {one['benchmark']}")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Ending AUM", money(one["aum"]), None if one["aum_yoy"] != one["aum_yoy"] else
          f"{pct(one['aum_yoy'])} vs {year - 1}")
c2.metric("YTD Return", "n/a" if suspect else pct(one["return_ytd"]))
c3.metric("Benchmark Return", pct(one["benchmark_return_ytd"]))
c4.metric("Alpha", pct(alpha))
c4.caption(alpha_signal(alpha))

history = sel["clients"]
history = history[(history["client_id"] == one["client_id"]) & (history["year"] == year)].sort_values("month")
ok = history[history["is_return_suspect"] == 0]
if len(ok) < len(history):
    st.caption(f"{len(history) - len(ok)} of {len(history)} months have a suspect return and are left out of the chart.")
if ok.empty:
    st.warning("Every month of this year has a suspect return for this client, so there is no chart.")
    st.stop()
if suspect:
    ui.insight(f"{name}: the year-end return is flagged suspect, so there is no verdict against {one['benchmark']}")
else:
    ui.insight(f"{name} {'beat' if alpha > 0 else 'trailed' if alpha < 0 else 'matched'} the {one['benchmark']} "
               f"by {abs(alpha) * 100:.1f} points in {year}")
st.plotly_chart(ui.two_lines(ok["month"].dt.strftime("%b"), ok["return_ytd"], ok["benchmark_return_ytd"],
                             "Client YTD return", f"Benchmark ({one['benchmark']})", ".1%"), width="stretch")
