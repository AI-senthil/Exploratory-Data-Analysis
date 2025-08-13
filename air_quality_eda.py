import streamlit as st
import pandas as pd
import plotly.express as px
import os

# Set the path to your dataset
DATA_PATH = "India Air Quality.csv"

st.title("India Air Quality EDA Dashboard")

# Load the dataset
@st.cache_data
def load_data(path):
    if not os.path.exists(path):
        st.error(f"File not found: {path}")
        return None
    df = pd.read_csv(path, encoding='latin1')
    # Standardize column names to Title Case for consistency
    df.columns = [col.strip().title() for col in df.columns]
    return df

df = load_data(DATA_PATH)

if df is not None:
    # Automatically detect and convert only truly numeric columns
    pollutant_cols = []
    for col in df.columns:
        # Try to convert a sample of the column to numeric
        try:
            pd.to_numeric(df[col].dropna().iloc[0:10])
            pollutant_cols.append(col)
        except Exception:
            continue
    # Convert detected pollutant columns to numeric
    for col in pollutant_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    st.write("## Dataset Preview")
    st.dataframe(df.head())

    # Sidebar filters
    st.sidebar.header("Filters")
    if 'Location' in df.columns:
        locations = df['Location'].unique()
        selected_locations = st.sidebar.multiselect("Select Locations", locations, default=list(locations))
        df = df[df['Location'].isin(selected_locations)]
    if 'Date' in df.columns:
        df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
        valid_dates = df['Date'].dropna()
        if not valid_dates.empty:
            min_date, max_date = valid_dates.min(), valid_dates.max()
            date_range = st.sidebar.date_input("Select Date Range", [min_date, max_date], min_value=min_date, max_value=max_date)
            if isinstance(date_range, list) and len(date_range) == 2:
                df = df[(df['Date'] >= pd.to_datetime(date_range[0])) & (df['Date'] <= pd.to_datetime(date_range[1]))]
        else:
            st.warning("No valid dates available for filtering.")

    st.write("## Summary Statistics")
    st.write(df.describe())

    # Select pollutant for visualization
    if pollutant_cols:
        selected_pollutant = st.selectbox("Select Pollutant to Visualize", pollutant_cols)
        st.write(f"### {selected_pollutant} Over Time")
        fig = px.line(df, x='Date', y=selected_pollutant, color='Location', title=f"{selected_pollutant} Over Time")
        st.plotly_chart(fig)

        st.write(f"### Distribution of {selected_pollutant}")
        fig2 = px.histogram(df, x=selected_pollutant, color='Location', nbins=50, title=f"Distribution of {selected_pollutant}")
        st.plotly_chart(fig2)

    # Correlation heatmap
    st.write("## Correlation Heatmap")
    corr = df[pollutant_cols].corr()
    fig3 = px.imshow(corr, text_auto=True, aspect="auto", title="Correlation Heatmap of Pollutants")
    st.plotly_chart(fig3)
else:
    st.warning("No data loaded. Please check the dataset path.")
