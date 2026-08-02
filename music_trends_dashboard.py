"""
Music Trends BI Dashboard
============================
A filterable business-intelligence style dashboard over 100 years of
music data -- KPI cards, trend charts, and era segmentation.

This is built to mirror what a real Data/Product Analyst role expects:
  - KPI tracking
  - Interactive dashboards & reporting
  - Segmentation
  - Trend analysis with drill-down filters

SETUP:
    pip install streamlit pandas numpy matplotlib seaborn

RUN:
    streamlit run music_trends_dashboard.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(page_title="Music Trends Dashboard", page_icon="📊", layout="wide")

sns.set_style("whitegrid")

FEATURES = ["valence", "energy", "danceability", "acousticness",
            "tempo", "loudness", "speechiness", "instrumentalness", "liveness"]


@st.cache_data
def load_data():
    df = pd.read_csv("data.csv")
    df = df.dropna(subset=["year", "valence", "energy", "danceability", "acousticness"])
    df = df[(df["year"] >= 1920) & (df["year"] <= 2020)]
    if "name" in df.columns and "artists" in df.columns:
        df = df.drop_duplicates(subset=["name", "artists"])
    df["decade"] = (df["year"] // 10) * 10

    # Simple era segmentation -- groups decades into named eras
    def assign_era(decade):
        if decade < 1950:
            return "Golden Age (1920s-1940s)"
        elif decade < 1970:
            return "Rock & Roll Era (1950s-1960s)"
        elif decade < 1990:
            return "Disco/Synth Era (1970s-1980s)"
        elif decade < 2010:
            return "Digital Transition (1990s-2000s)"
        else:
            return "Streaming Era (2010s+)"

    df["era"] = df["decade"].apply(assign_era)
    return df


df = load_data()

# ----------------------------------------------------------------------
# Sidebar filters
# ----------------------------------------------------------------------
st.sidebar.header("🎛️ Filters")

decade_options = sorted(df["decade"].unique())
selected_decades = st.sidebar.multiselect(
    "Select Decades", decade_options, default=decade_options
)

era_options = sorted(df["era"].unique())
selected_eras = st.sidebar.multiselect(
    "Select Eras", era_options, default=era_options
)

min_popularity, max_popularity = st.sidebar.slider(
    "Popularity Range", 0, 100, (0, 100)
)

filtered_df = df[
    (df["decade"].isin(selected_decades)) &
    (df["era"].isin(selected_eras))
]
if "popularity" in df.columns:
    filtered_df = filtered_df[
        (filtered_df["popularity"] >= min_popularity) &
        (filtered_df["popularity"] <= max_popularity)
    ]

st.sidebar.metric("Tracks Matching Filter", f"{len(filtered_df):,}")

if len(selected_decades) < len(decade_options) and len(selected_eras) < len(era_options):
    st.sidebar.info(
        "⚠️ Decade and Era filters both apply together (AND logic). "
        "If results look narrower than expected, check that your "
        "selected decades actually fall within your selected eras."
    )

# ----------------------------------------------------------------------
# Header + KPI cards
# ----------------------------------------------------------------------
st.title("📊 Music Trends Dashboard")
st.caption("100 years of Spotify audio-feature data (1920-2020) — filterable BI view")

st.subheader("Key Metrics")
kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)

kpi1.metric("Total Tracks", f"{len(filtered_df):,}")
kpi2.metric("Avg. Valence", f"{filtered_df['valence'].mean():.3f}")
kpi3.metric("Avg. Energy", f"{filtered_df['energy'].mean():.3f}")
kpi4.metric("Avg. Danceability", f"{filtered_df['danceability'].mean():.3f}")
kpi5.metric("Avg. Acousticness", f"{filtered_df['acousticness'].mean():.3f}")

st.divider()

# ----------------------------------------------------------------------
# Trend charts
# ----------------------------------------------------------------------
tab1, tab2, tab3 = st.tabs(["📈 Trends Over Time", "🧩 Era Segmentation", "🔍 Feature Deep-Dive"])

with tab1:
    st.subheader("How Selected Metrics Trend Across Decades")

    metric_choice = st.multiselect(
        "Choose metrics to plot",
        FEATURES,
        default=["valence", "energy", "acousticness"]
    )

    if metric_choice:
        decade_trends = filtered_df.groupby("decade")[metric_choice].mean().reset_index()

        fig, ax = plt.subplots(figsize=(11, 5))
        for metric in metric_choice:
            ax.plot(decade_trends["decade"], decade_trends[metric],
                    marker="o", linewidth=2, label=metric.capitalize())
        ax.set_xlabel("Decade")
        ax.set_ylabel("Average Value")
        ax.legend()
        ax.grid(alpha=0.3)
        st.pyplot(fig)
    else:
        st.info("Select at least one metric above to see the trend chart.")

with tab2:
    st.subheader("Era-Level Comparison")

    era_summary = filtered_df.groupby("era")[FEATURES].mean().round(3)
    st.dataframe(era_summary, use_container_width=True)

    st.subheader("Track Volume by Era")
    era_counts = filtered_df["era"].value_counts()
    fig2, ax2 = plt.subplots(figsize=(9, 4))
    era_counts.plot(kind="barh", ax=ax2, color="#1DB954")
    ax2.set_xlabel("Number of Tracks")
    st.pyplot(fig2)

with tab3:
    st.subheader("Distribution Explorer")

    feature_x = st.selectbox("Feature to analyze", FEATURES, index=0)

    fig3, ax3 = plt.subplots(figsize=(10, 5))
    for decade in sorted(filtered_df["decade"].unique()):
        subset = filtered_df[filtered_df["decade"] == decade][feature_x]
        sns.kdeplot(subset, ax=ax3, label=f"{int(decade)}s", alpha=0.6)
    ax3.set_xlabel(feature_x.capitalize())
    ax3.set_title(f"Distribution of {feature_x.capitalize()} by Decade")
    ax3.legend(fontsize=8, ncol=2)
    st.pyplot(fig3)

    st.caption(
        "This shows not just the average, but the full spread — useful for "
        "spotting whether a decade has a consistent 'sound' (narrow, tall "
        "distribution) or highly varied output (wide, flat distribution)."
    )

st.divider()
st.caption(
    "Data: Spotify Dataset 1921-2020 (160K+ tracks). "
    "Built with Streamlit, Pandas, and Seaborn."
)