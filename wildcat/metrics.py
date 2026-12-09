"""KPI functions mirroring the Assignment 6 DAX measures. Plain Python: no Streamlit code in this file.

Every function takes a filtered slice of the build_monthly() table.
Balances (AUM, clients) use the LAST month in the slice. Flows and fees are summed. Rates are rebuilt from sums.
"""
import math

import pandas as pd

NAN = float("nan")
ALPHA_THRESHOLD = 0.02   # +/- 2 percentage points, the Assignment 6 Alpha Signal rule
FEE_GAP_THRESHOLD = 2.0  # +/- 2 bps against the firm


def _last_month(df: pd.DataFrame) -> pd.DataFrame:
    """Rows of the last month in the selection."""
    return df[df["month"] == df["month"].max()]


def _divide(a: float, b: float) -> float:
    """a / b, or NaN when b is zero or missing (like DAX DIVIDE)."""
    return NAN if pd.isna(a) or pd.isna(b) or b == 0 else a / b


def ending_aum(df: pd.DataFrame) -> float:
    """AUM at the last month in the selection; a balance, never summed across months."""
    return NAN if df.empty else float(_last_month(df)["aum"].sum())


def ending_clients(df: pd.DataFrame) -> int:
    """Number of clients at the last month in the selection; a headcount, so also a balance."""
    return int(_last_month(df)["clients"].sum())


def total_fees(df: pd.DataFrame) -> float:
    """Sum of fees charged over the selection."""
    return float(df["fees"].sum())


def net_flows(df: pd.DataFrame) -> float:
    """Deposits minus withdrawals, summed over the selection."""
    return float(df["net_flows"].sum())


def effective_fee_rate_bps(df: pd.DataFrame) -> float:
    """Annualized price on BILLED assets: fees x 12 x 10,000 / sum of the fee table's aum_basis."""
    return _divide(total_fees(df) * 12 * 10_000, df["aum_basis"].sum())


def fee_yield_bps(df: pd.DataFrame) -> float:
    """Annualized revenue on ALL assets: fees x 12 x 10,000 / sum of monthly AUM."""
    return _divide(total_fees(df) * 12 * 10_000, df["aum"].sum())


def mix_adjusted_fee_gap_bps(df: pd.DataFrame, firm: pd.DataFrame) -> float:
    """Fee rate minus the rate the firm would earn on the same billed AUM by client tier."""
    expected = 0.0
    for tier, rows in df.groupby("client_tier", observed=True):
        expected += effective_fee_rate_bps(firm[firm["client_tier"] == tier]) * rows["aum_basis"].sum()
    return effective_fee_rate_bps(df) - _divide(expected, df["aum_basis"].sum())


def fee_flag(gap_bps: float) -> str:
    """'Above firm' at +2 bps or more, 'Below firm' at -2 bps or less, judged on the gap as shown (0.1 bps)."""
    if pd.isna(gap_bps):
        return "n/a"
    gap_bps = round(gap_bps, 1)  # +1.99 is shown as +2.0, so it must be flagged like +2.0
    if gap_bps >= FEE_GAP_THRESHOLD:
        return "Above firm"
    if gap_bps <= -FEE_GAP_THRESHOLD:
        return "Below firm"
    return "In line"


def growth_split(df: pd.DataFrame, year: int) -> dict:
    """Split a year's AUM change into net flows and market change; `df` must hold all years. No prior year = NaN."""
    this_year = df[df["year"] == year]
    end = ending_aum(this_year)
    flows = net_flows(this_year)
    prior = df[df["month"] == this_year["month"].max() - pd.DateOffset(years=1)]
    end_ly = ending_aum(prior)  # NaN when there is no prior year
    change = end - end_ly
    return {
        "ending_aum": end,
        "ending_aum_ly": end_ly,
        "aum_change": change,
        "aum_yoy": _divide(change, end_ly),
        "net_flows": flows,
        "market_change": change - flows,
        "organic_growth": _divide(flows, end_ly),
    }


def weighted_alpha(df: pd.DataFrame) -> float:
    """AUM-weighted YTD alpha at the last month (alpha_num / alpha_den), suspect returns excluded."""
    last = _last_month(df)
    return _divide(last["alpha_num"].sum(), last["alpha_den"].sum())


def alpha_signal(alpha: float) -> str:
    """'Outperforming' at +2% or more, 'Lagging' at -2% or less, otherwise 'In line'."""
    if pd.isna(alpha):
        return "n/a"
    if alpha >= ALPHA_THRESHOLD:
        return "Outperforming"
    if alpha <= -ALPHA_THRESHOLD:
        return "Lagging"
    return "In line"


def money(x: float) -> str:
    """Dollars as $B / $M / $K text: sign first (-$1.2M), missing values as n/a."""
    if x is None or pd.isna(x):
        return "n/a"
    sign, x = ("-" if x < 0 else ""), abs(x)
    if x >= 999_500_000:  # would otherwise round up to $1000.0M
        return f"{sign}${x / 1e9:.2f}B"
    if x >= 999_500:
        return f"{sign}${x / 1e6:.1f}M"
    return f"{sign}${x / 1e3:.0f}K"


def pct(x: float, digits: int = 1) -> str:
    """A ratio as percent text; missing values as n/a."""
    return "n/a" if x is None or math.isnan(x) else f"{x * 100:.{digits}f}%"
