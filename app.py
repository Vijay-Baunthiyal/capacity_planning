import os
from typing import Optional, Tuple
import streamlit as st
import pandas as pd
from datetime import date
from data_fetcher import fetch_trips_data, fetch_pax_data
from charts import create_line_chart
from datetime import timedelta

# Constants
DEFAULT_CSV_PATH = os.path.join("data", "trips_data.csv")

st.set_page_config(page_title="Capacity Planning", layout="wide", initial_sidebar_state="expanded")

# --- Helpers ---------------------------------------------------------
@st.cache_data(ttl=3600)
def load_data(csv_path: str) -> pd.DataFrame:
    """
    Load CSV and return a DataFrame. Cached by Streamlit for performance.
    """
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"CSV file not found at {csv_path}. Run data_fetcher or place a CSV there.")
    df = pd.read_csv(csv_path)
    # Standardize and validate
    df.columns = [c.lower() for c in df.columns]
    df["travel_date"] = pd.to_datetime(df["travel_date"]).dt.date
    # Ensure numeric
    df["trips_count"] = 1
    df["passenger_count"] = 1.5
    # Fill null providers/routes
    df["transport_provider"] = df["transport_provider"].fillna("Unknown")
    df["master_route_name"] = df["master_route_name"].fillna("Unknown")
    return df

def filter_data(df: pd.DataFrame, provider: Optional[str], route: Optional[str], date_range: Tuple[date, date]) -> pd.DataFrame:
    """
    Apply sidebar filters and return filtered DataFrame
    """
    dff = df.copy()
    if provider and provider != "All":
        dff = dff[dff["transport_provider"] == provider]
    if route and route != "All":
        dff = dff[dff["master_route_name"] == route]
    if date_range:
        start, end = date_range
        dff = dff[(dff["travel_date"] >= start) & (dff["travel_date"] <= end)]
    return dff

# --- UI layout -------------------------------------------------------
def main():
    st.title("Trips & Passengers Dashboard")
    st.markdown("Interactive dashboard showing daily trip counts and passenger counts. Select filters in the sidebar.")

    # Sidebar - data source path (optional)
    st.sidebar.header("Data Source")
    csv_path = st.sidebar.text_input("CSV path", value=DEFAULT_CSV_PATH)

    # Load data (with error handling)
    try:
        df = load_data(csv_path)
    except Exception as e:
        st.sidebar.error(f"Failed to load data: {e}")
        st.stop()

    # Sidebar - filters
    st.sidebar.header("Filters")

    providers = ["All"] + sorted(df["transport_provider"].unique().tolist())
    selected_provider = st.sidebar.multiselect("Transport Provider", options=providers, default="All")

    routes = ["All"] + sorted(df["master_route_name"].unique().tolist())
    selected_route = st.sidebar.selectbox("Master Route", routes)

    min_date = df["travel_date"].min()
    # max_date = df["travel_date"].max()
    max_date = min_date + timedelta(days=365)  # approx 2 years

    # default date range: last 30 days if available
    default_start = max(min_date, max_date.replace(day=1)) if (max_date - min_date).days > 30 else min_date
    selected_date_range = st.sidebar.date_input("Date range", value=(min_date, max_date), min_value=min_date, max_value=max_date)

    # Validate date input shape
    if isinstance(selected_date_range, tuple) and len(selected_date_range) == 2:
        start_date, end_date = selected_date_range
    else:
        # In case user selects single date, treat as single-day range
        start_date = selected_date_range
        end_date = selected_date_range

    # Filter data
    filtered = filter_data(df, selected_provider, selected_route, (start_date, end_date))

    filtered = filtered.groupby(["travel_date", "transport_provider", "master_route_name"], as_index=False)[["trips_count", "passenger_count"]].sum().reset_index(drop=True)

    # Aggregate daily (in case data contains multiple rows per date/provider/route)
    daily = (
        filtered.groupby("travel_date", as_index=False)[["trips_count", "passenger_count"]]
        .sum()
        .sort_values("travel_date")
    )

    # Layout - Chart and KPI row
    st.subheader("Daily trips & passengers")
    if daily.empty:
        st.warning("No data matches the selected filters and date range.")
    else:
        chart = create_line_chart(daily)
        st.altair_chart(chart, use_container_width=True)

    # Data table
    st.subheader("Underlying data")
    # Show filtered rows (paged)
    st.dataframe(filtered.sort_values(["travel_date", "transport_provider", "master_route_name"]).reset_index(drop=True), height=300)

    # Download button
    csv_bytes = filtered.to_csv(index=False).encode("utf-8")
    st.download_button(label="Download filtered CSV", data=csv_bytes, file_name="trips_filtered.csv", mime="text/csv")

    # Footer
    st.markdown("---")

if __name__ == "__main__":
    # fetch_trips_data()
    fetch_pax_data()
    main()