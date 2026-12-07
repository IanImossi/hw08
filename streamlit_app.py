"""Wildcat Capital Insights: entry point. Page config, cached data, shared sidebar filters, navigation."""
import streamlit as st

from wildcat.data import build_monthly, client_snapshots, load_tables

st.set_page_config(page_title="Wildcat Capital Insights", page_icon=":material/monitoring:", layout="wide")


@st.cache_data(show_spinner="Loading Wildcat Capital data...")
def get_data():
    """Read the raw CSVs once, keep only the two tables the pages need."""
    tables = load_tables()
    return build_monthly(tables), client_snapshots(tables)


st.session_state["monthly"], st.session_state["clients"] = get_data()
monthly = st.session_state["monthly"]

page = st.navigation([
    st.Page("app_pages/growth_overview.py", title="Growth Overview", icon=":material/trending_up:", default=True),
    st.Page("app_pages/segment_detail.py", title="Segment Detail", icon=":material/donut_small:"),
    st.Page("app_pages/advisor_explorer.py", title="Advisor Explorer", icon=":material/badge:"),
    st.Page("app_pages/client_explorer.py", title="Client Explorer", icon=":material/group:"),
    st.Page("app_pages/about.py", title="About", icon=":material/info:"),
])

# Shared filters. They are drawn here on every run, so key= keeps their values when the page changes.
TIERS = ["Retail", "HNW", "UHNW"]
REGIONS = sorted(monthly["region"].unique())
with st.sidebar:
    st.header("Filters for all pages")
    st.selectbox("Year", sorted(monthly["year"].unique(), reverse=True), key="f_year")
    st.multiselect("Client tier", TIERS, default=TIERS, key="f_tier")
    st.multiselect("Region", REGIONS, default=REGIONS, key="f_region")
    st.caption("Synthetic course data, 2020 to 2024.")

page.run()
