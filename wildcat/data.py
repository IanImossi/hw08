"""Load the Wildcat Capital CSVs and aggregate them. No Streamlit code here: the cache is in streamlit_app.py."""
from pathlib import Path

import pandas as pd

# data.py sits in hw08/wildcat/, so go up one folder to reach hw08/data/wildcat/
DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "wildcat"

KEYS = ["month", "client_tier", "advisor_id"]


def load_tables() -> dict:
    """Read the six CSVs (only the columns the app uses) into a dict of DataFrames."""
    return {
        "advisor": pd.read_csv(DATA_DIR / "dim_advisor.csv"),
        "client": pd.read_csv(
            DATA_DIR / "dim_client.csv",
            usecols=["client_id", "first_name", "last_name", "risk_profile", "client_tier"],
        ),
        "benchmark": pd.read_csv(DATA_DIR / "dim_benchmark.csv"),
        "snapshot": pd.read_csv(
            DATA_DIR / "fact_portfolio_snapshot.csv",
            usecols=["client_id", "advisor_id", "benchmark_id", "snapshot_date", "aum", "return_ytd",
                     "benchmark_return_ytd", "active_alpha_ytd", "is_return_suspect"],
            parse_dates=["snapshot_date"],
        ),
        "fees": pd.read_csv(
            DATA_DIR / "fact_fees.csv",
            usecols=["client_id", "advisor_id", "fee_date", "aum_basis", "amount"],
            parse_dates=["fee_date"],
        ),
        "transactions": pd.read_csv(
            DATA_DIR / "fact_transactions.csv",
            usecols=["client_id", "advisor_id", "txn_date", "txn_type", "amount"],
            parse_dates=["txn_date"],
        ),
    }


def _advisor_names(advisor: pd.DataFrame) -> pd.DataFrame:
    """Advisor id, full name and region."""
    out = advisor[["advisor_id", "region"]].copy()
    out["advisor"] = advisor["first_name"] + " " + advisor["last_name"]
    return out


def build_monthly(tables: dict) -> pd.DataFrame:
    """One row per month x client tier x advisor (4,500 rows) with balances, flows and alpha parts."""
    tier = tables["client"][["client_id", "client_tier"]]

    # Balances and the two alpha parts. Suspect returns count as 0 in BOTH alpha_num and alpha_den.
    snap = tables["snapshot"].merge(tier, on="client_id", validate="many_to_one")
    snap["month"] = snap["snapshot_date"]
    clean = snap["is_return_suspect"] == 0
    snap["alpha_num"] = (snap["aum"] * snap["active_alpha_ytd"]).where(clean, 0.0)
    snap["alpha_den"] = snap["aum"].where(clean, 0.0)
    monthly = snap.groupby(KEYS, as_index=False).agg(
        aum=("aum", "sum"),
        clients=("client_id", "nunique"),
        alpha_num=("alpha_num", "sum"),
        alpha_den=("alpha_den", "sum"),
    )

    # Fees: summed
    fees = tables["fees"].merge(tier, on="client_id", validate="many_to_one")
    fees["month"] = fees["fee_date"].dt.to_period("M").dt.to_timestamp()
    fees = fees.groupby(KEYS, as_index=False).agg(fees=("amount", "sum"), aum_basis=("aum_basis", "sum"))

    # Net flows: deposits minus withdrawals only
    flows = tables["transactions"]
    flows = flows[flows["txn_type"].isin(["Deposit", "Withdrawal"])].merge(
        tier, on="client_id", validate="many_to_one")
    flows["net_flows"] = flows["amount"].where(flows["txn_type"] == "Deposit", -flows["amount"])
    flows["month"] = flows["txn_date"].dt.to_period("M").dt.to_timestamp()
    flows = flows.groupby(KEYS, as_index=False)["net_flows"].sum()

    monthly = monthly.merge(fees, on=KEYS, how="left").merge(flows, on=KEYS, how="left")
    # No fee or flow rows in a month means $0 of fees or flows
    monthly[["fees", "aum_basis", "net_flows"]] = monthly[["fees", "aum_basis", "net_flows"]].fillna(0.0)
    monthly = monthly.merge(_advisor_names(tables["advisor"]), on="advisor_id", validate="many_to_one")
    monthly["year"] = monthly["month"].dt.year
    return monthly


def client_snapshots(tables: dict) -> pd.DataFrame:
    """One row per client per month with client, advisor and benchmark names, for the explorers."""
    client = tables["client"].copy()
    # The id keeps clients with the same name apart (there are two Amy Brooks)
    client["client"] = client["first_name"] + " " + client["last_name"] + " (" + client["client_id"].astype(str) + ")"
    bench = tables["benchmark"][["benchmark_id", "name"]].rename(columns={"name": "benchmark"})
    out = (
        tables["snapshot"]
        .rename(columns={"snapshot_date": "month"})
        .merge(client[["client_id", "client", "client_tier", "risk_profile"]], on="client_id", validate="many_to_one")
        .merge(_advisor_names(tables["advisor"]), on="advisor_id", validate="many_to_one")
        .merge(bench, on="benchmark_id", validate="many_to_one")
    )
    out["year"] = out["month"].dt.year
    # Categories keep the cached table small
    for col in ["client", "client_tier", "risk_profile", "advisor", "region", "benchmark"]:
        out[col] = out[col].astype("category")
    return out


def client_year_end(clients: pd.DataFrame, year: int) -> pd.DataFrame:
    """Clients present in the last month of `year`, with AUM YoY % against the same month a year earlier."""
    in_year = clients[clients["year"] == year]
    last = in_year["month"].max()  # one date for everybody, so departed clients are not counted
    now = in_year[in_year["month"] == last]
    prior = clients.loc[clients["month"] == last - pd.DateOffset(years=1), ["client_id", "aum"]]
    now = now.merge(prior.rename(columns={"aum": "aum_ly"}), on="client_id", how="left")
    now["aum_yoy"] = now["aum"] / now["aum_ly"] - 1
    return now.sort_values("aum", ascending=False)
