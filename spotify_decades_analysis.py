"""
Spotify "Sound of a Decade" — Day 1 Starter Script
====================================================
Goal: Has music actually gotten sadder/more anxious over the last century,
or is that just internet folklore? Let's find out with real data.

SETUP INSTRUCTIONS (do this first, on your own machine):
1. Go to Kaggle and search "Spotify Dataset 1921-2020, 160k+ Tracks"
   (dataset by yamaerenay, or similar — several versions exist, any with
   audio features + year column will work)
2. Download the CSV (likely named 'data.csv' or 'spotify_data.csv')
3. Place it in the same folder as this script
4. Install dependencies:
       pip install pandas numpy matplotlib seaborn scipy

Then just run: python spotify_decades_analysis.py
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

sns.set_style("whitegrid")

# ----------------------------------------------------------------------
# STEP 1: Load the data
# ----------------------------------------------------------------------
# NOTE: adjust the filename below to match whatever the Kaggle CSV is
# actually called once you download it.
DATA_PATH = "data.csv"

df = pd.read_csv(DATA_PATH)

print("=" * 60)
print("STEP 1: Data loaded")
print("=" * 60)
print(f"Shape: {df.shape}")
print(f"Columns: {list(df.columns)}")
print(df.head())

# ----------------------------------------------------------------------
# STEP 2: Basic cleaning
# ----------------------------------------------------------------------
# Common issue with this dataset: some rows have missing or malformed
# 'year' values, or duplicate tracks (same song, multiple releases).
# We handle both explicitly rather than silently — this is worth noting
# in your resume/README as a deliberate data-quality decision.

print("\n" + "=" * 60)
print("STEP 2: Cleaning")
print("=" * 60)

before = len(df)
df = df.dropna(subset=["year", "valence", "energy", "danceability", "acousticness"])
print(f"Dropped {before - len(df)} rows with missing core fields")

# Keep only a sane year range (dataset sometimes has stray bad values)
df = df[(df["year"] >= 1920) & (df["year"] <= 2020)]

# Deduplicate on track name + artist if those columns exist, to avoid
# double-counting re-releases/remasters skewing decade averages
if "name" in df.columns and "artists" in df.columns:
    before = len(df)
    df = df.drop_duplicates(subset=["name", "artists"])
    print(f"Dropped {before - len(df)} duplicate tracks")

# ----------------------------------------------------------------------
# STEP 3: Bucket into decades
# ----------------------------------------------------------------------
df["decade"] = (df["year"] // 10) * 10

print("\n" + "=" * 60)
print("STEP 3: Tracks per decade")
print("=" * 60)
print(df["decade"].value_counts().sort_index())

# ----------------------------------------------------------------------
# STEP 4: The core question — valence & energy trends over time
# ----------------------------------------------------------------------
decade_trends = df.groupby("decade")[
    ["valence", "energy", "danceability", "acousticness"]
].mean().reset_index()

print("\n" + "=" * 60)
print("STEP 4: Decade-level averages")
print("=" * 60)
print(decade_trends)

# Plot: valence & energy over decades — this is your headline chart
fig, axes = plt.subplots(2, 2, figsize=(13, 9))

for ax, feature, title, color in zip(
    axes.flat,
    ["valence", "energy", "danceability", "acousticness"],
    ["Valence (Musical Positivity)", "Energy (Intensity)",
     "Danceability", "Acousticness"],
    ["#1DB954", "#E63946", "#457B9D", "#F4A261"],
):
    ax.plot(decade_trends["decade"], decade_trends[feature],
            marker="o", linewidth=2.5, color=color)
    ax.set_title(title, fontsize=12, fontweight="bold")
    ax.set_xlabel("Decade")
    ax.set_ylabel(feature.capitalize())
    ax.grid(alpha=0.3)

plt.suptitle("How Music Has Changed: 1920s–2010s (Spotify Audio Features)",
             fontsize=15, fontweight="bold", y=1.02)
plt.tight_layout()
plt.savefig("decade_trends.png", dpi=150, bbox_inches="tight")
print("\nSaved chart: decade_trends.png")
plt.close()

# ----------------------------------------------------------------------
# STEP 5: Statistical rigor — is the valence trend real, or just noise?
# ----------------------------------------------------------------------
print("\n" + "=" * 60)
print("STEP 5: Regression — is the mood shift statistically real?")
print("=" * 60)

slope, intercept, r_value, p_value, std_err = stats.linregress(
    df["year"], df["valence"]
)

print(f"Valence vs. Year regression:")
print(f"  Slope:       {slope:.6f}  (change in valence per year)")
print(f"  R-squared:   {r_value**2:.4f}")
print(f"  P-value:     {p_value:.2e}")

if p_value < 0.05:
    direction = "declined" if slope < 0 else "increased"
    print(f"\n  --> Statistically significant: valence has {direction} "
          f"over time (p < 0.05).")
else:
    print(f"\n  --> Not statistically significant at p < 0.05 — the "
          f"'music got sadder' claim may not hold up in this data.")

# Same test for energy
slope_e, intercept_e, r_e, p_e, se_e = stats.linregress(df["year"], df["energy"])
print(f"\nEnergy vs. Year regression:")
print(f"  Slope:       {slope_e:.6f}")
print(f"  R-squared:   {r_e**2:.4f}")
print(f"  P-value:     {p_e:.2e}")

# ----------------------------------------------------------------------
# STEP 6 (stretch, for Day 2): valence vs energy decoupling
# ----------------------------------------------------------------------
# Interesting follow-up question: has music gotten MORE energetic while
# simultaneously getting LESS happy? If so, that's a genuinely
# non-obvious, resume-worthy insight worth digging into further.

print("\n" + "=" * 60)
print("Day 1 complete. Next steps for Day 2:")
print("=" * 60)
print("""
1. Look at decade_trends.png — does valence trend down while energy
   trends up? If so, that's your headline finding for Day 2.
2. Try grouping by genre (if the dataset has a genre column) to see
   which genres drove the biggest shifts.
3. Write up your findings in a README with the regression numbers
   as evidence, not just the chart.
""")