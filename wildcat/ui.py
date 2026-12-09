"""Shared page helpers: active filters, insight titles and Plotly charts."""
import math

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from wildcat.metrics import growth_split, money, pct

ACCENT = "#2F5DA8"  # the one accent color
GRAY = "#A9AFB8"
DARK = "#5B6472"  # totals


def md(text: str) -> str:
    """Escape dollar signs, which Streamlit would otherwise read as LaTeX."""
    return text.replace("$", r"\$")


def insight(text: str) -> None:
    """The takeaway, shown as the title of the chart or table below it."""
    st.markdown(f"##### {md(text)}")


def stop_if_empty(df: pd.DataFrame, hint: str) -> None:
    """Show a warning and stop the page when a filter combination has no data."""
    if df.empty:
        st.warning(f"No data for this filter combination. {hint}")
        st.stop()


def show_filters() -> tuple:
    """Show the shared sidebar filters in a caption and return (year, tiers, regions)."""
    year = st.session_state["f_year"]
    tiers = st.session_state["f_tier"]
    regions = st.session_state["f_region"]
    st.caption(f"Active filters: Year **{year}** · Client tier **{', '.join(tiers) or 'none'}** · "
               f"Region **{', '.join(regions) or 'none'}**")
    return year, tiers, regions


def selection() -> dict:
    """Read the shared sidebar filters, show them in a caption, and return the filtered tables."""
    year, tiers, regions = show_filters()

    def keep(df):
        return df[df["client_tier"].isin(tiers) & df["region"].isin(regions)]

    monthly = st.session_state["monthly"]
    all_years = keep(monthly)
    this_year = all_years[all_years["year"] == year]
    stop_if_empty(this_year, "Pick at least one client tier and one region in the sidebar.")
    return {
        "year": year,
        "all_years": all_years,  # tier + region filters, every year (trends, prior year)
        "this_year": this_year,  # tier + region + year
        # Firm comparison: same year and tiers, but ALL regions, so a region is compared with the firm, not itself
        "firm": monthly[(monthly["year"] == year) & monthly["client_tier"].isin(tiers)],
        "clients": keep(st.session_state["clients"]),
    }


def growth_title(g: dict, year: int) -> str:
    """One-sentence answer to 'where did growth come from?', for rising, falling and first-year cases."""
    change, flows, market = g["aum_change"], g["net_flows"], g["market_change"]
    if pd.isna(change):
        return f"{year} is the first year in the data, so growth cannot be split"
    flow_text = f"net flows {'added' if flows >= 0 else 'took out'} {money(abs(flows))}"
    if change < 0:
        market_text = f"market change {'added' if market >= 0 else 'took out'} {money(abs(market))}"
        return f"AUM fell {money(-change)} in {year}: {market_text} and {flow_text}"
    if flows < 0 or market < 0:
        driver = "Markets" if flows < 0 else "New money"
        drag = "net outflows" if flows < 0 else "negative market change"
        return f"{driver} drove {year} growth: AUM rose {money(change)} despite {money(abs(min(flows, market)))} of {drag}"
    if market >= flows:
        return f"Markets, not new money, drove {year} growth: {pct(market / change, 0)} of the {money(change)} increase"
    return f"New money drove {year} growth: {pct(flows / change, 0)} of the {money(change)} increase"


def split_by(df: pd.DataFrame, year: int, column: str) -> pd.DataFrame:
    """growth_split for each value of `column`, largest AUM change first."""
    rows = [{column: name, **growth_split(part, year)} for name, part in df.groupby(column, observed=True)]
    return pd.DataFrame(rows).sort_values("aum_change", ascending=False)


def split_title(split: pd.DataFrame, column: str) -> str:
    """Name the segment that moved the most."""
    top = split.loc[split["aum_change"].abs().idxmax()]
    verb = "added" if top["aum_change"] >= 0 else "lost"
    most = "the most AUM: " if len(split) > 1 else ""
    return f"{top[column]} {verb} {most}{money(abs(top['aum_change']))}, with {money(top['net_flows'])} of net flows"


def _layout(fig: go.Figure, height: int, **kwargs) -> go.Figure:
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10), plot_bgcolor="white",
                      legend=dict(orientation="h", y=-0.18, x=0), **kwargs)
    return fig


def _money_ticks(low: float, high: float) -> dict:
    """Axis ticks with the sign first (-$200M); Plotly's own prefix would give $-200M."""
    rough = (high - low) / 5
    size = 10 ** math.floor(math.log10(rough))
    step = next(k * size for k in (1, 2, 5, 10) if k * size >= rough)
    values = [i * step for i in range(math.ceil(low / step), math.floor(high / step) + 1)]

    def label(v):
        unit, name = next((u, n) for u, n in ((1e9, "B"), (1e6, "M"), (1e3, "K"), (1, "")) if step * 5 >= u)
        return f"{'-' if v < 0 else ''}${abs(v) / unit:g}{name}"

    return {"tickvals": values, "ticktext": [label(v) for v in values]}


def waterfall(g: dict) -> go.Figure:
    """Net flows + market change = total AUM change. Floating bars, so each step keeps the colors of split_bars."""
    flows, market, change = g["net_flows"], g["market_change"], g["aum_change"]
    fig = go.Figure(go.Bar(
        x=["Net flows", "Market change", "Total AUM change"], y=[flows, market, change], base=[0, flows, 0],
        marker_color=[ACCENT, GRAY, DARK], text=[money(v) for v in (flows, market, change)],
        textposition="outside", cliponaxis=False, hovertemplate="%{x}: %{text}<extra></extra>",
    ))
    # Room for the outside labels
    low, high = min(0, flows, change), max(0, flows, change)
    pad = (high - low) * 0.12
    low, high = (low - pad if low < 0 else 0), high + pad
    fig.update_yaxes(range=[low, high], gridcolor="#EEF0F4", zerolinecolor="#9AA1AC", **_money_ticks(low, high))
    return _layout(fig, 340, showlegend=False)


def split_bars(split: pd.DataFrame, column: str) -> go.Figure:
    """Stacked horizontal bars from zero: net flows (accent) and market change (gray), with the total as a label."""
    fig = go.Figure()
    for name, field, color in [("Net flows", "net_flows", ACCENT), ("Market change", "market_change", GRAY)]:
        fig.add_bar(y=split[column], x=split[field], name=name, orientation="h", marker_color=color,
                    customdata=[money(v) for v in split[field]],
                    hovertemplate="%{y} " + name.lower() + ": %{customdata}<extra></extra>")
    right_end = split[["net_flows", "market_change"]].clip(lower=0).sum(axis=1)
    fig.add_scatter(y=split[column], x=right_end, mode="text", text=["  " + money(v) for v in split["aum_change"]],
                    textposition="middle right", showlegend=False, hoverinfo="skip", cliponaxis=False)
    left = split[["net_flows", "market_change"]].clip(upper=0).sum(axis=1).min()
    span = right_end.max() - left
    low, high = left * 1.05, right_end.max() + span * 0.2
    fig.update_xaxes(range=[low, high], gridcolor="#EEF0F4", zerolinecolor="#9AA1AC", **_money_ticks(low, high))
    fig.update_yaxes(autorange="reversed")
    return _layout(fig, 120 + 42 * len(split), barmode="relative")


def aum_trend(df: pd.DataFrame, year: int, height: int = 300) -> go.Figure:
    """Month-end AUM for every year, with the selected year in the accent color. Axis starts at zero."""
    trend = df.groupby("month")["aum"].sum()
    chosen = trend[trend.index.year == year]
    fig = go.Figure()
    for line, name, color, width in [(trend, "Other years", GRAY, 2), (chosen, str(year), ACCENT, 4)]:
        fig.add_scatter(x=line.index, y=line, mode="lines", line=dict(color=color, width=width), name=name,
                        customdata=[money(v) for v in line], hovertemplate="%{x|%b %Y}: %{customdata}<extra></extra>")
    fig.update_yaxes(rangemode="tozero", tickprefix="$", gridcolor="#EEF0F4")
    return _layout(fig, height)


def two_lines(x, y1, y2, name1: str, name2: str, tickformat: str, prefix: str = "", zero: bool = False) -> go.Figure:
    """Accent line against a gray comparison line."""
    fig = go.Figure()
    for y, name, color in [(y2, name2, GRAY), (y1, name1, ACCENT)]:
        fig.add_scatter(x=x, y=y, name=name, mode="lines+markers", line=dict(color=color, width=3),
                        hovertemplate="%{x}: %{y}<extra>" + name + "</extra>")
    fig.update_yaxes(tickformat=tickformat, tickprefix=prefix, gridcolor="#EEF0F4", zerolinecolor="#9AA1AC",
                     rangemode="tozero" if zero else "normal")
    return _layout(fig, 320)


def top_clients_table(rows: pd.DataFrame, extra: tuple = ()) -> None:
    """Formatted client table: AUM in $M, YoY and alpha in %. Suspect returns show as blank."""
    show = rows[["client", *extra, "aum", "aum_yoy", "active_alpha_ytd", "is_return_suspect"]].copy()
    show["aum"] = show["aum"] / 1e6
    show["aum_yoy"] = show["aum_yoy"] * 100
    show["active_alpha_ytd"] = show["active_alpha_ytd"].where(show["is_return_suspect"] == 0) * 100
    st.dataframe(
        show.drop(columns="is_return_suspect"), width="stretch", hide_index=True,
        column_config={
            "client": st.column_config.TextColumn("Client (ID)"),
            "client_tier": st.column_config.TextColumn("Tier"),
            "region": st.column_config.TextColumn("Region"),
            "aum": st.column_config.NumberColumn("Ending AUM", format="$%.1fM"),
            "aum_yoy": st.column_config.NumberColumn("AUM YoY", format="%.1f%%"),
            "active_alpha_ytd": st.column_config.NumberColumn("YTD alpha", format="%.2f%%",
                                                              help="Blank when the return is flagged suspect"),
        },
    )
