"""Metrics module against the verified Assignment 6 / Assignment 7 values. Run from hw08/ with: pytest -q"""
import math

import pytest

from wildcat import metrics as m
from wildcat.data import build_monthly, load_tables

CENT = 0.01    # dollars: within a cent
RATIO = 1e-4   # ratios and bps: within 0.0001


@pytest.fixture(scope="module")
def monthly():
    return build_monthly(load_tables())


@pytest.fixture(scope="module")
def y2024(monthly):
    return monthly[monthly["year"] == 2024]


def test_monthly_table_shape(monthly):
    assert len(monthly) == 4500  # 60 months x 3 tiers x 25 advisors
    assert not monthly.duplicated(["month", "client_tier", "advisor_id"]).any()


def test_2024_firm_kpis(y2024):
    assert m.ending_aum(y2024) == pytest.approx(12_729_572_078.86, abs=CENT)
    assert m.total_fees(y2024) == pytest.approx(48_714_005.93, abs=CENT)
    assert m.net_flows(y2024) == pytest.approx(77_513_055.26, abs=CENT)
    assert m.effective_fee_rate_bps(y2024) == pytest.approx(45.5323, abs=RATIO)
    assert m.fee_yield_bps(y2024) == pytest.approx(43.1543, abs=RATIO)
    assert m.ending_clients(y2024) == 2325


def test_2024_growth_split(monthly):
    g = m.growth_split(monthly, 2024)
    assert g["ending_aum_ly"] == pytest.approx(10_644_971_737.00, abs=CENT)
    assert g["market_change"] == pytest.approx(2_007_087_286.60, abs=CENT)
    assert g["aum_yoy"] == pytest.approx(0.195830, abs=1e-6)
    assert g["organic_growth"] == pytest.approx(0.007282, abs=1e-6)


def test_2024_client_tiers(monthly, y2024):
    retail = m.growth_split(monthly[monthly["client_tier"] == "Retail"], 2024)
    uhnw = m.growth_split(monthly[monthly["client_tier"] == "UHNW"], 2024)
    assert retail["net_flows"] == pytest.approx(44_184_047.61, abs=CENT)
    assert retail["organic_growth"] == pytest.approx(0.098670, abs=1e-6)
    assert retail["net_flows"] / m.net_flows(y2024) == pytest.approx(0.570, abs=1e-3)
    assert uhnw["ending_aum"] == pytest.approx(9_647_598_426.64, abs=CENT)
    assert uhnw["net_flows"] == pytest.approx(8_101_601.39, abs=CENT)


def test_2024_northeast_region(monthly):
    g = m.growth_split(monthly[monthly["region"] == "Northeast"], 2024)
    assert g["net_flows"] == pytest.approx(32_200_393.44, abs=CENT)
    assert g["market_change"] == pytest.approx(703_081_496.10, abs=CENT)


def test_trap_ending_aum_is_not_the_sum_of_months(y2024):
    naive = y2024["aum"].sum()
    assert naive == pytest.approx(135_459_843_783.73, abs=CENT)  # the Assignment 6 "naive SUM"
    assert m.ending_aum(y2024) != pytest.approx(naive, rel=0.5)
    assert naive / m.ending_aum(y2024) > 10


def test_first_year_has_no_prior_year(monthly):
    g = m.growth_split(monthly, 2020)
    assert g["ending_aum"] == pytest.approx(8_130_190_789.37, abs=CENT)
    for key in ["ending_aum_ly", "aum_yoy", "market_change", "organic_growth"]:
        assert math.isnan(g[key]), f"{key} should be NaN in 2020, not {g[key]}"


def test_2022_market_change_is_negative(monthly):
    g = m.growth_split(monthly, 2022)
    assert g["market_change"] == pytest.approx(-777_716_973.41, abs=CENT)
    assert g["net_flows"] == pytest.approx(75_574_310.83, abs=CENT)


def test_alpha_excludes_suspect_returns(monthly, y2024):
    assert m.weighted_alpha(y2024) == pytest.approx(0.014480, abs=1e-6)  # 1.67% if suspects were included
    assert m.alpha_signal(m.weighted_alpha(y2024)) == "In line"
    assert m.alpha_signal(m.weighted_alpha(monthly[monthly["year"] == 2022])) == "Outperforming"


def test_advisor_fee_gaps_are_client_mix(y2024):
    gaps = [m.mix_adjusted_fee_gap_bps(part, y2024) for _, part in y2024.groupby("advisor_id")]
    assert len(gaps) == 25
    assert max(abs(g) for g in gaps) < 0.5


def test_fee_flag_matches_the_rounded_gap_on_screen(y2024):
    firm = m.effective_fee_rate_bps(y2024)
    dudley = y2024[y2024["advisor"] == "Amanda Dudley"]
    gap = m.effective_fee_rate_bps(dudley) - firm
    assert gap == pytest.approx(1.993, abs=1e-3)  # shown as +2.0 bps
    assert m.fee_flag(gap) == "Above firm"
    assert m.fee_flag(1.94) == "In line" and m.fee_flag(-1.96) == "Below firm"


@pytest.mark.parametrize("value, text", [
    (12_729_572_078.86, "$12.73B"), (77_513_055.26, "$77.5M"), (-1_200_000, "-$1.2M"),
    (-777_716_973.41, "-$777.7M"), (float("nan"), "n/a"),
])
def test_money(value, text):
    assert m.money(value) == text
